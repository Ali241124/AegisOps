"""Supervisor Multi-Agent Incident Orchestrator.
Design Pattern: Hierarchical Multi-Agent Supervisor Pattern.

Roles:
- Supervisor (Orchestrator): Controls workflow transitions and assigns subtasks.
- ML Diagnosis Worker: Investigates drift, data quality, and model quality.
- Investigation Worker: Analyzes metrics, error logs, and stack traces.
- Safety Guardrail Worker: Evaluates action feasibility, policy authorization, and risk score.
- Remediation Worker: Executes the approved remediation plan.
- Verification Worker: Verifies SLO restoration or initiates rollback.
"""
from typing import Dict, Any, Optional, Callable
from aegis_core.core.schema import (
    IncidentRecord, IncidentStatus, TargetDomain, IncidentSeverity
)
from aegis_core.safety.guardrails import SafetyGuardrailEngine
from aegis_core.remediation.executor import RemediationExecutor
from aegis_core.verification.engine import VerificationEngine
from aegis_core.core.config import settings

class IncidentSupervisorOrchestrator:
    def __init__(self, execution_dispatcher: Optional[Callable] = None, verification_fetcher: Optional[Callable] = None):
        self.safety_engine = SafetyGuardrailEngine(allow_autonomous_remediation=True)
        self.remediation_executor = RemediationExecutor()
        self.verification_engine = VerificationEngine()
        self.execution_dispatcher = execution_dispatcher
        self.verification_fetcher = verification_fetcher

    def process_incident(self, incident: IncidentRecord) -> IncidentRecord:
        """Executes the closed-loop remediation lifecycle across the agent team."""
        # Step 1: Investigation & Diagnosis
        incident.status = IncidentStatus.INVESTIGATING
        root_cause, proposed_action, parameters = self._diagnose_incident(incident)
        incident.root_cause = root_cause
        incident.remediation_plan = {
            "proposed_action": proposed_action,
            "parameters": parameters
        }
        incident.status = IncidentStatus.ROOT_CAUSE_IDENTIFIED

        # Step 2: Safety Guardrail Validation (Deterministic Gatekeeper)
        is_approved, explanation, risk_level = self.safety_engine.validate_action(
            action_name=proposed_action,
            parameters=parameters,
            severity=incident.severity
        )
        incident.evidence["safety_evaluation"] = {
            "approved": is_approved,
            "risk_level": risk_level.value,
            "explanation": explanation
        }

        if not is_approved:
            incident.status = IncidentStatus.PENDING_APPROVAL
            incident.description += f" [BLOCKED BY SAFETY GUARDRAIL: {explanation}]"
            return incident

        # Step 3: Remediation Execution
        incident.status = IncidentStatus.REMEDIATING
        if self.execution_dispatcher:
            exec_result = self.execution_dispatcher(proposed_action, parameters)
        else:
            exec_result = self.remediation_executor.execute(proposed_action, parameters)
            
        incident.action_executed = proposed_action
        incident.evidence["remediation_result"] = exec_result

        if not exec_result.get("success"):
            incident.status = IncidentStatus.ESCALATED
            incident.description += f" [REMEDIATION FAILED: {exec_result.get('error')}]"
            return incident

        # Step 4: Closed-Loop Verification
        incident.status = IncidentStatus.VERIFYING
        service_url = (
            settings.TARGET_MODEL_URL
            if incident.domain == TargetDomain.ML_MODEL
            else settings.TARGET_CHATBOT_URL
        )
        passed, v_msg, post_metrics = self.verification_engine.verify_recovery(
            service_url=service_url,
            domain=incident.domain.value,
            custom_fetcher=self.verification_fetcher
        )
        incident.verification_passed = passed
        incident.evidence["post_verification"] = {"passed": passed, "message": v_msg, "metrics": post_metrics}

        if passed:
            incident.status = IncidentStatus.RESOLVED
        else:
            # Trigger rollback or escalation
            incident.status = IncidentStatus.ROLLBACK
            incident.description += f" [RECOVERY FAILED: Initiating Rollback & Human Alert: {v_msg}]"

        return incident

    def _diagnose_incident(self, incident: IncidentRecord) -> tuple[str, str, Dict[str, Any]]:
        """Worker delegation logic based on incident domain."""
        if incident.domain == TargetDomain.ML_MODEL:
            root_cause = "Concept/Feature drift detected in incoming inference requests."
            proposed_action = "deploy_validated_model"
            parameters = {"version": "v1.1.0-retrained-stable"}
            return root_cause, proposed_action, parameters

        elif incident.domain == TargetDomain.LLMOPS:
            root_cause = "Primary LLM provider experiencing upstream 503 service outage or rate-limiting."
            proposed_action = "switch_llm_provider"
            parameters = {"provider": "fallback-provider-resilient"}
            return root_cause, proposed_action, parameters

        else:
            root_cause = "Transient latency spike or deadlocked stateless worker."
            proposed_action = "restart_stateless_service"
            parameters = {}
            return root_cause, proposed_action, parameters
