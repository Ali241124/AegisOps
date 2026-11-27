"""Runtime Dynamic Settings Manager for AegisOps."""
from aegis_core.core.config import settings

class RuntimeSettingsManager:
    def __init__(self):
        self.enable_autonomous_remediation = settings.ENABLE_AUTONOMOUS_REMEDIATION
        self.require_human_approval_high_risk = settings.REQUIRE_HUMAN_APPROVAL_HIGH_RISK
        self.max_remediation_retries = settings.MAX_REMEDIATION_RETRIES
        self.llm_model = settings.LLM_MODEL

    def to_dict(self):
        return {
            "app_name": settings.APP_NAME,
            "app_env": settings.APP_ENV,
            "enable_autonomous_remediation": self.enable_autonomous_remediation,
            "require_human_approval_high_risk": self.require_human_approval_high_risk,
            "max_remediation_retries": self.max_remediation_retries,
            "llm_model": self.llm_model
        }

runtime_settings = RuntimeSettingsManager()
