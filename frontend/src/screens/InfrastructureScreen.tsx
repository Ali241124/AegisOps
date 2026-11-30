// Infrastructure Monitoring - Screen 02
import { useState, useEffect } from 'react';
import { api } from '../api';

const DEFAULT_SERVICES = [
  { name: 'payment-api', type: 'Kubernetes service', env: 'PROD', status: 'Degraded', cpu: '78%', mem: '82%', lat: '842ms', checked: '3s ago', statusColor: 'var(--status-critical)' },
  { name: 'auth-service', type: 'Kubernetes service', env: 'PROD', status: 'Healthy', cpu: '32%', mem: '48%', lat: '46ms', checked: '3s ago', statusColor: 'var(--status-success)' },
  { name: 'postgres-primary', type: 'PostgreSQL', env: 'PROD', status: 'Healthy', cpu: '45%', mem: '68%', lat: '18ms', checked: '3s ago', statusColor: 'var(--status-success)' },
  { name: 'event-stream', type: 'Kafka consumer', env: 'PROD', status: 'Warning', cpu: '54%', mem: '63%', lat: '164ms', checked: '3s ago', statusColor: 'var(--status-warning)' },
  { name: 'fraud-detector', type: 'ML inference', env: 'PROD', status: 'Healthy', cpu: '42%', mem: '68%', lat: '92ms', checked: '3s ago', statusColor: 'var(--status-success)' },
  { name: 'checkout-web', type: 'Web application', env: 'PROD', status: 'Healthy', cpu: '23%', mem: '41%', lat: '61ms', checked: '3s ago', statusColor: 'var(--status-success)' },
];

