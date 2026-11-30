// LLMOps Monitoring - Screen 08
export default function LLMOpsScreen() {
  const traces = [
    { id: 'req_8f2a91', model: 'Claude Sonnet', provider: 'Anthropic', prompt: 'incident-analysis · 12 messages', lat: '842 ms', tokens: '2,418', status: 'Success' },
    { id: 'req_8f2a90', model: 'GPT-4.1', provider: 'OpenAI', prompt: 'remediation-plan · 8 messages', lat: '1,204 ms', tokens: '3,126', status: 'Success' },
    { id: 'req_8f2a8f', model: 'Llama 3.3', provider: 'Ollama', prompt: 'log-summary · 4 messages', lat: '612 ms', tokens: '1,842', status: 'Success' },
  ];

  function Sparkline({ color }: { color: string }) {
    const pts = Array.from({ length: 12 }, (_, i) => ({ x: i * 17, y: 30 + Math.cos(i * 0.6) * 15 }));
    const d = pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x},${p.y}`).join(' ');
    return <svg viewBox="0 0 200 60" style={{ width: '100%', height: 50 }}><path d={d} fill="none" stroke={color} strokeWidth="1.5" /></svg>;
  }

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>LLMOps monitoring</h1>
          <p>Observe every request. Govern every model.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div className="stat-grid mb-4" style={{ gridTemplateColumns: 'repeat(5,1fr)' }}>
        {[
          { label: 'Requests today', val: '128.4k', col: 'val-white' },
          { label: 'Response latency', val: '842 ms', col: 'val-white' },
          { label: 'Tokens consumed', val: '18.2M', col: 'val-white' },
          { label: 'Error rate', val: '0.12%', col: 'val-green' },
          { label: 'Estimated cost', val: '$284.62', col: 'val-white' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`} style={{ fontSize: 22 }}>{s.val}</div>
          </div>
        ))}
      </div>

      {/* Provider status */}
      <div className="card mb-4">
        <div style={{ display: 'flex', alignItems: 'center', gap: 24 }}>
          <div className="inline-label">PROVIDERS</div>
          {[
            { name: 'Ollama', avail: '99.98% availability' },
            { name: 'OpenAI', avail: '99.99% availability' },
            { name: 'Anthropic', avail: '99.97% availability' },
          ].map(p => (
            <div key={p.name} style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              <span style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--status-success)', display: 'inline-block' }} />
              <span style={{ fontSize: 13, fontWeight: 500, color: 'var(--accent-cyan)' }}>{p.name}</span>
              <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>{p.avail}</span>
            </div>
          ))}
          <div style={{ marginLeft: 'auto', fontSize: 12, color: 'var(--text-secondary)' }}>Response quality <strong style={{ color: 'var(--accent-cyan)' }}>4.7 / 5</strong></div>
        </div>
      </div>

      {/* Charts */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 16, marginBottom: 16 }}>
        {[
          { title: 'Request volume', sub: '128.4k / day', color: 'var(--accent-cyan)' },
          { title: 'Latency distribution', sub: 'p50 842 ms · p99 2.1s', color: 'var(--status-success)' },
          { title: 'Token consumption', sub: '18.2M tokens · +8.4%', color: 'var(--accent-blue)' },
        ].map(c => (
          <div key={c.title} className="card">
            <div style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>{c.title}</div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4 }}>{c.sub}</div>
            <Sparkline color={c.color} />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              <span>00:00</span><span>12:00</span><span>Now</span>
            </div>
          </div>
        ))}
      </div>

      {/* Trace explorer */}
      <div className="card mb-4">
        <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12 }}>LLM trace explorer</div>
        <table className="data-table">
          <thead>
            <tr><th>Request ID</th><th>Model / provider</th><th>Prompt / response metadata</th><th>Latency</th><th>Tokens</th><th>Status</th></tr>
          </thead>
          <tbody>
            {traces.map(t => (
              <tr key={t.id}>
                <td><span className="mono">{t.id}</span></td>
                <td><span style={{ fontSize: 12 }}>{t.model} / {t.provider}</span></td>
                <td><span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{t.prompt}</span></td>
                <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: 12 }}>{t.lat}</span></td>
                <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: 12 }}>{t.tokens}</span></td>
                <td><span style={{ color: 'var(--status-success)', fontWeight: 500 }}>{t.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Privacy notice */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Trace privacy by design</div>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>Prompt payloads are redacted. Credentials are stored securely and never displayed in traces.</div>
            <div style={{ marginTop: 8, fontSize: 11, fontFamily: 'var(--font-mono)' }}>
              <span style={{ color: 'var(--status-success)' }}>PII masking enabled</span>
              {' · '}<span style={{ color: 'var(--accent-cyan)' }}>Metadata retention 30 days</span>
              {' · '}<span style={{ color: 'var(--accent-cyan)' }}>Token budgets enforced</span>
              {' · '}<span style={{ color: 'var(--status-success)' }}>Error trend 0.12% ↓ 0.04%</span>
            </div>
          </div>
          <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)', flexShrink: 0 }}>Inspect selected trace →</button>
        </div>
      </div>
    </div>
  );
}
