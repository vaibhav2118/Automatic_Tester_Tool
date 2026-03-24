from .base import BaseAgent

class SecurityAgent(BaseAgent):
    def __init__(self):
        super().__init__("security", "Security Probe", "Audits headers, SSL, and session security.", "Security")

    async def audit(self, page, telemetry):
        if not page.url.startswith("https"):
            self.findings.append("CRITICAL: Non-secure protocol detection (TLS/SSL absence).")
        
        # Check for exposed tokens in URL
        sensitive = ["token", "key", "auth", "secret", "sid", "session"]
        if any(k in page.url.lower() for k in sensitive):
            self.findings.append("Security Warning: Potential session leak - sensitive identifiers found in URL.")
            
        # Simulated header audit (from telemetry network logs)
        headers = telemetry.get('network', [])[0].get('headers', {}) if telemetry.get('network') else {}
        if headers:
            if 'Content-Security-Policy' not in headers:
                self.findings.append("Risk Profile: Missing 'Content-Security-Policy' (CSP) header.")
            if 'X-Frame-Options' not in headers:
                self.findings.append("Vulnerability Risk: Clickjacking defense (X-Frame-Options) is missing.")

        self.verdict = "Hardened" if not self.findings else "Risk Identified"

class PrivacyAgent(BaseAgent):
    def __init__(self):
        super().__init__("privacy", "Privacy Watchdog", "Tests PII handling and GDPR compliance.", "Security")

    async def audit(self, page, telemetry):
        content = (await page.content()).lower()
        # Sophisticated PII pattern matching
        pii_patterns = {
            "Email Address": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
            "Phone Number": r"(\+?\d{1,3}[- ]?)?\d{10}",
            "Credit Card": r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b"
        }
        
        import re
        for p_name, pattern in pii_patterns.items():
            if re.search(pattern, content):
                self.findings.append(f"GDPR Compliance Warning: Potential {p_name} exposure in public DOM.")
        
        self.verdict = "Audited" if not self.findings else "Review Needed"
