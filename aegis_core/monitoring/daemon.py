"""Autonomous Closed-Loop Monitoring & Remediation Daemon.
Continuously polls registered target services (ML model, LLM chatbot, APIs),
passes telemetry to AnomalyDetector, and triggers IncidentSupervisorOrchestrator
when incidents occur.
"""
import time
import threading
import requests
from typing import Dict, Any, List
from aegis_core.anomaly_detection.engine import AnomalyDetector
from aegis_core.agents.orchestrator import IncidentSupervisorOrchestrator
from aegis_core.core.schema import IncidentRecord, IncidentStatus
from aegis_core.core.config import settings

class AutonomousMonitoringDaemon:
    def __init__(self, orchestrator: IncidentSupervisorOrchestrator, poll_interval_sec: float = 3.0):
        self.orchestrator = orchestrator
        self.detector = AnomalyDetector()
        self.poll_interval_sec = poll_interval_sec
        self.is_running = False
        self._thread = None
        self.incident_history: List[IncidentRecord] = []
        
        # Registry of targets to observe
        self.targets = [
            {"name": "recommendation-service", "url": settings.TARGET_MODEL_URL},
            {"name": "chatbot-service", "url": settings.TARGET_CHATBOT_URL}
        ]

    def start(self):
        """Starts the autonomous monitoring loop in a background thread."""
        if self.is_running:
            return
        self.is_running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stops the monitoring loop."""
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=2.0)

    def poll_once(self) -> List[IncidentRecord]:
        """Performs a single evaluation pass over all targets and self-heals detected issues."""
        new_incidents = []
        for target in self.targets:
            metrics = self._fetch_metrics(target["url"])
            if not metrics:
                continue

            # Detect potential anomaly
            incident_candidate = self.detector.analyze_metrics(target["name"], metrics)
            if incident_candidate:
                # Orchestrate closed-loop diagnosis, safety check, remediation, and verification
                processed = self.orchestrator.process_incident(incident_candidate)
                self.incident_history.append(processed)
                new_incidents.append(processed)

        return new_incidents

    def _run_loop(self):
        while self.is_running:
            self.poll_once()
            time.sleep(self.poll_interval_sec)

    def _fetch_metrics(self, url: str) -> Dict[str, Any]:
        try:
            res = requests.get(f"{url}/metrics", timeout=2)
            if res.status_code == 200:
                return res.json()
        except Exception:
            pass

        # In-process dev/test fallback when external services aren't running as separate HTTP servers
        try:
            if "8003" in url or "recommendation" in url or "model" in url:
                from target_services.models.recommendation_service import metrics as model_metrics_fn
                return model_metrics_fn()
            elif "8002" in url or "chatbot" in url:
                from target_services.chatbot.chatbot_service import chatbot_metrics as chatbot_metrics_fn
                return chatbot_metrics_fn()
        except Exception:
            pass

        return {}
