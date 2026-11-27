"""AegisOps Core Types and Incident Schemas."""
from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

class IncidentSeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class IncidentStatus(str, Enum):
    DETECTED = "DETECTED"
    INVESTIGATING = "INVESTIGATING"
    ROOT_CAUSE_IDENTIFIED = "ROOT_CAUSE_IDENTIFIED"
    REMEDIATION_PLANNED = "REMEDIATION_PLANNED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    REMEDIATING = "REMEDIATING"
    VERIFYING = "VERIFYING"
    RESOLVED = "RESOLVED"
    ROLLBACK = "ROLLBACK"
    ESCALATED = "ESCALATED"

class TargetDomain(str, Enum):
    INFRASTRUCTURE = "INFRASTRUCTURE"
    API = "API"
    ML_MODEL = "ML_MODEL"
    LLMOPS = "LLMOPS"
    DATABASE = "DATABASE"
    DATA_PIPELINE = "DATA_PIPELINE"

class RemediationRiskLevel(str, Enum):
    LOW = "LOW"         # Safe to execute autonomously
    MEDIUM = "MEDIUM"   # Safe if policy permits & rollback exists
    HIGH = "HIGH"       # Requires human approval
    FORBIDDEN = "FORBIDDEN" # Strictly disallowed (e.g. destructive data drops)

class IncidentRecord(BaseModel):
    id: str = Field(default_factory=lambda: f"INC-{uuid.uuid4().hex[:6].upper()}")
    title: str
    description: str
    domain: TargetDomain
    severity: IncidentSeverity
    status: IncidentStatus = IncidentStatus.DETECTED
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    evidence: Dict[str, Any] = Field(default_factory=dict)
    root_cause: Optional[str] = None
    remediation_plan: Optional[Dict[str, Any]] = None
    action_executed: Optional[str] = None
    verification_passed: Optional[bool] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)
