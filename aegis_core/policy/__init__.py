"""Policy-as-Code Safety Engine Package.

Provides deterministic safety evaluation, RBAC, environment checks,
approval thresholds, emergency stop, and tamper-evident audit logging.
"""
from .engine import (
    PolicyEngine,
    PolicyRule,
    PolicyEnvironment,
    PolicyAction,
    Role,
    PolicyDecisionType,
    PolicyEvaluationResult,
    AuditLogEntry,
)

__all__ = [
    "PolicyEngine",
    "PolicyRule",
    "PolicyEnvironment",
    "PolicyAction",
    "Role",
    "PolicyDecisionType",
    "PolicyEvaluationResult",
    "AuditLogEntry",
]