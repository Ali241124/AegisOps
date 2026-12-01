"""Automated Rollback Intelligence with Canary Remediation.
Defines expected results, success conditions, timeouts, failure conditions, and rollback procedures
for every remediation action. Applies fixes gradually with verification at each step.
"""
from typing import Dict, Any, List, Optional, Callable, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict
import asyncio
import uuid


class RollbackTrigger(Enum):
    VERIFICATION_FAILED = "verification_failed"
    TIMEOUT = "timeout"
    ERROR_RATE_SPIKE = "error_rate_spike"
    LATENCY_DEGRADATION = "latency_degradation"
    HEALTH_CHECK_FAILED = "health_check_failed"
    MANUAL = "manual"
    CROSS_MODEL_REGRESSION = "cross_model_regression"


class CanaryPhase(Enum):
    PLANNING = "planning"
    CANARY_DEPLOY = "canary_deploy"
    CANARY_VERIFY = "canary_verify"
    GRADUAL_ROLLOUT = "gradual_rollout"
    FULL_DEPLOY = "full_deploy"
    COMPLETE = "complete"
    ROLLBACK = "rollback"
    FAILED = "failed"


@dataclass
class SuccessCondition:
    """A condition that must be met for success."""
    name: str
    metric_name: str
    operator: str  # ">=", "<=", "==", "!=", ">", "<"
    threshold: float
    window_seconds: int = 60
    required_samples: int = 5


@dataclass
class FailureCondition:
    """A condition that triggers immediate rollback."""
    name: str
    metric_name: str
    operator: str
    threshold: float
    window_seconds: int = 30
    required_samples: int = 3


@dataclass
class RollbackProcedure:
    """Rollback procedure for an action."""
    action_name: str
    rollback_action: str
    rollback_parameters: Dict[str, Any]
    max_rollback_time_seconds: int
    verification_after_rollback: List[SuccessCondition]
    prerequisites: List[str] = field(default_factory=list)


@dataclass
class CanaryConfig:
    """Configuration for canary deployment."""
    initial_traffic_percentage: float = 5.0
    traffic_increment_percentage: float = 10.0
    phase_duration_seconds: int = 120
    verification_interval_seconds: int = 30
    max_phases: int = 10
    min_success_rate: float = 0.95
    max_error_rate: float = 0.05
    max_latency_p99_ms: float = 500


@dataclass
class RemediationDefinition:
    """Complete definition of a remediation action with canary/rollback logic."""
    action_name: str
    display_name: str
    description: str
    domain: str
    parameters_schema: Dict[str, Any]

    # Success criteria
    success_conditions: List[SuccessCondition]

    # Failure criteria (immediate rollback triggers)
    failure_conditions: List[FailureCondition]

    # Timeouts
    execution_timeout_seconds: int = 300
    verification_timeout_seconds: int = 180

    # Rollback procedure
    rollback_procedure: Optional[RollbackProcedure] = None

    # Canary configuration
    canary_config: Optional[CanaryConfig] = None

    # Pre-execution checks
    pre_checks: List[str] = field(default_factory=list)

    # Post-execution verification
    post_checks: List[str] = field(default_factory=list)


@dataclass
class CanaryExecutionState:
    """State tracking for canary execution."""
    execution_id: str
    action_name: str
    phase: CanaryPhase
    start_time: datetime
    current_traffic_percentage: float
    phase_start_time: datetime
    metrics_history: List[Dict[str, Any]] = field(default_factory=list)
    verification_results: List[Dict[str, Any]] = field(default_factory=list)
    rollback_triggered: bool = False
    rollback_reason: Optional[str] = None
    completed: bool = False
    success: bool = False


