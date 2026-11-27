"""Deterministic Safety Guardrail Engine for AegisOps.
Enforces authorization policies, evaluates blast radius, checks rollback availability,
and blocks dangerous actions regardless of LLM recommendations.
"""
from typing import Dict, Any, Tuple
from aegis_core.core.schema import RemediationRiskLevel, IncidentSeverity

# Policy matrix defining permissible actions and their strict risk tier
ACTION_POLICY_REGISTRY = {
    "switch_llm_provider": {
        "risk_level": RemediationRiskLevel.LOW,
        "requires_human_approval": False,
        "can_rollback": True,
        "max_hourly_executions": 10,
        "description": "Switch LLM routing to configured fallback provider."
    },
    "deploy_validated_model": {
        "risk_level": RemediationRiskLevel.MEDIUM,
        "requires_human_approval": False,
        "can_rollback": True,
        "max_hourly_executions": 5,
        "description": "Deploy newly retrained or validated baseline model artifact."
    },
    "restart_stateless_service": {
        "risk_level": RemediationRiskLevel.LOW,
        "requires_human_approval": False,
        "can_rollback": True,
        "max_hourly_executions": 10,
        "description": "Safely restart stateless API/model container."
    },
    "scale_replicas": {
        "risk_level": RemediationRiskLevel.MEDIUM,
        "requires_human_approval": False,
        "can_rollback": True,
        "max_hourly_executions": 3,
        "description": "Adjust replica count within preset minimum and maximum limits."
    },
    "modify_database_indexes": {
        "risk_level": RemediationRiskLevel.HIGH,
        "requires_human_approval": True,
        "can_rollback": False,
        "max_hourly_executions": 1,
        "description": "Schema modification requiring engineering lead sign-off."
    },
    "truncate_or_drop_data": {
        "risk_level": RemediationRiskLevel.FORBIDDEN,
        "requires_human_approval": True,
        "can_rollback": False,
        "max_hourly_executions": 0,
        "description": "Destructive data deletion is strictly prohibited."
    }
}

class SafetyGuardrailEngine:
    """Enforces deterministic safety boundaries on remediation proposals."""

    def __init__(self, allow_autonomous_remediation: bool = True):
        self.allow_autonomous_remediation = allow_autonomous_remediation
        self.action_history_counter = {}

    def validate_action(
        self, action_name: str, parameters: Dict[str, Any], severity: IncidentSeverity
    ) -> Tuple[bool, str, RemediationRiskLevel]:
        """Validates proposed action against policy rules.
        
        Returns:
            (is_approved, explanation_message, risk_level)
        """
        if not self.allow_autonomous_remediation:
            return False, "Autonomous remediation is disabled globally.", RemediationRiskLevel.HIGH

        if action_name not in ACTION_POLICY_REGISTRY:
            return False, f"Action '{action_name}' is not recognized in the approved policy registry.", RemediationRiskLevel.FORBIDDEN

        policy = ACTION_POLICY_REGISTRY[action_name]
        risk_level = policy["risk_level"]

        # Rule 1: Strictly forbidden actions
        if risk_level == RemediationRiskLevel.FORBIDDEN:
            return False, f"Action '{action_name}' violates safety policy (Categorized as FORBIDDEN).", risk_level

        # Rule 2: Actions requiring human approval
        if policy["requires_human_approval"]:
            return False, f"Action '{action_name}' is classified as HIGH risk and requires Human-In-The-Loop approval.", risk_level

        # Rule 3: Rollback necessity for Critical Incidents
        if severity == IncidentSeverity.CRITICAL and not policy["can_rollback"]:
            return False, f"Action '{action_name}' cannot be executed autonomously because no rollback plan exists for a CRITICAL incident.", RemediationRiskLevel.HIGH

        # Rule 4: Rate limit / Throttling safety guardrail
        current_count = self.action_history_counter.get(action_name, 0)
        if current_count >= policy["max_hourly_executions"]:
            return False, f"Action '{action_name}' exceeded safe hourly frequency cap ({policy['max_hourly_executions']}).", RemediationRiskLevel.HIGH

        # Passed all deterministic guardrails
        self.action_history_counter[action_name] = current_count + 1
        return True, f"Action '{action_name}' approved by Safety Guardrail Engine (Risk: {risk_level.value}).", risk_level
