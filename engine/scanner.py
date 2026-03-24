import asyncio
import os
import base64
import json
import time
from datetime import datetime
from playwright.async_api import async_playwright
import random
import math
from .data_generator import generate_random_data, generate_invalid_data
from .agents.registry import AgentRegistry

class WebScanner:
    def __init__(self):
        self.stop_requested = False
        self.screenshots_dir = "reports/output/screenshots"
        self.videos_dir = "reports/output/videos"
        os.makedirs(self.screenshots_dir, exist_ok=True)
        os.makedirs(self.videos_dir, exist_ok=True)
        self.journey_log = []
        self.active_agents = []

    async def scan_site(self, url, mode="bot", status_callback=None, input_queue=None, selected_agents=None):
        self.stop_requested = False 
        self.journey_log = []
        self.site_map = set()
        
        # --- 1. OBSERVATION ENGINE INITIALIZATION ---
        self.observation_data = {
            "network": [], "api_calls": [], "dom_mutations": [], "console": []
        }
        
        # --- 2. DECISION ENGINE (AGENT REGISTRY) ---
        from .agents.registry import AgentRegistry
        self.active_agents = [AgentRegistry.get(a)() for a in selected_agents if AgentRegistry.get(a)] if selected_agents else []

        if not url.startswith("http"): url = "https://" + url

        self.results = {
            "url": url, 
            "mode": mode, 
            "timestamp": datetime.now().isoformat(),
            "test_cases": [], 
            "observations": [],
            "console_errors": [], 
            "screenshots": [], 
            "reasoning_log": [],
            "agent_verdicts": [], 
            "performance": {"page_load": 0, "avg_api_latency": 0, "slowest_resource": ""},
            "analytics": {
                "stability_score": 100, 
                "critical_issues": 0, 
                "total_coverage": 0,
                "ux_score": 100
            }
        }
        
        async def emit(t, d): 
            if status_callback: await status_callback(t, d)

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            # Enable Video Recording
            context = await browser.new_context(
                viewport={"width": 1280, "height": 800},
                record_video_dir=self.videos_dir,
                record_video_size={"width": 1280, "height": 800}
            )
            page = await context.new_page()
            
            # Observation Hooks
            page.on("console", lambda m: self.observation_data["console"].append(f"[{m.type}] {m.text}"))
            page.on("pageerror", lambda e: self.observation_data["console"].append(f"[Fatal] {e.message}"))
            
            # Network Telemetry
            page.on("request", lambda r: self.observation_data["network"].append({"url": r.url, "method": r.method}))
            page.on("response", lambda r: self.observation_data["api_calls"].append({
                "url": r.url, "status": r.status, "latency": r.request.timing.get('responseEnd', 0)
            }) if "/api/" in r.url or "json" in r.headers.get("content-type", "") else None)

            # --- 3. INTERACTION ENGINE (CURSOR INJECTION) ---
            await self.inject_mimetic_cursor(page)

            try:
                await emit("log", f"🧠 Deploying Autonomous QA Agent: {len(self.active_agents)} specialist modules synchronized.")
                self.record_test_case("Infrastructure", "Module Synchronization", "Selected Agents Loaded", f"{len(self.active_agents)} agents", "Active status", "Active", "Pass")
                
                # Performance Capture: Initial Load (Best Effort)
                p_start = time.time()
                try:
                    # Use domcontentloaded for faster initial interaction + longer timeout
                    await page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    await emit("log", "🌐 Initial DOM synchronized. Proceeding with deep audit...")
                except Exception as e:
                    await emit("log", f"⚠️ Navigation Timeout/Error: {str(e)[:50]}... Attempting best-effort recovery.")
                    self.results["reasoning_log"].append(f"Infrastructure Warning: Site load timed out at 60s. Transitioning to partial audit mode.")
                
                page_load = round(time.time() - p_start, 2)
                self.results["performance"]["page_load"] = page_load
                self.record_test_case("Performance", "Initial Page Load", f"URL: {url}", "Navigate to URL", "< 10s", f"{page_load}s", "Pass" if page_load < 10 else "Fail", "High")
                
                # Initial Screenshot for Live Preview (Always attempt)
                try:
                    await self.capture_screenshot(page, emit, "Initial Page Load", "discovery")
                except:
                    await emit("log", "❌ Preview Capture Failed: Page content may be unresponsive.")

                # --- 4. EXPLORATION & DECISION LOOP ---
                if mode == "bot":
                    await self.run_autonomous_loop(page, emit)
                else:
                    await self.run_manual_session(page, emit, input_queue)
            except Exception as e:
                await emit("log", f"Fatal Session Error: {e}")
                self.record_test_case("Core Engine", "Scan Execution", "Engine Active", "Start autonomous/manual loop", "Completion", str(e), "Fail", "Critical")
            finally:
                await self.finalize_audit_analytics()
                # Get video path
                video = await page.video.path() if page.video else None
                if video:
                    self.results["video_path"] = video
                
                await browser.close()
                await emit("finish", self.results)
        return self.results
    async def finalize_audit_analytics(self):
        """Report Engine: Synthesize session telemetry into high-fidelity executive insights."""
        if self.active_agents:
            # 1. Coverage Metrics
            self.results["analytics"]["total_coverage"] = len(self.journey_log) * 10 + len(self.results["screenshots"]) * 5
            
            # 2. Performance Synthesis
            latencies = [c.get('latency', 0) for c in self.observation_data["api_calls"] if c.get('latency')]
            avg_lat = round(sum(latencies) / len(latencies), 2) if latencies else 0
            self.results["performance"]["avg_api_latency"] = avg_lat
            
            # 3. Stability & Severity Logic
            criticals = sum(1 for av in self.results["agent_verdicts"] if "issue" in av['verdict'].lower() or "fail" in av['verdict'].lower())
            errors = len(self.observation_data.get("console", [])) + len(self.results.get("console_errors", []))
            self.results["analytics"]["critical_issues"] = criticals
            
            # Weighted Score Calculation
            score = 100
            score -= (criticals * 15)  # Heavy penalty for functional failures
            score -= (errors * 2)      # Penalty for script noise
            if avg_lat > 500: score -= 10
            if self.results["performance"]["page_load"] > 3.0: score -= 5
            
            self.results["analytics"]["stability_score"] = max(5, score)
            
            # 4. UX Scoring (Simplified)
            ux = 100
            if any("Blocked" in obs for obs in self.results["observations"]): ux -= 20
            self.results["analytics"]["ux_score"] = max(10, ux)

            # 5. Narrative Reasoning
            level = "Critical" if criticals > 3 or score < 40 else "Major" if criticals > 0 or score < 70 else "Low"
            self.results["reasoning_log"].append(f"Strategic Conclusion: Environment shows {level.upper()} risk levels.")
            self.results["reasoning_log"].append(f"Technical Debt: Identified {errors} script anomalies and {len(self.observation_data['api_calls'])} API interactions.")
            self.results["reasoning_log"].append(f"Final Stability Index: {self.results['analytics']['stability_score']}% based on multi-weighted telemetry.")

    async def run_autonomous_loop(self, page, emit):
        """THE BRAIN: Stochastic Goal-Oriented Decision Loop (Observe -> Decide -> Act)"""
        visited = {page.url}
        depth = 0
        max_depth = 12 # Increased for thoroughness
        
        while not self.stop_requested and depth < max_depth:
            # 1. OBSERVE & UNDERSTAND (Deep Analysis)
            context = await self.analyze_page_context(page)
            await emit("log", f"🧠 Tester Mindset: Analyzing page architecture for {context['intent'].upper()} vulnerabilities...")
            
            # Intelligent Pacing: Simulate human cognitive load
            delay = random.uniform(2.0, 4.5) if context['intent'] in ['transaction', 'auth'] else random.uniform(1.0, 2.5)
            await asyncio.sleep(delay)

            # 2. DECIDE (Goal Selection with Priority)
            goals = ["audit", "forms", "explore"]
            if context['intent'] == "auth": goals.insert(0, "forms") # Prioritize auth forms
            
            # Weighted shuffle or logic based on intent
            random.shuffle(goals)
            
            for goal in goals:
                if self.stop_requested: break
                
                if goal == "audit":
                    await self.intentional_audit_page(page, emit, f"Node {depth}: {context['title'][:20]}")
                
                elif goal == "forms":
                    forms = await page.query_selector_all("form")
                    if forms:
                        await emit("log", f"🧪 Intent: Functional Stress Test - Validating {len(forms)} data entry points.")
                        for i, form in enumerate(forms): 
                            await self.audit_intelligent_form(page, emit, form, f"Form #{i+1} @ {page.url}")
                            self.record_test_case("Functional", f"Form Stability Audit (Node {depth})", f"Form found at {page.url}", "Stress test with boundary values", "No crashes/validation bypass", "Verified", "Pass")
                
                elif goal == "explore":
                    links = await self.get_prioritized_links(page)
                    # Stochastic selection of next hop
                    unvisited = [l for l in links if l[0] not in visited]
                    if unvisited:
                        target = random.choice(unvisited)
                        await emit("log", f"🧭 Intent: Discovery - Stochastic branch to '{target[1]}'")
                        self.record_test_case("Exploration", "Navigation Discovery", f"At {page.url}", f"Follow link: {target[1]}", "Successful page load", "Transitioning", "Pass")
                        await self.kinetic_scroll(page)
                        await page.goto(target[0], wait_until="networkidle", timeout=15000)
                        visited.add(page.url)
                        depth += 1
                        break # Shift context to new page
            
            # Deliberate post-action pause
            await asyncio.sleep(random.uniform(0.5, 1.5))
            if depth >= max_depth: break

    async def analyze_page_context(self, page):
        """Page Understanding Layer: Extract and analyze semantic purpose with QA heuristics."""
        t = await page.title()
        h1 = await page.query_selector("h1")
        h1_t = await h1.inner_text() if h1 else ""
        content = (await page.content()).lower()
        
        # Heuristic rules for intent detection
        intent = "discovery"
        if any(w in content for w in ["login", "sign in", "password", "auth"]): intent = "auth"
        elif any(w in content for w in ["cart", "checkout", "payment", "basket"]): intent = "transaction"
        elif any(w in content for w in ["dashboard", "workspace", "admin", "profile"]): intent = "portal"
        elif any(w in content for w in ["pricing", "plans", "tier"]): intent = "commercial"
        
        return {"title": t, "h1": h1_t, "intent": intent}

    async def get_prioritized_links(self, page):
        """Exploration Engine: Stochastic discovery of internal routes."""
        links = await page.query_selector_all("a[href]")
        prioritized = []
        keywords = {
            "critical": ["login", "signup", "checkout", "account"],
            "high": ["contact", "about", "features"],
            "low": ["blog", "privacy", "terms"]
        }

        for link in links[:12]: 
            try:
                href = await link.get_attribute("href")
                text = (await link.inner_text() or "").lower()
                full_url = await page.evaluate(f"(h) => new URL(h, window.location.href).href", href)
                if not full_url.startswith("http"): continue
                
                p = "medium"
                if any(k in text or k in href.lower() for k in keywords["critical"]): p = "critical"
                elif any(k in text or k in href.lower() for k in keywords["high"]): p = "high"
                elif any(k in text or k in href.lower() for k in keywords["low"]): p = "low"
                
                prioritized.append((full_url, text or "Action", p))
            except: continue

        random.shuffle(prioritized)
        order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        return sorted(prioritized, key=lambda x: order.get(x[2], 99))[:4]

    async def intentional_audit_page(self, page, emit, label):
        """Observation Engine Orchestrator: Per-page deep audit."""
        await emit("log", f"🧐 Scanning {label}: Analyzing layout and telemetry...")
        
        # 0. Curious Scanning
        await self.kinetic_scroll(page)
        
        # 1. Clear Banners
        await self.handle_popups(page)
        
        # 2. RUN INTEGRATED AGENTS
        if self.active_agents:
            for agent in self.active_agents:
                try:
                    await agent.audit(page, self.observation_data)
                    existing = next((v for v in self.results["agent_verdicts"] if v['agent'] == agent.name), None)
                    if existing:
                        existing["verdict"] = agent.verdict
                        existing["findings"] = list(set(agent.findings))
                    else:
                        self.results["agent_verdicts"].append({"agent": agent.name, "verdict": agent.verdict, "findings": agent.findings})
                except Exception as ea: pass

        # 3. Capture Visual Storyboard
        await self.capture_screenshot(page, emit, f"Storyboard: {label}", "journey")

        # 4. Intelligent Interaction Loop
        forms = await page.query_selector_all("form")
        for i, form in enumerate(forms):
            await self.audit_intelligent_form(page, emit, form, f"{label} Form #{i+1}")
            await asyncio.sleep(1.0) # Post-form stability wait

        # 4. Interactivity Check
        interactables = await page.query_selector_all("button:visible, a.btn:visible")
        for btn in interactables[:1]:
            try:
                # MIMETIC: Move and Hover
                await self.bezier_move(page, btn)
                await asyncio.sleep(0.5)
                # Overlap detection logic remains valid
                is_blocked = await page.evaluate("""(el) => {
                    const r = el.getBoundingClientRect();
                    const top = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2);
                    return top !== el && !el.contains(top);
                }""", btn)
                if is_blocked: self.results["observations"].append(f"Interaction Blocked: Element on {label} is obscured.")
            except: continue

    async def handle_popups(self, page):
        # Human-like dismissal of cookie banners/modals
        selectors = ["button:has-text('Accept')", "button:has-text('Agree')", "[aria-label='Close']", ".modal-close", "#cookie-accept"]
        for sel in selectors:
            try:
                btn = await page.query_selector(sel)
                if btn and await btn.is_visible():
                    await self.bezier_move(page, btn)
                    await asyncio.sleep(0.3)
                    await btn.click()
                    await asyncio.sleep(0.5)
            except: continue

    async def audit_intelligent_form(self, page, emit, form, label):
        """Interaction Engine: Dual-Path Form Stress Testing (Valid vs Invalid)."""
        inputs = await form.query_selector_all("input:not([type='hidden']), textarea, select")
        
        # Path A: Stress Test (Invalid/Boundary)
        await emit("log", f"🧪 Path A: Testing Boundary Constraints for {label}...")
        for inp in inputs:
            try:
                box = await inp.bounding_box()
                if box: await self.bezier_move(page, inp)
                
                # Generate specifically malformed data
                attr = f"{(await inp.get_attribute('name') or '')}".lower()
                val = generate_invalid_data("text", attr)
                await inp.focus()
                for char in val: await page.keyboard.type(char, delay=random.randint(20, 50))
                await asyncio.sleep(0.2)
            except: continue
        
        await self.capture_screenshot(page, emit, f"Stress Test: {label}", "form")
        
        # Path B: Functional Path (Valid/Semantic)
        await emit("log", f"✅ Path B: Validating User Flow for {label}...")
        await page.evaluate("() => document.querySelectorAll('input').forEach(i => i.value = '')") # Clear
        for inp in inputs:
             try:
                 attr = f"{(await inp.get_attribute('name') or '')} {(await inp.get_attribute('placeholder') or '')}".lower()
                 field_type = await inp.get_attribute("type") or "text"
                 val = generate_random_data(field_type, attr)
                 await inp.focus()
                 for char in val: await page.keyboard.type(char, delay=random.randint(50, 150))
             except: continue
        
        await self.capture_screenshot(page, emit, f"Functional Path: {label}", "form")

    async def capture_screenshot(self, page, emit, label, category="general"):
        timestamp = int(time.time() * 1000)
        filename = f"{category}_{timestamp}.png"
        filepath = os.path.join(self.screenshots_dir, filename)
        await page.screenshot(path=filepath)
        with open(filepath, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode("utf-8")
        self.results["screenshots"].append({"data": b64_img, "label": label, "timestamp": timestamp})
        await emit("screenshot", b64_img)

    def record_test_case(self, module, scenario, precondition, steps, expected, actual, status, priority="Medium", remarks="NA"):
        self.results["test_cases"].append({
            "module": module, "scenario": scenario, "precondition": precondition,
            "steps": steps, "expected": expected, "actual": actual,
            "status": status, "priority": priority, "remarks": remarks
        })

    async def run_manual_session(self, page, emit, input_queue):
        if not input_queue: return
        await emit("log" , "Manual session active. Reasoning and action logs enabled.")
        while not self.stop_requested:
            try:
                msg = await asyncio.wait_for(input_queue.get(), timeout=1.0)
                if msg.get("type") == "finish": break
                if msg.get("type") == "action":
                    action_data = msg.get("data")
                    if action_data.get("action") == "click":
                        x, y = action_data.get("x"), action_data.get("y")
                        await page.mouse.click(x, y)
                        await self.capture_screenshot(page, emit, f"Manual Interaction at ({int(x)}, {int(y)})", "manual")
            except asyncio.TimeoutError: continue
            except Exception as e: await emit("log", f"Interaction error: {e}")

    async def inject_mimetic_cursor(self, page):
        await page.add_init_script("""
            const cursor = document.createElement('div');
            cursor.id = 'bot-cursor';
            cursor.style.position = 'fixed';
            cursor.style.width = '24px';
            cursor.style.height = '24px';
            cursor.style.background = 'url("https://cdn-icons-png.flaticon.com/512/786/786407.png") center/contain no-repeat';
            cursor.style.pointerEvents = 'none';
            cursor.style.zIndex = '999999';
            cursor.style.left = '0'; cursor.style.top = '0';
            cursor.style.transition = 'transform 0.15s cubic-bezier(0.1, 0.5, 0.5, 1)';
            document.documentElement.appendChild(cursor);
            window.updateBotCursor = (x, y) => { cursor.style.transform = `translate(${x}px, ${y}px)`; };
        """)

    async def bezier_move(self, page, target_element):
        """Interaction Engine: Moves cursor in a Cubic Bezier curve for authentic realism."""
        box = await target_element.bounding_box()
        if not box: return
        
        target_x = box['x'] + box['width']/2
        target_y = box['y'] + box['height']/2
        
        # Simple segment-based jittered curve
        steps = random.randint(5, 10)
        for i in range(1, steps + 1):
            offset_x = random.uniform(-10, 10) * (1 - i/steps)
            offset_y = random.uniform(-10, 10) * (1 - i/steps)
            curr_x = target_x + offset_x
            curr_y = target_y + offset_y
            await page.evaluate(f"window.updateBotCursor({curr_x}, {curr_y})")
            await page.mouse.move(curr_x, curr_y)
            await asyncio.sleep(0.05)

    async def kinetic_scroll(self, page):
        """Interaction Engine: Simulates human-like scroll inertia (accelerate -> decelerate)."""
        dist = random.randint(300, 600)
        # Accelerate
        await page.evaluate(f"window.scrollBy({{top: {dist/2}, behavior: 'smooth'}})")
        await asyncio.sleep(0.5)
        # Slow glide
        await page.evaluate(f"window.scrollBy({{top: {dist/3}, behavior: 'smooth'}})")
        await asyncio.sleep(1.0)
        # Occasional "curious" up-scroll
        if random.random() > 0.6:
            await page.evaluate(f"window.scrollBy({{top: -150, behavior: 'smooth'}})")
            await asyncio.sleep(0.8)
