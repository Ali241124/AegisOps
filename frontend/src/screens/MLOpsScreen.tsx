// MLOps Monitoring - Screen 07
export default function MLOpsScreen() {
  const models = [
    { name: 'fraud-detector', version: 'v3.2', fw: 'PyTorch', env: 'Production', status: 'Healthy', acc: '96.8%', f1: '0.94', lat: '92 ms', drift: 'Stable', statusColor: 'var(--status-success)', driftColor: 'var(--text-secondary)' },
    { name: 'churn-predictor', version: 'v2.4', fw: 'XGBoost', env: 'Production', status: 'Healthy', acc: '94.2%', f1: '0.91', lat: '24 ms', drift: 'Drift', statusColor: 'var(--status-success)', driftColor: 'var(--status-warning)' },
    { name: 'demand-forecast', version: 'v1.8', fw: 'TensorFlow', env: 'Staging', status: 'Healthy', acc: '92.7%', f1: '0.89', lat: '118 ms', drift: 'Stable', statusColor: 'var(--status-success)', driftColor: 'var(--text-secondary)' },
  ];

  function Sparkline({ color }: { color: string }) {
    const pts = Array.from({ length: 10 }, (_, i) => ({ x: i * 20, y: 30 + Math.sin(i) * 10 }));
    const d = pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x},${p.y}`).join(' ');
    return (
      <svg viewBox="0 0 190 60" style={{ width: '100%', height: 60 }}>
        <path d={d} fill="none" stroke={color} strokeWidth="1.5" />
      </svg>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>MLOps monitoring</h1>
          <p>Model performance, drift, and deployment health.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div className="stat-grid stat-grid-4 mb-4">
        {[
          { label: 'Deployed models', val: '08', col: 'val-white' },
          { label: 'Model health', val: '96.8%', col: 'val-green' },
          { label: 'Prediction latency', val: '92 ms', col: 'val-white' },
          { label: 'Drift alerts', val: '01', col: 'val-yellow' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`}>{s.val}</div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 16, marginBottom: 16 }}>
        {[
          { title: 'Evaluation metrics', sub: 'Accuracy 96.8% · F1 0.94', color: 'var(--accent-cyan)' },
          { title: 'Data & concept drift', sub: 'PSI 0.18 · Monitor threshold 0.20', color: 'var(--status-warning)' },
          { title: 'Prediction latency', sub: 'p50 92 ms · p99 184 ms', color: 'var(--status-success)' },
        ].map(c => (
          <div key={c.title} className="card">
            <div className="card-header">
              <span style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-primary)' }}>{c.title}</span>
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4 }}>{c.sub}</div>
            <Sparkline color={c.color} />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              <span>May 14</span><span>May 17</span><span>May 20</span>
            </div>
          </div>
        ))}
      </div>

      {/* Model inventory */}
      <div className="card mb-4">
        <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12 }}>Model inventory</div>
        <table className="data-table">
          <thead>
            <tr>
              <th>Model / version</th><th>Framework</th><th>Environment</th><th>Status</th><th>Accuracy</th><th>F1</th><th>Latency</th><th>Drift</th>
            </tr>
          </thead>
          <tbody>
            {models.map(m => (
              <tr key={m.name}>
                <td><div className="mono">{m.name} / {m.version}</div></td>
                <td>{m.fw}</td>
                <td>{m.env}</td>
                <td><span style={{ color: m.statusColor, fontWeight: 500 }}>● {m.status}</span></td>
                <td>{m.acc}</td>
                <td>{m.f1}</td>
                <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: 12 }}>{m.lat}</span></td>
                <td><span style={{ color: m.driftColor, fontWeight: 500 }}>{m.drift}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Detail */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <div className="card">
          <code style={{ fontSize: 15, fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--text-primary)' }}>fraud-detector / v3.2</code>
          <div style={{ display: 'flex', gap: 16, margin: '10px 0 12px', borderBottom: '1px solid var(--border-subtle)', paddingBottom: 10 }}>
            {['Metadata', 'Training history', 'Versions', 'Evaluation', 'Incidents'].map((t, i) => (
              <span key={t} style={{ fontSize: 12, cursor: 'pointer', color: i === 0 ? 'var(--accent-cyan)' : 'var(--text-muted)', borderBottom: i === 0 ? '1px solid var(--accent-cyan)' : 'none', paddingBottom: 4 }}>{t}</span>
            ))}
          </div>
          <div style={{ fontSize: 12, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginBottom: 12 }}>
            Trained May 18, 2026 · 2.4M samples · Dataset fraud_transactions_v12
          </div>
          <div style={{ display: 'flex', gap: 24, marginBottom: 16, fontFamily: 'var(--font-mono)', fontSize: 13 }}>
            {[['Precision', '0.95'], ['Recall', '0.93'], ['F1', '0.94']].map(([k, v]) => (
              <span key={k}><span style={{ color: 'var(--text-muted)' }}>{k}</span> {v}</span>
            ))}
            <span style={{ color: 'var(--text-secondary)' }}>Deployment: 3 / 3 replicas</span>
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)' }}>Compare versions</button>
            <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)' }}>Trigger evaluation</button>
            <button className="btn btn-ghost btn-sm" style={{ color: 'var(--status-warning)' }}>Request retraining</button>
            <button className="btn btn-ghost btn-sm">Roll back model</button>
          </div>
        </div>
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 10 }}>Release governance</div>
          <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>
            Approved: v3.2 · Candidate: v3.3<br /><br />
            Model promotion requires evaluation, owner approval, and deployment policy checks.
          </div>
          <button className="btn btn-primary btn-sm" style={{ width: '100%', justifyContent: 'center' }}>Deploy approved version →</button>
        </div>
      </div>
    </div>
  );
}
