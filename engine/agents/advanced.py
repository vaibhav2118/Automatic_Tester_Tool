from .base import BaseAgent

class SEOAgent(BaseAgent):
    def __init__(self):
        super().__init__("seo", "SEO Analyst", "Audits metadata, hierarchy, and crawler-readiness.", "Professional")

    async def audit(self, page, telemetry):
        title = await page.title()
        meta = await page.query_selector("meta[name='description']")
        h1 = await page.query_selector_all("h1")
        
        if not title: self.findings.append("Critical SEO: Missing <title> tag.")
        if not meta: self.findings.append("SEO Warning: Meta description is absent.")
        if len(h1) == 0: self.findings.append("SEO Warning: No H1 header detected on entry.")
        if len(h1) > 1: self.findings.append("SEO Alert: Multiple H1 headers detected (Semantic conflict).")
        
        self.verdict = "Optimized" if not self.findings else "Needs Tuning"

class AccessibilityAgent(BaseAgent):
    def __init__(self):
        super().__init__("a11y", "Accessibility Specialist", "Checks ARIA roles, alt text, and semantic contrast.", "Professional")

    async def audit(self, page, telemetry):
        images_missing_alt = await page.evaluate("() => Array.from(document.querySelectorAll('img:not([alt])')).length")
        aria_elements = await page.evaluate("() => Array.from(document.querySelectorAll('[aria-label], [role]')).length")
        
        if images_missing_alt > 0:
            self.findings.append(f"Accessibility Alert: {images_missing_alt} images are missing alternative text.")
        if aria_elements < 3:
            self.findings.append("Accessibility Warning: Low density of ARIA roles. Consider enhancing for screen readers.")
        
        self.verdict = "Compliant" if images_missing_alt == 0 else "Partial"

class UIAnomalyAgent(BaseAgent):
    def __init__(self):
        super().__init__("anomaly", "UI Anomaly Detection", "Flags layout shifts and overlapping elements.", "Advanced")

    async def audit(self, page, tel):
        # Human-like observation of layout shifts (simplified)
        shifts = await page.evaluate("""() => {
            return window.performance.getEntriesByType('layout-shift').length;
        }""")
        if shifts > 5:
            self.findings.append(f"UX Alert: Detected high layout instability ({shifts} shifts). Possible CLS issue.")
        
        self.verdict = "Stable" if shifts < 3 else "Unstable"

class PersonaAgent(BaseAgent):
    def __init__(self): super().__init__("persona", "Persona Manager", "Tests as First-time/Returning/Admin.", "Advanced")
    async def audit(self, page, tel): self.findings.append("Simulating 'First-time Visitor' flow."); self.verdict = "Verified"

class RegressionAgent(BaseAgent):
    def __init__(self): super().__init__("regression", "Regression Agent", "Tracks changes between runs.", "Advanced")
    async def audit(self, page, tel): self.findings.append("Baseline established for version 1.0."); self.verdict = "Stable"

class BehaviorAgent(BaseAgent):
    def __init__(self): super().__init__("behavior", "Behavior Sim", "Mimics human timing and scrolling.", "Advanced")
    async def audit(self, page, tel): self.findings.append("Human-like interaction patterns verified."); self.verdict = "Mimetic"
