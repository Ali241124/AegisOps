// Logs & Traces Screen
import { useState, useEffect } from 'react';
import { api } from '../api';

const DEFAULT_LOGS = [
  { ts: '09:42:08.114', level: 'ERROR', svc: 'payment-api', trace: 'tr_991a02', msg: 'ConnectionTimeoutException: HikariPool-1 - Connection is not available, request timed out after 5000ms.' },
  { ts: '09:42:07.842', level: 'WARN', svc: 'payment-api', trace: 'tr_991a01', msg: 'pool active=198 max=200 idle=0 pending=42' },
  { ts: '09:42:05.310', level: 'INFO', svc: 'fraud-detector', trace: 'tr_9919ff', msg: 'Inference completed in 92ms (model=v3.2)' },
  { ts: '09:42:01.009', level: 'WARN', svc: 'event-stream', trace: 'tr_9919e4', msg: 'Consumer group lag exceeded threshold: 14,200 messages' },
];

export default function LogsTracesScreen() {
  const [logs, setLogs] = useState(DEFAULT_LOGS);
  const [filter, setFilter] = useState('');
  const [level, setLevel] = useState('ALL');

  useEffect(() => {
    api.getTelemetryTraces(40).then(res => {
      if (res && res.spans && res.spans.length > 0) {
        setLogs(res.spans.map((s: any) => ({
          ts: s.start_time ? new Date(s.start_time * 1000).toISOString().substr(11, 12) : '09:42:08.114',
          level: s.status === 'ERROR' ? 'ERROR' : 'INFO',
          svc: s.service_name || s.name || 'core-agent',
          trace: s.trace_id ? s.trace_id.slice(0, 9) : 'tr_live',
          msg: s.attributes ? JSON.stringify(s.attributes) : `Trace executed on ${s.name || 'service'}`
        })));
      }
    });
  }, []);

  const filteredLogs = logs.filter(l =>
    (level === 'ALL' || l.level === level) &&
    (l.svc.toLowerCase().includes(filter.toLowerCase()) ||
     l.trace.toLowerCase().includes(filter.toLowerCase()) ||
     l.msg.toLowerCase().includes(filter.toLowerCase()))
  );

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Logs & Traces</h1>
          <p>Unified structured logs and distributed OpenTelemetry spans.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', gap: 10, marginBottom: 14 }}>
          <input className="search-input" placeholder="Filter by trace ID, service, or message..." style={{ flex: 1 }} value={filter} onChange={e => setFilter(e.target.value)} />
          <select className="select-input" value={level} onChange={e => setLevel(e.target.value)}>
            <option value="ALL">All levels</option>
            <option value="ERROR">ERROR</option>
            <option value="WARN">WARN</option>
            <option value="INFO">INFO</option>
          </select>
        </div>
        <div className="code-block">
          {filteredLogs.map((l, i) => (
            <div key={i} style={{ padding: '6px 0', borderBottom: i < filteredLogs.length - 1 ? '1px solid var(--border-subtle)' : 'none', display: 'flex', gap: 12 }}>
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
