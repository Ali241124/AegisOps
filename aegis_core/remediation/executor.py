"""Remediation Executor for AegisOps.
Executes concrete recovery actions against target services.
"""
from typing import Dict, Any
import requests
from aegis_core.core.config import settings

class RemediationExecutor:
    def __init__(self):
        self.model_service_url = settings.TARGET_MODEL_URL
        self.chatbot_service_url = settings.TARGET_CHATBOT_URL

    def execute(self, action_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches approved action to target service driver."""
        if action_name == "switch_llm_provider":
            target_provider = parameters.get("provider", "fallback-provider-resilient")
            try:
                res = requests.post(
                    f"{self.chatbot_service_url}/admin/switch-provider",
                    params={"provider": target_provider},
                    timeout=5
                )
                return {"success": res.status_code == 200, "details": res.json()}
            except Exception as e:
                return {"success": False, "error": str(e)}

        elif action_name == "deploy_validated_model":
            model_ver = parameters.get("version", "v1.1.0-retrained-stable")
            try:
                res = requests.post(
                    f"{self.model_service_url}/admin/deploy-model",
                    params={"version": model_ver},
                    timeout=5
                )
                return {"success": res.status_code == 200, "details": res.json()}
            except Exception as e:
                return {"success": False, "error": str(e)}

        elif action_name == "restart_stateless_service":
            # Resets any injected chaos latency/errors
            try:
                res = requests.post(f"{self.model_service_url}/admin/reset", timeout=5)
                return {"success": res.status_code == 200, "details": res.json()}
            except Exception as e:
                return {"success": False, "error": str(e)}

        return {"success": False, "error": f"Unhandled executor action '{action_name}'"}
