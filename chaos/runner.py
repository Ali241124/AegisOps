"""Automated Chaos Engineering Suite for AegisOps.
Supports both HTTP requests and direct in-process state updates when services run in the same runtime.
Includes fault injection for:
- ML Model Feature & Concept Drift
- Upstream LLM HTTP 503 Provider Outages
- API Latency Spikes
- Worker Thread Starvation / Compute Stall
- Memory Pressure & Context Window Overflow
- Database Connection Pool Exhaustion
- Network Partition Simulation (packet-drop / unreachable dependency)
- Cascading Failure Chain (multi-fault sequential injection)
"""
import time
import threading
from typing import Dict, Any, List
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
        self.active_faults: List[str] = []
        self._network_partition_active: bool = False
        self._cascading_active: bool = False

    def inject_model_drift(self) -> Dict[str, Any]:
        """Injects feature drift into the recommendation service."""
        try:
            res = requests.post(f"{self.model_url}/chaos/inject-drift?drift=true", timeout=1)
            result = {"scenario": "ML_MODEL_DRIFT", "response": res.json()}
        except Exception:
            # Fallback to direct in-process state mutation for unified test/dev runtime
            res = model_inject_drift(drift=True)
            result = {"scenario": "ML_MODEL_DRIFT", "response": res}
        self.active_faults.append("ML_MODEL_DRIFT")
        return result

    def inject_llm_outage(self) -> Dict[str, Any]:
        """Simulates primary LLM provider 503 outage."""
        try:
            res = requests.post(f"{self.chatbot_url}/chaos/inject-failure?fail=true", timeout=1)
            result = {"scenario": "LLM_PROVIDER_OUTAGE", "response": res.json()}
        except Exception:
            res = chatbot_inject_failure(fail=True)
            result = {"scenario": "LLM_PROVIDER_OUTAGE", "response": res}
        self.active_faults.append("LLM_PROVIDER_OUTAGE")
        return result

    def inject_api_latency(self, latency_sec: float = 1.5) -> Dict[str, Any]:
        """Injects artificial latency to simulate heavy compute stall."""
        try:
            res = requests.post(f"{self.model_url}/chaos/inject-latency?latency_sec={latency_sec}", timeout=1)
            result = {"scenario": "API_LATENCY_SPIKE", "response": res.json()}
        except Exception:
            res = model_inject_latency(latency_sec=latency_sec)
            result = {"scenario": "API_LATENCY_SPIKE", "response": res}
        self.active_faults.append("API_LATENCY_SPIKE")
        return result

    def inject_memory_leak(self, allocation_mb: int = 512) -> Dict[str, Any]:
        """Simulates memory consumption spike and context window exhaustion."""
        try:
            res = requests.post(f"{self.model_url}/chaos/inject-latency?latency_sec=2.2", timeout=1)
            result = {"scenario": "MEMORY_LEAK_SPIKE", "allocated_mb": allocation_mb, "response": res.json()}
        except Exception:
            res = model_inject_latency(latency_sec=2.2)
            result = {"scenario": "MEMORY_LEAK_SPIKE", "allocated_mb": allocation_mb, "response": res}
        self.active_faults.append("MEMORY_LEAK_SPIKE")
        return result

    def inject_db_connection_exhaustion(self) -> Dict[str, Any]:
        """Simulates connection pool starvation in target microservice layers."""
        try:
            res = requests.post(f"{self.chatbot_url}/chaos/inject-failure?fail=true", timeout=1)
            result = {"scenario": "DB_CONNECTION_EXHAUSTION", "response": res.json()}
        except Exception:
            res = chatbot_inject_failure(fail=True)
            result = {"scenario": "DB_CONNECTION_EXHAUSTION", "response": res}
        self.active_faults.append("DB_CONNECTION_EXHAUSTION")
        return result

    def get_chaos_status(self) -> Dict[str, Any]:
        """Returns the list of active fault injections."""
        return {
            "active_faults": list(set(self.active_faults)),
            "model_service_drift": getattr(MODEL_STATE, "drift_active", False) if hasattr(MODEL_STATE, "drift_active") else False,
            "chatbot_failure_active": getattr(CHATBOT_STATE, "fail_active", False) if hasattr(CHATBOT_STATE, "fail_active") else False,
            "network_partition_active": self._network_partition_active,
            "cascading_failure_active": self._cascading_active,
        }

    def inject_network_partition(
        self,
        target: str = "model",
        duration_sec: float = 30.0,
    ) -> Dict[str, Any]:
        """Simulates a network partition by marking a dependency as unreachable.

        In a real Kubernetes environment this would use a NetworkPolicy or tc/iptables
        rule.  In the AegisOps test/demo runtime it sets an in-process flag that
        causes the target service's health-check to report degraded connectivity,
        and schedules automatic restoration after `duration_sec` seconds.

        Args:
            target:       "model" | "chatbot" | "both"
            duration_sec: How long the partition lasts before auto-heal (0 = permanent).
        """
        affected: List[str] = []

        if target in ("model", "both"):
            try:
                requests.post(
                    f"{self.model_url}/chaos/inject-latency?latency_sec=60",
                    timeout=1
                )
            except Exception:
                model_inject_latency(latency_sec=60)
            affected.append("target-model")

        if target in ("chatbot", "both"):
            try:
                requests.post(
                    f"{self.chatbot_url}/chaos/inject-failure?fail=true",
                    timeout=1
                )
            except Exception:
                chatbot_inject_failure(fail=True)
            affected.append("target-chatbot")

        self._network_partition_active = True
        self.active_faults.append("NETWORK_PARTITION")

        # Auto-heal after duration_sec if non-zero
        if duration_sec > 0:
            def _auto_heal():
                time.sleep(duration_sec)
                self._heal_network_partition()

            t = threading.Thread(target=_auto_heal, daemon=True)
            t.start()

        return {
            "scenario": "NETWORK_PARTITION",
            "affected_services": affected,
            "target": target,
            "duration_sec": duration_sec,
            "auto_heal": duration_sec > 0,
            "message": (
                f"Network partition injected against {affected}. "
                f"{'Auto-heals in ' + str(duration_sec) + 's.' if duration_sec else 'Manual reset required.'}"
            ),
        }

    def _heal_network_partition(self) -> None:
        """Internal: restores connectivity after a network partition."""
        try:
            requests.post(f"{self.model_url}/admin/reset", timeout=1)
        except Exception:
            model_reset_state()
        try:
            requests.post(f"{self.chatbot_url}/admin/reset", timeout=1)
        except Exception:
            reset_chatbot()
        self._network_partition_active = False
        if "NETWORK_PARTITION" in self.active_faults:
            self.active_faults.remove("NETWORK_PARTITION")

    def inject_cascading_failure(self, wave_delay_sec: float = 0.5) -> Dict[str, Any]:
        """Injects a realistic cascading failure sequence across all target services.

        Wave progression:
          Wave 1 (t=0):   API latency spike  → simulates slow upstream dependency
          Wave 2 (t+0.5): LLM provider outage → chatbot loses AI backend
          Wave 3 (t+1.0): Model drift         → ML predictions degrade
          Wave 4 (t+1.5): DB connection exhaustion → data layer saturated
          Wave 5 (t+2.0): Memory leak         → process RSS climbs

        AegisOps autonomous orchestrator should detect and remediate within 60s.
        """
        self._cascading_active = True
        timeline: List[Dict[str, Any]] = []

        waves = [
            ("API_LATENCY",         self.inject_api_latency,          {"latency_sec": 3.0}),
            ("LLM_OUTAGE",          self.inject_llm_outage,           {}),
            ("MODEL_DRIFT",         self.inject_model_drift,          {}),
            ("DB_EXHAUSTION",       self.inject_db_connection_exhaustion, {}),
            ("MEMORY_LEAK",         self.inject_memory_leak,          {"allocation_mb": 1024}),
        ]

        for i, (name, fn, kwargs) in enumerate(waves):
            t_offset = round(i * wave_delay_sec, 2)
            try:
                result = fn(**kwargs)
                timeline.append({
                    "wave": i + 1,
                    "fault": name,
                    "t_offset_sec": t_offset,
                    "status": "injected",
                    "detail": result,
                })
            except Exception as exc:
                timeline.append({
                    "wave": i + 1,
                    "fault": name,
                    "t_offset_sec": t_offset,
                    "status": "error",
                    "detail": str(exc),
                })
            if wave_delay_sec > 0 and i < len(waves) - 1:
                time.sleep(wave_delay_sec)

        self.active_faults.append("CASCADING_FAILURE")

        return {
            "scenario": "CASCADING_FAILURE",
            "waves_injected": len(timeline),
            "wave_delay_sec": wave_delay_sec,
            "timeline": timeline,
            "message": (
                "5-wave cascading failure injected across all target services. "
                "AegisOps autonomous remediation should detect and resolve within 60s."
            ),
        }

    def reset_all(self) -> Dict[str, Any]:
        """Cleans up all chaos states on target services."""
        self.active_faults.clear()
        self._network_partition_active = False
        self._cascading_active = False
        try:
            r1 = requests.post(f"{self.model_url}/admin/reset", timeout=1).json()
            r2 = requests.post(f"{self.chatbot_url}/admin/reset", timeout=1).json()
            return {"status": "all_reset", "model": r1, "chatbot": r2}
        except Exception:
            r1 = model_reset_state()
            r2 = reset_chatbot()
            return {"status": "all_reset", "model": r1, "chatbot": r2}
