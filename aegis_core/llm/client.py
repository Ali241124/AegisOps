"""Pluggable LLM Client for AegisOps.
Supports:
1. Ollama (e.g. qwen2.5:1.5b) via HTTP/Ollama API
2. OpenAI / Cloud API compatibility (optional)
3. Zero-dependency Deterministic Rule Fallback (if Ollama is offline or in low-RAM environments)
"""
from typing import Dict, Any, Optional
import os
import requests
from aegis_core.core.config import settings

class LLMClient:
    def __init__(self, provider: Optional[str] = None):
        self.provider = provider or os.getenv("LLM_PROVIDER", "ollama").lower()
        self.ollama_url = settings.OLLAMA_BASE_URL
        self.model = settings.LLM_MODEL

    def generate_incident_explanation(
        self,
        domain: str,
        severity: str,
        metrics: Dict[str, Any],
        triggers: list[str],
        similar_incidents: Optional[list[Dict[str, Any]]] = None
    ) -> Dict[str, str]:
        """Generates natural language root-cause explanation and remediation recommendations.
        Attempts to call Ollama first; if unreachable, falls back seamlessly to deterministic generation.
        """
        prompt = self._construct_prompt(domain, severity, metrics, triggers, similar_incidents)

        if self.provider == "ollama":
            try:
                res = requests.post(
                    f"{self.ollama_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {"temperature": 0.2, "num_predict": 256}
                    },
                    timeout=4
                )
                if res.status_code == 200:
                    text = res.json().get("response", "").strip()
                    if text:
                        return {
                            "summary": text,
                            "mode": f"ollama_{self.model}"
                        }
            except Exception:
                pass  # Fall back to deterministic engine gracefully

        # Deterministic Expert Fallback (Guarantees zero-failure incident processing)
        return self._generate_deterministic_explanation(domain, severity, metrics, triggers, similar_incidents)

    def _construct_prompt(
        self,
        domain: str,
        severity: str,
        metrics: Dict[str, Any],
        triggers: list[str],
        similar_incidents: Optional[list[Dict[str, Any]]] = None
    ) -> str:
        past_context = ""
        if similar_incidents:
            past_context = "\nSimilar Past Incidents:\n" + "\n".join(
                [f"- Incident {inc.get('id')}: {inc.get('root_cause')} -> Fix: {inc.get('action_executed')}" for inc in similar_incidents[:2]]
            )

        return f"""You are AegisOps AI SRE Orchestrator. Analyze this system incident:
Domain: {domain}
Severity: {severity}
Symptoms: {', '.join(triggers)}
Current Metrics: {metrics}
{past_context}

Provide a concise 2-sentence technical root-cause explanation and recommended action:"""

    def _generate_deterministic_explanation(
        self,
        domain: str,
        severity: str,
        metrics: Dict[str, Any],
        triggers: list[str],
        similar_incidents: Optional[list[Dict[str, Any]]] = None
    ) -> Dict[str, str]:
        """Generates a reliable, structured explanation without needing external LLM runtime."""
        memory_note = ""
        if similar_incidents:
            best_match = similar_incidents[0]
            memory_note = f" Matches historical incident {best_match.get('id')} with resolution '{best_match.get('action_executed')}'."

        if domain == "ML_MODEL":
            drift_delta = abs(metrics.get("feature_mean", 0.5) - metrics.get("baseline_feature_mean", 0.5))
            summary = (
                f"Feature distribution drift of {drift_delta:.2f} observed in production inference requests, "
                f"causing prediction quality degradation.{memory_note} Recommended: Deploy validated model artifact."
            )
        elif domain == "LLMOPS":
            summary = (
                f"Upstream LLM provider failure or elevated rate limiting detected with error rate {metrics.get('error_rate', 0.0)*100:.1f}%. "
                f"Recommended: Switch to designated fallback provider."
            )
        else:
            summary = (
                f"Stateless service experiencing severe latency degradation ({metrics.get('avg_latency_ms', 0.0)}ms). "
                f"Recommended: Restart container instance and re-verify latency SLOs."
            )

        return {
            "summary": summary,
            "mode": "deterministic_expert_rules"
        }
