"""Automated Chaos Engineering Suite for AegisOps.
Simulates realistic failure modes across:
1. ML Model Drift (Feature distribution shift)
2. LLM Provider Outage / Rate-Limiting (HTTP 503)
3. API Latency Spikes (Thread pool stalls / heavy computation)
4. Service Error Spikes
"""
import requests
import time
from typing import Dict, Any

class ChaosScenarioRunner:
    def __init__(self, model_url: str = "http://localhost:8001", chatbot_url: str = "http://localhost:8002"):
        self.model_url = model_url
        self.chatbot_url = chatbot_url

    def inject_model_drift(self) -> Dict[str, Any]:
        """Injects feature drift into the recommendation service."""
        res = requests.post(f"{self.model_url}/chaos/inject-drift?drift=true", timeout=3)
        return {"scenario": "ML_MODEL_DRIFT", "response": res.json()}

    def inject_llm_outage(self) -> Dict[str, Any]:
        """Simulates primary LLM provider 503 outage."""
        res = requests.post(f"{self.chatbot_url}/chaos/inject-failure?fail=true", timeout=3)
        return {"scenario": "LLM_PROVIDER_OUTAGE", "response": res.json()}

    def inject_api_latency(self, latency_sec: float = 1.5) -> Dict[str, Any]:
        """Injects artificial latency to simulate heavy compute stall."""
        res = requests.post(f"{self.model_url}/chaos/inject-latency?latency_sec={latency_sec}", timeout=3)
        return {"scenario": "API_LATENCY_SPIKE", "response": res.json()}

    def reset_all(self) -> Dict[str, Any]:
        """Cleans up all chaos states on target services."""
        r1 = requests.post(f"{self.model_url}/admin/reset", timeout=3)
        r2 = requests.post(f"{self.chatbot_url}/admin/reset", timeout=3)
        return {"status": "all_reset", "model": r1.json(), "chatbot": r2.json()}
