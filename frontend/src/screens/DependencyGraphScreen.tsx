import React, { useState, useEffect, useCallback } from 'react';

interface ServiceNode {
  id: string;
  name: string;
  namespace: string;
  version: string;
  status: string;
  health_score: number;
  endpoints: string[];
  tags: Record<string, string>;
  metadata: Record<string, any>;
  last_seen: number;
}

interface DependencyEdge {
  source: string;
  target: string;
  type: string;
  weight: number;
  is_critical: boolean;
  metadata: Record<string, any>;
  discovered_at: number;
  last_verified: number;
}

interface GraphData {
  version: number;
  nodes: ServiceNode[];
  edges: DependencyEdge[];
  stats: {
    node_count: number;
    edge_count: number;
    namespaces: string[];
  };
}

interface ImpactData {
  failed_service: string;
  failed_service_name: string;
  directly_impacted: number;
  total_downstream_impacted: number;
  upstream_dependencies: number;
  impact_details: Record<string, any>;
  cascade_risk: string;
}

interface HealthData {
  [nodeId: string]: number;
}

const STATUS_COLORS: Record<string, string> = {
  healthy: '#10b981',
  degraded: '#f59e0b',
  unhealthy: '#ef4444',
  unknown: '#6b7280',
};

const TYPE_COLORS: Record<string, string> = {
  http: '#3b82f6',
  grpc: '#8b5cf6',
  database: '#f59e0b',
  message_queue: '#ec4899',
  cache: '#06b6d4',
  external_api: '#84cc16',
  inferred: '#6b7280',
};

