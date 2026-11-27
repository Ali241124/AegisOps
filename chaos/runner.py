"""Automated Chaos Engineering Suite for AegisOps.
Supports both HTTP requests and direct in-process state updates when services run in the same runtime.
"""
from typing import Dict, Any
import requests
from target_services.models.recommendation_service import (
    inject_drift as model_inject_drift,
    inject_latency as model_inject_latency,
    reset_state as model_reset_state,
    STATE as MODEL_STATE
)
from target_services.chatbot.chatbot_service import (
    inject_failure as chatbot_inject_failure,
    reset_chatbot,
    STATE as CHATBOT_STATE
)

class ChaosScenarioRunner:
    def __init__(self, model_url: str = "http://localhost:8001", chatbot_url: str = "http://localhost:8002"):
        self.model_url = model_url
        self.chatbot_url = chatbot_url

    def inject_model_drift(self) -> Dict[str, Any]:
        """Injects feature drift into the recommendation service."""
        try:
            res = requests.post(f"{self.model_url}/chaos/inject-drift?drift=true", timeout=1)
            return {"scenario": "ML_MODEL_DRIFT", "response": res.json()}
        except Exception:
            # Fallback to direct in-process state mutation for unified test/dev runtime
            res = model_inject_drift(drift=True)
            return {"scenario": "ML_MODEL_DRIFT", "response": res}

    def inject_llm_outage(self) -> Dict[str, Any]:
        """Simulates primary LLM provider 503 outage."""
        try:
            res = requests.post(f"{self.chatbot_url}/chaos/inject-failure?fail=true", timeout=1)
            return {"scenario": "LLM_PROVIDER_OUTAGE", "response": res.json()}
        except Exception:
            res = chatbot_inject_failure(fail=True)
            return {"scenario": "LLM_PROVIDER_OUTAGE", "response": res}

    def inject_api_latency(self, latency_sec: float = 1.5) -> Dict[str, Any]:
        """Injects artificial latency to simulate heavy compute stall."""
        try:
            res = requests.post(f"{self.model_url}/chaos/inject-latency?latency_sec={latency_sec}", timeout=1)
            return {"scenario": "API_LATENCY_SPIKE", "response": res.json()}
        except Exception:
            res = model_inject_latency(latency_sec=latency_sec)
            return {"scenario": "API_LATENCY_SPIKE", "response": res}

    def reset_all(self) -> Dict[str, Any]:
        """Cleans up all chaos states on target services."""
        try:
            r1 = requests.post(f"{self.model_url}/admin/reset", timeout=1).json()
            r2 = requests.post(f"{self.chatbot_url}/admin/reset", timeout=1).json()
            return {"status": "all_reset", "model": r1, "chatbot": r2}
        except Exception:
            r1 = model_reset_state()
            r2 = reset_chatbot()
            return {"status": "all_reset", "model": r1, "chatbot": r2}
