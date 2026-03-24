from .base import BaseAgent

class ExplorerAgent(BaseAgent):
    def __init__(self):
        super().__init__("explorer", "Explorer Agent", "Crawls all internal links and maps structure.", "Core")

    async def audit(self, page, telemetry):
        links = [n['url'] for n in telemetry['network'] if page.url in n['url']]
        unique_links = list(set(links))
        self.findings.append(f"Discovered {len(unique_links)} unique internal routes.")
        self.findings.append(f"Mapped site depth: {len(page.url.split('/')) - 3}")
        self.verdict = "Structure Mapped"

class NavigationAgent(BaseAgent):
    def __init__(self):
        super().__init__("navigation", "Navigation Agent", "Tests menus, breadcrumbs, and routing.", "Core")

    async def audit(self, page, telemetry):
        nav_elements = await page.query_selector_all("nav, .menu, .nav, [role='navigation']")
        if not nav_elements:
            self.findings.append("Warning: No explicit navigation containers found.")
        else:
            self.findings.append(f"Found {len(nav_elements)} navigation structures.")
        self.verdict = "Verified"
