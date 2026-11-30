"""Failure Propagation Analyzer for AegisOps."""
from __future__ import annotations
from typing import Dict, List, Set, Any
from .graph import ServiceDependencyGraph, DependencyEdge, ServiceStatus

class FailurePropagationAnalyzer:
    """Analyzes potential failure propagation paths in the service dependency graph."""

    def __init__(self, graph: ServiceDependencyGraph):
        self.graph = graph

    def analyze_failure(self, failed_node_id: str) -> Dict[str, Any]:
        """
        Analyze the impact of a service failure, identifying:
        - Downstream cascading failures
        - Upstream impacts (e.g., waiting requests)
        - Critical dependency paths
        """
        # Get downstream impact (services that depend on this one)
        downstream = self.graph.get_downstream_services(failed_node_id)

        # Get upstream dependencies (services this node depends on)
        upstream = self.graph.get_upstream_services(failed_node_id)

        # Analyze cascading risks
        cascade_impact = self._calculate_cascade_impact(failed_node_id, downstream)

        # Analyze upstream recovery impact
        recovery_impact = self._calculate_recovery_impact(failed_node_id, upstream)

        return {
            "failed_node": failed_node_id,
            "downstream_impact": {
                "services": list(downstream),
                "count": len(downstream),
                "cascade_risk": cascade_impact["risk"],
                "critical_paths": cascade_impact["critical_paths"]
            },
            "upstream_impact": {
                "services": list(upstream),
                "count": len(upstream),
                "recovery_bottlenecks": recovery_impact["bottlenecks"]
            },
            "recommendation": self._generate_recommendation(cascade_impact, recovery_impact)
        }

    def _calculate_cascade_impact(self, failed_node_id: str, downstream: Set[str]) -> Dict[str, Any]:
        """Analyze severity of cascading failures."""
        critical_paths = []
        for svc_id in downstream:
            path = self.graph.get_critical_path(failed_node_id, svc_id)
            if path:
                critical_paths.append(path)

        risk = "LOW"
        if len(downstream) > 5:
            risk = "HIGH"
        elif len(downstream) > 2:
            risk = "MEDIUM"

        return {
            "risk": risk,
            "critical_paths": critical_paths
        }

    def _calculate_recovery_impact(self, failed_node_id: str, upstream: Set[str]) -> Dict[str, Any]:
        """Analyze bottlenecks that impede service recovery."""
        bottlenecks = []
        for svc_id in upstream:
            node = self.graph.get_node(svc_id)
            if node and node.status in [ServiceStatus.DEGRADED, ServiceStatus.UNHEALTHY]:
                bottlenecks.append(svc_id)

        return {
            "bottlenecks": bottlenecks
        }

    def _generate_recommendation(self, cascade: Dict, recovery: Dict) -> str:
        """Generate remediation recommendations."""
        if cascade["risk"] == "HIGH":
            return "IMMEDIATE_CIRCUIT_BREAK: Isolate downstream dependencies to prevent cascade."
        if recovery["bottlenecks"]:
            return f"ADDRESS_ROOT_CAUSE: Upstream dependencies {recovery['bottlenecks']} are unhealthy; recover these first."
        return "MONITOR: Observe downstream impact and verify health checks."
