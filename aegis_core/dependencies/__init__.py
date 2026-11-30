"""Service Dependency Graph Module for AegisOps.

Provides live service dependency discovery, visualization, failure propagation analysis,
impacted service identification, and dependency health scoring.
"""
from .graph import ServiceDependencyGraph, ServiceNode, DependencyEdge, DependencyType, ServiceStatus
from .discovery import DependencyDiscovery
from .analyzer import FailurePropagationAnalyzer
from .health import DependencyHealthScorer

__all__ = [
    "ServiceDependencyGraph",
    "ServiceNode",
    "DependencyEdge",
    "DependencyType",
    "ServiceStatus",
    "DependencyDiscovery",
    "FailurePropagationAnalyzer",
    "DependencyHealthScorer",
]