// Integrations - Screen 14
import { useState } from 'react';

const INTEGRATIONS = [
  { name: 'Prometheus', cat: 'Monitoring', desc: 'Metrics collection and alert routing', status: 'Connected' },
  { name: 'Grafana', cat: 'Monitoring', desc: 'Operational dashboards and alert context', status: 'Connected' },
  { name: 'OpenTelemetry', cat: 'Monitoring', desc: 'Distributed traces, metrics, and context', status: 'Connected' },
  { name: 'Loki', cat: 'Monitoring', desc: 'Centralized application log aggregation', status: 'Demo' },
  { name: 'Docker', cat: 'Infrastructure', desc: 'Container lifecycle and runtime health', status: 'Connected' },
  { name: 'Kubernetes', cat: 'Infrastructure', desc: 'Cluster visibility and scoped orchestration', status: 'Connected' },
  { name: 'MLflow', cat: 'ML & AI', desc: 'Model registry, experiments, and lineage', status: 'Demo' },
  { name: 'Ollama', cat: 'ML & AI', desc: 'Private model inference and availability', status: 'Disconnected' },
  { name: 'PostgreSQL', cat: 'Data', desc: 'Database metrics and connection health', status: 'Connected' },
  { name: 'Redis', cat: 'Data', desc: 'Cache performance and memory metrics', status: 'Disconnected' },
  { name: 'GitHub', cat: 'Development', desc: 'Deployments, commits, and change events', status: 'Disconnected' },
];

export default function IntegrationsScreen() {
  const [cat, setCat] = useState('All integrations');
  const [search, setSearch] = useState('');

  const filtered = INTEGRATIONS.filter(i =>
    (cat === 'All integrations' || i.cat === cat) &&
    i.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Integrations</h1>
          <p>Connect your operational ecosystem.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div style={{ display: 'flex', gap: 10, alignItems: 'center', marginBottom: 16, flexWrap: 'wrap' }}>
        <input
          className="search-input"
          placeholder="Search integrations..."
          style={{ width: 240 }}
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
        {['All integrations', 'Monitoring', 'Infrastructure', 'ML & AI', 'Data', 'Development'].map(c => (
          <button
            key={c}
            className={`filter-btn ${cat === c ? 'active' : ''}`}
            onClick={() => setCat(c)}
          >
            {c}
          </button>
        ))}
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, color: 'var(--text-muted)', marginBottom: 12 }}>
        <span>{filtered.length} integrations</span>
        <span style={{ fontFamily: 'var(--font-mono)' }}>6 connected &nbsp;/&nbsp; 2 demo &nbsp;/&nbsp; 3 disconnected</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 16 }}>
        {filtered.map(item => (
          <div key={item.name} className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                <div>
                  <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>{item.name}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{item.cat}</div>
                </div>
                <span className={`badge ${item.status === 'Connected' ? 'badge-success' : item.status === 'Demo' ? 'badge-cyan' : 'badge-neutral'}`}>
                  {item.status}
                </span>
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 16 }}>{item.desc}</div>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button className={`btn btn-sm ${item.status === 'Disconnected' ? 'btn-primary' : 'btn-ghost'}`} style={{ flex: 1, justifyContent: 'center' }}>
                {item.status === 'Disconnected' ? 'Connect' : 'Configure'}
              </button>
              <button className="btn btn-ghost btn-sm">Documentation ↗</button>
            </div>
          </div>
        ))}

        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', borderStyle: 'dashed' }}>
          <div>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 6 }}>Build a custom integration</div>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)', lineHeight: 1.5 }}>Use webhooks or the AegisOps API with scoped credentials and auditable access.</div>
          </div>
          <button className="btn btn-ghost btn-sm" style={{ marginTop: 16, justifyContent: 'center' }}>Explore developer API ↗</button>
        </div>
      </div>
    </div>
  );
}
