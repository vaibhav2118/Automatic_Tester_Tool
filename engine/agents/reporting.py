from .base import BaseAgent

class ExecutiveSummaryAgent(BaseAgent):
    def __init__(self):
        super().__init__("executive", "Executive Summary", "Writes human-like stakeholder summaries.", "Reporting")

    async def audit(self, page, telemetry):
        criticals = sum(1 for c in telemetry.get('api_calls', []) if c['status'] >= 400)
        # Check for navigation timeouts in reason logs
        is_partial = any("timed out" in r.lower() for r in self.findings) # Note: Findings are cleared per audit
        # Better: check for global state flags to be implemented if needed, 
        # but for now we look at telemetry or page load
        p_load = telemetry.get('performance', {}).get('page_load', 0)
        
        stability = "Stable" if criticals == 0 and p_load < 10 else "Degraded" if criticals < 3 else "Critical"
        if p_load > 60: stability = "Infrastructure Failure"

        summary = f"Autonomous Analysis Conclusion: ENVIRONMENT STATUS IS {stability.upper()}. "
        if stability == "Infrastructure Failure":
            summary += "THE TARGET SYSTEM FAILED TO RESPOND WITHIN OPERATIONAL THRESHOLDS (60s). "
        
        summary += f"Our specialist swarm revealed {criticals} functional blockers across the user journey. "
        
        self.findings = [
            summary,
            "Quality Assurance Verdict: Stability thresholds were challenged by extreme latency profiles." if p_load > 10 else "Quality Assurance Verdict: The site architecture demonstrates logical consistency."
        ]
        self.verdict = "Verified"

class MasterTesterAgent(BaseAgent):
    def __init__(self):
        super().__init__("master_tester", "Master Tester", "Senior auditor synthesizing core intelligence.", "Reporting")

    async def audit(self, page, telemetry):
        # High-fidelity synthesis of telemetry
        errors = len(telemetry.get('console', []))
        api_fails = sum(1 for c in telemetry.get('api_calls', []) if c['status'] >= 400)
        perf_data = telemetry.get('performance', {})
        p_load = perf_data.get('page_load', 0)
        
        narration = "As a Lead QA Architect, I've synthesized the following strategic insights: "
        
        if p_load > 30:
            narration += f"CRITICAL INFRASTRUCTURE ALERT: Initial paint exceeds 30s ({p_load}s). This environment is currently inoperable for general users. "
        elif p_load > 3:
            narration += f"Strategic Performance Risk: The initial paint latency ({p_load}s) exceeds the 3s benchmark. "

        if api_fails > 0:
            narration += f"Backend stability is compromised by {api_fails} failing endpoints. "
        
        if errors > 5:
            narration += f"The client-side environment is noisy with {errors} script exceptions. "

        self.findings = [
            narration,
            "Technical Strategic Recommendation: Investigate server response times and asset optimization to recover from critical latency." if p_load > 10 else "Technical Strategic Recommendation: Maintain current stability while optimizing micro-interactions."
        ]
        self.verdict = "Critical" if p_load > 30 else "Refined"

class HealthScoreAgent(BaseAgent):
    def __init__(self):
        super().__init__("health", "Health Scorer", "Calculates overall site health percentage.", "Reporting")

    async def audit(self, page, telemetry):
        score = 100
        if not page.url.startswith("https"): score -= 30
        
        slow_calls = [c for c in telemetry.get('api_calls', []) if c['latency'] > 800]
        score -= (len(slow_calls) * 2)
        
        failed_res = [c for c in telemetry.get('api_calls', []) if c['status'] >= 400]
        score -= (len(failed_res) * 5)
        
        score = max(5, score)
        self.findings = [f"Environment Health Index: {score}/100."]
        if score < 70: self.findings.append("Operational Warning: Stability threshold breached.")
        self.verdict = f"{score}%"
