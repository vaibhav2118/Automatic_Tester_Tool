class BaseAgent:
    def __init__(self, key, name, description, category="General"):
        self.key = key
        self.name = name
        self.description = description
        self.category = category
        self.findings = []
        self.verdict = "Pending"
    
    async def audit(self, page, telemetry):
        """Override this in sub-agents. Consumes both live page and observation telemetry."""
        pass
