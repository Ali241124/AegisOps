// Dashboard / Executive Overview - Screen 01
import { useState, useEffect } from 'react';
import { api } from '../api';

function MiniChart({ color, points }: { color: string; points: number[] }) {
  const max = Math.max(...points);
  const min = Math.min(...points);
  const range = max - min || 1;
  const w = 200, h = 60;
  const pts = points.map((p, i) => {
    const x = (i / (points.length - 1)) * w;
    const y = h - ((p - min) / range) * h * 0.8 - 4;
    return `${x},${y}`;
  }).join(' ');
  const area = `0,${h} ${pts} ${w},${h}`;
  return (
    <svg viewBox={`0 0 ${w} ${h}`} style={{ width: '100%', height: 60, display: 'block' }}>
      <defs>
        <linearGradient id={`g-${color}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity="0.25" />
          <stop offset="100%" stopColor={color} stopOpacity="0.02" />
        </linearGradient>
      </defs>
      <polygon points={area} fill={`url(#g-${color})`} />
      <polyline points={pts} fill="none" stroke={color} strokeWidth="1.5" />
    </svg>
  );
}

export default function DashboardScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const [, setTick] = useState(0);
  useEffect(() => { const t = setInterval(() => setTick(x => x + 1), 3000); return () => clearInterval(t); }, []);

  const [windowRange, setWindowRange] = useState('Last 24 hours');
  const [refreshing, setRefreshing] = useState(false);

  const handleRefresh = async () => {
    setRefreshing(true);
    await api.getIncidents();
    setTick(x => x + 1);
    setRefreshing(false);
  };
  const healthPoints = [98,97,99,99,98,96,94,91,88,89,92,96,97,99,99];
  const cpuPoints   = [38,40,41,42,43,41,42,44,43,42,41,43,42,42,42];
  const memPoints   = [62,64,65,67,66,65,67,68,67,68,69,68,67,68,68];

  return (
    <div>
      {/* Header */}
      <div className="page-header">
        <div className="page-header-left">
          <h1>Executive overview</h1>
          <p>Wednesday, May 20, 2026 · 09:42 UTC &nbsp;/ &nbsp;Your operational picture.</p>
        </div>
        <div className="page-header-right">
          <span className="demo-badge">LIVE // ACTIVE</span>
          <select className="select-input" value={windowRange} onChange={e => setWindowRange(e.target.value)} style={{ fontSize: 12, padding: '4px 24px 4px 10px' }}>
            <option>Last 24 hours</option>
            <option>Last 7 days</option>
            <option>Last 1 hour</option>
          </select>
          <button className="btn btn-ghost btn-sm" onClick={handleRefresh}>{refreshing ? 'Refreshing...' : '↻ Refresh'}</button>
        </div>
      </div>

      {/* Top stat row */}
      <div className="stat-grid stat-grid-5 mb-4">
        {/* System health - wide card */}
        <div className="stat-card" style={{ gridColumn: 'span 2', background: 'var(--bg-surface)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
            <div className="stat-label">SYSTEM HEALTH</div>
            <span className="badge badge-success"><span className="dot-status dot-green" style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--status-success)' }} />Operational · 15 of 18 healthy</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-end', gap: 16 }}>
            <div>
              <div className="stat-value val-white">83.3<span style={{ fontSize: 16, color: 'var(--text-muted)' }}> / 100</span></div>
              <div className="stat-sub">Protected. Observed.</div>
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ display: 'flex', gap: 2, alignItems: 'flex-end', height: 32 }}>
                {Array.from({ length: 32 }, (_, i) => {
                  const h = 60 + Math.random() * 40;
                  const col = i > 26 ? '#f85149' : i > 22 ? '#d29922' : '#3fb950';
                  return <div key={i} style={{ width: 4, height: `${h}%`, background: col, borderRadius: 1, opacity: 0.9 }} />;
                })}
              </div>
              <div style={{ fontSize: 10, color: 'var(--status-warning)', marginTop: 4, fontFamily: 'var(--font-mono)' }}>3 incidents need attention</div>
              <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Last sync 09:42:08 UTC</div>
            </div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Total services</div>
          <div className="stat-value val-white">18</div>
          <div className="stat-sub val-green">15 healthy / 3 degraded</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Active incidents</div>
          <div className="stat-value val-red">03</div>
          <div className="stat-sub"><span style={{ color: 'var(--status-critical)' }}>1 critical</span> · <span style={{ color: 'var(--status-warning)' }}>2 warning</span></div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Average MTTR</div>
          <div className="stat-value val-white">4m 12s</div>
          <div className="stat-sub val-green">↓ 28% vs last week</div>
        </div>
      </div>

      {/* Second stat row */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 12 }}>
        <div className="stat-card">
          <div className="stat-label">Agents active</div>
          <div className="stat-value val-cyan">07</div>
          <div className="stat-sub val-green">All agents available</div>
        </div>
        <div />
      </div>

      {/* Charts row */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr', gap: 16, marginBottom: 16 }}>
        <div className="card">
          <div className="card-header">
            <span className="card-title">Infrastructure health</span>
            <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>Last 24 hours</span>
          </div>
          <div className="stat-value val-white" style={{ marginBottom: 4 }}>99.94%<span style={{ fontSize: 13, color: 'var(--text-muted)', fontWeight: 400 }}> availability</span></div>
          <div style={{ position: 'relative' }}>
            <MiniChart color="var(--accent-cyan)" points={healthPoints} />
            <div style={{ position: 'absolute', top: 10, left: '42%', background: 'rgba(0,180,216,0.1)', border: '1px solid rgba(0,180,216,0.3)', borderRadius: 4, padding: '2px 6px', fontSize: 10, color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)' }}>Incident detected</div>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: 4 }}>
            {['00:00','06:00','12:00','18:00','Now'].map(t => <span key={t}>{t}</span>)}
          </div>
        </div>
        <div className="card">
          <div className="card-header">
            <span className="card-title">Resource utilization</span>
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 8 }}>
            <span>● CPU 42%</span> &nbsp; <span>● Memory 68%</span>
          </div>
          <MiniChart color="var(--accent-blue)" points={cpuPoints} />
          <MiniChart color="var(--status-success)" points={memPoints} />
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 6 }}>Disk 54% · Network 1.8 GB/s</div>
        </div>
        <div className="card">
          <div className="card-header">
            <span className="card-title">Incident distribution</span>
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 12 }}>24 incidents / last 7 days</div>
          {[
            { label: 'Critical', pct: 4, val: '01', color: 'var(--status-critical)' },
            { label: 'Warning', pct: 8, val: '02', color: 'var(--status-warning)' },
            { label: 'Resolved', pct: 88, val: '21', color: 'var(--status-success)' },
          ].map(r => (
            <div key={r.label} style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
              <span style={{ fontSize: 12, color: 'var(--text-secondary)', width: 60 }}>{r.label}</span>
              <div style={{ flex: 1, height: 6, background: 'var(--bg-elevated)', borderRadius: 3 }}>
                <div style={{ width: `${r.pct}%`, height: '100%', background: r.color, borderRadius: 3 }} />
              </div>
              <span style={{ fontSize: 12, fontFamily: 'var(--font-mono)', color: r.color, minWidth: 20 }}>{r.val}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Bottom row */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, marginBottom: 16 }}>
        {/* Active incidents */}
        <div className="card">
          <div className="card-header">
            <span className="card-title" style={{ fontSize: 15, color: 'var(--text-primary)', fontWeight: 600 }}>Active incidents</span>
            <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)' }} onClick={() => onNavigate?.('incidents')}>View all incidents →</button>
          </div>
          {[
            { id: 'INC-2026-0042', title: 'Database Connection Pool Exhaustion', svc: 'payment-api', sev: 'Critical', status: 'Investigating', sevColor: 'var(--status-critical)' },
            { id: 'INC-2026-0041', title: 'Elevated inference latency', svc: 'fraud-detector', sev: 'Warning', status: 'Investigating', sevColor: 'var(--status-warning)' },
            { id: 'INC-2026-0040', title: 'Consumer lag above threshold', svc: 'event-stream', sev: 'Warning', status: 'Investigating', sevColor: 'var(--status-warning)' },
          ].map(inc => (
            <div key={inc.id} onClick={() => onNavigate?.('ai-investigation')} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '10px 0', borderBottom: '1px solid var(--border-subtle)', cursor: 'pointer' }}>
              <div style={{ width: 3, height: 36, background: inc.sevColor, borderRadius: 2, flexShrink: 0 }} />
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{inc.id}</div>
                <div style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)' }}>{inc.title}</div>
              </div>
              <code style={{ fontSize: 11, color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)' }}>{inc.svc}</code>
              <span className={`badge badge-${inc.sev === 'Critical' ? 'critical' : 'warning'}`}>{inc.sev}</span>
              <span style={{ fontSize: 12, color: 'var(--accent-cyan)', cursor: 'pointer' }}>{inc.status} →</span>
            </div>
          ))}
        </div>

        {/* Autonomous activity */}
        <div className="card">
          <div className="card-header">
            <span className="card-title" style={{ fontSize: 15, color: 'var(--text-primary)', fontWeight: 600 }}>Autonomous activity</span>
            <span className="badge badge-success">7 online</span>
          </div>
          {[
            { agent: 'Investigation', task: 'Correlating 248 trace spans', ts: '09:42:02', dotClass: 'dot-cyan' },
            { agent: 'Safety', task: 'Production policy check passed', ts: '09:41:58', dotClass: 'dot-green' },
            { agent: 'Monitoring', task: 'Anomaly detected in payment-api', ts: '09:41:12', dotClass: 'dot-yellow' },
          ].map((a, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 10, padding: '10px 0', borderBottom: i < 2 ? '1px solid var(--border-subtle)' : 'none' }}>
              <span className={`dot-status ${a.dotClass}`} style={{ width: 7, height: 7, borderRadius: '50%', marginTop: 5, flexShrink: 0 }} />
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-primary)' }}>{a.agent}</div>
                <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{a.task}</div>
              </div>
              <span style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', flexShrink: 0 }}>{a.ts}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Operational brief */}
      <div className="ai-brief">
        <div className="ai-brief-label">OPERATIONAL BRIEF <span className="ts" style={{ marginLeft: 'auto', fontWeight: 400 }}>09:42 UTC</span></div>
        <p>One critical incident is contained. The payment-api pool limit was reached after deployment v2.8.1.</p>
        <p style={{ marginTop: 4, color: 'var(--text-muted)', fontSize: 12 }}>A restart recommendation is awaiting human approval. 142 successful remediations this month · 98.6% success · Model health 96.8%</p>
      </div>
    </div>
  );
}
