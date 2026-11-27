"""Post-remediation Verification Engine.
Validates that SLOs and model health metrics returned to normal baseline after remediation.
Triggers immediate rollback if recovery fails.
Supports both in-process test dispatchers and HTTP service probes.
"""
from typing import Dict, Any, Tuple, Optional
import time
import requests

class VerificationEngine:
    def __init__(self, metrics_fetcher=None):
        self.max_verification_probes = 3
        self.probe_interval_sec = 0.2
        self.metrics_fetcher = metrics_fetcher

    def verify_recovery(
        self, service_url: Optional[str] = None, domain: str = "API", custom_fetcher=None
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """Queries the target service metrics over a short sampling window to verify healthy recovery."""
        fetcher = custom_fetcher or self.metrics_fetcher

        for _ in range(self.max_verification_probes):
            try:
                metrics = None
                if fetcher:
                    metrics = fetcher()
                elif service_url:
                    res = requests.get(f"{service_url}/metrics", timeout=3)
                    if res.status_code == 200:
                        metrics = res.json()

                if metrics:
                    # 1. Verification for ML Model
                    if domain == "ML_MODEL":
                        drift = abs(metrics.get("feature_mean", 0.5) - metrics.get("baseline_feature_mean", 0.5))
                        if drift <= 0.35 and metrics.get("error_rate", 0.0) <= 0.05:
                            return True, f"Model recovered: drift delta is {drift:.2f} (acceptable <= 0.35)", metrics

                    # 2. Verification for LLMOps Chatbot
                    elif domain == "LLMOPS":
                        if metrics.get("active_provider") != "primary-provider-fast" or metrics.get("error_rate", 0.0) < 0.05:
                            return True, f"LLM Chatbot recovered: provider={metrics.get('active_provider')}", metrics

                    # 3. Verification for API / Infrastructure
                    else:
                        if metrics.get("avg_latency_ms", 0.0) < 500.0 and metrics.get("error_rate", 0.0) < 0.05:
                            return True, "API Latency and Error rate stabilized within SLO limits.", metrics

                time.sleep(self.probe_interval_sec)
            except Exception:
                time.sleep(self.probe_interval_sec)

        return False, "Verification failed: Service metrics remained outside SLO thresholds.", {}
