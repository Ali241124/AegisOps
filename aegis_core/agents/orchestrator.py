"""Supervisor Multi-Agent Incident Orchestrator with Semantic Memory, LLM Client, Audit Logging, and Notifications."""
from typing import Dict, Any, Optional, Callable
from aegis_core.core.schema import (
    IncidentRecord, IncidentStatus, TargetDomain, IncidentSeverity
)
from aegis_core.safety.guardrails import SafetyGuardrailEngine
from aegis_core.remediation.executor import RemediationExecutor
from aegis_core.remediation.runbook_generator import RunbookPlaybookGenerator
from aegis_core.verification.engine import VerificationEngine
from aegis_core.verification.cross_model_verifier import CrossModelFleetVerifier
from aegis_core.telemetry.tracing import tracer
from aegis_core.memory.store import IncidentMemoryStore
from aegis_core.llm.client import LLMClient
from aegis_core.audit.logger import AuditLogger
from aegis_core.notifications.dispatcher import NotificationDispatcher
from aegis_core.core.config import settings

class IncidentSupervisorOrchestrator:
    def __init__(
        self,
        execution_dispatcher: Optional[Callable] = None,
        verification_fetcher: Optional[Callable] = None,
        memory_store: Optional[IncidentMemoryStore] = None,
        memory_learning_loop: Optional[MemoryLearningLoop] = None,
        llm_client: Optional[LLMClient] = None,
        audit_logger: Optional[AuditLogger] = None,
        notification_dispatcher: Optional[NotificationDispatcher] = None
    ):
        self.safety_engine = SafetyGuardrailEngine(allow_autonomous_remediation=True)
        self.remediation_executor = RemediationExecutor()
        self.runbook_generator = RunbookPlaybookGenerator()
        self.verification_engine = VerificationEngine()
        self.cross_model_verifier = CrossModelFleetVerifier()
        self.memory_store = memory_store or IncidentMemoryStore()
        self.memory_learning_loop = memory_learning_loop or MemoryLearningLoop()
        self.memory_store.record_incident(incident_data)  # Persist on init
        self.llm_client = llm_client or LLMClient()
        self.audit_logger = audit_logger or AuditLogger()
        self.notification_dispatcher = notification_dispatcher or NotificationDispatcher()
        self.execution_dispatcher = execution_dispatcher
        self.verification_fetcher = verification_fetcher

    def process_incident(self, incident: IncidentRecord) -> IncidentRecord:
        """Executes the closed-loop remediation lifecycle with full audit tracking, notifications, and OpenTelemetry tracing."""
        with tracer.start_agent_span(
            name="orchestrator.process_incident",
            incident_id=incident.id,
            agent_role="SupervisorOrchestrator",
            attributes={"domain": incident.domain.value, "severity": incident.severity.value}
        ) as root_span:
            # Dispatch Initial Detection Notification
            self.notification_dispatcher.dispatch_incident_alert(incident)
            root_span.add_event("notification_dispatched")

            # Step 1: Query Semantic Memory for Similar Historical Incidents
            with tracer.start_agent_span(
                name="memory.query_similar",
                incident_id=incident.id,
                agent_role="MemoryAgent",
                parent_trace_id=root_span.trace_id
            ):
                incident.status = IncidentStatus.INVESTIGATING
                query_text = f"{incident.domain.value} {incident.title} {incident.description}"
                similar_incidents = self.memory_store.find_similar(
                    query=query_text,
                    domain=incident.domain.value,
                    top_k=2
                )
                if similar_incidents:
                    incident.evidence["similar_historical_incidents"] = [
                        {"id": inc["id"], "root_cause": inc["root_cause"], "action": inc["action_executed"]}
                        for inc in similar_incidents
                    ]

            # Step 2: Diagnostic & LLM Reasoning
            with tracer.start_agent_span(
                name="diagnosis.root_cause_analysis",
                incident_id=incident.id,
                agent_role="DiagnosticWorker",
                parent_trace_id=root_span.trace_id
            ):
                root_cause, proposed_action, parameters = self._diagnose_incident(incident, similar_incidents)
                incident.root_cause = root_cause
                incident.remediation_plan = {
                    "proposed_action": proposed_action,
                    "parameters": parameters
                }
                
                # LLM Natural Language Summary
                llm_insights = self.llm_client.generate_incident_explanation(
                    domain=incident.domain.value,
                    severity=incident.severity.value,
                    metrics=incident.evidence.get("metrics_snapshot", {}),
                    triggers=incident.evidence.get("triggers", []),
                    similar_incidents=similar_incidents
                )
                incident.evidence["llm_insights"] = llm_insights
                incident.status = IncidentStatus.ROOT_CAUSE_IDENTIFIED

            # Step 3: Safety Guardrail Validation (Deterministic Gatekeeper)
            with tracer.start_agent_span(
                name="safety.guardrail_validation",
                incident_id=incident.id,
                agent_role="SafetyGatekeeper",
                parent_trace_id=root_span.trace_id
            ):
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

                # Step 3.5: Synthesize Executable Runbook Playbook
                runbook = self.runbook_generator.generate_runbook(
                    incident_id=incident.id,
                    incident_title=incident.title,
                    domain=incident.domain.value,
                    severity=incident.severity.value,
                    root_cause=root_cause,
                    action_name=proposed_action,
                    parameters=parameters,
                    risk_level=risk_level.value
                )
                incident.evidence["runbook"] = runbook.to_dict()

            # Attach trace ID to incident evidence
            incident.evidence["trace_id"] = root_span.trace_id

        # Log safety evaluation event to audit ledger
        self.audit_logger.log_event(
            event_type="SAFETY_EVALUATION",
            actor="Agent:SafetyGatekeeper",
            action=proposed_action,
            status="APPROVED" if is_approved else "BLOCKED",
            details={"risk_level": risk_level.value, "explanation": explanation},
            incident_id=incident.id
        )

        if not is_approved:
            incident.status = IncidentStatus.PENDING_APPROVAL
            incident.description += f" [BLOCKED BY SAFETY GUARDRAIL: {explanation}]"
            # Escalate via notification
            self.memory_learning_loop.update_from_incident(incident)
            self.notification_dispatcher.dispatch_incident_alert(incident)
            return incident

        # Step 4: Remediation Execution
        incident.status = IncidentStatus.REMEDIATING
        if self.execution_dispatcher:
            exec_result = self.execution_dispatcher(proposed_action, parameters)
        else:
            exec_result = self.remediation_executor.execute(proposed_action, parameters)

        incident.action_executed = proposed_action
        incident.evidence["remediation_result"] = exec_result

        # Log remediation execution to audit ledger
        self.audit_logger.log_event(
            event_type="REMEDIATION_EXECUTION",
            actor="Agent:RemediationWorker",
            action=proposed_action,
            status="SUCCESS" if exec_result.get("success") else "FAILED",
            details=exec_result,
            incident_id=incident.id
        )

        if not exec_result.get("success"):
            incident.status = IncidentStatus.ESCALATED
            incident.description += f" [REMEDIATION FAILED: {exec_result.get('error')}]"
            self.memory_learning_loop.update_from_incident(incident)
            self.notification_dispatcher.dispatch_incident_alert(incident)
            return incident

        # Step 5: Closed-Loop Verification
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

        # Step 5.5: Cross-Model Fleet Sanity & Regression Probes
        cross_fleet = self.cross_model_verifier.verify_fleet_health(source_incident_id=incident.id)
        incident.evidence["cross_model_verification"] = cross_fleet

        # Log verification outcome to audit ledger
        self.audit_logger.log_event(
            event_type="VERIFICATION_RECOVERY",
            actor="Agent:VerificationWorker",
            action=f"verify_{incident.domain.value.lower()}",
            status="VERIFIED_HEALTHY" if passed and cross_fleet.get("overall_healthy") else "ROLLBACK_TRIGGERED",
            details={
                "message": v_msg,
                "passed": passed,
                "cross_model_passed": cross_fleet.get("overall_healthy"),
                "fleet_summary": f"{cross_fleet.get('services_passed')}/{cross_fleet.get('total_services_tested')} passed"
            },
            incident_id=incident.id
        )

        if passed:
            incident.status = IncidentStatus.RESOLVED
        self.memory_learning_loop.update_from_incident(incident)
            # Learn from success: Store in Semantic Incident Memory
            self.memory_store.record_incident({
                "id": incident.id,
                "domain": incident.domain.value,
                "title": incident.title,
                "description": incident.description,
                "root_cause": incident.root_cause,
                "action_executed": incident.action_executed,
                "verification_passed": True
            })
        else:
            incident.status = IncidentStatus.ROLLBACK
            incident.description += f" [RECOVERY FAILED: Initiating Rollback & Human Alert: {v_msg}]"

        # Final Notification Dispatch (Resolution or Rollback)
        self.notification_dispatcher.dispatch_incident_alert(incident)
        return incident

    def _diagnose_incident(
        self, incident: IncidentRecord, similar_incidents: list[Dict[str, Any]]
    ) -> tuple[str, str, Dict[str, Any]]:
        """Worker delegation logic with memory-informed heuristic."""
        if similar_incidents and similar_incidents[0].get("verification_passed"):
            best_past = similar_incidents[0]
            if best_past.get("action_executed"):
                return (
                    f"Recalled verified solution from incident {best_past['id']}: {best_past['root_cause']}",
                    best_past["action_executed"],
                    {"version": "v1.1.0-retrained-stable"} if incident.domain == TargetDomain.ML_MODEL else {"provider": "fallback-provider-resilient"}
                )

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
