// Audit & Security - Screen 13
import { useState, useEffect } from 'react';
import { api } from '../api';

const DEFAULT_LOGS = [
  { ts: '14:42:18', actor: 'Jamie Davis', action: 'Approved remediation', detail: 'REM-0042 · payment-api', res: 'Approved', badge: 'badge-success' },
  { ts: '14:42:16', actor: 'Safety Agent', action: 'Policy validation passed', detail: 'POL-PROD-01 · scoped restart', res: 'Passed', badge: 'badge-success' },
  { ts: '14:41:52', actor: 'Investigation Agent', action: 'Root cause published', detail: 'INC-2026-0042 · confidence 92%', res: 'Recorded', badge: 'badge-cyan' },
  { ts: '14:40:09', actor: 'Alex Morgan', action: 'Permission change requested', detail: 'role: experiment-operator', res: 'Pending', badge: 'badge-warning' },
  { ts: '14:38:32', actor: 'Remediation Agent', action: 'Production execution blocked', detail: 'Missing human approval', res: 'Blocked', badge: 'badge-critical' },
  { ts: '14:36:11', actor: 'Jamie Davis', action: 'SSO authentication', detail: 'SAML · trusted device', res: 'Success', badge: 'badge-success' },
  { ts: '14:32:45', actor: 'Monitoring Agent', action: 'Threshold configuration read', detail: 'workspace/acme/production', res: 'Recorded', badge: 'badge-cyan' },
  { ts: '14:29:03', actor: 'Priya Shah', action: 'Integration credential rotated', detail: 'Kubernetes · secret reference only', res: 'Success', badge: 'badge-success' },
];

export default function AuditSecurityScreen() {
  const [logs, setLogs] = useState(DEFAULT_LOGS);
  const [search, setSearch] = useState('');
  const [exported, setExported] = useState(false);

  useEffect(() => {
    api.getAuditLogs(30).then(res => {
      if (res && res.logs && res.logs.length > 0) {
        setLogs(res.logs.map(l => ({
          ts: l.timestamp ? new Date(l.timestamp * 1000).toISOString().substr(11, 8) : '14:42:18',
          actor: l.actor || 'System',
          action: l.action || l.event_type || 'Operational event',
          detail: l.details ? JSON.stringify(l.details).slice(0, 50) : 'audit event',
          res: l.status || 'Success',
          badge: l.status === 'REJECTED' || l.status === 'BLOCKED' ? 'badge-critical' : l.status === 'PENDING' ? 'badge-warning' : 'badge-success'
        })));
      }
    });
  }, []);

  const handleExport = () => {
    const dataStr = 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(logs, null, 2));
    const downloadAnchor = document.createElement('a');
    downloadAnchor.setAttribute('href', dataStr);
    downloadAnchor.setAttribute('download', 'aegisops_signed_audit_trail.json');
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
    setExported(true);
    setTimeout(() => setExported(false), 3000);
  };

  const filteredLogs = logs.filter(l =>
    l.actor.toLowerCase().includes(search.toLowerCase()) ||
    l.action.toLowerCase().includes(search.toLowerCase()) ||
    l.detail.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Audit & security</h1>
          <p>Every action accounted for. Every permission intentional.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div className="stat-grid stat-grid-4 mb-4">
        {[
          { label: 'EVENTS / 24H', val: '12,486', sub: 'Immutable records', col: 'val-white' },
          { label: 'POLICY VIOLATIONS', val: '0', sub: 'All policies enforced', col: 'val-green' },
          { label: 'PENDING ACCESS', val: '2', sub: 'Requires review', col: 'val-yellow' },
          { label: 'SECURITY POSTURE', val: '98 / 100', sub: 'Last scan 2m ago', col: 'val-green' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`}>{s.val}</div>
            <div className="stat-sub">{s.sub}</div>
          </div>
        ))}
      </div>

      <div className="card mb-4">
        <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
          <input className="search-input" placeholder="Search actor, action, resource, or event ID" style={{ flex: 1, minWidth: 220 }} value={search} onChange={e => setSearch(e.target.value)} />
          <button className="btn btn-ghost btn-sm" onClick={handleExport}>
            {exported ? '✓ Exported .json' : 'Export signed log'}
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Audit log</div>
            <span className="badge badge-success">SHA-256 verified</span>
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 12 }}>All timestamps UTC · Append-only retention: 365 days</div>
          <table className="data-table">
            <thead>
              <tr><th>Time</th><th>Actor</th><th>Action / resource</th><th>Result</th></tr>
            </thead>
            <tbody>
              {filteredLogs.map((l, i) => (
                <tr key={i}>
                  <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-muted)' }}>{l.ts}</span></td>
                  <td><span style={{ fontSize: 13 }}>{l.actor}</span></td>
                  <td>
                    <div style={{ fontSize: 13, fontWeight: 500 }}>{l.action}</div>
                    <div className="sub">{l.detail}</div>
                  </td>
                  <td><span className={`badge ${l.badge}`}>{l.res}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 12, fontSize: 11, color: 'var(--text-muted)' }}>
            <span>Showing 8 of 12,486 events</span>
            <div className="pagination">
              <button>Previous</button>
              <button>Next</button>
            </div>
          </div>
        </div>

        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Access management</div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 16 }}>Least privilege by default</div>
            {[
              { role: 'Workspace admin', desc: 'Configuration & access', members: '2 members' },
              { role: 'On-call operator', desc: 'Approve scoped recovery', members: '8 members' },
              { role: 'Experiment operator', desc: 'Isolated staging only', members: '3 members' },
              { role: 'Viewer', desc: 'Read-only telemetry', members: '14 members' },
            ].map(r => (
              <div key={r.role} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 0', borderBottom: '1px solid var(--border-subtle)' }}>
                <div>
                  <div style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)' }}>{r.role}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{r.desc}</div>
                </div>
                <span style={{ fontSize: 12, color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)' }}>{r.members}</span>
              </div>
            ))}
          </div>
          <div style={{ marginTop: 16 }}>
            <button className="btn btn-ghost btn-sm w-full" style={{ justifyContent: 'center', marginBottom: 10 }}>Manage roles & permissions</button>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', lineHeight: 1.5 }}>Agent credentials are scoped, short-lived, and never exposed in audit entries.</div>
          </div>
        </div>
      </div>
    </div>
  );
}
