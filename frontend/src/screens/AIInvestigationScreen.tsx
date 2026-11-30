// AI Investigation - Screen 04
export default function AIInvestigationScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const evidence = [
    { label: 'METRICS', title: 'DB connections 198 / 200', sub: 'Pool saturation at 99%' },
    { label: 'APPLICATION LOGS', title: 'ConnectionTimeoutException', sub: '142 errors in last 5 minutes' },
    { label: 'DISTRIBUTED TRACES', title: 'checkout → payment → db', sub: '218 ms database wait' },
    { label: 'RECENT DEPLOYMENT', title: 'payment-api v2.8.1', sub: 'Deployed 3 min before onset' },
    { label: 'RELATED INCIDENT', title: 'INC-2026-0018', sub: 'Similar pool leak · 96% match' },
  ];

  const timeline = [
    { ts: '09:41:12', label: 'Anomaly detected', agent: 'Monitoring' },
    { ts: '09:41:28', label: '248 traces correlated', agent: 'Investigation' },
    { ts: '09:41:46', label: 'Deployment linked', agent: 'ML Diagnosis' },
    { ts: '09:42:02', label: 'Root cause identified', agent: 'Investigation' },
    { ts: '09:42:08', label: 'Safety checks passed', agent: 'Safety' },
  ];

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>AI investigation</h1>
          <p>Follow the evidence. Understand the failure.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      {/* Stats */}
      <div className="stat-grid stat-grid-4 mb-4">
        {[
          { label: 'Incident', val: 'INC-2026-0042', col: 'val-red', mono: true },
          { label: 'Investigation', val: 'Diagnosed', col: 'val-cyan', mono: false },
          { label: 'Duration', val: '01m 24s', col: 'val-white', mono: true },
          { label: 'Root cause confidence', val: '92%', col: 'val-cyan', mono: false },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`} style={{ fontSize: s.mono ? 18 : 26, fontFamily: s.mono ? 'var(--font-mono)' : undefined }}>{s.val}</div>
          </div>
        ))}
      </div>

      {/* Main 3-col */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr 1fr', gap: 16, marginBottom: 16 }}>
        {/* Evidence workspace */}
        <div className="card">
          <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Evidence workspace</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 12 }}>6 sources · 248 trace spans</div>
          {evidence.map((e, i) => (
            <div key={i} style={{ padding: '10px 0', borderBottom: i < evidence.length - 1 ? '1px solid var(--border-subtle)' : 'none' }}>
              <div style={{ fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)', marginBottom: 3 }}>{e.label}</div>
              <div style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)' }}>{e.title}</div>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{e.sub}</div>
            </div>
          ))}
        </div>

        {/* Causal dependency map */}
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Causal dependency map</div>
            <span className="badge badge-cyan">Evidence-backed</span>
          </div>
          {/* Simplified dependency tree */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
            <div style={{ display: 'flex', gap: 16 }}>
              <div style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)', borderRadius: 6, padding: '10px 16px', textAlign: 'center', minWidth: 120 }}>
                <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-primary)' }}>Deployment v2.8.1</div>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>09:38:45 · pool config changed</div>
              </div>
              <div style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)', borderRadius: 6, padding: '10px 16px', textAlign: 'center', minWidth: 120 }}>
                <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-primary)' }}>Connection saturation</div>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>99% utilization · 142 timeouts</div>
              </div>
            </div>
            <div style={{ width: 2, height: 20, background: 'var(--border-subtle)' }} />
            <div style={{ background: 'rgba(248,81,73,0.1)', border: '1px solid rgba(248,81,73,0.4)', borderRadius: 8, padding: '14px 24px', textAlign: 'center', width: '70%' }}>
              <div style={{ fontSize: 10, fontFamily: 'var(--font-mono)', color: 'var(--status-critical)', letterSpacing: '0.08em', marginBottom: 4 }}>ROOT CAUSE / 92% CONFIDENCE</div>
              <div style={{ fontSize: 15, fontWeight: 700, color: 'var(--text-primary)' }}>Unreleased database connections</div>
            </div>
            <div style={{ width: 2, height: 20, background: 'var(--border-subtle)' }} />
            <div style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)', borderRadius: 6, padding: '10px 16px', textAlign: 'center' }}>
              <div style={{ fontSize: 12, fontWeight: 600, fontFamily: 'var(--font-mono)', color: 'var(--accent-cyan)' }}>payment-api</div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>Checkout errors elevated to 2.4%</div>
            </div>
          </div>
          <div style={{ marginTop: 16, paddingTop: 12, borderTop: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-secondary)', marginBottom: 6 }}>Alternative hypotheses</div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>Traffic spike <strong style={{ color: 'var(--text-secondary)' }}>6%</strong> &nbsp;·&nbsp; Database resource limit <strong style={{ color: 'var(--text-secondary)' }}>2%</strong></div>
            <div style={{ fontSize: 12, color: 'var(--accent-cyan)', marginTop: 6 }}>3 independent signals support this diagnosis.</div>
          </div>
        </div>

        {/* Why this happened */}
        <div className="card">
          <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 16 }}>Why this happened</div>
          {[
            { n: '01', label: 'WHAT', text: 'Payment requests timed out when the database pool reached capacity.' },
            { n: '02', label: 'WHY', text: 'v2.8.1 introduced a connection leak in the payment retry handler.' },
            { n: '03', label: 'IMPACT', text: 'payment-api and checkout-web. No data loss detected.' },
          ].map(r => (
            <div key={r.n} style={{ marginBottom: 14 }}>
              <div style={{ fontSize: 10, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', letterSpacing: '0.08em' }}>{r.n} / {r.label}</div>
              <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginTop: 4, lineHeight: 1.5 }}>{r.text}</div>
            </div>
          ))}
          <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: 10, fontFamily: 'var(--font-mono)', color: 'var(--status-warning)', letterSpacing: '0.08em', marginBottom: 6 }}>RECOMMENDED NEXT ACTION</div>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.5 }}>Restart the unhealthy service using approved runbook RB-018. A human must approve production execution.</div>
            <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)', marginTop: 10 }} onClick={() => onNavigate?.('remediation')}>Review remediation →</button>
          </div>
        </div>
      </div>

      {/* Timeline */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
          <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Investigation timeline</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>Click a finding to inspect its evidence</div>
        </div>
        <div style={{ display: 'flex', gap: 0 }}>
          {timeline.map((step, i) => (
            <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', position: 'relative' }}>
              {i < timeline.length - 1 && (
                <div style={{ position: 'absolute', top: 10, left: '50%', width: '100%', height: 1, background: 'var(--accent-cyan)', zIndex: 0 }} />
              )}
              <div style={{ width: 20, height: 20, borderRadius: '50%', background: 'var(--accent-cyan)', zIndex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#000' }} />
              </div>
              <div style={{ textAlign: 'center', marginTop: 8 }}>
                <div style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--accent-cyan)', fontWeight: 600 }}>{step.ts}</div>
                <div style={{ fontSize: 12, color: 'var(--text-primary)', marginTop: 2, fontWeight: 500 }}>{step.label}</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{step.agent}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
