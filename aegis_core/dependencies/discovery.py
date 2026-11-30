"""Automatic Service Dependency Discovery for AegisOps.

Discovers service dependencies from multiple sources:
- Kubernetes service configs and DNS
- Distributed tracing data (OpenTelemetry/Jaeger)
- Environment variables and config files
- Network traffic analysis
- API gateway routes
- Database connection strings
- Message queue topologies
"""
from __future__ import annotations
import os
import re
import json
import yaml
import asyncio
import socket
import logging
from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from urllib.parse import urlparse
from collections import defaultdict

from .graph import ServiceDependencyGraph, ServiceNode, DependencyEdge, DependencyType, ServiceStatus

logger = logging.getLogger(__name__)


@dataclass
class DiscoverySource:
    """Represents a source of dependency information."""
    name: str
    type: str  # k8s, tracing, config, env, dns, network
    priority: int = 0  # Higher = more trusted
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DiscoveredDependency:
    """A discovered dependency relationship."""
    source_service: str
    target_service: str
    dependency_type: DependencyType
    confidence: float  # 0.0 - 1.0
    source: DiscoverySource
    evidence: Dict[str, Any] = field(default_factory=dict)
    discovered_at: datetime = field(default_factory=datetime.utcnow)


class DependencyDiscovery:
    """Automatic service dependency discovery from multiple sources."""

    def __init__(self, graph: ServiceDependencyGraph):
        self.graph = graph
        self.sources: List[DiscoverySource] = []
        self._discovered: List[DiscoveredDependency] = []
        self._running = False
        self._discovery_task: Optional[asyncio.Task] = None

    # ============================================================
    # Source Registration
    # ============================================================
    def register_source(self, source: DiscoverySource) -> None:
        """Register a discovery source."""
        self.sources.append(source)
        self.sources.sort(key=lambda s: s.priority, reverse=True)

    def register_k8s_source(self, kubeconfig_path: str = None, namespace: str = "default") -> None:
        """Register Kubernetes as a discovery source."""
        self.register_source(DiscoverySource(
            name="kubernetes",
            type="k8s",
            priority=100,
            metadata={"kubeconfig": kubeconfig_path, "namespace": namespace}
        ))

    def register_tracing_source(self, endpoint: str, service_name: str = "aegis") -> None:
        """Register distributed tracing (Jaeger/OTel) as a discovery source."""
        self.register_source(DiscoverySource(
            name="tracing",
            type="tracing",
            priority=90,
            metadata={"endpoint": endpoint, "service_name": service_name}
        ))

    def register_config_source(self, config_paths: List[str]) -> None:
        """Register configuration files as a discovery source."""
        self.register_source(DiscoverySource(
            name="config_files",
            type="config",
            priority=80,
            metadata={"paths": config_paths}
        ))

    def register_env_source(self, prefix: str = "SERVICE_") -> None:
        """Register environment variables as a discovery source."""
        self.register_source(DiscoverySource(
            name="environment",
            type="env",
            priority=70,
            metadata={"prefix": prefix}
        ))

    def register_dns_source(self, domain_suffix: str = "cluster.local") -> None:
        """Register DNS-based discovery."""
        self.register_source(DiscoverySource(
            name="dns",
            type="dns",
            priority=60,
            metadata={"domain_suffix": domain_suffix}
        ))

    # ============================================================
    # Discovery Methods
    # ============================================================
    async def discover_all(self) -> List[DiscoveredDependency]:
        """Run all registered discovery sources."""
        all_deps = []

        for source in self.sources:
            try:
                deps = await self._discover_from_source(source)
                all_deps.extend(deps)
                logger.info(f"Discovered {len(deps)} dependencies from {source.name}")
            except Exception as e:
                logger.error(f"Discovery failed for source {source.name}: {e}")

        # Deduplicate and merge by confidence
        merged = self._merge_discovered(all_deps)
        self._discovered = merged
        return merged

    async def _discover_from_source(self, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Run discovery for a specific source."""
        if source.type == "k8s":
            return await self._discover_k8s(source)
        elif source.type == "tracing":
            return await self._discover_tracing(source)
        elif source.type == "config":
            return await self._discover_config(source)
        elif source.type == "env":
            return await self._discover_env(source)
        elif source.type == "dns":
            return await self._discover_dns(source)
        elif source.type == "network":
            return await self._discover_network(source)
        return []

    # ============================================================
    # Kubernetes Discovery
    # ============================================================
    async def _discover_k8s(self, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Discover dependencies from Kubernetes resources."""
        deps = []
        namespace = source.metadata.get("namespace", "default")

        try:
            # Try to use kubernetes client if available
            from kubernetes import client, config

            if source.metadata.get("kubeconfig"):
                config.load_kube_config(config_file=source.metadata["kubeconfig"])
            else:
                config.load_incluster_config()

            v1 = client.CoreV1Api()
            apps_v1 = client.AppsV1Api()
            networking_v1 = client.NetworkingV1Api()

            # Discover Services
            services = v1.list_namespaced_service(namespace)
            service_map = {}
            for svc in services.items:
                svc_name = f"{svc.metadata.namespace}/{svc.metadata.name}"
                service_map[svc_name] = {
                    "name": svc_name,
                    "ports": [p.port for p in (svc.spec.ports or [])],
                    "selector": svc.spec.selector or {},
                    "cluster_ip": svc.spec.cluster_ip,
                }
                # Add service as node
                node = ServiceNode(
                    id=svc_name,
                    name=svc.metadata.name,
                    namespace=svc.metadata.namespace,
                    metadata={"k8s_service": True, "cluster_ip": svc.spec.cluster_ip},
                    endpoints=[f"{svc.spec.cluster_ip}:{p.port}" for p in (svc.spec.ports or [])],
                )
                self.graph.add_node(node)

            # Discover Deployments -> Services dependencies
            deployments = apps_v1.list_namespaced_deployment(namespace)
            for dep in deployments.items:
                dep_name = f"{dep.metadata.namespace}/{dep.metadata.name}"
                selector = dep.spec.selector.match_labels if dep.spec.selector else {}

                # Find matching service
                for svc_name, svc_info in service_map.items():
                    if self._labels_match(selector, svc_info["selector"]):
                        deps.append(DiscoveredDependency(
                            source_service=dep_name,
                            target_service=svc_name,
                            dependency_type=DependencyType.HTTP,
                            confidence=0.95,
                            source=source,
                            evidence={"type": "k8s_deployment_service", "selector": selector}
                        ))

            # Discover Ingress -> Services
            ingresses = networking_v1.list_namespaced_ingress(namespace)
            for ing in ingresses.items:
                ing_name = f"{ing.metadata.namespace}/{ing.metadata.name}"
                for rule in (ing.spec.rules or []):
                    for path in (rule.http.paths if rule.http else []):
                        svc_name = f"{ing.metadata.namespace}/{path.backend.service.name}"
                        deps.append(DiscoveredDependency(
                            source_service=ing_name,
                            target_service=svc_name,
                            dependency_type=DependencyType.HTTP,
                            confidence=0.9,
                            source=source,
                            evidence={"type": "k8s_ingress", "host": rule.host, "path": path.path}
                        ))

        except ImportError:
            logger.warning("kubernetes client not installed, skipping K8s discovery")
        except Exception as e:
            logger.error(f"K8s discovery error: {e}")

        return deps

    def _labels_match(self, selector: Dict, labels: Dict) -> bool:
        """Check if label selector matches labels."""
        return all(labels.get(k) == v for k, v in selector.items())

    # ============================================================
    # Distributed Tracing Discovery
    # ============================================================
    async def _discover_tracing(self, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Discover dependencies from distributed tracing data."""
        deps = []
        endpoint = source.metadata.get("endpoint", "http://jaeger:16686")
        service_name = source.metadata.get("service_name", "aegis")

        try:
            import aiohttp

            async with aiohttp.ClientSession() as session:
                # Get services from Jaeger
                async with session.get(f"{endpoint}/api/services") as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        services = data.get("data", [])

                # Get traces for each service to find dependencies
                for svc in services:
                    async with session.get(
                        f"{endpoint}/api/traces",
                        params={"service": svc, "limit": 100}
                    ) as resp:
                        if resp.status == 200:
                            trace_data = await resp.json()
                            for trace in trace_data.get("data", []):
                                spans = trace.get("spans", [])
                                for span in spans:
                                    # Look for child spans indicating service calls
                                    if span.get("references"):
                                        for ref in span["references"]:
                                            if ref.get("refType") == "CHILD_OF":
                                                parent_svc = span.get("process", {}).get("serviceName")
                                                child_svc = ref.get("spanID")  # Would need span lookup
                                                # Simplified - in reality would correlate spans
                                                pass

                # Alternative: Get service dependencies from Jaeger dependencies endpoint
                async with session.get(f"{endpoint}/api/dependencies") as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        for dep in data.get("data", []):
                            parent = dep.get("parent")
                            child = dep.get("child")
                            call_count = dep.get("callCount", 0)

                            if parent and child:
                                deps.append(DiscoveredDependency(
                                    source_service=parent,
                                    target_service=child,
                                    dependency_type=DependencyType.HTTP,
                                    confidence=min(0.9, 0.5 + (call_count / 1000)),
                                    source=source,
                                    evidence={"type": "jaeger_dependencies", "call_count": call_count}
                                ))

        except ImportError:
            logger.warning("aiohttp not installed, skipping tracing discovery")
        except Exception as e:
            logger.error(f"Tracing discovery error: {e}")

        return deps

    # ============================================================
    # Configuration File Discovery
    # ============================================================
    async def _discover_config(self, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Discover dependencies from configuration files."""
        deps = []
        paths = source.metadata.get("paths", [])

        # Common config file patterns
        config_patterns = [
            "*.yaml", "*.yml", "*.json", "*.toml", "*.ini", "*.conf",
            "docker-compose*.yml", "docker-compose*.yaml",
            ".env*", "config*", "settings*",
        ]

        for base_path in paths:
            for root, dirs, files in os.walk(base_path):
                for file in files:
                    if any(self._match_pattern(file, pat) for pat in config_patterns):
                        filepath = os.path.join(root, file)
                        file_deps = await self._parse_config_file(filepath, source)
                        deps.extend(file_deps)

        return deps

    def _match_pattern(self, filename: str, pattern: str) -> bool:
        """Simple glob pattern matching."""
        import fnmatch
        return fnmatch.fnmatch(filename.lower(), pattern.lower())

    async def _parse_config_file(self, filepath: str, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Parse a single config file for service references."""
        deps = []

        try:
            with open(filepath, 'r') as f:
                content = f.read()

            # Extract service references from various formats
            # Environment variable references: ${SERVICE_URL}, $SERVICE_HOST
            env_refs = re.findall(r'\$\{?([A-Z_]+(?:_URL|_HOST|_ENDPOINT|_URI))\}?', content)
            for ref in env_refs:
                service_name = ref.replace('_URL', '').replace('_HOST', '').replace('_ENDPOINT', '').replace('_URI', '').lower()
                deps.append(DiscoveredDependency(
                    source_service=os.path.basename(filepath),
                    target_service=service_name,
                    dependency_type=DependencyType.INFERRED,
                    confidence=0.6,
                    source=source,
                    evidence={"file": filepath, "pattern": "env_ref", "variable": ref}
                ))

            # URL patterns
            urls = re.findall(r'(https?://[^\s"\'<>]+)', content)
            for url in urls:
                parsed = urlparse(url)
                host = parsed.hostname or ""
                if host and not host.startswith(('localhost', '127.0.0.1')):
                    deps.append(DiscoveredDependency(
                        source_service=os.path.basename(filepath),
                        target_service=host,
                        dependency_type=DependencyType.EXTERNAL_API,
                        confidence=0.7,
                        source=source,
                        evidence={"file": filepath, "url": url}
                    ))

            # Database connection strings
            db_patterns = [
                r'postgresql://[^@]+@([^:/]+)',
                r'mysql://[^@]+@([^:/]+)',
                r'mongodb://[^@]+@([^:/]+)',
                r'redis://[^@]+@([^:/]+)',
            ]
            for pattern in db_patterns:
                matches = re.findall(pattern, content)
                for host in matches:
                    deps.append(DiscoveredDependency(
                        source_service=os.path.basename(filepath),
                        target_service=host,
                        dependency_type=DependencyType.DATABASE,
                        confidence=0.8,
                        source=source,
                        evidence={"file": filepath, "pattern": "database_url"}
                    ))

            # Parse YAML/JSON for structured config
            if filepath.endswith(('.yaml', '.yml')):
                try:
                    config = yaml.safe_load(content)
                    deps.extend(self._extract_from_yaml(config, filepath, source))
                except Exception:
                    pass
            elif filepath.endswith('.json'):
                try:
                    config = json.loads(content)
                    deps.extend(self._extract_from_yaml(config, filepath, source))
                except Exception:
                    pass

        except Exception as e:
            logger.debug(f"Config parse error for {filepath}: {e}")

        return deps

    def _extract_from_yaml(self, config: Any, filepath: str, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Recursively extract service references from YAML/JSON config."""
        deps = []

        def traverse(obj, path=""):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    new_path = f"{path}.{k}" if path else k
                    # Check for service references in keys
                    if any(keyword in k.lower() for keyword in ['service', 'host', 'url', 'endpoint', 'upstream', 'downstream']):
                        if isinstance(v, str) and v:
                            deps.append(DiscoveredDependency(
                                source_service=os.path.basename(filepath),
                                target_service=v,
                                dependency_type=DependencyType.INFERRED,
                                confidence=0.65,
                                source=source,
                                evidence={"file": filepath, "key": new_path, "value": v}
                            ))
                    traverse(v, new_path)
            elif isinstance(obj, list):
                for i, v in enumerate(obj):
                    traverse(v, f"{path}[{i}]")

        traverse(config)
        return deps

    # ============================================================
    # Environment Variable Discovery
    # ============================================================
    async def _discover_env(self, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Discover dependencies from environment variables."""
        deps = []
        prefix = source.metadata.get("prefix", "SERVICE_")

        for key, value in os.environ.items():
            if key.startswith(prefix):
                service_name = key[len(prefix):].lower().replace('_URL', '').replace('_HOST', '').replace('_ENDPOINT', '')
                parsed = urlparse(value) if '://' in value else None

                if parsed and parsed.hostname:
                    target = parsed.hostname
                    dep_type = DependencyType.EXTERNAL_API
                else:
                    target = value
                    dep_type = DependencyType.INFERRED

                deps.append(DiscoveredDependency(
                    source_service=os.environ.get("SERVICE_NAME", "current"),
                    target_service=target,
                    dependency_type=dep_type,
                    confidence=0.75,
                    source=source,
                    evidence={"env_var": key, "value": value}
                ))

        return deps

    # ============================================================
    # DNS Discovery
    # ============================================================
    async def _discover_dns(self, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Discover dependencies via DNS SRV records and service discovery."""
        deps = []
        domain_suffix = source.metadata.get("domain_suffix", "cluster.local")

        # Common service names to check
        common_services = [
            "api", "auth", "database", "cache", "queue", "storage",
            "frontend", "backend", "gateway", "monitoring", "logging",
        ]

        for svc in common_services:
            fqdn = f"{svc}.{domain_suffix}"
            try:
                # Check SRV records
                import dns.resolver
                resolver = dns.resolver.Resolver()
                answers = resolver.resolve(f"_http._tcp.{fqdn}", 'SRV')
                for rdata in answers:
                    target = str(rdata.target).rstrip('.')
                    port = rdata.port
                    deps.append(DiscoveredDependency(
                        source_service="dns_discovery",
                        target_service=f"{target}:{port}",
                        dependency_type=DependencyType.HTTP,
                        confidence=0.7,
                        source=source,
                        evidence={"type": "dns_srv", "fqdn": fqdn, "target": target, "port": port}
                    ))
            except ImportError:
                break  # dnspython not installed
            except Exception:
                pass  # No SRV record

            # Check A/AAAA records
            try:
                import dns.resolver
                answers = dns.resolver.resolve(fqdn, 'A')
                for rdata in answers:
                    deps.append(DiscoveredDependency(
                        source_service="dns_discovery",
                        target_service=str(rdata),
                        dependency_type=DependencyType.HTTP,
                        confidence=0.5,
                        source=source,
                        evidence={"type": "dns_a", "fqdn": fqdn}
                    ))
            except Exception:
                pass

        return deps

    # ============================================================
    # Network Traffic Discovery
    # ============================================================
    async def _discover_network(self, source: DiscoverySource) -> List[DiscoveredDependency]:
        """Discover dependencies from network traffic analysis (e.g., eBPF, NetFlow)."""
        deps = []
        # This would integrate with eBPF tools like Cilium, Pixie, or cloud provider flow logs
        # For now, return empty - requires privileged access
        logger.info("Network discovery requires privileged access / eBPF integration")
        return deps

    # ============================================================
    # Merge and Apply
    # ============================================================
    def _merge_discovered(self, discovered: List[DiscoveredDependency]) -> List[DiscoveredDependency]:
        """Merge duplicate discoveries, keeping highest confidence."""
        merged: Dict[Tuple[str, str, DependencyType], DiscoveredDependency] = {}

        for dep in discovered:
            key = (dep.source_service, dep.target_service, dep.dependency_type)
            if key not in merged or dep.confidence > merged[key].confidence:
                merged[key] = dep

        return list(merged.values())

    def apply_discovered(self, discovered: List[DiscoveredDependency] = None, min_confidence: float = 0.5) -> int:
        """Apply discovered dependencies to the graph."""
        deps = discovered or self._discovered
        applied = 0

        for dep in deps:
            if dep.confidence < min_confidence:
                continue

            # Ensure nodes exist
            source_node = self.graph.get_node(dep.source_service)
            if not source_node:
                source_node = ServiceNode(
                    id=dep.source_service,
                    name=dep.source_service,
                    metadata={"discovered": True, "discovery_source": dep.source.name}
                )
                self.graph.add_node(source_node)

            target_node = self.graph.get_node(dep.target_service)
            if not target_node:
                target_node = ServiceNode(
                    id=dep.target_service,
                    name=dep.target_service,
                    metadata={"discovered": True, "discovery_source": dep.source.name}
                )
                self.graph.add_node(target_node)

            # Add edge
            edge = DependencyEdge(
                source_id=dep.source_service,
                target_id=dep.target_service,
                dependency_type=dep.dependency_type,
                weight=dep.confidence,
                is_critical=dep.confidence > 0.7,
                metadata={"discovery": dep.evidence, "confidence": dep.confidence}
            )
            self.graph.add_edge(edge)
            applied += 1

        return applied

    # ============================================================
    # Continuous Discovery
    # ============================================================
    async def start_continuous_discovery(self, interval_seconds: int = 300) -> None:
        """Start continuous background discovery."""
        if self._running:
            return
        self._running = True
        self._discovery_task = asyncio.create_task(self._discovery_loop(interval_seconds))
        logger.info(f"Started continuous discovery with {interval_seconds}s interval")

    async def stop_continuous_discovery(self) -> None:
        """Stop continuous discovery."""
        self._running = False
        if self._discovery_task:
            self._discovery_task.cancel()
            try:
                await self._discovery_task
            except asyncio.CancelledError:
                pass
        logger.info("Stopped continuous discovery")

    async def _discovery_loop(self, interval: int) -> None:
        """Background discovery loop."""
        while self._running:
            try:
                discovered = await self.discover_all()
                self.apply_discovered(discovered)
                logger.info(f"Discovery cycle complete: {len(discovered)} dependencies found")
            except Exception as e:
                logger.error(f"Discovery cycle error: {e}")
            await asyncio.sleep(interval)

    # ============================================================
    # Export/Import
    # ============================================================
    def export_discovered(self, filepath: str) -> None:
        """Export discovered dependencies to file."""
        data = [
            {
                "source": d.source_service,
                "target": d.target_service,
                "type": d.dependency_type.value,
                "confidence": d.confidence,
                "source_name": d.source.name,
                "evidence": d.evidence,
                "discovered_at": d.discovered_at.isoformat(),
            }
            for d in self._discovered
        ]
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def load_discovered(self, filepath: str) -> List[DiscoveredDependency]:
        """Load discovered dependencies from file."""
        with open(filepath, 'r') as f:
            data = json.load(f)

        self._discovered = []
        for item in data:
            dep = DiscoveredDependency(
                source_service=item["source"],
                target_service=item["target"],
                dependency_type=DependencyType(item["type"]),
                confidence=item["confidence"],
                source=DiscoverySource(name=item["source_name"], type="imported"),
                evidence=item.get("evidence", {}),
                discovered_at=datetime.fromisoformat(item["discovered_at"]),
            )
            self._discovered.append(dep)

        return self._discovered