export default function InfrastructureScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const [services, setServices] = useState(DEFAULT_SERVICES);

  useEffect(() => {
    api.getInfrastructureServices().then(res => {
      if (res && res.services && res.services.length > 0) {
        setServices(res.services.map(s => ({
          ...s,
          mem: s.memory || '50%',
          lat: s.latency || '50ms',
          statusColor: s.status === 'Degraded' ? 'var(--status-critical)' : s.status === 'Warning' ? 'var(--status-warning)' : 'var(--status-success)'
        })));
      }
    });
  }, []);

  function MiniSparkline({ color }: { color: string }) {
    const pts = Array.from({ length: 12 }, (_, i) => ({ x: i * 17, y: 30 + Math.sin(i * 0.8) * 15 }));
    const d = pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x},${p.y}`).join(' ');
    return (
      <svg viewBox="0 0 190 60" style={{ width: '100%', height: 50 }}>
        <path d={d} fill="none" stroke={color} strokeWidth="1.5" />
      </svg>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Infrastructure monitoring</h1>
          <p>Real-time visibility across your infrastructure and dependencies.</p>
        </div>
        <div className="page-header-right">
          <span className="demo-badge">LIVE // ACTIVE</span>
        </div>
      </div>

      {/* Stats */}
      <div className="stat-grid stat-grid-4" style={{ gridTemplateColumns: 'repeat(7,1fr)' }}>
        {[
          { label: 'CPU utilization', val: '42%', col: 'val-white' },
          { label: 'Memory', val: '68%', col: 'val-white' },
          { label: 'Disk usage', val: '54%', col: 'val-white' },
          { label: 'Network', val: '1.8 GB/s', col: 'val-cyan' },
          { label: 'API latency', val: '128 ms', col: 'val-green' },
          { label: 'Error rate', val: '2.4%', col: 'val-red' },
          { label: 'DB connections', val: '198 / 200', col: 'val-red' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`} style={{ fontSize: 20 }}>{s.val}</div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 16, margin: '16px 0' }}>
        {[
          { title: 'Compute resources', sub: 'CPU 42% · Memory 68%', color: 'var(--accent-cyan)' },
          { title: 'Traffic & request volume', sub: '12.8k req/min · 1.8 GB/s', color: 'var(--status-success)' },
          { title: 'API response latency', sub: 'p50 128 ms · p99 842 ms', color: 'var(--status-warning)' },
        ].map(c => (
          <div key={c.title} className="card">
            <div className="card-header">
              <span className="card-title" style={{ fontSize: 14, color: 'var(--text-primary)', fontWeight: 600 }}>{c.title}</span>
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{c.sub}</div>
            <MiniSparkline color={c.color} />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              <span>08:45</span><span>09:15</span><span>09:45 UTC</span>
            </div>
          </div>
        ))}
      </div>

      {/* Service inventory + detail */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <div className="card">
          <div className="card-header">
            <div>
              <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Service inventory</div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>18 services · 3 require attention</div>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <input className="search-input" placeholder="Search services..." style={{ width: 160 }} />
              <select className="select-input"><option>All types ↓</option></select>
            </div>
          </div>
          <table className="data-table">
            <thead>
              <tr>
                <th>Service / type</th>
                <th>Env.</th>
                <th>Status</th>
                <th>CPU</th>
                <th>Memory</th>
                <th>Latency</th>
                <th>Checked</th>
              </tr>
            </thead>
            <tbody>
              {services.map(s => (
                <tr key={s.name}>
                  <td>
                    <div className="mono">{s.name}</div>
                    <div className="sub">{s.type}</div>
                  </td>
                  <td><span style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>{s.env}</span></td>
                  <td><span style={{ color: s.statusColor, fontWeight: 500, fontSize: 12 }}>● {s.status}</span></td>
                  <td><span style={{ fontSize: 12 }}>{s.cpu}</span></td>
                  <td><span style={{ fontSize: 12 }}>{s.mem}</span></td>
                  <td><span style={{ fontSize: 12, fontFamily: 'var(--font-mono)' }}>{s.lat}</span></td>
                  <td><span style={{ fontSize: 11, color: 'var(--text-muted)' }}>{s.checked}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 10, fontSize: 11, color: 'var(--text-muted)' }}>
            <span>Showing 6 of 18 services</span>
            <div style={{ display: 'flex', gap: 8 }}>
              {['←', '1', '2', '3', '→'].map(p => (
                <button key={p} style={{ background: p === '1' ? 'var(--accent-cyan-dim)' : 'transparent', border: '1px solid var(--border-subtle)', borderRadius: 4, padding: '2px 8px', cursor: 'pointer', color: p === '1' ? 'var(--accent-cyan)' : 'var(--text-muted)', fontSize: 11 }}>{p}</button>
              ))}
            </div>
          </div>
        </div>

        {/* Detail panel */}
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <code style={{ fontSize: 15, fontFamily: 'var(--font-mono)', color: 'var(--text-primary)', fontWeight: 600 }}>payment-api</code>
            <span className="badge badge-critical">Degraded</span>
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Kubernetes · prod-eu-west-1 · v2.8.1</div>
          <div style={{ display: 'flex', gap: 16, margin: '12px 0 8px', borderBottom: '1px solid var(--border-subtle)', paddingBottom: 8 }}>
            {['Overview', 'Metrics', 'Logs', 'Dependencies'].map((t, i) => (
              <span key={t} style={{ fontSize: 12, cursor: 'pointer', color: i === 0 ? 'var(--accent-cyan)' : 'var(--text-muted)', borderBottom: i === 0 ? '1px solid var(--accent-cyan)' : 'none', paddingBottom: 4 }}>{t}</span>
            ))}
          </div>
          <div className="inline-label" style={{ marginBottom: 8 }}>HEALTH HISTORY</div>
          <div style={{ display: 'flex', gap: 2, height: 20 }}>
            {Array.from({ length: 40 }, (_, i) => (
              <div key={i} style={{ flex: 1, background: i > 34 ? 'var(--status-critical)' : 'var(--status-success)', borderRadius: 1, opacity: 0.9 }} />
            ))}
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: 4 }}>
            <span>1 hour ago</span><span>Now</span>
          </div>
          <div style={{ marginTop: 14 }}>
            <div className="inline-label" style={{ marginBottom: 8 }}>LATEST EVENT</div>
            <div style={{ fontSize: 12, fontFamily: 'var(--font-mono)', color: 'var(--status-critical)' }}>09:41:12 Connection pool saturated</div>
            <div style={{ fontSize: 12, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', marginTop: 4 }}>09:38:45 Deployment v2.8.1 completed</div>
          </div>
          <div style={{ marginTop: 14 }}>
            <div className="inline-label" style={{ marginBottom: 8 }}>DEPENDENCIES</div>
            <div style={{ display: 'flex', gap: 8 }}>
              <span className="badge badge-critical">postgres-primary</span>
              <span className="badge badge-neutral">redis-cache</span>
            </div>
          </div>
          <div style={{ marginTop: 14 }}>
            <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)', fontSize: 12 }} onClick={() => onNavigate?.('incidents')}>Open incident INC-2026-0042 →</button>
          </div>
        </div>
      </div>
    </div>
  );
}
