from .core import ExplorerAgent, NavigationAgent
from .functional import FormValidationAgent, LoginAgent
from .security import SecurityAgent, PrivacyAgent
from .performance import PerformanceAgent
from .reporting import ExecutiveSummaryAgent, HealthScoreAgent, MasterTesterAgent
from .advanced import SEOAgent, AccessibilityAgent, UIAnomalyAgent, PersonaAgent, RegressionAgent, BehaviorAgent

class AgentRegistry:
    _agents = {
        # MVP Suite
        "explorer": ExplorerAgent,
        "navigation": NavigationAgent,
        "form_val": FormValidationAgent,
        "login": LoginAgent,
        "health": HealthScoreAgent,
        "executive": ExecutiveSummaryAgent,
        "master_tester": MasterTesterAgent, # Added Master Tester
        # Professional Suite
        "security": SecurityAgent,
        "privacy": PrivacyAgent,
        "performance": PerformanceAgent,
        "seo": SEOAgent,
        "a11y": AccessibilityAgent,
        # Advanced Suite
        "persona": PersonaAgent,
        "anomaly": UIAnomalyAgent,
        "regression": RegressionAgent,
        "behavior": BehaviorAgent
    }

    @classmethod
    def get(cls, key):
        return cls._agents.get(key)

    @classmethod
    def get_all(cls):
        return cls._agents