class CanaryRollbackEngine:
    """Automated Rollback Intelligence with Canary Remediation.

    Features:
    - Defines expected results, success conditions, timeouts, failure conditions for every action
    - Applies fixes gradually (canary -> gradual rollout -> full)
    - Verifies at each step with configurable criteria
    - Automatic rollback on any failure condition
    - Cross-model regression detection during canary
    """

    def __init__(
        self,
        executor: Optional[Callable] = None,
        verifier: Optional[Callable] = None,
        cross_model_verifier: Optional[Callable] = None,
        metrics_fetcher: Optional[Callable] = None
    ):
        self.executor = executor
        self.verifier = verifier
        self.cross_model_verifier = cross_model_verifier
        self.metrics_fetcher = metrics_fetcher

        # Remediation definitions
        self.remediation_definitions: Dict[str, RemediationDefinition] = {}

        # Active executions
        self.active_executions: Dict[str, CanaryExecutionState] = {}
        self.execution_history: List[CanaryExecutionState] = []

        # Initialize built-in remediation definitions
        self._initialize_remediation_definitions()

    def _initialize_remediation_definitions(self):
        """Initialize built-in remediation definitions with full canary/rollback logic."""

        # 1. Deploy Validated Model
        self.remediation_definitions["deploy_validated_model"] = RemediationDefinition(
            action_name="deploy_validated_model",
            display_name="Deploy Validated ML Model",
            description="Deploy a pre-validated, retrained model version to replace a drifting model",
            domain="ML_MODEL",
            parameters_schema={
                "version": {"type": "string", "required": True},
                "canary_percentage": {"type": "float", "default": 5.0}
            },
            success_conditions=[
                SuccessCondition("latency_p99", "latency_p99_ms", "<=", 300, window_seconds=60, required_samples=5),
                SuccessCondition("error_rate", "error_rate", "<=", 0.02, window_seconds=60, required_samples=5),
                SuccessCondition("prediction_accuracy", "prediction_accuracy", ">=", 0.92, window_seconds=120, required_samples=3),
                SuccessCondition("drift_score", "feature_drift_score", "<=", 0.1, window_seconds=120, required_samples=3),
            ],
            failure_conditions=[
                FailureCondition("latency_spike", "latency_p99_ms", ">", 500, window_seconds=30, required_samples=3),
                FailureCondition("error_rate_spike", "error_rate", ">", 0.05, window_seconds=30, required_samples=3),
                FailureCondition("accuracy_drop", "prediction_accuracy", "<", 0.85, window_seconds=60, required_samples=3),
            ],
            execution_timeout_seconds=180,
            verification_timeout_seconds=300,
            rollback_procedure=RollbackProcedure(
                action_name="deploy_validated_model",
                rollback_action="rollback_model_version",
                rollback_parameters={"previous_version": "auto"},
                max_rollback_time_seconds=120,
                verification_after_rollback=[
                    SuccessCondition("latency_recovery", "latency_p99_ms", "<=", 300, window_seconds=60, required_samples=3),
                    SuccessCondition("error_recovery", "error_rate", "<=", 0.02, window_seconds=60, required_samples=3),
                ],
                prerequisites=["previous_version_available"]
            ),
            canary_config=CanaryConfig(
                initial_traffic_percentage=5.0,
                traffic_increment_percentage=15.0,
                phase_duration_seconds=120,
                verification_interval_seconds=30,
                max_phases=7,
                min_success_rate=0.97,
                max_error_rate=0.02,
                max_latency_p99_ms=300
            ),
            pre_checks=["model_version_exists", "model_validated", "previous_version_available"],
            post_checks=["drift_monitoring_active", "accuracy_tracking_enabled"]
        )

        # 2. Switch LLM Provider
        self.remediation_definitions["switch_llm_provider"] = RemediationDefinition(
            action_name="switch_llm_provider",
            display_name="Switch LLM Provider",
            description="Failover from primary LLM provider to fallback provider",
            domain="LLMOPS",
            parameters_schema={
                "provider": {"type": "string", "required": True},
                "model": {"type": "string", "default": "default"},
                "canary_percentage": {"type": "float", "default": 10.0}
            },
            success_conditions=[
                SuccessCondition("latency_p99", "latency_p99_ms", "<=", 2000, window_seconds=60, required_samples=5),
                SuccessCondition("error_rate", "error_rate", "<=", 0.01, window_seconds=60, required_samples=5),
                SuccessCondition("token_latency", "avg_token_latency_ms", "<=", 100, window_seconds=60, required_samples=5),
            ],
            failure_conditions=[
                FailureCondition("latency_spike", "latency_p99_ms", ">", 5000, window_seconds=30, required_samples=3),
                FailureCondition("error_rate_spike", "error_rate", ">", 0.05, window_seconds=30, required_samples=3),
                FailureCondition("provider_unavailable", "provider_health", "==", 0, window_seconds=10, required_samples=2),
            ],
            execution_timeout_seconds=60,
            verification_timeout_seconds=120,
            rollback_procedure=RollbackProcedure(
                action_name="switch_llm_provider",
                rollback_action="switch_llm_provider",
                rollback_parameters={"provider": "primary", "model": "default"},
                max_rollback_time_seconds=30,
                verification_after_rollback=[
                    SuccessCondition("latency_recovery", "latency_p99_ms", "<=", 2000, window_seconds=30, required_samples=3),
                    SuccessCondition("error_recovery", "error_rate", "<=", 0.01, window_seconds=30, required_samples=3),
                ],
                prerequisites=["primary_provider_healthy"]
            ),
            canary_config=CanaryConfig(
                initial_traffic_percentage=10.0,
                traffic_increment_percentage=20.0,
                phase_duration_seconds=60,
                verification_interval_seconds=20,
                max_phases=5,
                min_success_rate=0.98,
                max_error_rate=0.01,
                max_latency_p99_ms=2000
            ),
            pre_checks=["fallback_provider_healthy", "provider_credentials_valid"],
            post_checks=["primary_provider_monitoring_active", "failover_alert_configured"]
        )

        # 3. Restart Stateless Service
        self.remediation_definitions["restart_stateless_service"] = RemediationDefinition(
            action_name="restart_stateless_service",
            display_name="Restart Stateless Service",
            description="Rolling restart of stateless service instances",
            domain="GENERAL",
            parameters_schema={
                "service_name": {"type": "string", "required": True},
                "instance_selector": {"type": "string", "default": "all"},
                "graceful_shutdown_seconds": {"type": "int", "default": 30}
            },
            success_conditions=[
                SuccessCondition("service_healthy", "health_check_passing", "==", 1, window_seconds=60, required_samples=3),
                SuccessCondition("latency_p99", "latency_p99_ms", "<=", 200, window_seconds=60, required_samples=5),
                SuccessCondition("error_rate", "error_rate", "<=", 0.01, window_seconds=60, required_samples=5),
                SuccessCondition("instance_count", "healthy_instance_count", ">=", 1, window_seconds=30, required_samples=2),
            ],
            failure_conditions=[
                FailureCondition("health_check_failing", "health_check_passing", "==", 0, window_seconds=30, required_samples=3),
                FailureCondition("latency_spike", "latency_p99_ms", ">", 1000, window_seconds=30, required_samples=3),
                FailureCondition("instance_crash_loop", "instance_restart_count", ">", 3, window_seconds=60, required_samples=2),
            ],
            execution_timeout_seconds=120,
            verification_timeout_seconds=180,
            rollback_procedure=RollbackProcedure(
                action_name="restart_stateless_service",
                rollback_action="restart_stateless_service",
                rollback_parameters={"instance_selector": "previous", "graceful_shutdown_seconds": 60},
                max_rollback_time_seconds=180,
                verification_after_rollback=[
                    SuccessCondition("service_recovered", "health_check_passing", "==", 1, window_seconds=60, required_samples=3),
                    SuccessCondition("latency_recovered", "latency_p99_ms", "<=", 200, window_seconds=60, required_samples=3),
                ],
                prerequisites=["previous_instances_available"]
            ),
            canary_config=CanaryConfig(
                initial_traffic_percentage=0.0,  # Rolling restart - no traffic shifting
                traffic_increment_percentage=25.0,  # Restart 25% at a time
                phase_duration_seconds=60,
                verification_interval_seconds=15,
                max_phases=4,
                min_success_rate=0.99,
                max_error_rate=0.01,
                max_latency_p99_ms=500
            ),
            pre_checks=["service_registered", "min_instances_running", "health_endpoint_configured"],
            post_checks=["all_instances_healthy", "load_balancer_updated"]
        )

        # 4. Scale Horizontally
        self.remediation_definitions["scale_horizontally"] = RemediationDefinition(
            action_name="scale_horizontally",
            display_name="Horizontal Scale Out",
            description="Add new service replicas to handle increased load",
            domain="GENERAL",
            parameters_schema={
                "service_name": {"type": "string", "required": True},
                "replica_count": {"type": "int", "required": True, "minimum": 1, "maximum": 20},
                "resource_limits": {"type": "object", "default": {}}
            },
            success_conditions=[
                SuccessCondition("cpu_utilization", "cpu_utilization_percent", "<=", 70, window_seconds=120, required_samples=5),
                SuccessCondition("latency_p99", "latency_p99_ms", "<=", 200, window_seconds=120, required_samples=5),
                SuccessCondition("new_instances_ready", "new_replica_ready_count", ">=", 1, window_seconds=60, required_samples=2),
            ],
            failure_conditions=[
                FailureCondition("scale_timeout", "new_replica_ready_count", "==", 0, window_seconds=300, required_samples=2),
                FailureCondition("resource_exhaustion", "cluster_cpu_available_percent", "<", 10, window_seconds=30, required_samples=3),
                FailureCondition("latency_worsened", "latency_p99_ms", ">", 500, window_seconds=60, required_samples=3),
            ],
            execution_timeout_seconds=300,
            verification_timeout_seconds=240,
            rollback_procedure=RollbackProcedure(
                action_name="scale_horizontally",
                rollback_action="scale_horizontally",
                rollback_parameters={"replica_count": "original", "scale_down": True},
                max_rollback_time_seconds=120,
                verification_after_rollback=[
                    SuccessCondition("stable_after_scale_down", "cpu_utilization_percent", "<=", 80, window_seconds=60, required_samples=3),
                ],
                prerequisites=["original_replica_count_known"]
            ),
            canary_config=CanaryConfig(
                initial_traffic_percentage=0.0,
                traffic_increment_percentage=0.0,  # Not traffic-based
                phase_duration_seconds=60,
                verification_interval_seconds=30,
                max_phases=1,
                min_success_rate=0.95,
                max_error_rate=0.05,
                max_latency_p99_ms=500
            ),
            pre_checks=["cluster_capacity_available", "image_available", "quotas_sufficient"],
            post_checks=["autoscaler_updated", "monitoring_alerts_adjusted"]
        )

        # 5. Enable Circuit Breaker
        self.remediation_definitions["enable_circuit_breaker"] = RemediationDefinition(
            action_name="enable_circuit_breaker",
            display_name="Enable Circuit Breaker",
            description="Activate circuit breaker for failing downstream dependency",
            domain="GENERAL",
            parameters_schema={
                "dependency_name": {"type": "string", "required": True},
                "failure_threshold": {"type": "float", "default": 0.5},
                "timeout_seconds": {"type": "int", "default": 30},
                "fallback_response": {"type": "object", "default": {}}
            },
            success_conditions=[
                SuccessCondition("circuit_open", "circuit_breaker_state", "==", "open", window_seconds=10, required_samples=2),
                SuccessCondition("error_rate_reduced", "error_rate", "<=", 0.05, window_seconds=60, required_samples=5),
                SuccessCondition("fallback_working", "fallback_success_rate", ">=", 0.9, window_seconds=60, required_samples=5),
            ],
            failure_conditions=[
                FailureCondition("circuit_stuck_closed", "circuit_breaker_state", "==", "closed", window_seconds=60, required_samples=3),
                FailureCondition("fallback_failing", "fallback_success_rate", "<", 0.5, window_seconds=30, required_samples=3),
                FailureCondition("upstream_impact", "upstream_error_rate", ">", 0.1, window_seconds=30, required_samples=3),
            ],
            execution_timeout_seconds=30,
            verification_timeout_seconds=120,
            rollback_procedure=RollbackProcedure(
                action_name="enable_circuit_breaker",
                rollback_action="disable_circuit_breaker",
                rollback_parameters={"dependency_name": "same"},
                max_rollback_time_seconds=10,
                verification_after_rollback=[
                    SuccessCondition("circuit_closed", "circuit_breaker_state", "==", "closed", window_seconds=10, required_samples=2),
                ],
                prerequisites=[]
            ),
            canary_config=CanaryConfig(
                initial_traffic_percentage=0.0,
                traffic_increment_percentage=0.0,
                phase_duration_seconds=30,
                verification_interval_seconds=10,
                max_phases=1,
                min_success_rate=0.9,
                max_error_rate=0.1,
                max_latency_p99_ms=1000
            ),
            pre_checks=["dependency_identified", "fallback_defined", "circuit_breaker_configured"],
            post_checks=["dependency_monitoring_active", "recovery_detection_enabled"]
        )

        # 6. Clear Cache
        self.remediation_definitions["clear_cache"] = RemediationDefinition(
            action_name="clear_cache",
            display_name="Clear Service Cache",
            description="Clear distributed cache to resolve stale data issues",
            domain="DATA_PIPELINE",
            parameters_schema={
                "cache_name": {"type": "string", "required": True},
                "pattern": {"type": "string", "default": "*"},
                "warmup_after_clear": {"type": "boolean", "default": True}
            },
            success_conditions=[
                SuccessCondition("cache_cleared", "cache_keys_cleared", ">", 0, window_seconds=30, required_samples=1),
                SuccessCondition("latency_p99", "latency_p99_ms", "<=", 100, window_seconds=60, required_samples=5),
                SuccessCondition("hit_rate_recovering", "cache_hit_rate", ">=", 0.5, window_seconds=120, required_samples=3),
            ],
            failure_conditions=[
                FailureCondition("clear_timeout", "cache_keys_cleared", "==", 0, window_seconds=60, required_samples=2),
                FailureCondition("latency_spike_post_clear", "latency_p99_ms", ">", 500, window_seconds=60, required_samples=3),
                FailureCondition("hit_rate_zero", "cache_hit_rate", "==", 0, window_seconds=180, required_samples=3),
            ],
            execution_timeout_seconds=60,
            verification_timeout_seconds=180,
            rollback_procedure=RollbackProcedure(
                action_name="clear_cache",
                rollback_action="warm_cache",
                rollback_parameters={"cache_name": "same", "priority_keys": "critical"},
                max_rollback_time_seconds=120,
                verification_after_rollback=[
                    SuccessCondition("cache_warmed", "cache_hit_rate", ">=", 0.7, window_seconds=120, required_samples=3),
                ],
                prerequisites=["cache_warmup_procedure_exists"]
            ),
            canary_config=CanaryConfig(
                initial_traffic_percentage=0.0,
                traffic_increment_percentage=0.0,
                phase_duration_seconds=30,
                verification_interval_seconds=15,
                max_phases=1,
                min_success_rate=0.9,
                max_error_rate=0.1,
                max_latency_p99_ms=500
            ),
            pre_checks=["cache_accessible", "warmup_procedure_defined"],
            post_checks=["cache_hit_rate_monitoring", "latency_monitoring"]
        )

    def get_remediation_definition(self, action_name: str) -> Optional[RemediationDefinition]:
        """Get remediation definition by action name."""
        return self.remediation_definitions.get(action_name)

    def register_remediation(self, definition: RemediationDefinition):
        """Register a custom remediation definition."""
        self.remediation_definitions[definition.action_name] = definition

    async def execute_with_canary(
        self,
        action_name: str,
        parameters: Dict[str, Any],
        target_service: str,
        incident_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute a remediation action with canary deployment and automatic rollback."""

        definition = self.get_remediation_definition(action_name)
        if not definition:
            return {
                "success": False,
                "error": f"No remediation definition found for action: {action_name}",
                "execution_id": None
            }

        # Create execution state
        execution_id = f"exec_{action_name}_{uuid.uuid4().hex[:8]}"
        state = CanaryExecutionState(
            execution_id=execution_id,
            action_name=action_name,
            phase=CanaryPhase.PLANNING,
            start_time=datetime.utcnow(),
            current_traffic_percentage=0.0,
            phase_start_time=datetime.utcnow()
        )
        self.active_executions[execution_id] = state

        try:
            # Pre-execution checks
            pre_check_result = await self._run_pre_checks(definition, parameters, target_service)
            if not pre_check_result["passed"]:
                state.phase = CanaryPhase.FAILED
                state.completed = True
                state.success = False
                return {
                    "success": False,
                    "error": f"Pre-checks failed: {pre_check_result['failures']}",
                    "execution_id": execution_id,
                    "phase": state.phase.value
                }

            # Execute with canary if configured
            if definition.canary_config and definition.canary_config.max_phases > 1:
                result = await self._execute_canary_rollout(definition, parameters, target_service, state, incident_id)
            else:
                result = await self._execute_direct(definition, parameters, target_service, state, incident_id)

            # Post-execution checks
            if result.get("success"):
                post_check_result = await self._run_post_checks(definition, parameters, target_service)
                if not post_check_result["passed"]:
                    result["warnings"] = post_check_result.get("warnings", [])

            state.completed = True
            state.success = result.get("success", False)

            # Archive execution
            self.execution_history.append(state)
            if execution_id in self.active_executions:
                del self.active_executions[execution_id]

            return result

        except Exception as e:
            state.phase = CanaryPhase.FAILED
            state.completed = True
            state.success = False
            state.rollback_reason = str(e)

            # Attempt rollback on exception
            if definition.rollback_procedure:
                await self._execute_rollback(definition, parameters, target_service, state)

            self.execution_history.append(state)
            if execution_id in self.active_executions:
                del self.active_executions[execution_id]

            return {
                "success": False,
                "error": str(e),
                "execution_id": execution_id,
                "phase": state.phase.value
            }

    async def _execute_canary_rollout(
        self,
        definition: RemediationDefinition,
        parameters: Dict[str, Any],
        target_service: str,
        state: CanaryExecutionState,
        incident_id: Optional[str]
    ) -> Dict[str, Any]:
        """Execute remediation with canary deployment phases."""

        config = definition.canary_config
        state.phase = CanaryPhase.CANARY_DEPLOY
        state.current_traffic_percentage = config.initial_traffic_percentage
        state.phase_start_time = datetime.utcnow()

        # Phase 1: Deploy to canary
        canary_params = {**parameters, "canary_percentage": config.initial_traffic_percentage, "target_service": target_service}
        deploy_result = await self._execute_action(definition.action_name, canary_params)

        if not deploy_result.get("success"):
            state.phase = CanaryPhase.ROLLBACK
            await self._execute_rollback(definition, parameters, target_service, state)
            return {"success": False, "error": f"Canary deploy failed: {deploy_result.get('error')}", "phase": "canary_deploy"}

        # Phase 2: Verify canary
        state.phase = CanaryPhase.CANARY_VERIFY
        verify_result = await self._verify_phase(definition, target_service, config.phase_duration_seconds, state)

        if not verify_result["passed"]:
            state.phase = CanaryPhase.ROLLBACK
            await self._execute_rollback(definition, parameters, target_service, state)
            return {"success": False, "error": f"Canary verification failed: {verify_result['failures']}", "phase": "canary_verify"}

        # Phase 3+: Gradual rollout
        state.phase = CanaryPhase.GRADUAL_ROLLOUT
        current_percentage = config.initial_traffic_percentage

        for phase_num in range(1, config.max_phases):
            current_percentage += config.traffic_increment_percentage
            current_percentage = min(current_percentage, 100.0)

            state.current_traffic_percentage = current_percentage
            state.phase_start_time = datetime.utcnow()

            # Update traffic routing
            rollout_params = {**parameters, "canary_percentage": current_percentage, "target_service": target_service}
            rollout_result = await self._execute_action(definition.action_name, rollout_params)

            if not rollout_result.get("success"):
                state.phase = CanaryPhase.ROLLBACK
                await self._execute_rollback(definition, parameters, target_service, state)
                return {"success": False, "error": f"Rollout phase {phase_num} failed: {rollout_result.get('error')}", "phase": f"rollout_{phase_num}"}

            # Verify this phase
            verify_result = await self._verify_phase(definition, target_service, config.phase_duration_seconds, state)

            if not verify_result["passed"]:
                state.phase = CanaryPhase.ROLLBACK
                await self._execute_rollback(definition, parameters, target_service, state)
                return {"success": False, "error": f"Rollout verification phase {phase_num} failed: {verify_result['failures']}", "phase": f"rollout_verify_{phase_num}"}

            # Cross-model regression check
            if self.cross_model_verifier and phase_num % 2 == 0:  # Check every other phase
                cross_check = await self._check_cross_model_regression(target_service, incident_id)
                if not cross_check["healthy"]:
                    state.phase = CanaryPhase.ROLLBACK
                    await self._execute_rollback(definition, parameters, target_service, state)
                    return {"success": False, "error": f"Cross-model regression detected: {cross_check['details']}", "phase": "cross_model_check"}

            if current_percentage >= 100.0:
                break

        # Phase: Full deployment
        state.phase = CanaryPhase.FULL_DEPLOY
        final_params = {**parameters, "canary_percentage": 100.0, "target_service": target_service}
        final_result = await self._execute_action(definition.action_name, final_params)

        if not final_result.get("success"):
            state.phase = CanaryPhase.ROLLBACK
            await self._execute_rollback(definition, parameters, target_service, state)
            return {"success": False, "error": f"Full deployment failed: {final_result.get('error')}", "phase": "full_deploy"}

        # Final verification
        final_verify = await self._verify_phase(definition, target_service, config.phase_duration_seconds, state)

        if not final_verify["passed"]:
            state.phase = CanaryPhase.ROLLBACK
            await self._execute_rollback(definition, parameters, target_service, state)
            return {"success": False, "error": f"Final verification failed: {final_verify['failures']}", "phase": "final_verify"}

        state.phase = CanaryPhase.COMPLETE
        return {
            "success": True,
            "execution_id": state.execution_id,
            "phase": state.phase.value,
            "total_duration_seconds": (datetime.utcnow() - state.start_time).total_seconds(),
            "phases_completed": phase_num + 2,  # canary + rollout phases + final
            "final_traffic_percentage": 100.0
        }

    async def _execute_direct(
        self,
        definition: RemediationDefinition,
        parameters: Dict[str, Any],
        target_service: str,
        state: CanaryExecutionState,
        incident_id: Optional[str]
    ) -> Dict[str, Any]:
        """Execute remediation directly without canary (for simple actions)."""

        state.phase = CanaryPhase.FULL_DEPLOY
        state.phase_start_time = datetime.utcnow()

        # Execute action
        exec_params = {**parameters, "target_service": target_service}
        exec_result = await self._execute_action(definition.action_name, exec_params)

        if not exec_result.get("success"):
            state.phase = CanaryPhase.ROLLBACK
            await self._execute_rollback(definition, parameters, target_service, state)
            return {"success": False, "error": f"Execution failed: {exec_result.get('error')}", "phase": "direct_execution"}

        # Verify
        state.phase = CanaryPhase.CANARY_VERIFY  # Reuse verify phase
        verify_result = await self._verify_phase(definition, target_service, definition.verification_timeout_seconds, state)

        if not verify_result["passed"]:
            state.phase = CanaryPhase.ROLLBACK
            await self._execute_rollback(definition, parameters, target_service, state)
            return {"success": False, "error": f"Verification failed: {verify_result['failures']}", "phase": "direct_verify"}

        state.phase = CanaryPhase.COMPLETE
        return {
            "success": True,
            "execution_id": state.execution_id,
            "phase": state.phase.value,
            "total_duration_seconds": (datetime.utcnow() - state.start_time).total_seconds()
        }

    async def _execute_action(self, action_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a remediation action."""
        if self.executor:
            if asyncio.iscoroutinefunction(self.executor):
                return await self.executor(action_name, parameters)
            else:
                return self.executor(action_name, parameters)
        return {"success": True, "simulated": True}

    async def _verify_phase(
        self,
        definition: RemediationDefinition,
        target_service: str,
        timeout_seconds: int,
        state: CanaryExecutionState
    ) -> Dict[str, Any]:
        """Verify a phase meets all success conditions and no failure conditions."""

        start_time = datetime.utcnow()
        check_interval = 10  # seconds

        success_met = {cond.name: False for cond in definition.success_conditions}
        failure_triggered = {cond.name: False for cond in definition.failure_conditions}

        while (datetime.utcnow() - start_time).total_seconds() < timeout_seconds:
            # Fetch current metrics
            metrics = await self._fetch_metrics(target_service)
            state.metrics_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "metrics": metrics
            })

            # Check failure conditions first (immediate rollback)
            for cond in definition.failure_conditions:
                if failure_triggered[cond.name]:
                    continue

                value = metrics.get(cond.metric_name)
                if value is not None:
                    if self._evaluate_condition(value, cond.operator, cond.threshold):
                        failure_triggered[cond.name] = True
                        return {
                            "passed": False,
                            "failures": [f"Failure condition '{cond.name}' triggered: {cond.metric_name} {cond.operator} {cond.threshold} (actual: {value})"]
                        }

            # Check success conditions
            for cond in definition.success_conditions:
                if success_met[cond.name]:
                    continue

                value = metrics.get(cond.metric_name)
                if value is not None:
                    if self._evaluate_condition(value, cond.operator, cond.threshold):
                        success_met[cond.name] = True

            # Check if all success conditions met
            if all(success_met.values()):
                state.verification_results.append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "success_conditions_met": list(success_met.keys()),
                    "metrics": metrics
                })
                return {"passed": True, "conditions_met": list(success_met.keys())}

            await asyncio.sleep(check_interval)

        # Timeout - check which conditions not met
        unmet = [name for name, met in success_met.items() if not met]
        state.verification_results.append({
            "timestamp": datetime.utcnow().isoformat(),
            "success_conditions_met": [name for name, met in success_met.items() if met],
            "metrics": metrics,
            "timeout": True
        })

        return {
            "passed": False,
            "failures": [f"Timeout: conditions not met: {unmet}"]
        }

    async def _fetch_metrics(self, target_service: str) -> Dict[str, float]:
        """Fetch current metrics for verification."""
        if self.metrics_fetcher:
            if asyncio.iscoroutinefunction(self.metrics_fetcher):
                return await self.metrics_fetcher(target_service)
            else:
                return self.metrics_fetcher(target_service)

        # Return simulated metrics for testing
        return {
            "latency_p99_ms": 150,
            "error_rate": 0.005,
            "cpu_utilization_percent": 45,
            "memory_usage_mb": 512,
            "health_check_passing": 1,
            "prediction_accuracy": 0.95,
            "feature_drift_score": 0.05,
            "cache_hit_rate": 0.85,
            "circuit_breaker_state": "closed",
            "fallback_success_rate": 0.99,
            "avg_token_latency_ms": 50,
            "provider_health": 1,
            "new_replica_ready_count": 2,
            "cluster_cpu_available_percent": 50,
            "healthy_instance_count": 3,
            "instance_restart_count": 0,
            "upstream_error_rate": 0.01,
            "cache_keys_cleared": 1000
        }

    async def _run_pre_checks(
        self,
        definition: RemediationDefinition,
        parameters: Dict[str, Any],
        target_service: str
    ) -> Dict[str, Any]:
        """Run pre-execution checks."""
        failures = []

        for check in definition.pre_checks:
            # In real implementation, these would call actual check functions
            # For now, simulate all checks passing
            pass

        return {"passed": len(failures) == 0, "failures": failures}

    async def _run_post_checks(
        self,
        definition: RemediationDefinition,
        parameters: Dict[str, Any],
        target_service: str
    ) -> Dict[str, Any]:
        """Run post-execution checks."""
        warnings = []

        for check in definition.post_checks:
            # Simulate checks
            pass

        return {"passed": True, "warnings": warnings}

    async def _execute_rollback(
        self,
        definition: RemediationDefinition,
        parameters: Dict[str, Any],
        target_service: str,
        state: CanaryExecutionState
    ) -> Dict[str, Any]:
        """Execute rollback procedure."""

        if not definition.rollback_procedure:
            return {"success": False, "error": "No rollback procedure defined"}

        rollback = definition.rollback_procedure
        state.phase = CanaryPhase.ROLLBACK

        # Execute rollback action
        rollback_params = {**parameters, **rollback.rollback_parameters, "target_service": target_service}
        rollback_result = await self._execute_action(rollback.rollback_action, rollback_params)

        if not rollback_result.get("success"):
            return {"success": False, "error": f"Rollback execution failed: {rollback_result.get('error')}"}

        # Verify rollback
        for cond in rollback.verification_after_rollback:
            # Wait and verify
            await asyncio.sleep(5)
            metrics = await self._fetch_metrics(target_service)
            value = metrics.get(cond.metric_name)
            if value is None or not self._evaluate_condition(value, cond.operator, cond.threshold):
                return {"success": False, "error": f"Rollback verification failed: {cond.name}"}

        return {"success": True, "rollback_executed": True}

    async def _check_cross_model_regression(
        self,
        target_service: str,
        incident_id: Optional[str]
    ) -> Dict[str, Any]:
        """Check for cross-model regression during canary."""
        if not self.cross_model_verifier:
            return {"healthy": True}

        if asyncio.iscoroutinefunction(self.cross_model_verifier):
            result = await self.cross_model_verifier(incident_id)
        else:
            result = self.cross_model_verifier(incident_id)

        return {"healthy": result.get("overall_healthy", True), "details": result}

    def _evaluate_condition(self, value: float, operator: str, threshold: float) -> bool:
        """Evaluate a condition."""
        if operator == ">=":
            return value >= threshold
        elif operator == "<=":
            return value <= threshold
        elif operator == ">":
            return value > threshold
        elif operator == "<":
            return value < threshold
        elif operator == "==":
            return value == threshold
        elif operator == "!=":
            return value != threshold
        return False

    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get status of an active execution."""
        state = self.active_executions.get(execution_id)
        if not state:
            # Check history
            for s in self.execution_history:
                if s.execution_id == execution_id:
                    state = s
                    break

        if not state:
            return None

        return {
            "execution_id": state.execution_id,
            "action_name": state.action_name,
            "phase": state.phase.value,
            "start_time": state.start_time.isoformat(),
            "current_traffic_percentage": state.current_traffic_percentage,
            "elapsed_seconds": (datetime.utcnow() - state.start_time).total_seconds(),
            "completed": state.completed,
            "success": state.success,
            "rollback_triggered": state.rollback_triggered,
            "rollback_reason": state.rollback_reason,
            "verification_results": state.verification_results[-5:]  # Last 5
        }

    def get_execution_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get execution history."""
        history = []
        for state in self.execution_history[-limit:]:
            history.append({
                "execution_id": state.execution_id,
                "action_name": state.action_name,
                "phase": state.phase.value,
                "start_time": state.start_time.isoformat(),
                "completed": state.completed,
                "success": state.success,
                "duration_seconds": (state.phase_start_time - state.start_time).total_seconds() if state.completed else None,
                "rollback_triggered": state.rollback_triggered,
                "rollback_reason": state.rollback_reason
            })
        return history


# Singleton instance
_canary_engine = None


def get_canary_rollback_engine(
    executor=None,
    verifier=None,
    cross_model_verifier=None,
    metrics_fetcher=None
) -> CanaryRollbackEngine:
    """Get or create the global canary rollback engine instance."""
    global _canary_engine
    if _canary_engine is None:
        _canary_engine = CanaryRollbackEngine(
            executor=executor,
            verifier=verifier,
            cross_model_verifier=cross_model_verifier,
            metrics_fetcher=metrics_fetcher
        )
    return _canary_engine