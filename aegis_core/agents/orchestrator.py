"""Supervisor Multi-Agent Incident Orchestrator with Semantic Memory, LLM Client, Audit Logging, Notifications,
Predictive Incident Prevention, Canary Rollback Intelligence, and SLO/Error-Budget Intelligence."""
from typing import Dict, Any, Optional, Callable, List
from datetime import datetime
from aegis_core.core.schema import (
    IncidentRecord, IncidentStatus, TargetDomain, IncidentSeverity
)
from aegis_core.safety.guardrails import SafetyGuardrailEngine
from aegis_core.remediation.strategy_engine import RemediationStrategyEngine, RemediationStrategy
from aegis_core.remediation.executor import RemediationExecutor
from aegis_core.remediation.runbook_generator import RunbookPlaybookGenerator
from aegis_core.verification.engine import VerificationEngine
from aegis_core.verification.cross_model_verifier import CrossModelFleetVerifier
from aegis_core.telemetry.tracing import tracer
from aegis_core.memory.store import IncidentMemoryStore
from aegis_core.memory.learning_loop import MemoryLearningLoop
from aegis_core.simulation.sandbox import RemediationSandbox
from aegis_core.llm.client import LLMClient
from aegis_core.audit.logger import AuditLogger
from aegis_core.notifications.dispatcher import NotificationDispatcher
from aegis_core.core.config import settings
from aegis_core.prediction.incident_predictor import IncidentPredictor, Prediction, PredictionConfidence
from aegis_core.investigation.engine import InvestigationEngine
from aegis_core.postmortem.generator import PostmortemGenerator
from aegis_core.postmortem.exporter import PostmortemExporter
from aegis_core.copilot.engine import IncidentAICopilot
from aegis_core.rollback.canary_rollback import CanaryRollbackEngine, CanaryPhase
from aegis_core.reliability.slo_engine import SLOEngine

