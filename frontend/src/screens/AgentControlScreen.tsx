// Agent Control Center - Screen 05
export default function AgentControlScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const agents = [
    { key: 'O', label: 'O', name: 'Orchestrator Agent', status: 'Running', task: 'Coordinating incident response', model: 'GPT-4.1', duration: '01:24', statusColor: 'var(--status-success)', col: 1, row: 1, span: false },
    { key: 'M', label: 'M', name: 'Monitoring Agent', status: 'Running', task: 'Watching 18 service signals', model: 'Llama 3.3', duration: '01:24', statusColor: 'var(--status-success)', col: 0, row: 2, span: false },
    { key: 'I', label: 'I', name: 'Investigation Agent', status: 'Thinking', task: 'Correlating database failures', model: 'Claude Sonnet', duration: '01:24', statusColor: 'var(--accent-cyan)', col: 1, row: 2, span: false, active: true },
    { key: 'D', label: 'D', name: 'ML Diagnosis Agent', status: 'Completed', task: 'Anomaly signature matched', model: 'XGBoost v3', duration: '01:24', statusColor: 'var(--status-success)', col: 2, row: 2, span: false },
    { key: 'S', label: 'S', name: 'Safety Agent', status: 'Requires approval', task: 'Production scope validated', model: 'Policy engine', duration: '00:00', statusColor: 'var(--status-warning)', col: 0, row: 3, span: false },
    { key: 'R', label: 'R', name: 'Remediation Agent', status: 'Waiting', task: 'Approved action ready to run', model: 'GPT-4.1', duration: '00:00', statusColor: 'var(--text-muted)', col: 1, row: 3, span: false },
    { key: 'V', label: 'V', name: 'Verification Agent', status: 'Idle', task: 'Waiting for recovery signal', model: 'Llama 3.3', duration: '00:00', statusColor: 'var(--text-muted)', col: 2, row: 3, span: false },
  ];

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Agent control center</h1>
          <p>Seven specialized agents. One coordinated response.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      {/* Incident bar */}
      <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-lg)', padding: '12px 16px', marginBottom: 16, display: 'flex', alignItems: 'center', gap: 16 }}>
        <span style={{ fontSize: 11, color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)' }}>◆</span>
        <code style={{ fontFamily: 'var(--font-mono)', fontSize: 13, color: 'var(--text-primary)', fontWeight: 600 }}>INC-2026-0042</code>
        <span style={{ flex: 1, fontSize: 13, color: 'var(--text-secondary)' }}>Database Connection Pool Exhaustion</span>
        <span className="badge badge-cyan"><span style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--accent-cyan)', display: 'inline-block', marginRight: 4 }} />Workflow active</span>
        <button className="btn btn-ghost btn-sm">Agent configuration</button>
        <button className="btn btn-ghost btn-sm" style={{ color: 'var(--status-warning)', borderColor: 'rgba(210,153,34,0.4)' }}>Pause</button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        {/* Graph */}
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div className="inline-label">AUTONOMOUS RESPONSE GRAPH</div>
            <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>7 AGENTS / 1 WORKFLOW</span>
          </div>

          {/* Orchestrator */}
          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 16 }}>
            <div style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)', borderRadius: 8, padding: '12px 20px', textAlign: 'center', minWidth: 200 }}>
              <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginBottom: 2 }}>O</div>
              <div style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Orchestrator Agent</div>
              <span className="badge badge-success" style={{ fontSize: 10 }}>● Running</span>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 6 }}>Coordinating incident response</div>
              <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: 4 }}>GPT-4.1 / 01:24</div>
            </div>
          </div>

          {/* Connector */}
          <div style={{ width: 1, height: 20, background: 'var(--border-subtle)', margin: '0 auto', marginBottom: 16 }} />

          {/* Row 2 */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 12, marginBottom: 16 }}>
            {[agents[1], agents[2], agents[3]].map(a => (
              <div key={a.key} style={{ background: 'var(--bg-elevated)', border: `1px solid ${a.active ? 'var(--accent-cyan)' : 'var(--border-subtle)'}`, borderRadius: 8, padding: '12px 14px', boxShadow: a.active ? '0 0 0 1px rgba(0,180,216,0.2)' : 'none' }}>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginBottom: 2 }}>{a.label}</div>
                <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>{a.name}</div>
                <span style={{ fontSize: 11, color: a.statusColor, fontWeight: 500 }}>● {a.status}</span>
                <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>{a.task}</div>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: 4 }}>{a.model} / {a.duration}</div>
              </div>
            ))}
          </div>

          {/* Row 3 */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 12 }}>
            {[agents[4], agents[5], agents[6]].map(a => (
              <div key={a.key} style={{ background: 'var(--bg-elevated)', border: `1px solid ${a.status === 'Requires approval' ? 'rgba(210,153,34,0.4)' : 'var(--border-subtle)'}`, borderRadius: 8, padding: '12px 14px' }}>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginBottom: 2 }}>{a.label}</div>
                <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>{a.name}</div>
                <span style={{ fontSize: 11, color: a.statusColor, fontWeight: 500 }}>● {a.status}</span>
                <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>{a.task}</div>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: 4 }}>{a.model} / {a.duration}</div>
              </div>
            ))}
          </div>

          {/* Agent communication */}
          <div style={{ marginTop: 16, paddingTop: 14, borderTop: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 10 }}>Agent communication</div>
            {[
              { from: 'Investigation', to: 'Orchestrator', msg: 'Pool exhaustion confirmed. 92% confidence.', ts: '09:42:08' },
              { from: 'ML Diagnosis', to: 'Investigation', msg: 'Deployment anomaly correlation: 0.96', ts: '09:42:02' },
              { from: 'Safety', to: 'Remediation', msg: 'PRD-SAFE-02 passed. Human approval required.', ts: '09:41:58' },
            ].map((m, i) => (
              <div key={i} style={{ display: 'flex', gap: 10, marginBottom: 8, alignItems: 'flex-start' }}>
                <span style={{ fontSize: 10, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', flexShrink: 0, paddingTop: 1 }}>{m.ts}</span>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  <span style={{ color: 'var(--accent-cyan)', fontWeight: 500 }}>{m.from} → {m.to}</span>
                  <span style={{ color: 'var(--text-muted)' }}> · {m.msg}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Detail panel */}
        <div>
          <div className="card" style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)', marginBottom: 8 }}>INVESTIGATION AGENT</div>
            <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 4 }}>Following the evidence.</div>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>Correlates logs, metrics, traces, and deployments to isolate root causes.</div>
            <span className="badge badge-cyan">● Thinking</span>
            <div style={{ marginTop: 14 }}>
              <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 10 }}>Current execution</div>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>Analyzing database connection failures in payment-api.</div>
              {[
                { label: 'Model', val: 'Claude Sonnet' },
                { label: 'Execution duration', val: '01m 24s' },
                { label: 'Last activity', val: '2 seconds ago' },
                { label: 'Task success rate', val: '98.2%' },
                { label: 'Root cause confidence', val: '92%', valColor: 'var(--accent-cyan)' },
              ].map(r => (
                <div key={r.label} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, marginBottom: 8 }}>
                  <span style={{ color: 'var(--text-secondary)' }}>{r.label}</span>
                  <span style={{ fontFamily: 'var(--font-mono)', color: r.valColor ?? 'var(--text-primary)', fontWeight: 500 }}>{r.val}</span>
                </div>
              ))}
              <div style={{ display: 'flex', gap: 12, marginTop: 8 }}>
                {['Input / output', 'History', 'Logs'].map(t => (
                  <span key={t} style={{ fontSize: 12, color: 'var(--accent-cyan)', cursor: 'pointer' }}>{t}</span>
                ))}
              </div>
              <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)', marginTop: 12 }} onClick={() => onNavigate?.('ai-investigation')}>Inspect investigation →</button>
            </div>
          </div>

          {/* Workflow timeline */}
          <div className="card">
            <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12 }}>Workflow timeline</div>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 12 }}>
              {['Detect', 'Investigate', 'Diagnose', 'Approve', 'Verify'].map((step, i) => (
                <div key={step} style={{ display: 'flex', alignItems: 'center', gap: 8, flex: 1 }}>
                  <span style={{ fontSize: 11, color: i <= 1 ? 'var(--text-primary)' : 'var(--text-muted)', fontWeight: i <= 1 ? 500 : 400 }}>{step}</span>
                  {i < 4 && <div style={{ flex: 1, height: 2, background: i < 2 ? 'var(--accent-cyan)' : 'var(--border-subtle)', borderRadius: 1 }} />}
                </div>
              ))}
            </div>
            <div className="inline-label" style={{ marginBottom: 8 }}>TASK QUEUE</div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 12 }}>
              <span style={{ color: 'var(--text-secondary)' }}>01 &nbsp;Restart payment-api safely</span>
              <span style={{ color: 'var(--status-warning)' }}>Awaiting approval →</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
