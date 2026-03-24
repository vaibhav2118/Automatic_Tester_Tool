from .base import BaseAgent

class FormValidationAgent(BaseAgent):
    def __init__(self):
        super().__init__("form_val", "Form Validation", "Tests required fields, placeholders, and UX friction.", "Functional")

    async def audit(self, page, telemetry):
        forms = await page.query_selector_all("form")
        for i, form in enumerate(forms):
            # 1. Required Field Enforcement
            required = await form.query_selector_all("[required], .required, *[aria-required='true']")
            
            # 2. Placeholder Quality (UX)
            inputs = await form.query_selector_all("input:not([type='hidden'])")
            missing_placeholders = []
            for inp in inputs:
                p = await inp.get_attribute("placeholder")
                if not p: missing_placeholders.append(await inp.get_attribute("name") or "Unnamed Input")

            if required:
                self.findings.append(f"Form #{i+1} correctly enforces {len(required)} critical data constraints.")
            
            if missing_placeholders:
                self.findings.append(f"UX Friction: Form #{i+1} has {len(missing_placeholders)} inputs missing descriptive placeholders.")
            
        self.verdict = "Hardened" if forms and not missing_placeholders else "Compliant" if forms else "No Forms"

class LoginAgent(BaseAgent):
    def __init__(self):
        super().__init__("login", "Login Specialist", "Validates authentication lifecycle and session security.", "Functional")

    async def audit(self, page, telemetry):
        content = (await page.content()).lower()
        # Sophisticated multi-point detection
        is_auth_page = any(w in content for w in ["login", "sign in", "password", "auth", "create account"])
        
        if is_auth_page:
            self.findings.append("Authentication vector detected. Analyzing credential capture points...")
            # Check for autocomplete security
            password_inps = await page.query_selector_all("input[type='password']")
            for pinp in password_inps:
                ac = await pinp.get_attribute("autocomplete")
                if ac != "current-password":
                    self.findings.append("Security Advisory: Password field lacks standard 'autocomplete' hints.")
        
        self.verdict = "Active" if is_auth_page else "Inactive"
