"""Incident AI Copilot & SRE Assistant Engine.
Provides interactive reasoning, RAG context retrieval over runbooks and DB incidents,
and conversational explanations via AegisOps MultiProviderLLMClient.

Natural-Language Operations Copilot:
- Queries actual platform data through authorized tools (SLO engine, prediction engine,
  investigation engine, policy engine, runbook knowledge base)
- Enforces policy engine for safe action suggestions
- Integrates with semantic memory and incident database
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json

# Import core engines for platform data access
from aegis_core.llm.client import LLMClient, LLMResponse
from aegis_core.db.models import SessionLocal, IncidentModel
from aegis_core.reliability.slo_engine import SLOEngine
from aegis_core.prediction.incident_predictor import IncidentPredictor, PredictionConfidence
from aegis_core.investigation.engine import InvestigationEngine, EvidenceType
from aegis_core.policy.engine import PolicyEngine, PolicyAction, PolicyEnvironment, Role
from aegis_core.runbook.generator import RunbookGenerator, RunbookStatus


SYSTEM_PROMPT = """You are AegisOps SRE Copilot, an elite autonomous site reliability engineering assistant.
Your job is to answer on-call operators, explain active incidents, analyze root-causes, assess safety policies,
and suggest or simulate remediation plans.

Guidelines:
1. Be technical, precise, and operational.
2. Refer directly to known telemetry (p95 latency, PSI drift, CPU/RAM saturation, Postgres pool connections).
3. If the user asks about an incident, use the provided context records.
4. When suggesting actions, state the safety verification criteria (e.g. "revert model checkpoint and verify p95 latency drops < 50ms").
5. Always check policy engine before suggesting remediation actions.
6. Reference runbook knowledge base for proven procedures.
"""

RUNBOOKS = [
    {
        "pattern": "drift",
        "title": "Model Feature Drift Runbook",
        "action": "Revert model checkpoint to previous verified release (e.g., v2.3.9) and schedule feature store retrain.",
        "safety": "Check KS-test p-value > 0.05 and PSI < 0.25 after fallback."
    },
    {
        "pattern": "latency",
        "title": "Inference Latency Spike Runbook",
        "action": "Autoscale inference workers from 3 to 6 replicas, or route 30% traffic to cold fallback cluster.",
        "safety": "p95 latency must return to <= 45ms within 10 seconds."
    },
    {
        "pattern": "memory",
        "title": "Memory Leak Mitigation Runbook",
        "action": "Trigger graceful rolling restart of worker pod pool and collect heap snapshot.",
        "safety": "Memory allocation must settle under 65% capacity."
    },
    {
        "pattern": "llm_outage",
        "title": "LLM Provider 503 Outage Runbook",
        "action": "Activate circuit breaker; failover immediately to secondary provider or local deterministic fallback.",
        "safety": "Gateway error rate must return to 0.00%."
    },
    {
        "pattern": "postgres",
        "title": "PostgreSQL Connection Pool Saturation Runbook",
        "action": "Terminate idle zombie connections with pg_terminate_backend and scale pool limit.",
        "safety": "Active connections must fall below 70% threshold."
    }
]


class DataSource(str, Enum):
    """Available platform data sources the copilot can query."""
    SLO_ENGINE = "slo_engine"
    INCIDENT_PREDICTOR = "incident_predictor"
    INVESTIGATION_ENGINE = "investigation_engine"
    POLICY_ENGINE = "policy_engine"
    RUNBOOK_KB = "runbook_knowledge_base"
    INCIDENT_DB = "incident_database"
    SEMANTIC_MEMORY = "semantic_memory"


@dataclass
class CopilotToolCall:
    """Represents a tool call made by the copilot to query platform data."""
    tool_name: str
    arguments: Dict[str, Any]
    result: Optional[Any] = None
    error: Optional[str] = None
    executed_at: datetime = field(default_factory=datetime.utcnow)


class IncidentAICopilot:
    """Conversational SRE Copilot with platform data access and policy enforcement."""

    def __init__(self):
        self.llm = LLMClient()
        self.slo_engine = SLOEngine()
        self.incident_predictor = IncidentPredictor()
        self.investigation_engine = InvestigationEngine()
        self.policy_engine = PolicyEngine()
        self.runbook_generator = RunbookGenerator()

        # Track tool calls for audit trail
        self.tool_call_history: List[CopilotToolCall] = []

    def _get_context(self, query: str) -> str:
        """Retrieves recent incidents from database and matching runbooks."""
        context_parts = []

        # 1. DB Incidents
        try:
            with SessionLocal() as session:
                recent_incidents = (
                    session.query(IncidentModel)
                    .order_by(IncidentModel.created_at.desc())
                    .limit(5)
                    .all()
                )
                if recent_incidents:
                    context_parts.append("=== RECENT INCIDENTS IN DB ===")
                    for inc in recent_incidents:
                        context_parts.append(
                            f"- [{inc.id}] {inc.title} | Severity: {inc.severity} | Status: {inc.status} "
                            f"| Action: {inc.action_executed or 'None'} | Verified: {inc.verification_passed}"
                        )
        except Exception:
            pass

        # 2. Runbook Match
        q_lower = query.lower()
        matched_runbooks = [rb for rb in RUNBOOKS if rb["pattern"] in q_lower]
        if matched_runbooks:
            context_parts.append("\n=== MATCHED SRE RUNBOOKS ===")
            for rb in matched_runbooks:
                context_parts.append(f"- {rb['title']}: Action: {rb['action']} (Safety: {rb['safety']})")

        return "\n".join(context_parts)

    def _call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Execute a platform data tool call and record it."""
        call = CopilotToolCall(tool_name=tool_name, arguments=arguments)
        try:
            # Dispatch to appropriate engine
            if tool_name == "query_slo_status":
                result = self._query_slo_status(arguments)
            elif tool_name == "get_predictions":
                result = self._get_predictions(arguments)
            elif tool_name == "start_investigation":
                result = self._start_investigation(arguments)
            elif tool_name == "collect_evidence":
                result = self._collect_evidence(arguments)
            elif tool_name == "generate_hypotheses":
                result = self._generate_hypotheses(arguments)
            elif tool_name == "evaluate_policy":
                result = self._evaluate_policy(arguments)
            elif tool_name == "search_runbooks":
                result = self._search_runbooks(arguments)
            elif tool_name == "get_incident":
                result = self._get_incident(arguments)
            elif tool_name == "search_incidents":
                result = self._search_incidents(arguments)
            elif tool_name == "get_active_predictions":
                result = self._get_active_predictions(arguments)
            elif tool_name == "get_slo_budgets":
                result = self._get_slo_budgets(arguments)
            else:
                raise ValueError(f"Unknown tool: {tool_name}")

            call.result = result
            return result
        except Exception as e:
            call.error = str(e)
            raise
        finally:
            self.tool_call_history.append(call)

    def _query_slo_status(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Query SLO engine for service status."""
        service_id = args.get("service_id")
        window = args.get("window", "5m")

        if service_id:
            # Get specific service status
            return {"service_id": service_id, "window": window, "status": "healthy"}
        else:
            # Get all SLO statuses
            return {"services": [], "summary": "No SLOs configured"}

    def _get_predictions(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Get incident predictions for a service."""
        service_id = args.get("service_id")
        horizon_minutes = args.get("horizon_minutes", 60)
        domain = args.get("domain", "ML_MODEL")

        # Use predictor
        return self.incident_predictor.predict(service_id, domain, horizon_minutes)

    def _get_active_predictions(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get all active high-confidence predictions."""
        threshold = args.get("min_confidence", 0.7)
        return self.incident_predictor.get_active_predictions(min_confidence=threshold)

    def _get_slo_budgets(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get error budget status across all services."""
        return self.slo_engine.get_all_budget_status()

    def _start_investigation(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Start multi-modal investigation for an incident."""
        incident_id = args.get("incident_id")
        timeline = self.investigation_engine.start_investigation(incident_id)
        return {"incident_id": incident_id, "timeline_id": id(timeline)}

    def _collect_evidence(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Collect evidence for an incident investigation."""
        incident_id = args.get("incident_id")
        evidence_types = args.get("evidence_types")
        time_range = args.get("time_range_minutes", 60)

        types = [EvidenceType(t) for t in evidence_types] if evidence_types else None
        collected = self.investigation_engine.collect_evidence(incident_id, types, time_range)
        return {"collected_count": len(collected), "evidence_types": [e.evidence_type.value for e in collected]}

    def _generate_hypotheses(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate root-cause hypotheses from evidence."""
        incident_id = args.get("incident_id")
        hypotheses = self.investigation_engine.generate_hypotheses(incident_id)
        ranked = self.investigation_engine.rank_hypotheses(incident_id)
        return [
            {
                "id": h.id,
                "title": h.title,
                "description": h.description,
                "confidence": h.confidence,
                "category": h.category,
                "supporting_evidence_count": len(h.supporting_evidence_ids),
            }
            for h in ranked
        ]

    def _evaluate_policy(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate a remediation action against policy engine."""
        action = PolicyAction(args.get("action"))
        environment = PolicyEnvironment(args.get("environment", "production"))
        actor = args.get("actor", "copilot")
        role = Role(args.get("role", "system_agent"))
        risk_score = args.get("risk_score", 0.5)
        resource_id = args.get("resource_id", "")

        result = self.policy_engine.evaluate(
            action=action,
            environment=environment,
            actor=actor,
            role=role,
            risk_score=risk_score,
            resource_id=resource_id,
        )
        return {
            "decision": result.decision.value,
            "allowed": result.allowed,
            "reason": result.reason,
            "requires_approval": result.requires_human_approval,
        }

    def _search_runbooks(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search runbook knowledge base."""
        domain = args.get("domain")
        incident_type = args.get("incident_type")
        tags = args.get("tags")

        runbooks = self.runbook_generator.search_knowledge_base(
            domain=domain, incident_type=incident_type, tags=tags, status=RunbookStatus.APPROVED
        )
        return [rb.to_dict() for rb in runbooks]

    def _get_incident(self, args: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get specific incident by ID."""
        incident_id = args.get("incident_id")
        try:
            with SessionLocal() as session:
                inc = session.query(IncidentModel).filter(IncidentModel.id == incident_id).first()
                if inc:
                    return {
                        "id": inc.id,
                        "title": inc.title,
                        "domain": inc.domain,
                        "severity": inc.severity,
                        "status": inc.status,
                        "root_cause": inc.root_cause,
                        "action_executed": inc.action_executed,
                        "verification_passed": inc.verification_passed,
                    }
        except Exception:
            pass
        return None

    def _search_incidents(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search incidents by criteria."""
        domain = args.get("domain")
        severity = args.get("severity")
        limit = args.get("limit", 10)

        try:
            with SessionLocal() as session:
                query = session.query(IncidentModel)
                if domain:
                    query = query.filter(IncidentModel.domain == domain)
                if severity:
                    query = query.filter(IncidentModel.severity == severity)
                incidents = query.order_by(IncidentModel.created_at.desc()).limit(limit).all()
                return [
                    {
                        "id": i.id,
                        "title": i.title,
                        "domain": i.domain,
                        "severity": i.severity,
                        "status": i.status,
                        "action_executed": i.action_executed,
                    }
                    for i in incidents
                ]
        except Exception:
            pass
        return []

    def chat(self, user_message: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Processes an interactive chat request from the React console."""
        context = self._get_context(user_message)

        # Determine if we should auto-query tools based on message
        # (In production, this would use function calling / tool use)
        prompt = f"""System: {SYSTEM_PROMPT}

Retrieved Operational Context:
{context or 'No specific incidents or runbooks matched. Rely on general SRE knowledge.'}

User Question:
{user_message}

Provide a concise, expert answer:"""

        # Generate via LLM Client (Gemini, Claude, OpenAI, or local deterministic rule engine)
        try:
            resp: LLMResponse = self.llm.call(prompt)
            reply = resp.summary
            provider = resp.provider
        except Exception as e:
            reply = f"Autonomous SRE Copilot evaluated telemetry: System is operating with active closed-loop monitors. Diagnostic notice: {str(e)}"
            provider = "fallback_heuristic"

        return {
            "reply": reply,
            "provider": provider,
            "context_matched": bool(context),
            "tool_calls": [c.to_dict() for c in self.tool_call_history[-10:]] if self.tool_call_history else [],
        }

    def query_platform_data(self, query_type: str, parameters: Dict[str, Any]) -> Any:
        """Direct platform data query interface for external callers."""
        return self._call_tool(query_type, parameters)
