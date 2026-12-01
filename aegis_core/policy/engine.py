"""Policy-as-Code Safety Engine.

Enforces deterministic rules, role-based access control (RBAC), environment restrictions,
approval thresholds, emergency stop, and immutable action history audit logging.
"""
from typing import Dict, Any, List, Optional, Set, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import uuid
import hashlib
import json


class PolicyEnvironment(str, Enum):
    """Target environment for execution."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    CANARY = "canary"
    PRODUCTION = "production"


class PolicyAction(str, Enum):
    """Types of remediation/control actions."""
    RESTART_POD = "restart_pod"
    SCALE_REPLICAS = "scale_replicas"
    ROLLBACK_DEPLOYMENT = "rollback_deployment"
    FLUSH_CACHE = "flush_cache"
    TOGGLE_FEATURE_FLAG = "toggle_feature_flag"
    BLOCK_IP = "block_ip"
    FAILOVER_DATABASE = "failover_database"
    REBOOT_NODE = "reboot_node"
    RUN_MIGRATION = "run_migration"
    CUSTOM_SCRIPT = "custom_script"


class Role(str, Enum):
    """User/agent roles for RBAC."""
    VIEWER = "viewer"
    OPERATOR = "operator"
    REMEDIATOR = "remediator"
    ADMIN = "admin"
    SYSTEM_AGENT = "system_agent"


class PolicyDecisionType(str, Enum):
    """Outcome of policy evaluation."""
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"
    BLOCKED_EMERGENCY_STOP = "blocked_emergency_stop"


@dataclass
class PolicyRule:
    """A single deterministic policy rule."""
    id: str = field(default_factory=lambda: f"rule-{uuid.uuid4().hex[:8]}")
    name: str = ""
    description: str = ""
    action: PolicyAction = PolicyAction.RESTART_POD
    environment: PolicyEnvironment = PolicyEnvironment.PRODUCTION
    allowed_roles: List[Role] = field(default_factory=lambda: [Role.ADMIN, Role.REMEDIATOR, Role.SYSTEM_AGENT])
    max_risk_score: float = 0.7  # Above this requires human approval
    requires_approval_above_risk: float = 0.5
    rate_limit_max_per_hour: int = 10
    time_window_allowed_start_hour: int = 0  # 0-23 (UTC)
    time_window_allowed_end_hour: int = 24    # 0-24 (UTC)
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)

    def is_time_allowed(self, current_time: Optional[datetime] = None) -> bool:
        """Check if current time is within allowed window."""
        if current_time is None:
            current_time = datetime.utcnow()
        hour = current_time.hour
        if self.time_window_allowed_start_hour <= self.time_window_allowed_end_hour:
            return self.time_window_allowed_start_hour <= hour < self.time_window_allowed_end_hour
        else:  # Spans midnight
            return hour >= self.time_window_allowed_start_hour or hour < self.time_window_allowed_end_hour


@dataclass
class PolicyEvaluationResult:
    """Result of evaluating an action against policies."""
    decision: PolicyDecisionType
    allowed: bool
    reason: str
    rule_id: Optional[str] = None
    rule_name: Optional[str] = None
    action: str = ""
    environment: str = ""
    actor: str = ""
    risk_score: float = 0.0
    requires_human_approval: bool = False
    approval_threshold: float = 0.5
    evaluated_at: datetime = field(default_factory=datetime.utcnow)
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditLogEntry:
    """Immutable audit log entry for policy evaluations and action executions."""
    id: str = field(default_factory=lambda: f"audit-{uuid.uuid4().hex[:12]}")
    timestamp: datetime = field(default_factory=datetime.utcnow)
    actor: str = ""
    role: str = ""
    action: str = ""
    environment: str = ""
    resource_id: str = ""
    decision: str = ""
    reason: str = ""
    risk_score: float = 0.0
    approved_by: Optional[str] = None
    execution_result: Optional[str] = None
    previous_hash: str = ""
    entry_hash: str = field(init=False)

    def __post_init__(self):
        self.entry_hash = self._calculate_hash()

    def _calculate_hash(self) -> str:
        """Calculate cryptographic hash for tamper verification."""
        content = (
            f"{self.id}:{self.timestamp.isoformat()}:{self.actor}:{self.role}:"
            f"{self.action}:{self.environment}:{self.resource_id}:{self.decision}:"
            f"{self.reason}:{self.risk_score}:{self.approved_by}:{self.execution_result}:"
            f"{self.previous_hash}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def verify_hash(self) -> bool:
        """Verify hash matches entry content."""
        return self.entry_hash == self._calculate_hash()


class PolicyEngine:
    """Policy-as-Code Safety Engine that governs all system actions."""

    def __init__(self):
        self.rules: Dict[str, PolicyRule] = {}
        self.emergency_stop_active: bool = False
        self.emergency_stop_reason: str = ""
        self.emergency_stop_activated_by: str = ""
        self.emergency_stop_activated_at: Optional[datetime] = None

        self.audit_log: List[AuditLogEntry] = []
        self.last_hash: str = "GENESIS_HASH_0000000000000000"

        # Track execution rates for rate limiting
        self.execution_history: List[Dict[str, Any]] = []

        # Load default policy rules
        self._load_default_rules()

    def _load_default_rules(self) -> None:
        """Load standard default safety policy rules."""

        # Rule 1: Pod Restarts
        self.add_rule(PolicyRule(
            name="Restart Pod Policy",
            description="Allows pod restarts with moderate rate limit",
            action=PolicyAction.RESTART_POD,
            environment=PolicyEnvironment.PRODUCTION,
            allowed_roles=[Role.ADMIN, Role.REMEDIATOR, Role.SYSTEM_AGENT],
            max_risk_score=0.8,
            requires_approval_above_risk=0.6,
            rate_limit_max_per_hour=20,
        ))

        # Rule 2: Rollback Deployment
        self.add_rule(PolicyRule(
            name="Rollback Deployment Policy",
            description="Allows automated rollbacks with low risk score",
            action=PolicyAction.ROLLBACK_DEPLOYMENT,
            environment=PolicyEnvironment.PRODUCTION,
            allowed_roles=[Role.ADMIN, Role.REMEDIATOR, Role.SYSTEM_AGENT],
            max_risk_score=0.9,
            requires_approval_above_risk=0.5,
            rate_limit_max_per_hour=5,
        ))

        # Rule 3: Scale Replicas
        self.add_rule(PolicyRule(
            name="Scale Replicas Policy",
            description="Allows replica scaling within limits",
            action=PolicyAction.SCALE_REPLICAS,
            environment=PolicyEnvironment.PRODUCTION,
            allowed_roles=[Role.ADMIN, Role.REMEDIATOR, Role.OPERATOR, Role.SYSTEM_AGENT],
            max_risk_score=0.7,
            requires_approval_above_risk=0.5,
            rate_limit_max_per_hour=15,
        ))

        # Rule 4: Database Failover (High Risk - Requires Admin/Approval)
        self.add_rule(PolicyRule(
            name="Database Failover Policy",
            description="Database failover requires high privilege and human approval above 0.3 risk",
            action=PolicyAction.FAILOVER_DATABASE,
            environment=PolicyEnvironment.PRODUCTION,
            allowed_roles=[Role.ADMIN],
            max_risk_score=0.95,
            requires_approval_above_risk=0.3,  # Strict threshold
            rate_limit_max_per_hour=1,
        ))

        # Rule 5: Staging / Dev - Permissive
        for env in [PolicyEnvironment.DEVELOPMENT, PolicyEnvironment.STAGING, PolicyEnvironment.CANARY]:
            for act in PolicyAction:
                self.add_rule(PolicyRule(
                    name=f"Permissive {act.value} in {env.value}",
                    description=f"Permissive rules for non-prod environment {env.value}",
                    action=act,
                    environment=env,
                    allowed_roles=[Role.ADMIN, Role.REMEDIATOR, Role.OPERATOR, Role.SYSTEM_AGENT],
                    max_risk_score=1.0,
                    requires_approval_above_risk=0.9,
                    rate_limit_max_per_hour=100,
                ))

    def add_rule(self, rule: PolicyRule) -> None:
        """Add or update a policy rule."""
        self.rules[rule.id] = rule

    def remove_rule(self, rule_id: str) -> bool:
        """Remove a policy rule by ID."""
        if rule_id in self.rules:
            del self.rules[rule_id]
            return True
        return False

    def activate_emergency_stop(self, actor: str, reason: str) -> None:
        """Activate system-wide emergency stop halting all automated actions."""
        self.emergency_stop_active = True
        self.emergency_stop_reason = reason
        self.emergency_stop_activated_by = actor
        self.emergency_stop_activated_at = datetime.utcnow()

        self._log_audit(
            actor=actor,
            role="ADMIN",
            action="EMERGENCY_STOP_ACTIVATED",
            environment="ALL",
            resource_id="SYSTEM",
            decision="BLOCKED_EMERGENCY_STOP",
            reason=f"Emergency stop activated: {reason}",
            risk_score=1.0,
        )

    def deactivate_emergency_stop(self, actor: str, reason: str) -> None:
        """Deactivate emergency stop resuming normal operation."""
        self.emergency_stop_active = False
        self.emergency_stop_reason = ""

        self._log_audit(
            actor=actor,
            role="ADMIN",
            action="EMERGENCY_STOP_DEACTIVATED",
            environment="ALL",
            resource_id="SYSTEM",
            decision="ALLOW",
            reason=f"Emergency stop deactivated: {reason}",
            risk_score=0.0,
        )

    def evaluate(
        self,
        action: PolicyAction,
        environment: PolicyEnvironment,
        actor: str,
        role: Role,
        risk_score: float = 0.0,
        resource_id: str = "",
        parameters: Optional[Dict[str, Any]] = None,
        bypass_approval: bool = False,
        approved_by: Optional[str] = None,
    ) -> PolicyEvaluationResult:
        """Evaluate whether an action is allowed by policy."""

        action_str = action.value if isinstance(action, PolicyAction) else str(action)
        env_str = environment.value if isinstance(environment, PolicyEnvironment) else str(environment)

        # 1. Emergency Stop Check
        if self.emergency_stop_active:
            res = PolicyEvaluationResult(
                decision=PolicyDecisionType.BLOCKED_EMERGENCY_STOP,
                allowed=False,
                reason=f"EMERGENCY STOP ACTIVE: {self.emergency_stop_reason} (Activated by {self.emergency_stop_activated_by})",
                action=action_str,
                environment=env_str,
                actor=actor,
                risk_score=risk_score,
            )
            self._log_audit(
                actor=actor,
                role=role.value if isinstance(role, Role) else str(role),
                action=action_str,
                environment=env_str,
                resource_id=resource_id,
                decision=res.decision.value,
                reason=res.reason,
                risk_score=risk_score,
            )
            return res

        # 2. Find Matching Policy Rules
        matching_rules = [
            r for r in self.rules.values()
            if r.enabled and r.action == action and r.environment == environment
        ]

        if not matching_rules:
            # Fallback check: try string comparison or default restrictive rule
            res = PolicyEvaluationResult(
                decision=PolicyDecisionType.DENY,
                allowed=False,
                reason=f"No matching policy rule found for action '{action_str}' in environment '{env_str}'",
                action=action_str,
                environment=env_str,
                actor=actor,
                risk_score=risk_score,
            )
            self._log_audit(
                actor=actor,
                role=role.value if isinstance(role, Role) else str(role),
                action=action_str,
                environment=env_str,
                resource_id=resource_id,
                decision=res.decision.value,
                reason=res.reason,
                risk_score=risk_score,
            )
            return res

        # Select most specific rule (usually first match)
        rule = matching_rules[0]

        # 3. RBAC Check
        role_enum = Role(role) if isinstance(role, str) else role
        if role_enum not in rule.allowed_roles:
            res = PolicyEvaluationResult(
                decision=PolicyDecisionType.DENY,
                allowed=False,
                reason=f"Role '{role_enum.value}' is not authorized for action '{action_str}' (allowed: {[r.value for r in rule.allowed_roles]})",
                rule_id=rule.id,
                rule_name=rule.name,
                action=action_str,
                environment=env_str,
                actor=actor,
                risk_score=risk_score,
            )
            self._log_audit(
                actor=actor,
                role=role_enum.value,
                action=action_str,
                environment=env_str,
                resource_id=resource_id,
                decision=res.decision.value,
                reason=res.reason,
                risk_score=risk_score,
            )
            return res

        # 4. Time Window Check
        if not rule.is_time_allowed():
            res = PolicyEvaluationResult(
                decision=PolicyDecisionType.DENY,
                allowed=False,
                reason=f"Action '{action_str}' is outside allowed time window ({rule.time_window_allowed_start_hour}:00 - {rule.time_window_allowed_end_hour}:00 UTC)",
                rule_id=rule.id,
                rule_name=rule.name,
                action=action_str,
                environment=env_str,
                actor=actor,
                risk_score=risk_score,
            )
            self._log_audit(
                actor=actor,
                role=role_enum.value,
                action=action_str,
                environment=env_str,
                resource_id=resource_id,
                decision=res.decision.value,
                reason=res.reason,
                risk_score=risk_score,
            )
            return res

        # 5. Rate Limit Check
        current_hour_count = self._get_execution_count_past_hour(action_str, env_str)
        if current_hour_count >= rule.rate_limit_max_per_hour:
            res = PolicyEvaluationResult(
                decision=PolicyDecisionType.DENY,
                allowed=False,
                reason=f"Rate limit exceeded: {current_hour_count}/{rule.rate_limit_max_per_hour} executions in past hour for '{action_str}' in '{env_str}'",
                rule_id=rule.id,
                rule_name=rule.name,
                action=action_str,
                environment=env_str,
                actor=actor,
                risk_score=risk_score,
            )
            self._log_audit(
                actor=actor,
                role=role_enum.value,
                action=action_str,
                environment=env_str,
                resource_id=resource_id,
                decision=res.decision.value,
                reason=res.reason,
                risk_score=risk_score,
            )
            return res

        # 6. Max Risk Score Check
        if risk_score > rule.max_risk_score:
            res = PolicyEvaluationResult(
                decision=PolicyDecisionType.DENY,
                allowed=False,
                reason=f"Risk score {risk_score:.2f} exceeds max allowed risk threshold {rule.max_risk_score:.2f}",
                rule_id=rule.id,
                rule_name=rule.name,
                action=action_str,
                environment=env_str,
                actor=actor,
                risk_score=risk_score,
            )
            self._log_audit(
                actor=actor,
                role=role_enum.value,
                action=action_str,
                environment=env_str,
                resource_id=resource_id,
                decision=res.decision.value,
                reason=res.reason,
                risk_score=risk_score,
            )
            return res

        # 7. Human Approval Threshold Check
        requires_approval = risk_score >= rule.requires_approval_above_risk
        if requires_approval and not approved_by and not bypass_approval:
            res = PolicyEvaluationResult(
                decision=PolicyDecisionType.REQUIRE_APPROVAL,
                allowed=False,
                reason=f"Risk score {risk_score:.2f} >= threshold {rule.requires_approval_above_risk:.2f}. Human approval required.",
                rule_id=rule.id,
                rule_name=rule.name,
                action=action_str,
                environment=env_str,
                actor=actor,
                risk_score=risk_score,
                requires_human_approval=True,
                approval_threshold=rule.requires_approval_above_risk,
            )
            self._log_audit(
                actor=actor,
                role=role_enum.value,
                action=action_str,
                environment=env_str,
                resource_id=resource_id,
                decision=res.decision.value,
                reason=res.reason,
                risk_score=risk_score,
            )
            return res

        # 8. All checks passed - ALLOW
        approval_note = f" (Approved by {approved_by})" if approved_by else ""
        res = PolicyEvaluationResult(
            decision=PolicyDecisionType.ALLOW,
            allowed=True,
            reason=f"Action '{action_str}' allowed by policy '{rule.name}'{approval_note}",
            rule_id=rule.id,
            rule_name=rule.name,
            action=action_str,
            environment=env_str,
            actor=actor,
            risk_score=risk_score,
            requires_human_approval=False,
        )

        # Record execution timestamp for rate limiting
        self.execution_history.append({
            "timestamp": datetime.utcnow(),
            "action": action_str,
            "environment": env_str,
        })

        self._log_audit(
            actor=actor,
            role=role_enum.value,
            action=action_str,
            environment=env_str,
            resource_id=resource_id,
            decision=res.decision.value,
            reason=res.reason,
            risk_score=risk_score,
            approved_by=approved_by,
        )

        return res

    def _get_execution_count_past_hour(self, action: str, environment: str) -> int:
        """Count executions for action/env in past 60 minutes."""
        now = datetime.utcnow()
        one_hour_ago = now - timedelta(hours=1)

        # Prune old entries
        self.execution_history = [
            item for item in self.execution_history
            if item["timestamp"] > one_hour_ago
        ]

        return sum(
            1 for item in self.execution_history
            if item["action"] == action and item["environment"] == environment
        )

    def _log_audit(
        self,
        actor: str,
        role: str,
        action: str,
        environment: str,
        resource_id: str,
        decision: str,
        reason: str,
        risk_score: float,
        approved_by: Optional[str] = None,
        execution_result: Optional[str] = None,
    ) -> AuditLogEntry:
        """Log entry to cryptographic tamper-evident audit log."""
        entry = AuditLogEntry(
            actor=actor,
            role=role,
            action=action,
            environment=environment,
            resource_id=resource_id,
            decision=decision,
            reason=reason,
            risk_score=risk_score,
            approved_by=approved_by,
            execution_result=execution_result,
            previous_hash=self.last_hash,
        )

        self.last_hash = entry.entry_hash
        self.audit_log.append(entry)
        return entry

    def verify_audit_log_integrity(self) -> Dict[str, Any]:
        """Verify hash chain integrity across all audit log entries."""
        if not self.audit_log:
            return {"valid": True, "entries_checked": 0, "corrupted_entries": []}

        previous_hash = "GENESIS_HASH_0000000000000000"
        corrupted = []

        for i, entry in enumerate(self.audit_log):
            # Check entry hash self-consistency
            if not entry.verify_hash():
                corrupted.append({"index": i, "id": entry.id, "reason": "Hash mismatch with content"})

            # Check chain link
            if entry.previous_hash != previous_hash:
                corrupted.append({"index": i, "id": entry.id, "reason": f"Previous hash mismatch (expected {previous_hash}, got {entry.previous_hash})"})

            previous_hash = entry.entry_hash

        return {
            "valid": len(corrupted) == 0,
            "entries_checked": len(self.audit_log),
            "corrupted_entries": corrupted,
            "latest_hash": self.last_hash,
        }

    def get_audit_trail(
        self,
        actor: Optional[str] = None,
        environment: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Retrieve filtered audit log entries."""
        filtered = self.audit_log

        if actor:
            filtered = [e for e in filtered if e.actor == actor]
        if environment:
            filtered = [e for e in filtered if e.environment == environment]
        if action:
            filtered = [e for e in filtered if e.action == action]

        # Return latest entries up to limit
        return [
            {
                "id": e.id,
                "timestamp": e.timestamp.isoformat(),
                "actor": e.actor,
                "role": e.role,
                "action": e.action,
                "environment": e.environment,
                "resource_id": e.resource_id,
                "decision": e.decision,
                "reason": e.reason,
                "risk_score": e.risk_score,
                "approved_by": e.approved_by,
                "execution_result": e.execution_result,
                "entry_hash": e.entry_hash,
            }
            for e in filtered[-limit:]
        ]