class IncidentSupervisorOrchestrator:
    def __init__(
        self,
        execution_dispatcher: Optional[Callable] = None,
        verification_fetcher: Optional[Callable] = None,
        memory_store: Optional[IncidentMemoryStore] = None,
        memory_learning_loop: Optional[MemoryLearningLoop] = None,
        llm_client: Optional[LLMClient] = None,
        audit_logger: Optional[AuditLogger] = None,
        notification_dispatcher: Optional[NotificationDispatcher] = None,
        dependency_graph: Optional = None,
        metrics_fetcher: Optional[Callable] = None
    ):
        self.safety_engine = SafetyGuardrailEngine(allow_autonomous_remediation=True)
        self.remediation_strategy_engine = RemediationStrategyEngine(memory_store or IncidentMemoryStore())
        self.remediation_executor = RemediationExecutor()
        self.runbook_generator = RunbookPlaybookGenerator()
        self.verification_engine = VerificationEngine()
        self.cross_model_verifier = CrossModelFleetVerifier()
        self.memory_store = memory_store or IncidentMemoryStore()
        self.memory_learning_loop = memory_learning_loop or MemoryLearningLoop()
        self.llm_client = llm_client or LLMClient()
        self.audit_logger = audit_logger or AuditLogger()
        self.notification_dispatcher = notification_dispatcher or NotificationDispatcher()
        self.execution_dispatcher = execution_dispatcher
        self.verification_fetcher = verification_fetcher
        self.sandbox = RemediationSandbox(dependency_graph)

        # New enterprise features - Investigation, Postmortem, Copilot engines
        self.incident_predictor = IncidentPredictor(memory_store or IncidentMemoryStore())
        self.canary_rollback_engine = CanaryRollbackEngine(
            executor=execution_dispatcher or self.remediation_executor.execute,
            verifier=verification_fetcher,
            cross_model_verifier=self.cross_model_verifier.verify_fleet_health if self.cross_model_verifier else None,
            metrics_fetcher=metrics_fetcher
        )
        self.slo_engine = SLOEngine()

        # Track ingested metrics for predictive prevention
        self._last_metrics_ingestion: Dict[str, datetime] = {}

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

        # Step 3.5: Remediation Strategy Comparison & Sandbox Simulation
        # Generate multiple competing remediation strategies and simulate each in a digital twin
        # sandbox before selecting the optimal path for execution.
        with tracer.start_agent_span(
            name="remediation.compare_and_simulate",
            incident_id=incident.id,
            agent_role="RemediationComparer",
            parent_trace_id=root_span.trace_id
        ):
            similar_incidents = incident.evidence.get("similar_historical_incidents", [])

            # Get proposed action from diagnosis
            proposed_action = incident.remediation_plan.get("proposed_action", "") if incident.remediation_plan else ""
            proposed_parameters = incident.remediation_plan.get("parameters", {}) if incident.remediation_plan else {}

            # Generate strategy options, including the diagnostic recommendation
            strategies = self.remediation_strategy_engine.generate_strategies(
                incident=incident,
                similar_incidents=similar_incidents,
                proposed_action=proposed_action,
                proposed_parameters=proposed_parameters
            )

            # Run each strategy through the digital twin sandbox
            for strategy in strategies:
                sim_result = self.sandbox.simulate_strategy(
                    strategy=strategy,
                    target_service=incident.evidence.get("target_service", "recommendation-service"),
                    current_metrics=incident.evidence.get("metrics_snapshot", {})
                )
                strategy.simulation_result = sim_result

            # Rank strategies by composite score (already computed in engine)
            # but further filter based on sandbox simulation results
            executable_strategies = []
            for strategy in strategies:
                sim = strategy.simulation_result
                # Only keep strategies where sandbox predicts success with reasonable confidence
                if sim and sim.get("simulated_success", False) and sim.get("confidence", 0) >= 0.5:
                    # Override historical score if sandbox confidence is significantly different
                    if sim.get("confidence", 0) > strategy.historical_success_rate:
                        strategy.probability_of_success = min(1.0, strategy.probability_of_success + 0.1)
                    executable_strategies.append(strategy)
                else:
                    # Mark low-confidence strategies with rationale
                    strategy.score = max(0.0, strategy.score - 0.3)

            # Sort executable strategies by final score descending
            executable_strategies.sort(key=lambda x: x.score, reverse=True)

            # Prioritize the diagnostic-proposed action if present among executable strategies
            proposed_action = incident.remediation_plan.get("proposed_action", "") if incident.remediation_plan else ""
            if proposed_action:
                for i, s in enumerate(executable_strategies):
                    if s.action_name == proposed_action:
                        # Move the proposed action to the top
                        selected = executable_strategies.pop(i)
                        executable_strategies.insert(0, selected)
                        break

            # Store strategy comparison evidence in incident
            incident.evidence["remediation_strategy_comparison"] = [
                {
                    "id": s.id,
                    "title": s.title,
                    "score": round(s.score, 3),
                    "risk_level": s.risk_level,
                    "probability_of_success": s.probability_of_success,
                    "expected_recovery_time_seconds": s.expected_recovery_time_seconds,
                    "reversibility": s.reversibility,
                    "simulation_result": {
                        "simulated_success": s.simulation_result.get("simulated_success", False) if s.simulation_result else False,
                        "confidence": s.simulation_result.get("confidence", 0) if s.simulation_result else 0,
                        "side_effects": s.simulation_result.get("side_effects", []) if s.simulation_result else []
                    } if s.simulation_result else None
                }
                for s in executable_strategies
            ]
            # Select the top-ranked executable strategy as the proposed remediation
            if executable_strategies:
                incident.evidence["selected_remediation_strategy"] = executable_strategies[0].to_dict()
            else:
                incident.evidence["selected_remediation_strategy"] = {
                    "id": "no-viable-strategy",
                    "title": "No viable remediation strategy identified",
                    "score": 0.0,
                    "risk_level": "HIGH",
                    "reason": "Sandbox simulations predict failure or unacceptably high risk for all options.",
                    "recommendation": "REQUEST_APPROVAL_OR_ESCALATE"
                }

        # Step 4: Safety Guardrail Validation (Deterministic Gatekeeper)
        # The proposed action comes from the selected strategy's action_name + parameters
        proposed_action = incident.evidence["selected_remediation_strategy"].get("action_name", proposed_action)
        proposed_parameters = incident.evidence["selected_remediation_strategy"].get("parameters", {})

        with tracer.start_agent_span(
            name="safety.guardrail_validation",
            incident_id=incident.id,
            agent_role="SafetyGatekeeper",
            parent_trace_id=root_span.trace_id
        ):
            is_approved, explanation, risk_level = self.safety_engine.validate_action(
                action_name=proposed_action,
                parameters=proposed_parameters,
                severity=incident.severity
            )
            incident.evidence["safety_evaluation"] = {
                "approved": is_approved,
                "risk_level": risk_level.value,
                "explanation": explanation
            }

            # Step 4: Remediation Execution
        incident.status = IncidentStatus.REMEDIATING
        if self.execution_dispatcher:
            exec_result = self.execution_dispatcher(proposed_action, proposed_parameters)
        else:
            exec_result = self.remediation_executor.execute(proposed_action, proposed_parameters)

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
            # Learn from success: Store in Semantic Incident Memory
            self.memory_learning_loop.update_from_incident(incident)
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

    # =========================================================================
    # PREDICTIVE INCIDENT PREVENTION
    # =========================================================================

    def ingest_service_metrics(
        self,
        service_id: str,
        metrics: Dict[str, float],
        timestamp: Optional[datetime] = None
    ) -> List[Prediction]:
        """Ingest metrics for predictive incident prevention.

        This should be called periodically (e.g., every minute) with current
        service metrics to enable real-time prediction.
        """
        self.incident_predictor.ingest_metrics(service_id, metrics, timestamp)
        self._last_metrics_ingestion[service_id] = timestamp or datetime.utcnow()

        # Return active predictions for this service
        return self.incident_predictor.get_active_predictions(service_id)

    def get_predictive_prevention_summary(self) -> Dict[str, Any]:
        """Get summary of all active predictions across services."""
        return self.incident_predictor.get_predictions_summary()

    def check_and_act_on_predictions(self) -> List[Dict[str, Any]]:
        """Check active predictions and trigger preventive actions for high-confidence ones.

        This method should be called periodically (e.g., every 5 minutes) to
        proactively act on predictions before incidents occur.
        """
        actions_taken = []
        predictions = self.incident_predictor.get_active_predictions()

        for prediction in predictions:
            # Only act on HIGH or VERY_HIGH confidence predictions
            if prediction.confidence in (PredictionConfidence.HIGH, PredictionConfidence.VERY_HIGH):
                # Check if we've already acted on this prediction recently
                # (In production, you'd track this in a persistent store)

                # Create a preventive incident record
                preventive_incident = self._create_preventive_incident(prediction)

                # Process it through the normal pipeline but with preventive flag
                result = self.process_incident(preventive_incident)

                actions_taken.append({
                    "prediction_id": prediction.prediction_id,
                    "service_id": prediction.service_id,
                    "prediction_type": prediction.prediction_type.value,
                    "confidence": prediction.confidence.value,
                    "risk_score": prediction.risk_score,
                    "preventive_incident_id": result.id,
                    "action_executed": result.action_executed,
                    "status": result.status.value
                })

        return actions_taken

    def _create_preventive_incident(self, prediction: Prediction) -> IncidentRecord:
        """Create an incident record for preventive action."""
        from aegis_core.core.schema import IncidentRecord, IncidentStatus, TargetDomain, IncidentSeverity
        import uuid

        # Map prediction type to domain
        domain_map = {
            "drift": TargetDomain.ML_MODEL,
            "resource_exhaustion": TargetDomain.DATA_PIPELINE,
            "latency_degradation": TargetDomain.GENERAL,
            "error_rate_spike": TargetDomain.LLMOPS,
            "cascading_failure": TargetDomain.GENERAL,
            "capacity_saturation": TargetDomain.DATA_PIPELINE
        }

        domain = domain_map.get(prediction.prediction_type.value, TargetDomain.GENERAL)

        # Create incident with PREVENTIVE prefix
        incident = IncidentRecord(
            id=f"PREVENTIVE-{prediction.prediction_id}",
            domain=domain,
            title=f"PREVENTIVE: {prediction.prediction_type.value.replace('_', ' ').title()} predicted for {prediction.service_id}",
            description=(
                f"Predictive prevention triggered. "
                f"Prediction: {prediction.prediction_type.value} for {prediction.service_id}. "
                f"Confidence: {prediction.confidence.value} ({prediction.confidence_score:.2f}). "
                f"Predicted in {prediction.time_horizon_minutes} minutes. "
                f"Evidence: {prediction.precursor_evidence}. "
                f"Recommended actions: {prediction.recommended_actions}"
            ),
            severity=IncidentSeverity.WARNING,  # Lower severity for preventive
            evidence={
                "metrics_snapshot": {k: v.get("current", 0) for k, v in prediction.precursor_evidence.items()},
                "predictive_prevention": True,
                "prediction_id": prediction.prediction_id,
                "recommended_actions": prediction.recommended_actions,
                "target_service": prediction.service_id
            },
            status=IncidentStatus.DETECTED
        )

        return incident

    # =========================================================================
    # CANARY ROLLBACK INTELLIGENCE
    # =========================================================================

    async def execute_remediation_with_canary(
        self,
        incident: IncidentRecord
    ) -> Dict[str, Any]:
        """Execute remediation using canary rollback intelligence.

        This replaces the direct execution in process_incident with gradual
        canary deployment, verification at each step, and automatic rollback.
        """
        selected_strategy = incident.evidence.get("selected_remediation_strategy", {})
        action_name = selected_strategy.get("action_name", "")
        parameters = selected_strategy.get("parameters", {})
        target_service = incident.evidence.get("target_service", "recommendation-service")

        if not action_name:
            return {"success": False, "error": "No action selected for canary execution"}

        # Add incident context to parameters
        canary_params = {
            **parameters,
            "incident_id": incident.id,
            "target_service": target_service
        }

        result = await self.canary_rollback_engine.execute_with_canary(
            action_name=action_name,
            parameters=canary_params,
            target_service=target_service,
            incident_id=incident.id
        )

        return result

    def get_canary_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a canary execution."""
        return self.canary_rollback_engine.get_execution_status(execution_id)

    def get_canary_execution_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get canary execution history."""
        return self.canary_rollback_engine.get_execution_history(limit)

    # =========================================================================
    # SLO / ERROR-BUDGET INTELLIGENCE
    # =========================================================================

    def register_slo_target(
        self,
        service_id: str,
        slo_name: str,
        target_percentage: float,
        window_days: int = 30,
        metric_query: str = "",
        burn_rate_threshold: float = 2.0
    ):
        """Register an SLO target for a service."""
        self.slo_engine.register_slo(
            service_id=service_id,
            slo_name=slo_name,
            target_percentage=target_percentage,
            window_days=window_days,
            metric_query=metric_query,
            burn_rate_threshold=burn_rate_threshold
        )

    def record_sli_measurement(
        self,
        service_id: str,
        slo_name: str,
        good_events: int,
        total_events: int,
        timestamp: Optional[datetime] = None
    ):
        """Record an SLI measurement for SLO tracking."""
        self.slo_engine.record_sli(
            service_id=service_id,
            slo_name=slo_name,
            good_events=good_events,
            total_events=total_events,
            timestamp=timestamp
        )

    def get_slo_status(self, service_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get current SLO status for services."""
        return self.slo_engine.get_error_budget_status(service_id)

    def get_services_at_risk(self, threshold_percentage: float = 50.0) -> List[Dict[str, Any]]:
        """Get services at risk of SLO breach."""
        return self.slo_engine.get_services_at_risk(threshold_percentage)

    def assess_incident_slo_impact(
        self,
        incident: IncidentRecord,
        affected_services: List[str],
        estimated_bad_events: int,
        estimated_duration_minutes: int
    ) -> Dict[str, Any]:
        """Assess the impact of an incident on SLOs."""
        return self.slo_engine.assess_incident_impact(
            incident_id=incident.id,
            affected_services=affected_services,
            estimated_bad_events=estimated_bad_events,
            estimated_duration_minutes=estimated_duration_minutes
        )

    def get_slo_preventive_recommendations(self) -> List[Dict[str, Any]]:
        """Get SLO-based preventive recommendations."""
        return self.slo_engine.get_preventive_recommendations()
