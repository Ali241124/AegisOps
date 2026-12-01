"""SLO/Error-Budget Intelligence Engine.
Tracks service reliability against SLO targets, calculates error-budget consumption rates,
identifies services at risk of SLO breach, prioritizes incidents by customer impact,
and recommends preventive actions before SLO violations occur.
"""
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import math
from collections import defaultdict


class SLOType(Enum):
    AVAILABILITY = "availability"
    LATENCY = "latency"
    ERROR_RATE = "error_rate"
    THROUGHPUT = "throughput"
    CUSTOM = "custom"


class SLOSeverity(Enum):
    HEALTHY = "healthy"           # Error budget > 50%
    AT_RISK = "at_risk"           # Error budget 20-50%
    CRITICAL = "critical"         # Error budget 5-20%
    BREACHED = "breached"         # Error budget < 5%


@dataclass
class SLOTarget:
    """Defines a Service Level Objective target."""
    service_id: str
    slo_type: SLOType
    target_value: float           # e.g., 99.9 for availability, 200 for latency (ms)
    window_seconds: int = 2592000  # 30-day rolling window
    threshold_comparison: str = "gte"  # gte: value >= target, lte: value <= target
    description: str = ""

    def is_met(self, actual_value: float) -> bool:
        """Check if the actual value meets the SLO target."""
        if self.threshold_comparison == "gte":
            return actual_value >= self.target_value
        elif self.threshold_comparison == "lte":
            return actual_value <= self.target_value
        return True


@dataclass
class ErrorBudget:
    """Represents the error budget for an SLO."""
    service_id: str
    slo_type: SLOType
    total_budget: float           # Total error budget (1 - target) * window
    consumed_budget: float        # Currently consumed
    remaining_budget: float       # Remaining budget
    burn_rate: float              # Current burn rate (budget consumed per hour)
    projected_exhaustion_hours: Optional[float] = None
    severity: SLOSeverity = SLOSeverity.HEALTHY
    last_updated: datetime = field(default_factory=datetime.utcnow)

    @property
    def budget_percentage(self) -> float:
        """Percentage of error budget remaining."""
        if self.total_budget <= 0:
            return 100.0
        return max(0.0, min(100.0, (self.remaining_budget / self.total_budget) * 100))

    @property
    def is_exhausted(self) -> bool:
        return self.remaining_budget <= 0


@dataclass
class SLOIncidentImpact:
    """Impact assessment of an incident on SLO/error budget."""
    service_id: str
    slo_type: SLOType
    estimated_budget_consumption: float
    estimated_burn_rate_increase: float
    time_to_breach_hours: Optional[float]
    customer_impact_score: float  # 0-100 scale
    recommended_action: str
    priority: str  # P0, P1, P2, P3


