"""Dependency Health Scorer for AegisOps."""
from __future__ import annotations
from typing import Dict, Any
from .graph import ServiceDependencyGraph, ServiceNode, DependencyEdge, ServiceStatus

class DependencyHealthScorer:
    """Calculates health scores for services based on dependency health."""

    def __init__(self, graph: ServiceDependencyGraph):
        self.graph = graph

    def calculate_health(self, node_id: str) -> float:
        """
        Calculate health score for a service:
        - Weighted average of upstream dependency health.
        - Penalize if critical dependencies are unhealthy.
        - Range: 0.0 (Unhealthy) to 1.0 (Healthy).
        """
        node = self.graph.get_node(node_id)
        if not node:
            return 0.0

        upstream_edges = self.graph.get_incoming_edges(node_id)
        if not upstream_edges:
            return node.health_score  # No dependencies, use self-reported health

        total_weight = 0.0
        weighted_score = 0.0

        for edge in upstream_edges:
            dep_node = self.graph.get_node(edge.source_id)
            if not dep_node:
                continue

            # Weight = dependency importance
            weight = edge.weight

            # Health contribution
            health = dep_node.health_score

            # Penalize critical dependencies
            if edge.is_critical and health < 0.5:
                health *= 0.5

            weighted_score += health * weight
            total_weight += weight

        if total_weight == 0:
            return node.health_score

        # Average dependencies + self-status
        dependency_health = weighted_score / total_weight
        return (node.health_score + dependency_health) / 2.0

    def update_all_scores(self) -> Dict[str, float]:
        """Update health scores for all services."""
        scores = {}
        for node in self.graph.get_all_nodes():
            scores[node.id] = self.calculate_health(node.id)
            self.graph.update_node_status(node.id, self._score_to_status(scores[node.id]), scores[node.id])
        return scores

    def _score_to_status(self, score: float) -> ServiceStatus:
        if score > 0.8: return ServiceStatus.HEALTHY
        if score > 0.4: return ServiceStatus.DEGRADED
        return ServiceStatus.UNHEALTHY