const DependencyGraphScreen: React.FC = () => {
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [impactData, setImpactData] = useState<ImpactData | null>(null);
  const [healthData, setHealthData] = useState<HealthData>({});
  const [selectedNode, setSelectedNode] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'graph' | 'impact' | 'health'>('graph');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [autoRefresh, setAutoRefresh] = useState(false);

  const fetchGraph = useCallback(async () => {
    try {
      const response = await fetch('/api/v1/dependency-graph');
      if (!response.ok) throw new Error('Failed to fetch graph');
      const data = await response.json();
      setGraphData(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchHealth = useCallback(async () => {
    try {
      const response = await fetch('/api/v1/dependency-graph/health');
      if (!response.ok) throw new Error('Failed to fetch health');
      const data = await response.json();
      setHealthData(data);
    } catch (err) {
      console.error('Health fetch error:', err);
    }
  }, []);

  const analyzeImpact = useCallback(async (nodeId: string) => {
    try {
      const response = await fetch(`/api/v1/dependency-graph/impact?failed_node_id=${nodeId}`);
      if (!response.ok) throw new Error('Failed to analyze impact');
      const data = await response.json();
      setImpactData(data);
      setViewMode('impact');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    }
  }, []);

  const runDiscovery = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/v1/dependency-graph/discover', { method: 'POST' });
      const data = await response.json();
      await fetchGraph();
      alert(`Discovery complete: ${data.discovered} dependencies found, ${data.applied} applied`);
    } catch (err) {
      alert(`Discovery failed: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGraph();
    fetchHealth();
  }, [fetchGraph, fetchHealth]);

  useEffect(() => {
    if (!autoRefresh) return;
    const interval = setInterval(() => {
      fetchGraph();
      fetchHealth();
    }, 10000);
    return () => clearInterval(interval);
  }, [autoRefresh, fetchGraph, fetchHealth]);

  const handleNodeClick = (nodeId: string) => {
    setSelectedNode(nodeId);
    analyzeImpact(nodeId);
  };

  const getNodeStatusColor = (status: string) => STATUS_COLORS[status] || STATUS_COLORS.unknown;

  const getEdgeTypeColor = (type: string) => TYPE_COLORS[type] || TYPE_COLORS.inferred;

  const renderGraphView = () => {
    if (!graphData) return <div className="text-center text-gray-500 py-8">No graph data</div>;

    const { nodes, edges, stats } = graphData;

    return (
      <div className="space-y-4">
        <div className="flex flex-wrap gap-2">
          {stats.namespaces.map(ns => (
            <span key={ns} className="px-2 py-1 bg-gray-100 rounded text-sm">{ns}</span>
          ))}
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50">
                <th className="px-4 py-2 text-left">Service</th>
                <th className="px-4 py-2 text-left">Namespace</th>
                <th className="px-4 py-2 text-left">Status</th>
                <th className="px-4 py-2 text-left">Health</th>
                <th className="px-4 py-2 text-left">Dependencies</th>
                <th className="px-4 py-2 text-left">Dependents</th>
                <th className="px-4 py-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {nodes.map(node => {
                const outgoingEdges = edges.filter(e => e.source === node.id);
                const incomingEdges = edges.filter(e => e.target === node.id);
                const healthScore = healthData[node.id] ?? node.health_score;

                return (
                  <tr key={node.id} className={selectedNode === node.id ? 'bg-blue-50' : 'hover:bg-gray-50'}>
                    <td className="px-4 py-2">
                      <div className="font-medium">{node.name}</div>
                      <div className="text-xs text-gray-500">{node.id}</div>
                    </td>
                    <td className="px-4 py-2">{node.namespace}</td>
                    <td className="px-4 py-2">
                      <span
                        className="inline-flex items-center px-2 py-1 rounded text-xs font-medium"
                        style={{ backgroundColor: getNodeStatusColor(node.status) + '20', color: getNodeStatusColor(node.status) }}
                      >
                        <span className="w-2 h-2 rounded-full mr-1" style={{ backgroundColor: getNodeStatusColor(node.status) }} />
                        {node.status}
                      </span>
                    </td>
                    <td className="px-4 py-2">
                      <div className="flex items-center gap-2">
                        <div className="w-24 h-2 bg-gray-200 rounded overflow-hidden">
                          <div
                            className="h-full rounded"
                            style={{
                              width: `${healthScore * 100}%`,
                              backgroundColor: healthScore > 0.8 ? '#10b981' : healthScore > 0.4 ? '#f59e0b' : '#ef4444',
                            }}
                          />
                        </div>
                        <span className="text-xs font-mono">
                          {(healthScore * 100).toFixed(0)}%
                        </span>
                      </div>
                    </td>
                    <td className="px-4 py-2 text-sm text-gray-600">
                      {outgoingEdges.length} outgoing
                    </td>
                    <td className="px-4 py-2 text-sm text-gray-600">
                      {incomingEdges.length} incoming
                    </td>
                    <td className="px-4 py-2">
                      <button
                        onClick={() => handleNodeClick(node.id)}
                        className="px-3 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700"
                      >
                        Analyze Impact
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="mt-4 p-4 bg-gray-50 rounded">
          <h4 className="font-medium mb-2">Dependency Edges</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
            {edges.slice(0, 20).map((edge, idx) => (
              <div key={idx} className="flex items-center gap-2 px-3 py-2 bg-white rounded border">
                <span className="text-xs px-2 py-0.5 rounded" style={{ backgroundColor: getEdgeTypeColor(edge.type) + '20', color: getEdgeTypeColor(edge.type) }}>
                  {edge.type}
                </span>
                <span className="flex-1 text-sm truncate">
                  {nodes.find(n => n.id === edge.source)?.name || edge.source}
                </span>
                <span className="text-gray-400">→</span>
                <span className="flex-1 text-sm truncate">
                  {nodes.find(n => n.id === edge.target)?.name || edge.target}
                </span>
                <span className="text-xs text-gray-500">
                  {edge.is_critical ? '⚠ Critical' : 'Normal'}
                </span>
              </div>
            ))}
            {edges.length > 20 && (
              <div className="text-sm text-gray-500 col-span-full">
                ... and {edges.length - 20} more edges
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  const renderImpactView = () => {
    if (!impactData) return <div className="text-center text-gray-500 py-8">Select a service to analyze impact</div>;

    return (
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-medium">Failure Impact Analysis</h3>
          <button
            onClick={() => { setViewMode('graph'); setSelectedNode(null); setImpactData(null); }}
            className="px-3 py-1 text-sm bg-gray-200 rounded hover:bg-gray-300"
          >
            Back to Graph
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="p-4 bg-red-50 rounded border border-red-200">
            <div className="text-sm text-red-700">Failed Service</div>
            <div className="font-bold text-red-900">{impactData.failed_service_name}</div>
          </div>
          <div className="p-4 bg-orange-50 rounded border border-orange-200">
            <div className="text-sm text-orange-700">Directly Impacted</div>
            <div className="font-bold text-orange-900">{impactData.directly_impacted}</div>
          </div>
          <div className="p-4 bg-yellow-50 rounded border border-yellow-200">
            <div className="text-sm text-yellow-700">Total Downstream</div>
            <div className="font-bold text-yellow-900">{impactData.total_downstream_impacted}</div>
          </div>
          <div className="p-4 bg-blue-50 rounded border border-blue-200">
            <div className="text-sm text-blue-700">Upstream Dependencies</div>
            <div className="font-bold text-blue-900">{impactData.upstream_dependencies}</div>
          </div>
        </div>

        <div className={`p-4 rounded border ${
          impactData.cascade_risk === 'HIGH' ? 'bg-red-50 border-red-200' :
          impactData.cascade_risk === 'MEDIUM' ? 'bg-yellow-50 border-yellow-200' :
          'bg-green-50 border-green-200'
        }`}>
          <div className="flex items-center justify-between">
            <span className="font-medium">Cascade Risk: </span>
            <span className={`font-bold px-2 py-1 rounded text-sm ${
              impactData.cascade_risk === 'HIGH' ? 'bg-red-100 text-red-800' :
              impactData.cascade_risk === 'MEDIUM' ? 'bg-yellow-100 text-yellow-800' :
              'bg-green-100 text-green-800'
            }`}>
              {impactData.cascade_risk}
            </span>
          </div>
        </div>

        <div>
          <h4 className="font-medium mb-2">Downstream Impact Details</h4>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50">
                  <th className="px-4 py-2 text-left">Service</th>
                  <th className="px-4 py-2 text-left">Paths</th>
                  <th className="px-4 py-2 text-left">Critical Paths</th>
                  <th className="px-4 py-2 text-left">Shortest Path</th>
                  <th className="px-4 py-2 text-left">Current Status</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(impactData.impact_details).map(([svcId, details]) => (
                  <tr key={svcId} className="hover:bg-gray-50">
                    <td className="px-4 py-2">{details.service}</td>
                    <td className="px-4 py-2">{details.path_count}</td>
                    <td className="px-4 py-2">{details.critical_path_count}</td>
                    <td className="px-4 py-2">{details.shortest_path_length} hops</td>
                    <td className="px-4 py-2">
                      <span className="px-2 py-0.5 rounded text-xs" style={{ backgroundColor: STATUS_COLORS[details.status] + '20', color: STATUS_COLORS[details.status] }}>
                        {details.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  };

  const renderHealthView = () => {
    if (!graphData) return <div className="text-center text-gray-500 py-8">No graph data</div>;

    const { nodes } = graphData;

    return (
      <div className="space-y-4">
        <h3 className="text-lg font-medium">Dependency Health Scores</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50">
                <th className="px-4 py-2 text-left">Service</th>
                <th className="px-4 py-2 text-left">Namespace</th>
                <th className="px-4 py-2 text-left">Self Health</th>
                <th className="px-4 py-2 text-left">Calculated Health</th>
                <th className="px-4 py-2 text-left">Status</th>
                <th className="px-4 py-2 text-left">Upstream Dependencies</th>
              </tr>
            </thead>
            <tbody>
              {nodes.map(node => {
                const calculatedHealth = healthData[node.id] ?? node.health_score;
                const upstreamCount = graphData.edges.filter(e => e.target === node.id).length;

                return (
                  <tr key={node.id} className="hover:bg-gray-50">
                    <td className="px-4 py-2 font-medium">{node.name}</td>
                    <td className="px-4 py-2">{node.namespace}</td>
                    <td className="px-4 py-2">
                      <div className="w-24 h-2 bg-gray-200 rounded overflow-hidden">
                        <div
                          className="h-full rounded"
                          style={{
                            width: `${node.health_score * 100}%`,
                            backgroundColor: node.health_score > 0.8 ? '#10b981' : node.health_score > 0.4 ? '#f59e0b' : '#ef4444',
                          }}
                        />
                      </div>
                    </td>
                    <td className="px-4 py-2">
                      <div className="w-24 h-2 bg-gray-200 rounded overflow-hidden">
                        <div
                          className="h-full rounded"
                          style={{
                            width: `${calculatedHealth * 100}%`,
                            backgroundColor: calculatedHealth > 0.8 ? '#10b981' : calculatedHealth > 0.4 ? '#f59e0b' : '#ef4444',
                          }}
                        />
                      </div>
                    </td>
                    <td className="px-4 py-2">
                      <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                        calculatedHealth > 0.8 ? 'bg-green-100 text-green-800' :
                        calculatedHealth > 0.4 ? 'bg-yellow-100 text-yellow-800' :
                        'bg-red-100 text-red-800'
                      }`}>
                        {calculatedHealth > 0.8 ? 'Healthy' : calculatedHealth > 0.4 ? 'Degraded' : 'Unhealthy'}
                      </span>
                    </td>
                    <td className="px-4 py-2 text-sm text-gray-600">{upstreamCount} services</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    );
  };

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Service Dependency Graph</h1>
        <div className="flex items-center gap-4">
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={autoRefresh}
              onChange={(e) => setAutoRefresh(e.target.checked)}
              className="rounded"
            />
            Auto-refresh (10s)
          </label>
          <button
            onClick={runDiscovery}
            disabled={loading}
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
          >
            {loading ? 'Discovering...' : 'Run Discovery'}
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded text-red-700">
          {error}
        </div>
      )}

      <div className="flex gap-2 mb-4 border-b">
        <button
          onClick={() => setViewMode('graph')}
          className={`px-4 py-2 text-sm font-medium rounded-t ${viewMode === 'graph' ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'}`}
        >
          Graph View
        </button>
        <button
          onClick={() => setViewMode('impact')}
          className={`px-4 py-2 text-sm font-medium rounded-t ${viewMode === 'impact' ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'}`}
          disabled={!selectedNode}
        >
          Impact Analysis
        </button>
        <button
          onClick={() => setViewMode('health')}
          className={`px-4 py-2 text-sm font-medium rounded-t ${viewMode === 'health' ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'}`}
        >
          Health Scores
        </button>
      </div>

      <div className="bg-white rounded-lg border shadow-sm">
        {viewMode === 'graph' && renderGraphView()}
        {viewMode === 'impact' && renderImpactView()}
        {viewMode === 'health' && renderHealthView()}
      </div>
    </div>
  );
};

export default DependencyGraphScreen;