class SLOEngine:
    """SLO/Error-Budget Intelligence Engine.

    Features:
    - Tracks multiple SLO types per service
    - Calculates error budget consumption with burn rate analysis
    - Projects time-to-breach based on current trends
    - Prioritizes incidents by customer impact and SLO risk
    - Recommends preventive actions before SLO violation
    """

    def __init__(self):
        self.slo_targets: Dict[str, List[SLOTarget]] = defaultdict(list)
        self.error_budgets: Dict[str, Dict[SLOType, ErrorBudget]] = defaultdict(dict)
        self.incident_history: List[Dict[str, Any]] = []
        self.metrics_history: Dict[str, List[Tuple[datetime, Dict[str, float]]]] = defaultdict(list)

        # Default SLO targets for common services
        self._initialize_default_targets()

    def _initialize_default_targets(self):
        """Initialize default SLO targets for common service types."""
        # Recommendation service SLOs
        self.add_slo_target(SLOTarget(
            service_id="recommendation-service",
            slo_type=SLOType.AVAILABILITY,
            target_value=99.9,
            window_seconds=2592000,  # 30 days
            threshold_comparison="gte",
            description="Recommendation service availability target"
        ))
        self.add_slo_target(SLOTarget(
            service_id="recommendation-service",
            slo_type=SLOType.LATENCY,
            target_value=200.0,  # ms p99
            window_seconds=2592000,
            threshold_comparison="lte",
            description="Recommendation service p99 latency target"
        ))
        self.add_slo_target(SLOTarget(
            service_id="recommendation-service",
            slo_type=SLOType.ERROR_RATE,
            target_value=0.1,  # 0.1%
            window_seconds=2592000,
            threshold_comparison="lte",
            description="Recommendation service error rate target"
        ))

        # Inference service SLOs
        self.add_slo_target(SLOTarget(
            service_id="inference-service",
            slo_type=SLOType.AVAILABILITY,
            target_value=99.95,
            window_seconds=2592000,
            threshold_comparison="gte",
            description="ML inference service availability target"
        ))
        self.add_slo_target(SLOTarget(
            service_id="inference-service",
            slo_type=SLOType.LATENCY,
            target_value=500.0,  # ms p99
            window_seconds=2592000,
            threshold_comparison="lte",
            description="ML inference service p99 latency target"
        ))

        # Chatbot service SLOs
        self.add_slo_target(SLOTarget(
            service_id="chatbot-service",
            slo_type=SLOType.AVAILABILITY,
            target_value=99.9,
            window_seconds=2592000,
            threshold_comparison="gte",
            description="Chatbot service availability target"
        ))
        self.add_slo_target(SLOTarget(
            service_id="chatbot-service",
            slo_type=SLOType.LATENCY,
            target_value=3000.0,  # ms p99 (LLM can be slower)
            window_seconds=2592000,
            threshold_comparison="lte",
            description="Chatbot service p99 latency target"
        ))

        # Database service SLOs
        self.add_slo_target(SLOTarget(
            service_id="database-primary",
            slo_type=SLOType.AVAILABILITY,
            target_value=99.99,
            window_seconds=2592000,
            threshold_comparison="gte",
            description="Primary database availability target"
        ))
        self.add_slo_target(SLOTarget(
            service_id="database-primary",
            slo_type=SLOType.LATENCY,
            target_value=50.0,  # ms p99
            window_seconds=2592000,
            threshold_comparison="lte",
            description="Primary database p99 latency target"
        ))

    def add_slo_target(self, target: SLOTarget):
        """Add or update an SLO target for a service."""
        self.slo_targets[target.service_id].append(target)
        # Initialize error budget
        self._initialize_error_budget(target)

    def _initialize_error_budget(self, target: SLOTarget):
        """Initialize error budget for a new SLO target."""
        # Error budget = (1 - target_ratio) * window_duration
        if target.slo_type == SLOType.AVAILABILITY:
            target_ratio = target.target_value / 100.0
        elif target.slo_type == SLOType.ERROR_RATE:
            target_ratio = 1.0 - (target.target_value / 100.0)
        else:
            # For latency/throughput, budget is based on threshold violations
            target_ratio = 0.999  # Assume 99.9% compliance target

        total_budget = (1.0 - target_ratio) * target.window_seconds
        self.error_budgets[target.service_id][target.slo_type] = ErrorBudget(
            service_id=target.service_id,
            slo_type=target.slo_type,
            total_budget=total_budget,
            consumed_budget=0.0,
            remaining_budget=total_budget,
            burn_rate=0.0
        )
        self._update_budget_severity(target.service_id, target.slo_type)

    def record_metrics(self, service_id: str, metrics: Dict[str, float], timestamp: Optional[datetime] = None):
        """Record metrics for a service and update error budgets."""
        ts = timestamp or datetime.utcnow()
        self.metrics_history[service_id].append((ts, metrics))

        # Keep only last 30 days of metrics
        cutoff = ts - timedelta(days=30)
        self.metrics_history[service_id] = [
            (t, m) for t, m in self.metrics_history[service_id] if t > cutoff
        ]

        # Update error budgets based on new metrics
        self._update_error_budgets(service_id, metrics, ts)

    def _update_error_budgets(self, service_id: str, metrics: Dict[str, float], timestamp: datetime):
        """Update error budgets based on current metrics."""
        targets = self.slo_targets.get(service_id, [])

        for target in targets:
            budget = self.error_budgets[service_id].get(target.slo_type)
            if not budget:
                continue

            # Calculate current SLO compliance
            actual_value = self._extract_metric_value(metrics, target.slo_type)
            if actual_value is None:
                continue

            is_met = target.is_met(actual_value)

            # Calculate budget consumption for this measurement window
            # Assume metrics are collected every minute
            window_seconds = 60  # 1 minute measurement window

            if not is_met:
                # Budget consumed proportional to violation severity
                if target.slo_type == SLOType.AVAILABILITY:
                    violation_ratio = (target.target_value - actual_value) / 100.0
                elif target.slo_type == SLOType.ERROR_RATE:
                    violation_ratio = (actual_value - target.target_value) / 100.0
                elif target.slo_type == SLOType.LATENCY:
                    violation_ratio = max(0.0, (actual_value - target.target_value) / target.target_value)
                else:
                    violation_ratio = 0.1

                consumed = window_seconds * max(0.01, violation_ratio)
                budget.consumed_budget += consumed

            budget.remaining_budget = max(0.0, budget.total_budget - budget.consumed_budget)
            budget.last_updated = timestamp

            # Calculate burn rate (budget consumed per hour)
            budget.burn_rate = self._calculate_burn_rate(service_id, target.slo_type)

            # Project time to exhaustion
            if budget.burn_rate > 0:
                budget.projected_exhaustion_hours = budget.remaining_budget / budget.burn_rate
            else:
                budget.projected_exhaustion_hours = None

            self._update_budget_severity(service_id, target.slo_type)

    def _extract_metric_value(self, metrics: Dict[str, float], slo_type: SLOType) -> Optional[float]:
        """Extract relevant metric value for SLO type."""
        mapping = {
            SLOType.AVAILABILITY: "availability",
            SLOType.LATENCY: "latency_p99",
            SLOType.ERROR_RATE: "error_rate",
            SLOType.THROUGHPUT: "throughput"
        }
        key = mapping.get(slo_type)
        return metrics.get(key) if key else None

    def _calculate_burn_rate(self, service_id: str, slo_type: SLOType) -> float:
        """Calculate current burn rate (budget consumed per hour)."""
        history = self.metrics_history.get(service_id, [])
        if len(history) < 2:
            return 0.0

        # Look at last hour of data
        cutoff = datetime.utcnow() - timedelta(hours=1)
        recent = [(t, m) for t, m in history if t > cutoff]
        if len(recent) < 2:
            return 0.0

        targets = self.slo_targets.get(service_id, [])
        target = next((t for t in targets if t.slo_type == slo_type), None)
        if not target:
            return 0.0

        violations = 0
        for _, metrics in recent:
            actual = self._extract_metric_value(metrics, slo_type)
            if actual is not None and not target.is_met(actual):
                violations += 1

        # Burn rate = violations per hour * average violation cost
        return violations * (3600 / max(1, len(recent))) * 0.1  # Normalized

    def _update_budget_severity(self, service_id: str, slo_type: SLOType):
        """Update severity based on remaining budget percentage."""
        budget = self.error_budgets[service_id].get(slo_type)
        if not budget:
            return

        pct = budget.budget_percentage
        if pct < 5:
            budget.severity = SLOSeverity.BREACHED
        elif pct < 20:
            budget.severity = SLOSeverity.CRITICAL
        elif pct < 50:
            budget.severity = SLOSeverity.AT_RISK
        else:
            budget.severity = SLOSeverity.HEALTHY

    def get_error_budget_status(self, service_id: str) -> Dict[str, Any]:
        """Get comprehensive error budget status for a service."""
        budgets = self.error_budgets.get(service_id, {})
        targets = self.slo_targets.get(service_id, [])

        result = {
            "service_id": service_id,
            "budgets": {},
            "overall_severity": SLOSeverity.HEALTHY.value,
            "at_risk_slos": [],
            "breached_slos": []
        }

        max_severity = SLOSeverity.HEALTHY
        severity_order = [SLOSeverity.HEALTHY, SLOSeverity.AT_RISK, SLOSeverity.CRITICAL, SLOSeverity.BREACHED]

        for target in targets:
            budget = budgets.get(target.slo_type)
            if not budget:
                continue

            budget_info = {
                "slo_type": target.slo_type.value,
                "target_value": target.target_value,
                "budget_percentage": round(budget.budget_percentage, 2),
                "remaining_budget_seconds": round(budget.remaining_budget, 2),
                "burn_rate_per_hour": round(budget.burn_rate, 4),
                "projected_exhaustion_hours": round(budget.projected_exhaustion_hours, 2) if budget.projected_exhaustion_hours else None,
                "severity": budget.severity.value,
                "description": target.description
            }
            result["budgets"][target.slo_type.value] = budget_info

            # Track overall severity
            if severity_order.index(budget.severity) > severity_order.index(max_severity):
                max_severity = budget.severity

            if budget.severity == SLOSeverity.AT_RISK:
                result["at_risk_slos"].append(target.slo_type.value)
            elif budget.severity in [SLOSeverity.CRITICAL, SLOSeverity.BREACHED]:
                result["breached_slos"].append(target.slo_type.value)

        result["overall_severity"] = max_severity.value
        return result

    def get_all_services_status(self) -> Dict[str, Any]:
        """Get error budget status for all services."""
        services = {}
        for service_id in self.slo_targets.keys():
            services[service_id] = self.get_error_budget_status(service_id)

        # Sort by severity
        severity_rank = {"breached": 0, "critical": 1, "at_risk": 2, "healthy": 3}
        sorted_services = dict(sorted(
            services.items(),
            key=lambda x: severity_rank.get(x[1]["overall_severity"], 3)
        ))

        return {
            "services": sorted_services,
            "summary": {
                "total_services": len(services),
                "healthy": sum(1 for s in services.values() if s["overall_severity"] == "healthy"),
                "at_risk": sum(1 for s in services.values() if s["overall_severity"] == "at_risk"),
                "critical": sum(1 for s in services.values() if s["overall_severity"] == "critical"),
                "breached": sum(1 for s in services.values() if s["overall_severity"] == "breached"),
            }
        }

    def assess_incident_impact(
        self,
        incident: Dict[str, Any],
        proposed_action: str,
        estimated_duration_seconds: float
    ) -> List[SLOIncidentImpact]:
        """Assess the impact of an incident (and proposed remediation) on SLOs."""
        service_id = incident.get("target_service", "recommendation-service")
        domain = incident.get("domain", "ML_MODEL")
        severity = incident.get("severity", "HIGH")

        impacts = []
        budgets = self.error_budgets.get(service_id, {})

        for slo_type, budget in budgets.items():
            target = next((t for t in self.slo_targets.get(service_id, []) if t.slo_type == slo_type), None)
            if not target:
                continue

            # Estimate budget consumption from incident
            base_consumption = self._estimate_incident_budget_consumption(
                incident, slo_type, estimated_duration_seconds
            )

            # Estimate additional consumption from remediation action
            remediation_cost = self._estimate_remediation_budget_cost(
                proposed_action, slo_type, estimated_duration_seconds
            )

            total_estimated_consumption = base_consumption + remediation_cost

            # Calculate new burn rate
            new_burn_rate = budget.burn_rate + (total_estimated_consumption / (estimated_duration_seconds / 3600))

            # Project time to breach
            remaining_after = budget.remaining_budget - total_estimated_consumption
            if new_burn_rate > 0 and remaining_after > 0:
                time_to_breach = remaining_after / new_burn_rate
            elif remaining_after <= 0:
                time_to_breach = 0.0
            else:
                time_to_breach = None

            # Customer impact score based on severity and SLO type
            customer_impact = self._calculate_customer_impact(
                severity, slo_type, budget.severity, service_id
            )

            # Determine priority
            priority = self._determine_priority(customer_impact, budget.severity, time_to_breach)

            # Recommend action
            recommended = self._recommend_preventive_action(
                budget.severity, proposed_action, slo_type, time_to_breach
            )

            impacts.append(SLOIncidentImpact(
                service_id=service_id,
                slo_type=slo_type,
                estimated_budget_consumption=total_estimated_consumption,
                estimated_burn_rate_increase=new_burn_rate - budget.burn_rate,
                time_to_breach_hours=time_to_breach,
                customer_impact_score=customer_impact,
                recommended_action=recommended,
                priority=priority
            ))

        # Sort by priority (P0 first) then by customer impact
        priority_order = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
        impacts.sort(key=lambda x: (priority_order.get(x.priority, 3), -x.customer_impact_score))

        return impacts

    def _estimate_incident_budget_consumption(
        self, incident: Dict[str, Any], slo_type: SLOType, duration_seconds: float
    ) -> float:
        """Estimate error budget consumption from an active incident."""
        severity_multiplier = {"LOW": 0.1, "MEDIUM": 0.5, "HIGH": 1.0, "CRITICAL": 2.0}
        mult = severity_multiplier.get(incident.get("severity", "HIGH"), 1.0)

        # Base consumption per hour of incident
        base_per_hour = {
            SLOType.AVAILABILITY: 3600.0,  # 1 hour of downtime = 1 hour budget
            SLOType.ERROR_RATE: 1800.0,    # Elevated error rate
            SLOType.LATENCY: 900.0,        # Latency violations
            SLOType.THROUGHPUT: 900.0
        }.get(slo_type, 900.0)

        return base_per_hour * mult * (duration_seconds / 3600.0)

    def _estimate_remediation_budget_cost(
        self, action: str, slo_type: SLOType, duration_seconds: float
    ) -> float:
        """Estimate additional budget cost from remediation action."""
        action_costs = {
            "restart": {"availability": 300, "latency": 600, "error_rate": 300},
            "rollback": {"availability": 600, "latency": 1200, "error_rate": 300},
            "scale": {"availability": 100, "latency": 200, "error_rate": 100},
            "fallback": {"availability": 50, "latency": 1000, "error_rate": 200},
            "deploy_validated_model": {"availability": 600, "latency": 1800, "error_rate": 500},
            "switch_llm_provider": {"availability": 200, "latency": 3000, "error_rate": 300},
        }

        costs = action_costs.get(action, {"availability": 300, "latency": 500, "error_rate": 300})
        key = slo_type.value if slo_type != SLOType.LATENCY else "latency"
        base_cost = costs.get(key, 300)

        return base_cost * (duration_seconds / 3600.0)

    def _calculate_customer_impact(
        self, severity: str, slo_type: SLOType, budget_severity: SLOSeverity, service_id: str
    ) -> float:
        """Calculate customer impact score (0-100)."""
        severity_score = {"LOW": 20, "MEDIUM": 40, "HIGH": 70, "CRITICAL": 95}.get(severity, 50)

        # SLO type weight - availability affects more customers
        slo_weight = {
            SLOType.AVAILABILITY: 1.0,
            SLOType.ERROR_RATE: 0.8,
            SLOType.LATENCY: 0.6,
            SLOType.THROUGHPUT: 0.5
        }.get(slo_type, 0.5)

        # Budget severity weight
        budget_weight = {
            SLOSeverity.HEALTHY: 0.5,
            SLOSeverity.AT_RISK: 0.8,
            SLOSeverity.CRITICAL: 1.0,
            SLOSeverity.BREACHED: 1.2
        }.get(budget_severity, 1.0)

        # Service criticality
        service_weight = 1.2 if "primary" in service_id or "inference" in service_id else 1.0

        score = severity_score * slo_weight * budget_weight * service_weight
        return min(100.0, max(0.0, score))

    def _determine_priority(
        self, customer_impact: float, budget_severity: SLOSeverity, time_to_breach: Optional[float]
    ) -> str:
        """Determine incident priority (P0-P3)."""
        if budget_severity == SLOSeverity.BREACHED or (time_to_breach is not None and time_to_breach < 1):
            return "P0"
        elif budget_severity == SLOSeverity.CRITICAL or customer_impact > 80 or (time_to_breach is not None and time_to_breach < 6):
            return "P1"
        elif budget_severity == SLOSeverity.AT_RISK or customer_impact > 50 or (time_to_breach is not None and time_to_breach < 24):
            return "P2"
        else:
            return "P3"

    def _recommend_preventive_action(
        self, budget_severity: SLOSeverity, proposed_action: str, slo_type: SLOType, time_to_breach: Optional[float]
    ) -> str:
        """Recommend preventive action based on SLO risk."""
        if budget_severity == SLOSeverity.BREACHED:
            return "IMMEDIATE ESCALATION: SLO breached. Execute fastest remediation with human approval."
        elif budget_severity == SLOSeverity.CRITICAL:
            if time_to_breach and time_to_breach < 2:
                return f"URGENT: {proposed_action} with parallel rollback preparation. Consider circuit breaker."
            return f"HIGH PRIORITY: Execute {proposed_action} with enhanced monitoring. Prepare rollback."
        elif budget_severity == SLOSeverity.AT_RISK:
            return f"PROACTIVE: Execute {proposed_action} with canary deployment. Monitor error budget closely."
        else:
            return f"STANDARD: Execute {proposed_action} with normal verification."

    def get_preventive_recommendations(self) -> List[Dict[str, Any]]:
        """Get proactive recommendations for services at risk."""
        recommendations = []

        for service_id, budgets in self.error_budgets.items():
            for slo_type, budget in budgets.items():
                if budget.severity in [SLOSeverity.AT_RISK, SLOSeverity.CRITICAL]:
                    target = next((t for t in self.slo_targets.get(service_id, []) if t.slo_type == slo_type), None)
                    if not target:
                        continue

                    rec = {
                        "service_id": service_id,
                        "slo_type": slo_type.value,
                        "current_budget_pct": round(budget.budget_percentage, 2),
                        "burn_rate_per_hour": round(budget.burn_rate, 4),
                        "projected_exhaustion_hours": round(budget.projected_exhaustion_hours, 2) if budget.projected_exhaustion_hours else None,
                        "severity": budget.severity.value,
                        "recommendations": self._generate_preventive_actions(service_id, slo_type, budget)
                    }
                    recommendations.append(rec)

        # Sort by urgency
        severity_order = {"critical": 0, "at_risk": 1}
        recommendations.sort(key=lambda x: severity_order.get(x["severity"], 2))

        return recommendations

    def _generate_preventive_actions(
        self, service_id: str, slo_type: SLOType, budget: ErrorBudget
    ) -> List[str]:
        """Generate specific preventive actions for at-risk SLO."""
        actions = []

        if slo_type == SLOType.AVAILABILITY:
            actions.extend([
                "Add redundancy: deploy additional replicas across availability zones",
                "Implement circuit breakers for downstream dependencies",
                "Configure aggressive health checks and auto-restart policies",
                "Pre-warm standby instances for faster failover"
            ])
        elif slo_type == SLOType.LATENCY:
            actions.extend([
                "Enable request caching for frequent queries",
                "Scale horizontally: add read replicas or worker instances",
                "Optimize database queries and add missing indexes",
                "Implement async processing for non-critical operations",
                "Configure CDN for static assets"
            ])
        elif slo_type == SLOType.ERROR_RATE:
            actions.extend([
                "Add comprehensive retry logic with exponential backoff",
                "Implement request validation and early rejection",
                "Add circuit breakers for failing downstream services",
                "Increase timeout thresholds for slow dependencies",
                "Deploy canary releases with automated rollback on error spike"
            ])

        if budget.burn_rate > 0.1:
            actions.insert(0, "URGENT: Investigate root cause of accelerated budget burn")

        if budget.projected_exhaustion_hours and budget.projected_exhaustion_hours < 24:
            actions.insert(0, f"CRITICAL: Projected SLO breach in {budget.projected_exhaustion_hours:.1f} hours")

        return actions[:5]  # Limit to top 5


# Singleton instance
_slo_engine = None


def get_slo_engine() -> SLOEngine:
    """Get or create the global SLO engine instance."""
    global _slo_engine
    if _slo_engine is None:
        _slo_engine = SLOEngine()
    return _slo_engine