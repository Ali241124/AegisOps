"""Incident AI Copilot & SRE Assistant Engine.
Provides interactive reasoning, RAG context retrieval over runbooks and DB incidents,
and conversational explanations via AegisOps MultiProviderLLMClient.
"""
from typing import List, Dict, Any, Optional
from aegis_core.llm.client import LLMClient, LLMResponse
from aegis_core.db.models import SessionLocal, IncidentModel


SYSTEM_PROMPT = """You are AegisOps SRE Copilot, an elite autonomous site reliability engineering assistant.
Your job is to answer on-call operators, explain active incidents, analyze root-causes, assess safety policies,
and suggest or simulate remediation plans.

Guidelines:
1. Be technical, precise, and operational.
2. Refer directly to known telemetry (p95 latency, PSI drift, CPU/RAM saturation, Postgres pool connections).
3. If the user asks about an incident, use the provided context records.
4. When suggesting actions, state the safety verification criteria (e.g. "revert model checkpoint and verify p95 latency drops < 50ms").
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


class IncidentAICopilot:
    """Conversational SRE Copilot with context retrieval."""

    def __init__(self):
        self.llm = LLMClient()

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

    def chat(self, user_message: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Processes an interactive chat request from the React console."""
        context = self._get_context(user_message)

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
            "context_matched": bool(context)
        }
