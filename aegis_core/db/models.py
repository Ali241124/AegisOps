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

class ServiceMetricsBaseline(Base):
    __tablename__ = "service_metrics_baselines"

    service_id = Column(String(64), primary_key=True, index=True)
    metric_type = Column(String(32), primary_key=True, index=True)
    baseline_value = Column(Float, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @classmethod
    def get_baseline(cls, service_id: str, metric_type: str) -> float:
        """Get baseline value from DB, return sensible defaults if not found."""
        from sqlalchemy.orm import Session
        session = SessionLocal()
        try:
            result = session.query(cls).filter_by(
                service_id=service_id,
                metric_type=metric_type
            ).first()
            if result:
                return result.baseline_value
            # Sensible defaults based on service type
            defaults = {
                ('model-recommendation-v2', 'drift'): 0.35,
                ('model-recommendation-v2', 'error_rate'): 0.05,
                ('llm-chatbot-gateway', 'error_rate'): 0.05,
                ('aegisops-control-plane', 'error_rate'): 0.02,
            }
            return defaults.get((service_id, metric_type), 0.05)
        finally:
            session.close()

    @classmethod
    def update_baseline(cls, service_id: str, metric_type: str, value: float):
        """Update or create baseline entry."""
        from sqlalchemy.orm import Session
        session = SessionLocal()
        try:
            result = session.query(cls).filter_by(
                service_id=service_id,
                metric_type=metric_type
            ).first()
            if result:
                result.baseline_value = value
            else:
                result = cls(service_id=service_id, metric_type=metric_type, baseline_value=value)
                session.add(result)
            session.commit()
        finally:
            session.close()


def init_db():
    Base.metadata.create_all(bind=engine)
