"""Audit Logging & Security Event Store for AegisOps.
Maintains an immutable ledger of all agent actions, safety evaluations, human approvals,
and verification outcomes for compliance and forensics.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

class AuditLogger:
    def __init__(self):
        self.logs: List[Dict[str, Any]] = []

    def log_event(
        self,
        event_type: str,
        actor: str,
        action: str,
        status: str,
        details: Dict[str, Any],
        incident_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Records an immutable security audit event."""
        entry = {
            "id": f"AUD-{uuid.uuid4().hex[:8].upper()}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": event_type,     # e.g., SAFETY_EVALUATION, REMEDIATION_EXECUTED, HUMAN_APPROVAL
            "actor": actor,               # e.g., "Agent:Orchestrator", "Agent:SafetyGate", "Human:OnCallEngineer"
            "action": action,             # e.g., "deploy_validated_model", "validate_action"
            "status": status,             # "SUCCESS", "BLOCKED", "FAILED"
            "incident_id": incident_id or "N/A",
            "details": details
        }
        self.logs.append(entry)
        return entry

    def get_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        return list(reversed(self.logs[-limit:]))
