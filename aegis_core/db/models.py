"""Database models and persistence layer for AegisOps using SQLAlchemy.
Supports SQLite out of the box and seamlessly switches to PostgreSQL in production.
"""
from datetime import datetime
import json
from sqlalchemy import create_engine, Column, String, Float, Boolean, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from aegis_core.core.config import settings

Base = declarative_base()

class IncidentModel(Base):
    __tablename__ = "incidents"

    id = Column(String(64), primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    domain = Column(String(64), nullable=False, index=True)
    severity = Column(String(32), nullable=False, index=True)
    status = Column(String(32), nullable=False, index=True)
    detected_at = Column(DateTime, default=datetime.utcnow)
    evidence_json = Column(Text, default="{}")
    root_cause = Column(Text, nullable=True)
    remediation_plan_json = Column(Text, nullable=True)
    action_executed = Column(String(128), nullable=True)
    verification_passed = Column(Boolean, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "domain": self.domain,
            "severity": self.severity,
            "status": self.status,
            "detected_at": self.detected_at.isoformat() if self.detected_at else None,
            "evidence": json.loads(self.evidence_json or "{}"),
            "root_cause": self.root_cause,
            "remediation_plan": json.loads(self.remediation_plan_json or "{}") if self.remediation_plan_json else None,
            "action_executed": self.action_executed,
            "verification_passed": self.verification_passed,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

class AuditEventModel(Base):
    __tablename__ = "audit_events"

    id = Column(String(64), primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    event_type = Column(String(64), nullable=False, index=True)
    actor = Column(String(128), nullable=False)
    action = Column(String(128), nullable=False)
    status = Column(String(32), nullable=False)
    incident_id = Column(String(64), default="N/A", index=True)
    details_json = Column(Text, default="{}")

    def to_dict(self):
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "event_type": self.event_type,
            "actor": self.actor,
            "action": self.action,
            "status": self.status,
            "incident_id": self.incident_id,
            "details": json.loads(self.details_json or "{}")
        }

# Database engine & session initialization
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
