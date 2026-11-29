// Logs & Traces Screen
export default function LogsTracesScreen() {
  const logs = [
    { ts: '09:42:08.114', level: 'ERROR', svc: 'payment-api', trace: 'tr_991a02', msg: 'ConnectionTimeoutException: HikariPool-1 - Connection is not available, request timed out after 5000ms.' },
    { ts: '09:42:07.842', level: 'WARN', svc: 'payment-api', trace: 'tr_991a01', msg: 'pool active=198 max=200 idle=0 pending=42' },
    { ts: '09:42:05.310', level: 'INFO', svc: 'fraud-detector', trace: 'tr_9919ff', msg: 'Inference completed in 92ms (model=v3.2)' },
    { ts: '09:42:01.009', level: 'WARN', svc: 'event-stream', trace: 'tr_9919e4', msg: 'Consumer group lag exceeded threshold: 14,200 messages' },
  ];

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Logs & Traces</h1>
          <p>Unified structured logs and distributed OpenTelemetry spans.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">DEMO DATA</span></div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', gap: 10, marginBottom: 14 }}>
          <input className="search-input" placeholder="Filter by trace ID, service, or message..." style={{ flex: 1 }} />
          <select className="select-input"><option>All levels</option><option>ERROR</option><option>WARN</option></select>
        </div>
        <div className="code-block">
          {logs.map((l, i) => (
            <div key={i} style={{ padding: '6px 0', borderBottom: i < logs.length - 1 ? '1px solid var(--border-subtle)' : 'none', display: 'flex', gap: 12 }}>
              <span className="code-gray">{l.ts}</span>
              <span className={l.level === 'ERROR' ? 'code-red' : l.level === 'WARN' ? 'code-yellow' : 'code-cyan'} style={{ minWidth: 46 }}>{l.level}</span>
              <span className="code-cyan" style={{ minWidth: 110 }}>{l.svc}</span>
              <span className="code-gray" style={{ minWidth: 80 }}>{l.trace}</span>
              <span style={{ color: 'var(--text-primary)' }}>{l.msg}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
