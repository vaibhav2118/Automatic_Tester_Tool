from .base import BaseAgent

class PerformanceAgent(BaseAgent):
    def __init__(self):
        super().__init__("performance", "Performance Expert", "Measures page load, Time to Interactive (TTI), and API latency.", "Performance")

    async def audit(self, page, telemetry):
        # 1. API Latency Heuristics
        api_latencies = [c['latency'] for c in telemetry.get('api_calls', [])]
        if api_latencies:
            avg_lat = sum(api_latencies) / len(api_latencies)
            max_lat = max(api_latencies)
            self.findings.append(f"Average API Response: {avg_lat:.2f}ms (Peak: {max_lat}ms)")
            if avg_lat > 500: self.findings.append("Performance Risk: Elevated API latency detected across the session.")
        
        # 2. Rendering Metrics (Simulated from telemetry)
        perf_data = telemetry.get('performance', {})
        p_load = perf_data.get('page_load', 0)
        dom_content = perf_data.get('dom_content', 0)
        
        if p_load > 0:
            self.findings.append(f"Standard Page Load Time: {p_load:.2f}s")
            if p_load > 2.5: 
                self.findings.append("Vitals Warning: LCP (Largest Contentful Paint) equivalent exceeds 2.5s threshold.")
        
        if dom_content > 0:
            self.findings.append(f"DOM Content Loaded: {dom_content:.2f}s")

        self.verdict = "Optimized" if not [f for f in self.findings if "Warning" in f or "Risk" in f] else "Sub-optimal"
