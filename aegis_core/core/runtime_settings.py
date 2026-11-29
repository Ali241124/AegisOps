"""Runtime Dynamic Settings Manager for AegisOps."""
from aegis_core.core.config import settings

class RuntimeSettingsManager:
    def __init__(self):
        self.enable_autonomous_remediation = settings.ENABLE_AUTONOMOUS_REMEDIATION
        self.require_human_approval_high_risk = settings.REQUIRE_HUMAN_APPROVAL_HIGH_RISK
        self.max_remediation_retries = settings.MAX_REMEDIATION_RETRIES
        self.llm_model = settings.LLM_MODEL
        self.target_model_url = settings.TARGET_MODEL_URL
        self.target_api_url = settings.TARGET_API_URL
        self.target_chatbot_url = settings.TARGET_CHATBOT_URL
        self.alert_webhook_url = ""

    def update(self, target_model_url=None, target_api_url=None, target_chatbot_url=None, alert_webhook_url=None, enable_autonomous=None):
        if target_model_url is not None:
            self.target_model_url = target_model_url
        if target_api_url is not None:
            self.target_api_url = target_api_url
        if target_chatbot_url is not None:
            self.target_chatbot_url = target_chatbot_url
        if alert_webhook_url is not None:
            self.alert_webhook_url = alert_webhook_url
        if enable_autonomous is not None:
            self.enable_autonomous_remediation = enable_autonomous

    def to_dict(self):
        return {
            "app_name": settings.APP_NAME,
            "app_env": settings.APP_ENV,
            "enable_autonomous_remediation": self.enable_autonomous_remediation,
            "require_human_approval_high_risk": self.require_human_approval_high_risk,
            "max_remediation_retries": self.max_remediation_retries,
            "llm_model": self.llm_model,
            "target_model_url": self.target_model_url,
            "target_api_url": self.target_api_url,
            "target_chatbot_url": self.target_chatbot_url,
            "alert_webhook_url": self.alert_webhook_url,
        }

runtime_settings = RuntimeSettingsManager()
