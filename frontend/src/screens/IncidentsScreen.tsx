// Incident Management - Screen 03
import { useState } from 'react';

const INCIDENTS = [
  { id: 'INC-2026-0042', title: 'Database Connection Pool Exhaustion', sev: 'Critical', svc: 'payment-api', detected: '09:41:12', agent: 'Investigation', status: 'Investigating', resolution: '–', sevColor: 'var(--status-critical)' },
  { id: 'INC-2026-0041', title: 'Elevated inference latency', sev: 'Warning', svc: 'fraud-detector', detected: '09:32:04', agent: 'ML Diagnosis', status: 'Diagnosed', resolution: '–', sevColor: 'var(--status-warning)' },
  { id: 'INC-2026-0040', title: 'Consumer lag above threshold', sev: 'Warning', svc: 'event-stream', detected: '09:18:36', agent: 'Investigation', status: 'Investigating', resolution: '–', sevColor: 'var(--status-warning)' },
  { id: 'INC-2026-0039', title: 'High pod restart count', sev: 'Medium', svc: 'auth-service', detected: '08:56:10', agent: 'Verification', status: 'Resolved', resolution: '3m 24s', sevColor: 'var(--status-success)' },
  { id: 'INC-2026-0038', title: 'Cache miss rate anomaly', sev: 'Low', svc: 'redis-cache', detected: '08:21:44', agent: 'Verification', status: 'Resolved', resolution: '2m 18s', sevColor: 'var(--status-success)' },
];

export default function IncidentsScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const [selected, setSelected] = useState<string | null>(null);
  const [search, setSearch] = useState('');
  const [sevFilter, setSevFilter] = useState('All');
  const [statusFilter, setStatusFilter] = useState('All');

  const filtered = INCIDENTS.filter(inc =>
    (sevFilter === 'All' || inc.sev === sevFilter) &&
    (statusFilter === 'All' || inc.status === statusFilter) &&
    (inc.title.toLowerCase().includes(search.toLowerCase()) || inc.id.toLowerCase().includes(search.toLowerCase()) || inc.svc.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Incident management</h1>
          <p>Detect, investigate, and resolve with a complete audit trail.</p>
        </div>
        <div className="page-header-right">
          <span className="demo-badge">DEMO DATA</span>
        </div>
      </div>

      {/* Stats */}
      <div className="stat-grid stat-grid-5 mb-4">
        {[
          { label: 'Total incidents', val: '24', col: 'val-white' },
          { label: 'Critical', val: '01', col: 'val-red' },
          { label: 'Open', val: '03', col: 'val-yellow' },
          { label: 'Investigating', val: '02', col: 'val-cyan' },
          { label: 'Resolved', val: '21', col: 'val-green' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`}>{s.val}</div>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div className="card mb-4">
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
          <input className="search-input" placeholder="Search incidents..." style={{ width: 200 }} value={search} onChange={e => setSearch(e.target.value)} />
          <select className="select-input" value={sevFilter} onChange={e => setSevFilter(e.target.value)}>
            <option value="All">Severity: All</option>
            <option value="Critical">Critical</option>
            <option value="Warning">Warning</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>
          <select className="select-input" value={statusFilter} onChange={e => setStatusFilter(e.target.value)}>
            <option value="All">Status: All</option>
            <option value="Investigating">Investigating</option>
            <option value="Diagnosed">Diagnosed</option>
            <option value="Resolved">Resolved</option>
          </select>
          {(sevFilter !== 'All' || statusFilter !== 'All' || search) && (
            <button className="btn btn-ghost btn-sm" onClick={() => { setSevFilter('All'); setStatusFilter('All'); setSearch(''); }}>Reset</button>
          )}
        </div>
      </div>

      {/* Table */}
      <div className="card mb-4">
        <table className="data-table">
          <thead>
            <tr>
              <th>Incident / title</th>
              <th>Severity</th>
              <th>Service</th>
              <th>Detected ↓</th>
              <th>Agent</th>
              <th>Status</th>
              <th>Resolution</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map(inc => (
              <tr key={inc.id} onClick={() => setSelected(inc.id)} style={{ background: selected === inc.id ? 'var(--bg-elevated)' : '' }}>
                <td>
                  <div className="mono" style={{ fontSize: 10 }}>{inc.id}</div>
                  <div style={{ fontWeight: 500 }}>{inc.title}</div>
                </td>
                <td><span style={{ color: inc.sevColor, fontWeight: 600, fontSize: 12 }}>● {inc.sev}</span></td>
                <td><code style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-secondary)' }}>{inc.svc}</code></td>
                <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: 12 }}>{inc.detected}</span></td>
                <td><span style={{ fontSize: 12 }}>{inc.agent}</span></td>
                <td>
                  <span style={{ color: inc.status === 'Resolved' ? 'var(--status-success)' : inc.status === 'Diagnosed' ? 'var(--status-warning)' : 'var(--accent-cyan)', fontWeight: 500, fontSize: 12 }}>
                    {inc.status}
                  </span>
                </td>
                <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-muted)' }}>{inc.resolution}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 10, fontSize: 11, color: 'var(--text-muted)' }}>
          <span>Showing 5 of 24 incidents · Demo environment</span>
          <div className="pagination">
            <button>← Previous</button>
            {[1,2,3].map(p => <button key={p} className={p === 1 ? 'active-page' : ''}>{p}</button>)}
            <button>Next →</button>
          </div>
        </div>
      </div>

      {/* Lifecycle + AI + Ownership */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: 16 }}>
        <div className="card">
          <div className="inline-label cyan mb-3">INCIDENT LIFECYCLE</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, overflowX: 'auto' }}>
            {[
              { label: 'Detected', done: true, active: false },
              { label: 'Investigating', done: false, active: true },
              { label: 'Diagnosed', done: false, active: false },
              { label: 'Awaiting approval', done: false, active: false },
              { label: 'Remediating', done: false, active: false },
              { label: 'Verifying', done: false, active: false },
              { label: 'Resolved', done: false, active: false },
            ].map((step, i, arr) => (
              <div key={step.label} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <div style={{
                    width: 10, height: 10, borderRadius: '50%',
                    background: step.done ? 'var(--status-success)' : step.active ? 'var(--accent-cyan)' : 'var(--bg-elevated)',
                    border: `2px solid ${step.done ? 'var(--status-success)' : step.active ? 'var(--accent-cyan)' : 'var(--border-subtle)'}`,
                  }} />
                  <span style={{ fontSize: 12, color: step.done ? 'var(--status-success)' : step.active ? 'var(--accent-cyan)' : 'var(--text-muted)', whiteSpace: 'nowrap', fontWeight: step.active ? 600 : 400 }}>
                    {step.label}
                  </span>
                </div>
                {i < arr.length - 1 && <span style={{ color: 'var(--text-muted)', fontSize: 12 }}>→</span>}
              </div>
            ))}
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
          <div className="card">
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>AI investigation in progress</div>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Database pool saturation correlates with deployment v2.8.1.</div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 6 }}>248 traces analyzed · 3 supporting evidence sources · 92% confidence</div>
            <div style={{ marginTop: 12 }}><button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)' }} onClick={() => onNavigate?.('ai-investigation')}>Open AI investigation →</button></div>
          </div>
          <div className="card">
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>Response ownership</div>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>Investigation Agent / on-call Jamie Davis</div>
            <div style={{ fontSize: 12, color: 'var(--status-warning)', marginTop: 6, fontWeight: 500 }}>Production changes require explicit approval.</div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: 6 }}>Runbook RB-018 · Policy PRD-SAFE-02</div>
          </div>
        </div>
      </div>
    </div>
  );
}
