import sys
import asyncio

# Set the event loop policy for Windows *before* importing anything else (like fastapi or playwright)
# This is crucial for Playwright to work on Windows, especially with uvicorn reloader.
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
import json
from datetime import datetime

from pydantic import BaseModel
from engine.scanner import WebScanner
from reports.reporter import ReportGenerator
from backend import history_manager
import os

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="TestGenie API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

scanner = WebScanner()
reporter = ReportGenerator()

class ScanRequest(BaseModel):
    url: str
    username: str = None
    password: str = None

@app.get("/api/status")
async def root():
    return {"message": "TestGenie API is running"}

@app.get("/api/history")
def get_scan_history():
    return history_manager.get_history()

@app.websocket("/ws/scan")
async def websocket_scan(websocket: WebSocket):
    await websocket.accept()
    input_queue = asyncio.Queue()
    scanner_task = None

    try:
        # Wait for the initial message containing the URL and Mode
        data = await websocket.receive_text()
        request_data = json.loads(data)
        url = request_data.get("url")
        mode = request_data.get("mode", "bot")
        selected_agents = request_data.get("agents", []) # ["ux", "seo", "security"]

        if not url:
            await websocket.send_json({"type": "error", "data": "No URL provided"})
            return

        async def run_ai_qa_system():
            import subprocess
            import threading
            
            script_dir = os.path.dirname(os.path.abspath(__file__))
            ai_qa_system_dir = os.path.abspath(os.path.join(script_dir, "..", "ai-qa-system"))
            
            # On Windows, npx is typically npx.cmd
            npx_cmd = "npx.cmd" if sys.platform == "win32" else "npx"
            cmd = [npx_cmd, "ts-node", "apps/test-runner/index.ts", url]
            
            loop = asyncio.get_running_loop()
            log_queue = asyncio.Queue()
            reports_future = loop.create_future()
            
            def run_process():
                try:
                    process = subprocess.Popen(
                        cmd,
                        cwd=ai_qa_system_dir,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        encoding='utf-8',
                        errors='replace'
                    )
                    
                    reports_json = None
                    is_reading_reports = False
                    report_buffer = ""
                    
                    for line in process.stdout:
                        line_text = line.strip()
                        if line_text == "===TESTGENIE_REPORTS===":
                            is_reading_reports = True
                            continue
                        elif line_text == "=======================" and is_reading_reports:
                            is_reading_reports = False
                            try:
                                reports_json = json.loads(report_buffer)
                            except Exception as e:
                                loop.call_soon_threadsafe(log_queue.put_nowait, f"Error parsing reports JSON: {e}")
                            continue
                        
                        if is_reading_reports:
                            report_buffer += line_text
                        else:
                            if line_text:
                                loop.call_soon_threadsafe(log_queue.put_nowait, line_text)
                    
                    process.wait()
                    def safe_set_result():
                        if not reports_future.done():
                            reports_future.set_result(reports_json)
                    loop.call_soon_threadsafe(safe_set_result)
                except Exception as e:
                    loop.call_soon_threadsafe(log_queue.put_nowait, f"Process execution failed: {e}")
                    def safe_set_result_err():
                        if not reports_future.done():
                            reports_future.set_result(None)
                    loop.call_soon_threadsafe(safe_set_result_err)
                        
            thread = threading.Thread(target=run_process, daemon=True)
            thread.start()
            
            # Yield lines as they come in until the future is done and queue is empty
            while not reports_future.done() or not log_queue.empty():
                try:
                    line = await asyncio.wait_for(log_queue.get(), timeout=0.1)
                    try:
                        await websocket.send_json({"type": "log", "data": line})
                    except Exception:
                        pass
                except asyncio.TimeoutError:
                    continue
                    
            return await reports_future

        scanner_task = asyncio.create_task(run_ai_qa_system())

        # Listen for real-time actions or stop/finish commands
        while not scanner_task.done():
            try:
                # Use wait_for to check if scanner finished while waiting for msg
                msg_text = await asyncio.wait_for(websocket.receive_text(), timeout=0.5)
                msg = json.loads(msg_text)
                
                if msg.get("type") == "stop":
                    scanner_task.cancel()
            except asyncio.TimeoutError:
                continue
            except WebSocketDisconnect:
                break

        try:
            reports_data = await scanner_task
        except asyncio.CancelledError:
            reports_data = None
            try:
                await websocket.send_json({"type": "log", "data": "Scan stopped."})
            except Exception:
                pass

        # Save to history
        scan_entry = {
            "url": url,
            "status": "Completed" if reports_data else "Stopped/Failed",
            "timestamp": datetime.now().strftime("%Y-%m-%d, %H:%M:%S"),
            "mode": mode,
            "stability": 100, # Handled internally by AI QA System now
            "ux_quality": 100,
            "pdf_report": reports_data.get("pdf_report") if reports_data else None,
            "excel_report": reports_data.get("excel_report") if reports_data else None,
            "screenshots_zip": None,
            "video_url": None
        }
        
        if reports_data:
            history_manager.save_scan(scan_entry)

            # Send completion message (Storytelling payload)
            # The structure matches what Dashboard expects to render
            await websocket.send_json({
                "type": "complete",
                "data": {
                    **scan_entry,
                    "analytics": {
                        "stability_score": 100,
                        "ux_score": 100,
                        "risk_matrix": {"level": "Low", "description": "See AI QA System comprehensive reports."}
                    },
                    "agent_verdicts": [],
                    "reasoning_log": ["AI QA System successfully audited the application."]
                }
            })

    except Exception as e:
        import traceback
        traceback.print_exc()
        if not scanner_task or not scanner_task.done():
             await websocket.send_json({"type": "error", "data": str(e)})

def generate_playwright_script(url, actions):
    script = [
        "const { chromium } = require('playwright');",
        "",
        "(async () => {",
        "  const browser = await chromium.launch({ headless: false });",
        "  const context = await browser.new_context({ viewport: { width: 1280, height: 800 } });",
        "  const page = await context.newPage();",
        f"  await page.goto('{url}');",
        "  console.log('Testing journey started...');",
        ""
    ]
    
    for action in actions:
        if action['type'] == 'click':
            script.append(f"  // Manual Click recorded at {int(action['x'])}, {int(action['y'])}")
            script.append(f"  await page.mouse.click({action['x']}, {action['y']});")
            script.append("  await page.waitForTimeout(500);")
            
    script.extend([
        "",
        "  console.log('Journey completed successfully.');",
        "  await browser.close();",
        "})();"
    ])
    return "\\n".join(script)

@app.post("/scan")
async def start_scan(request: ScanRequest):
    # Backward compatibility or fallback
    try:
        results = await scanner.scan_site(request.url)
        pdf_path = reporter.generate_pdf(results, request.url)
        excel_path = reporter.generate_excel(results, request.url)
        return {
            "status": "success", 
            "results": results,
            "reports": {
                "pdf": f"/reports/{os.path.basename(pdf_path)}",
                "excel": f"/reports/{os.path.basename(excel_path)}"
            }
        }
    except Exception as e:
         raise HTTPException(status_code=500, detail=str(e))

from fastapi.staticfiles import StaticFiles
# Serve reports and frontend
app.mount("/reports", StaticFiles(directory="reports/output"), name="reports")
app.mount("/ai-qa-system/reports", StaticFiles(directory="ai-qa-system/reports"), name="ai_reports")
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
