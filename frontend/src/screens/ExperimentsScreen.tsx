// Experiments & Evaluation - Screen 12
import { useState } from 'react';

export default function ExperimentsScreen() {
  const [tab, setTab] = useState<'Overview' | 'Experiment runs' | 'Evaluation reports' | 'Benchmarks'>('Overview');

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Experiments & evaluation</h1>
          <p>Measure the quality of autonomous operations.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <div style={{ display: 'flex', gap: 8 }}>
          {(['Overview', 'Experiment runs', 'Evaluation reports', 'Benchmarks'] as const).map(t => (
            <button
              key={t}
              className={`btn btn-sm ${tab === t ? 'btn-primary' : 'btn-ghost'}`}
              onClick={() => setTab(t)}
            >
              {t}
            </button>
          ))}
        </div>
        <button className="btn btn-primary btn-sm">New evaluation</button>
      </div>

      <div className="stat-grid stat-grid-4 mb-4">
        {[
          { label: 'DETECTION F1', val: '98.2%', sub: '↑ 1.4% vs baseline', col: 'val-green' },
          { label: 'ROOT CAUSE ACCURACY', val: '94.8%', sub: '↑ 3.2% vs baseline', col: 'val-white' },
          { label: 'REMEDIATION SUCCESS', val: '97.6%', sub: '243 / 249 actions', col: 'val-green' },
          { label: 'FALSE REMEDIATION', val: '0.4%', sub: 'Below 1% threshold', col: 'val-green' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`}>{s.val}</div>
            <div className="stat-sub">{s.sub}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, marginBottom: 16 }}>
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
            <div>
              <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Evaluation quality over time</div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>Weekly held-out benchmark · 2,400 labeled incidents</div>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <span className="badge badge-cyan">Agent v2.4</span>
              <span className="badge badge-neutral">Baseline</span>
            </div>
          </div>
          <svg viewBox="0 0 400 120" style={{ width: '100%', height: 120, marginTop: 8 }}>
            <line x1="0" y1="20" x2="400" y2="20" stroke="var(--border-subtle)" strokeDasharray="3 3" />
            <line x1="0" y1="60" x2="400" y2="60" stroke="var(--border-subtle)" strokeDasharray="3 3" />
            <line x1="0" y1="100" x2="400" y2="100" stroke="var(--border-subtle)" strokeDasharray="3 3" />
            <polyline points="10,90 80,82 150,84 220,62 290,50 360,36 395,28" fill="none" stroke="var(--accent-cyan)" strokeWidth="2" />
            <polyline points="10,95 80,92 150,90 220,88 290,84 360,78 395,76" fill="none" stroke="var(--text-muted)" strokeWidth="1.5" />
          </svg>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
            {['JAN 19', 'JAN 26', 'FEB 02', 'FEB 09', 'FEB 16', 'FEB 23'].map(d => <span key={d}>{d}</span>)}
          </div>
        </div>

        <div className="card">
          <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 14 }}>Quality & safety gates</div>
          {[
            { label: 'Detection precision', val: '99.1%', pct: 99, col: 'cyan' },
            { label: 'Detection recall', val: '97.4%', pct: 97, col: 'cyan' },
            { label: 'Rollback success', val: '100%', pct: 100, col: 'cyan' },
            { label: 'Mean time to detect', val: '2.8s', pct: 85, col: 'green' },
            { label: 'Mean time to resolve', val: '4m 32s', pct: 70, col: 'green' },
          ].map(g => (
            <div key={g.label} style={{ marginBottom: 12 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, marginBottom: 4 }}>
                <span style={{ color: 'var(--text-secondary)' }}>{g.label}</span>
                <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-primary)' }}>{g.val}</span>
              </div>
              <div className="progress-bar">
                <div className={`progress-fill ${g.col}`} style={{ width: `${g.pct}%` }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Experiment comparison</div>
          <button className="btn btn-ghost btn-sm">Compare selected</button>
        </div>
        <table className="data-table">
          <thead>
            <tr><th>Run / configuration</th><th>Detection F1</th><th>Root cause</th><th>MTTD</th><th>MTTR</th><th>Success</th><th>Report</th></tr>
          </thead>
          <tbody>
            {[
              { id: 'EVAL-0048 / Agent v2.4', f1: '98.2%', rc: '94.8%', mttd: '2.8s', mttr: '4m 32s', suc: '97.6%', rep: 'Current', col: 'var(--status-success)' },
              { id: 'EVAL-0047 / Agent v2.3', f1: '96.8%', rc: '91.6%', mttd: '3.4s', mttr: '5m 18s', suc: '95.1%', rep: 'Passed', col: 'var(--status-success)' },
              { id: 'EVAL-0046 / Rule-based baseline', f1: '89.4%', rc: '78.2%', mttd: '14.2s', mttr: '12m 40s', suc: '83.7%', rep: 'Baseline', col: 'var(--text-secondary)' },
            ].map(r => (
              <tr key={r.id}>
                <td><span className="mono">{r.id}</span></td>
                <td>{r.f1}</td>
                <td>{r.rc}</td>
                <td><span className="font-mono">{r.mttd}</span></td>
                <td><span className="font-mono">{r.mttr}</span></td>
                <td>{r.suc}</td>
                <td><span style={{ color: r.col, fontWeight: 500 }}>{r.rep}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
