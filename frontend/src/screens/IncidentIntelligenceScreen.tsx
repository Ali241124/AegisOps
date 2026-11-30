// Incident Intelligence - Screen 10
import { useState, useEffect } from 'react';
import { api } from '../api';

const DEFAULT_MEMORIES = [
  { id: 'INC-2026-0031', date: '18 FEB', title: 'Connection pool exhausted after release v2.8.0', svc: 'payment-api · PostgreSQL', fix: 'Expand pool + recycle unhealthy pods', match: '98% match', resolved: 'Resolved · 4m 12s' },
  { id: 'INC-2026-0018', date: '10 FEB', title: 'Database connections leaked by retry handler', svc: 'checkout-worker · PostgreSQL', fix: 'Roll back retry policy to approved version', match: '96% match', resolved: 'Resolved · 6m 08s' },
  { id: 'INC-2025-0296', date: '28 JAN', title: 'Payment latency linked to idle connections', svc: 'payment-api · PgBouncer', fix: 'Terminate approved idle-in-transaction sessions', match: '94% match', resolved: 'Resolved · 3m 42s' },
  { id: 'INC-2025-0271', date: '17 JAN', title: 'Order database saturation during traffic surge', svc: 'order-service · PostgreSQL', fix: 'Scale read replicas using reviewed runbook', match: '88% match', resolved: 'Resolved · 8m 19s' },
];

export default function IncidentIntelligenceScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const [query, setQuery] = useState('Database connection failures after deployment');
  const [memories, setMemories] = useState(DEFAULT_MEMORIES);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    api.getIncidentMemory().then(res => {
      if (res && res.records && res.records.length > 0) {
        setMemories(res.records.map((r: any) => ({
          id: r.id || 'INC-MEM',
          date: 'RECENT',
          title: r.title || r.summary || 'Historical Incident Pattern',
          svc: r.domain || 'Platform Core',
          fix: r.solution || r.root_cause || 'Automated mitigation verified',
          match: '96% match',
          resolved: 'Verified'
        })));
      }
    });
  }, []);

  const handleSearch = () => {
    setSearching(true);
    setTimeout(() => {
      setSearching(false);
      setMemories(DEFAULT_MEMORIES.filter(m =>
        m.title.toLowerCase().includes(query.toLowerCase()) ||
        m.svc.toLowerCase().includes(query.toLowerCase()) ||
        m.fix.toLowerCase().includes(query.toLowerCase())
      ));
    }, 400);
  };

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Incident intelligence</h1>
          <p>Every incident makes your operations smarter.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      {/* Search bar */}
      <div className="card mb-4">
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <span style={{ color: 'var(--text-muted)' }}>🔍</span>
          <input
            className="search-input"
            style={{ flex: 1, border: 'none', background: 'transparent', padding: '4px 0', fontSize: 14 }}
            value={query}
            onChange={e => setQuery(e.target.value)}
          />
          <span className="badge badge-cyan">Semantic search</span>
          <button className="btn btn-primary btn-sm" onClick={handleSearch} disabled={searching}>
            {searching ? 'Searching...' : 'Search memory'}
          </button>
        </div>
      </div>

      <div className="stat-grid stat-grid-4 mb-4">
        {[
          { label: 'INCIDENTS INDEXED', val: '1,284', sub: 'Last 90 days', col: 'val-white' },
          { label: 'REUSABLE STRATEGIES', val: '346', sub: 'Human reviewed', col: 'val-white' },
          { label: 'RECURRENCE RATE', val: '8.4%', sub: '↓ 3.1% this month', col: 'val-green' },
          { label: 'MEAN SIMILARITY', val: '94.2%', sub: 'Top 10 matches', col: 'val-white' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`}>{s.val}</div>
            <div className="stat-sub">{s.sub}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
            <div>
              <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Relevant incident memory</div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>6 results · Ranked by semantic similarity</div>
            </div>
            <select className="select-input"><option>All services ↓</option></select>
          </div>
          {memories.map((m, i) => (
            <div key={m.id} style={{
              padding: '12px 14px', borderRadius: 8, marginBottom: 8,
              background: i === 0 ? 'rgba(0,180,216,0.06)' : 'var(--bg-elevated)',
              border: `1px solid ${i === 0 ? 'rgba(0,180,216,0.3)' : 'var(--border-subtle)'}`,
              cursor: 'pointer'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                <span style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--accent-cyan)' }}>{m.id}</span>
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                  <span style={{ fontSize: 10, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>{m.date}</span>
                  <span className="badge badge-cyan">{m.match}</span>
                </div>
              </div>
              <div style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>{m.title}</div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6 }}>{m.svc}</div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 12 }}>
                <span style={{ color: 'var(--text-secondary)' }}>{m.fix}</span>
                <span style={{ color: 'var(--status-success)', fontFamily: 'var(--font-mono)', fontSize: 11 }}>{m.resolved}</span>
              </div>
            </div>
          ))}
        </div>

        {/* Memory snapshot */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div className="inline-label cyan mb-2">MEMORY SNAPSHOT</div>
            <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 8 }}>A proven recovery path</div>
            <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
              <span className="badge badge-success">98% similar</span>
              <span style={{ fontSize: 12, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>INC-2026-0031</span>
            </div>
            {[
              { label: 'Root cause', text: 'Release v2.8.0 raised worker concurrency without updating the database pool limit.', color: 'var(--text-primary)' },
              { label: 'Successful remediation', text: 'Recycled 2 unhealthy pods after pool validation. All actions were approved by an on-call operator.', color: 'var(--text-primary)' },
              { label: 'What did not work', text: 'Increasing request retries amplified saturation. The unsafe retry change was rejected.', color: 'var(--status-warning)' },
              { label: 'Recurrence pattern', text: '3 of 4 similar incidents followed a deployment.', color: 'var(--text-primary)' },
            ].map(s => (
              <div key={s.label} style={{ marginBottom: 14 }}>
                <div style={{ fontSize: 11, color: s.color === 'var(--status-warning)' ? 'var(--status-warning)' : 'var(--text-muted)', fontWeight: 600, marginBottom: 3 }}>{s.label}</div>
                <div style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.5 }}>{s.text}</div>
              </div>
            ))}
          </div>
          <button className="btn btn-primary w-full" style={{ justifyContent: 'center', marginTop: 12 }} onClick={() => onNavigate?.('ai-investigation')}>Use as investigation evidence</button>
        </div>
      </div>
    </div>
  );
}
