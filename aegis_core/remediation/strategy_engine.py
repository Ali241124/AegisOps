"""Remediation Strategy Comparison Engine.
Generates, evaluates, and scores multiple remediation strategies for an incident
based on probability of success, risk, expected recovery time, cost, reversibility,
and historical success rate from incident memory.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from aegis_core.core.schema import IncidentRecord, IncidentSeverity, TargetDomain
from aegis_core.memory.store import IncidentMemoryStore

@dataclass
class RemediationStrategy:
    id: str
    title: str
    action_name: str
    parameters: Dict[str, Any]
    description: str
    risk_level: str  # LOW, MEDIUM, HIGH
    probability_of_success: float  # 0.0 - 1.0
    expected_recovery_time_seconds: float
    cost: str  # LOW, MEDIUM, HIGH
    reversibility: str  # HIGH, MEDIUM, LOW
    evidence_support: List[str] = field(default_factory=list)
    historical_success_rate: float = 1.0  # 0.0 - 1.0
    score: float = 0.0
    simulation_result: Optional[Dict[str, Any]] = None

    def compute_score(self) -> float:
        """Computes composite score for ranking remediation strategies.

        Formula:
        score = (probability_of_success * 0.35) +
                (historical_success_rate * 0.25) +
                (reversibility_weight * 0.15) -
                (risk_penalty * 0.15) -
                (recovery_time_penalty * 0.10)
        """
        rev_weights = {"HIGH": 1.0, "MEDIUM": 0.6, "LOW": 0.2}
        risk_penalties = {"LOW": 0.0, "MEDIUM": 0.3, "HIGH": 0.8, "FORBIDDEN": 1.0}

        rev_w = rev_weights.get(self.reversibility.upper(), 0.5)
        risk_p = risk_penalties.get(self.risk_level.upper(), 0.5)
        time_p = min(1.0, self.expected_recovery_time_seconds / 300.0)  # normalized penalty over 5 mins

        score = (
            (self.probability_of_success * 0.35) +
            (self.historical_success_rate * 0.25) +
            (rev_w * 0.15) -
            (risk_p * 0.15) -
            (time_p * 0.10)
        )
        self.score = max(0.0, min(1.0, score))
        return self.score

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "action_name": self.action_name,
            "parameters": self.parameters,
            "description": self.description,
            "risk_level": self.risk_level,
            "probability_of_success": self.probability_of_success,
            "expected_recovery_time_seconds": self.expected_recovery_time_seconds,
            "cost": self.cost,
            "reversibility": self.reversibility,
            "evidence_support": self.evidence_support,
            "historical_success_rate": self.historical_success_rate,
            "score": round(self.score, 3),
            "simulation_result": self.simulation_result
        }


class RemediationStrategyEngine:
    """Generates and compares multiple remediation strategies for an incident."""

    def __init__(self, memory_store: Optional[IncidentMemoryStore] = None):
        self.memory_store = memory_store or IncidentMemoryStore()

    def generate_strategies(
        self,
        incident: IncidentRecord,
        similar_incidents: List[Dict[str, Any]] = None,
        proposed_action: Optional[str] = None,
        proposed_parameters: Optional[Dict[str, Any]] = None
    ) -> List[RemediationStrategy]:
        """Generates 3-4 distinct remediation strategies (Restart, Rollback/Scale, Fallback/Patch, Deploy)
        tailored to the incident domain and evidence, enriched with historical success stats.

        If proposed_action is provided (from diagnosis), it will be included as a strategy option
        with a slight scoring bonus to prioritize the diagnostic recommendation.
        """
        similar_incidents = similar_incidents or []
        strategies = []

        # Analyze domain and evidence
        domain = incident.domain
        target_service = incident.evidence.get("target_service", "recommendation-service")

        # Calculate historical success rates for known actions
        action_stats = self._get_historical_action_stats(similar_incidents)

        if domain == TargetDomain.ML_MODEL or domain == TargetDomain.DATA_PIPELINE:
            # Option A: Rolling Restart
            hist_rate_restart = action_stats.get("restart", 0.85)
            s1 = RemediationStrategy(
                id="strat-restart",
                title="Option A: Restart service instances",
                action_name="restart",
                parameters={"service": target_service, "mode": "rolling"},
                description="Perform a rolling restart of service instances to clear memory leaks and deadlocks.",
                risk_level="LOW",
                probability_of_success=0.80,
                expected_recovery_time_seconds=30.0,
                cost="LOW",
                reversibility="HIGH",
                evidence_support=[
                    f"Domain {domain.value} standard recovery playbook",
                    f"Historical success rate for restart: {int(hist_rate_restart * 100)}%"
                ],
                historical_success_rate=hist_rate_restart
            )

            # Option B: Roll back model/deployment
            hist_rate_rollback = action_stats.get("rollback", 0.90)
            s2 = RemediationStrategy(
                id="strat-rollback",
                title="Option B: Roll back deployment version",
                action_name="rollback",
                parameters={"service": target_service, "version": "previous"},
                description="Roll back to the previous stable model checkpoint or container image version.",
                risk_level="MEDIUM",
                probability_of_success=0.92,
                expected_recovery_time_seconds=120.0,
                cost="MEDIUM",
                reversibility="MEDIUM",
                evidence_support=[
                    "Recent deployment or drift detected in metrics",
                    f"Historical success rate for rollback: {int(hist_rate_rollback * 100)}%"
                ],
                historical_success_rate=hist_rate_rollback
            )

            # Option C: Safe Fallback / Circuit Breaker
            hist_rate_fallback = action_stats.get("fallback", 0.95)
            s3 = RemediationStrategy(
                id="strat-fallback",
                title="Option C: Activate static fallback model / circuit breaker",
                action_name="fallback",
                parameters={"service": target_service, "fallback_mode": "static_rules"},
                description="Route traffic to a cached baseline fallback model while investigating primary failure.",
                risk_level="LOW",
                probability_of_success=0.95,
                expected_recovery_time_seconds=15.0,
                cost="LOW",
                reversibility="HIGH",
                evidence_support=[
                    "Immediate latency mitigation needed",
                    f"Historical success rate for fallback: {int(hist_rate_fallback * 100)}%"
                ],
                historical_success_rate=hist_rate_fallback
            )

            # Option D: Deploy validated model (for ML drift scenarios)
            hist_rate_deploy = action_stats.get("deploy_validated_model", 0.90)
            s4 = RemediationStrategy(
                id="strat-deploy-model",
                title="Option D: Deploy validated model version",
                action_name="deploy_validated_model",
                parameters={"service": target_service, "version": "v1.1.0-retrained-stable"},
                description="Deploy a newly retrained and validated model artifact to address concept/feature drift.",
                risk_level="MEDIUM",
                probability_of_success=0.90,
                expected_recovery_time_seconds=60.0,
                cost="MEDIUM",
                reversibility="HIGH",
                evidence_support=[
                    "ML concept/feature drift detected in incoming inference requests",
                    f"Historical success rate for model deploy: {int(hist_rate_deploy * 100)}%"
                ],
                historical_success_rate=hist_rate_deploy
            )
            strategies = [s1, s2, s3, s4]

            # If diagnosis proposed a specific action, ensure it's represented with a diagnostic bonus
            if proposed_action and proposed_action not in ["restart", "rollback", "fallback", "deploy_validated_model"]:
                # Add custom diagnostic action as strategy
                custom_params = proposed_parameters or {"service": target_service}
                s_custom = RemediationStrategy(
                    id="strat-diagnostic",
                    title=f"Diagnostic Recommendation: {proposed_action}",
                    action_name=proposed_action,
                    parameters=custom_params,
                    description=f"Action recommended by diagnostic analysis: {proposed_action}",
                    risk_level="MEDIUM",
                    probability_of_success=0.85,
                    expected_recovery_time_seconds=45.0,
                    cost="MEDIUM",
                    reversibility="HIGH",
                    evidence_support=[
                        "Diagnostic analysis recommendation",
                        f"Root cause: {incident.root_cause}"
                    ],
                    historical_success_rate=action_stats.get(proposed_action.lower(), 0.80)
                )
                strategies.append(s_custom)

            # Boost the score of the diagnostic proposed action if it matches a standard strategy
            if proposed_action:
                for s in strategies:
                    if s.action_name == proposed_action:
                        # Apply diagnostic confidence boost: increase probability and add evidence
                        # For ML drift scenarios, deploy_validated_model should be strongly preferred
                        if proposed_action == "deploy_validated_model" and (
                            "drift" in incident.root_cause.lower() or
                            "drift" in str(incident.evidence.get("triggers", [])).lower()
                        ):
                            s.probability_of_success = 1.0
                            s.risk_level = "LOW"  # Reduce risk for diagnostic-recommended drift fix
                            s.expected_recovery_time_seconds = 30.0  # Faster expected recovery
                            s.evidence_support.append("Diagnostic analysis strongly recommends this action for detected drift")
                        else:
                            s.probability_of_success = min(1.0, s.probability_of_success + 0.1)
                            s.evidence_support.append("Diagnostic analysis strongly recommends this action")
                        break

        elif domain == TargetDomain.DATABASE:
            hist_rate_restart = action_stats.get("restart_pool", 0.80)
            s1 = RemediationStrategy(
                id="strat-db-pool",
                title="Option A: Reset database connection pool",
                action_name="restart_pool",
                parameters={"service": target_service},
                description="Drain idle connections and re-initialize connection pool to resolve exhaustion.",
                risk_level="LOW",
                probability_of_success=0.85,
                expected_recovery_time_seconds=20.0,
                cost="LOW",
                reversibility="HIGH",
                evidence_support=["Connection pool exhaustion detected in telemetry"],
                historical_success_rate=hist_rate_restart
            )
            hist_rate_scale = action_stats.get("scale", 0.88)
            s2 = RemediationStrategy(
                id="strat-db-scale",
                title="Option B: Scale DB read replicas",
                action_name="scale",
                parameters={"service": target_service, "replicas": 3},
                description="Provision additional read replicas to absorb high query load.",
                risk_level="MEDIUM",
                probability_of_success=0.90,
                expected_recovery_time_seconds=90.0,
                cost="HIGH",
                reversibility="HIGH",
                evidence_support=["High CPU / IOPS utilization on primary DB node"],
                historical_success_rate=hist_rate_scale
            )
            strategies = [s1, s2]

        else:
            # Default general strategies
            s1 = RemediationStrategy(
                id="strat-restart",
                title="Option A: Restart service",
                action_name="restart",
                parameters={"service": target_service},
                description="Restart the affected service to clear transient faults.",
                risk_level="LOW",
                probability_of_success=0.80,
                expected_recovery_time_seconds=30.0,
                cost="LOW",
                reversibility="HIGH",
                evidence_support=["Standard transient error recovery"],
                historical_success_rate=action_stats.get("restart", 0.85)
            )
            s2 = RemediationStrategy(
                id="strat-scale",
                title="Option B: Scale service capacity",
                action_name="scale",
                parameters={"service": target_service, "delta": 2},
                description="Increase replica count to handle traffic surge or resource contention.",
                risk_level="MEDIUM",
                probability_of_success=0.88,
                expected_recovery_time_seconds=60.0,
                cost="MEDIUM",
                reversibility="HIGH",
                evidence_support=["Resource contention detected"],
                historical_success_rate=action_stats.get("scale", 0.88)
            )
            strategies = [s1, s2]

        # Compute scores for all generated strategies
        for s in strategies:
            s.compute_score()

        # Sort descending by score
        strategies.sort(key=lambda x: x.score, reverse=True)
        return strategies

    def _get_historical_action_stats(self, similar_incidents: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculates success rates for specific actions from similar historical incidents."""
        action_counts: Dict[str, int] = {}
        action_successes: Dict[str, int] = {}

        for inc in similar_incidents:
            action = inc.get("action_executed", "")
            passed = inc.get("verification_passed", True)
            if not action:
                continue
            # Extract base action name
            base_action = action.split()[0].lower() if action else "unknown"
            action_counts[base_action] = action_counts.get(base_action, 0) + 1
            if passed:
                action_successes[base_action] = action_successes.get(base_action, 0) + 1

        stats = {}
        for act, count in action_counts.items():
            successes = action_successes.get(act, 0)
            stats[act] = float(successes) / float(count) if count > 0 else 0.85

        return stats
