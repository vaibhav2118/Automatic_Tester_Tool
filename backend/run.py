import sys
import os
import asyncio
import uvicorn

# Add project root to sys.path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

if __name__ == "__main__":
    # Use "backend.main:app" since we are running from project root context potentially
    # But if we run this script directly, we might need to be careful.
    # Let's try running uvicorn programmatically.
    # CRITICAL: reload=False is required on Windows when using ProactorEventLoop + Playwright + WebSockets
    # Enabling reload causes "connection closed" errors due to subprocess handling.
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)
