"""Core Service Dependency Graph data structures."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional, Any
from enum import Enum
import time
import threading
from collections import defaultdict, deque


class ServiceStatus(Enum):
    """Health status of a service."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class DependencyType(Enum):
    """Type of dependency relationship."""
    HTTP = "http"
    GRPC = "grpc"
    DATABASE = "database"
    MESSAGE_QUEUE = "message_queue"
    CACHE = "cache"
    EXTERNAL_API = "external_api"
    INFERRED = "inferred"  # Discovered via tracing/traffic analysis


@dataclass
class ServiceNode:
    """Represents a service in the dependency graph."""
    id: str
    name: str
    namespace: str = "default"
    version: str = "unknown"
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: ServiceStatus = ServiceStatus.UNKNOWN
    last_seen: float = field(default_factory=time.time)
    health_score: float = 1.0  # 0.0 - 1.0
    endpoints: List[str] = field(default_factory=list)
    tags: Dict[str, str] = field(default_factory=dict)

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        if isinstance(other, ServiceNode):
            return self.id == other.id
        return False


@dataclass
class DependencyEdge:
    """Represents a dependency relationship between services."""
    source_id: str  # Service that depends on target
    target_id: str  # Service being depended upon
    dependency_type: DependencyType = DependencyType.INFERRED
    weight: float = 1.0  # Importance/criticality of this dependency
    metadata: Dict[str, Any] = field(default_factory=dict)
    discovered_at: float = field(default_factory=time.time)
    last_verified: float = field(default_factory=time.time)
    is_critical: bool = True  # If failure propagates


class ServiceDependencyGraph:
    """Thread-safe directed graph representing service dependencies."""

    def __init__(self):
        self._nodes: Dict[str, ServiceNode] = {}
        self._edges: Dict[str, List[DependencyEdge]] = defaultdict(list)  # source -> edges
        self._reverse_edges: Dict[str, List[DependencyEdge]] = defaultdict(list)  # target -> edges
        self._lock = threading.RLock()
        self._version = 0

    # Node operations
    def add_node(self, node: ServiceNode) -> None:
        with self._lock:
            self._nodes[node.id] = node
            self._version += 1

    def remove_node(self, node_id: str) -> bool:
        with self._lock:
            if node_id not in self._nodes:
                return False
            del self._nodes[node_id]
            # Remove all edges involving this node
            self._edges.pop(node_id, None)
            self._reverse_edges.pop(node_id, None)
            for edges in self._edges.values():
                edges[:] = [e for e in edges if e.target_id != node_id]
            for edges in self._reverse_edges.values():
                edges[:] = [e for e in edges if e.source_id != node_id]
            self._version += 1
            return True

    def get_node(self, node_id: str) -> Optional[ServiceNode]:
        with self._lock:
            return self._nodes.get(node_id)

    def update_node_status(self, node_id: str, status: ServiceStatus, health_score: float = None) -> bool:
        with self._lock:
            node = self._nodes.get(node_id)
            if not node:
                return False
            node.status = status
            node.last_seen = time.time()
            if health_score is not None:
                node.health_score = max(0.0, min(1.0, health_score))
            self._version += 1
            return True

    def get_all_nodes(self) -> List[ServiceNode]:
        with self._lock:
            return list(self._nodes.values())

    # Edge operations
    def add_edge(self, edge: DependencyEdge) -> None:
        with self._lock:
            # Avoid duplicates
            existing = [
                e for e in self._edges[edge.source_id]
                if e.target_id == edge.target_id and e.dependency_type == edge.dependency_type
            ]
            if not existing:
                self._edges[edge.source_id].append(edge)
                self._reverse_edges[edge.target_id].append(edge)
                self._version += 1

    def remove_edge(self, source_id: str, target_id: str, dependency_type: DependencyType = None) -> bool:
        with self._lock:
            edges = self._edges.get(source_id, [])
            if dependency_type:
                edges[:] = [e for e in edges if not (e.target_id == target_id and e.dependency_type == dependency_type)]
            else:
                edges[:] = [e for e in edges if e.target_id != target_id]

            rev_edges = self._reverse_edges.get(target_id, [])
            if dependency_type:
                rev_edges[:] = [e for e in rev_edges if not (e.source_id == source_id and e.dependency_type == dependency_type)]
            else:
                rev_edges[:] = [e for e in rev_edges if e.source_id != source_id]

            self._version += 1
            return True

    def get_outgoing_edges(self, node_id: str) -> List[DependencyEdge]:
        with self._lock:
            return list(self._edges.get(node_id, []))

    def get_incoming_edges(self, node_id: str) -> List[DependencyEdge]:
        with self._lock:
            return list(self._reverse_edges.get(node_id, []))

    # Graph algorithms
    def get_downstream_services(self, node_id: str, max_depth: int = 10) -> Set[str]:
        """Get all services that depend on this node (downstream impact - services that will be affected if this node fails)."""
        with self._lock:
            visited = set()
            queue = deque([(node_id, 0)])

            while queue:
                current, depth = queue.popleft()
                if depth >= max_depth or current in visited:
                    continue
                visited.add(current)
                # Find services that have edges TO current (i.e., depend on current)
                for edge in self._reverse_edges.get(current, []):
                    if edge.is_critical:
                        queue.append((edge.source_id, depth + 1))

            visited.discard(node_id)  # Don't include self
            return visited

    def get_upstream_services(self, node_id: str, max_depth: int = 10) -> Set[str]:
        """Get all services this node depends on (upstream dependencies)."""
        with self._lock:
            visited = set()
            queue = deque([(node_id, 0)])

            while queue:
                current, depth = queue.popleft()
                if depth >= max_depth or current in visited:
                    continue
                visited.add(current)
                # Find services that current has edges TO (i.e., current depends on these)
                for edge in self._edges.get(current, []):
                    if edge.is_critical:
                        queue.append((edge.target_id, depth + 1))

            visited.discard(node_id)
            return visited

    def get_impacted_services(self, failed_node_id: str) -> Dict[str, Any]:
        """Analyze impact of a service failure."""
        with self._lock:
            downstream = self.get_downstream_services(failed_node_id)
            upstream = self.get_upstream_services(failed_node_id)

            # Calculate impact severity for each downstream service
            impact_details = {}
            for svc_id in downstream:
                paths = self._find_all_paths(failed_node_id, svc_id)
                critical_paths = []
                for p in paths:
                    # Check if all edges in the path are critical
                    is_critical_path = True
                    for i in range(len(p) - 1):
                        # Find the edge from p[i] to p[i+1] in reverse_edges
                        edges = self._reverse_edges.get(p[i], [])
                        edge_found = next((e for e in edges if e.source_id == p[i+1]), None)
                        if not edge_found or not edge_found.is_critical:
                            is_critical_path = False
                            break
                    if is_critical_path:
                        critical_paths.append(p)

                impact_details[svc_id] = {
                    "service": self._nodes.get(svc_id).name if svc_id in self._nodes else svc_id,
                    "path_count": len(paths),
                    "critical_path_count": len(critical_paths),
                    "shortest_path_length": min(len(p) for p in paths) if paths else 0,
                    "status": self._nodes.get(svc_id).status.value if svc_id in self._nodes else "unknown",
                }

            return {
                "failed_service": failed_node_id,
                "failed_service_name": self._nodes.get(failed_node_id).name if failed_node_id in self._nodes else failed_node_id,
                "directly_impacted": len([e for e in self._reverse_edges.get(failed_node_id, []) if e.is_critical]),
                "total_downstream_impacted": len(downstream),
                "upstream_dependencies": len(upstream),
                "impact_details": impact_details,
                "cascade_risk": "HIGH" if len(downstream) > 5 else "MEDIUM" if len(downstream) > 2 else "LOW",
            }

    def _find_all_paths(self, source: str, target: str, max_paths: int = 100) -> List[List[str]]:
        """Find all paths from source to target (limited) following REVERSE edges (failure propagation direction).

        For failure propagation: if source fails, which downstream services are affected?
        We follow reverse edges: source <- ... <- target means target depends on source.
        """
        paths = []
        stack = [(source, [source])]

        while stack and len(paths) < max_paths:
            node, path = stack.pop()
            if node == target:
                paths.append(path)
                continue
            if len(path) > 10:  # Prevent infinite loops
                continue
            # Follow REVERSE edges: services that depend on current node
            for edge in self._reverse_edges.get(node, []):
                if edge.source_id not in path:  # Avoid cycles
                    stack.append((edge.source_id, path + [edge.source_id]))

        return paths

    def get_critical_path(self, source: str, target: str) -> Optional[List[str]]:
        """Find the most critical path between two services."""
        paths = self._find_all_paths(source, target)
        if not paths:
            return None
        # Prefer shortest path with highest criticality
        return min(paths, key=lambda p: (len(p), -sum(
            1 for i in range(len(p)-1)
            for e in self._edges.get(p[i], [])
            if e.target_id == p[i+1] and e.is_critical
        )))

    def get_subgraph(self, node_ids: Set[str]) -> "ServiceDependencyGraph":
        """Extract a subgraph containing only specified nodes."""
        with self._lock:
            subgraph = ServiceDependencyGraph()
            for node_id in node_ids:
                if node_id in self._nodes:
                    subgraph.add_node(self._nodes[node_id])
            for node_id in node_ids:
                for edge in self._edges.get(node_id, []):
                    if edge.target_id in node_ids:
                        subgraph.add_edge(edge)
            return subgraph

    def to_dict(self) -> Dict[str, Any]:
        """Serialize graph for API/visualization."""
        with self._lock:
            return {
                "version": self._version,
                "nodes": [
                    {
                        "id": n.id,
                        "name": n.name,
                        "namespace": n.namespace,
                        "version": n.version,
                        "status": n.status.value,
                        "health_score": n.health_score,
                        "endpoints": n.endpoints,
                        "tags": n.tags,
                        "metadata": n.metadata,
                        "last_seen": n.last_seen,
                    }
                    for n in self._nodes.values()
                ],
                "edges": [
                    {
                        "source": e.source_id,
                        "target": e.target_id,
                        "type": e.dependency_type.value,
                        "weight": e.weight,
                        "is_critical": e.is_critical,
                        "metadata": e.metadata,
                        "discovered_at": e.discovered_at,
                        "last_verified": e.last_verified,
                    }
                    for edges in self._edges.values()
                    for e in edges
                ],
                "stats": {
                    "node_count": len(self._nodes),
                    "edge_count": sum(len(e) for e in self._edges.values()),
                    "namespaces": list(set(n.namespace for n in self._nodes.values())),
                }
            }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ServiceDependencyGraph":
        """Deserialize graph from dict."""
        graph = cls()
        for node_data in data.get("nodes", []):
            node = ServiceNode(
                id=node_data["id"],
                name=node_data["name"],
                namespace=node_data.get("namespace", "default"),
                version=node_data.get("version", "unknown"),
                metadata=node_data.get("metadata", {}),
                status=ServiceStatus(node_data.get("status", "unknown")),
                health_score=node_data.get("health_score", 1.0),
                endpoints=node_data.get("endpoints", []),
                tags=node_data.get("tags", {}),
            )
            node.last_seen = node_data.get("last_seen", time.time())
            graph.add_node(node)

        for edge_data in data.get("edges", []):
            edge = DependencyEdge(
                source_id=edge_data["source"],
                target_id=edge_data["target"],
                dependency_type=DependencyType(edge_data.get("type", "inferred")),
                weight=edge_data.get("weight", 1.0),
                is_critical=edge_data.get("is_critical", True),
                metadata=edge_data.get("metadata", {}),
            )
            edge.discovered_at = edge_data.get("discovered_at", time.time())
            edge.last_verified = edge_data.get("last_verified", time.time())
            graph.add_edge(edge)

        return graph