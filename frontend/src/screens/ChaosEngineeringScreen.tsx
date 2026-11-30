// Chaos Engineering - Screen 11
import { useState } from 'react';
import { api } from '../api';

const SCENARIOS = [
  { name: 'CPU stress', desc: 'Compute saturation', active: true },
  { name: 'Memory pressure', desc: 'Heap & OOM resilience' },
  { name: 'API latency', desc: 'Upstream delay tolerance' },
  { name: 'HTTP 500 errors', desc: 'Retry & circuit breakers' },
  { name: 'Container failure', desc: 'Pod replacement' },
  { name: 'DB connection failure', desc: 'Pool exhaustion' },
  { name: 'Data quality degradation', desc: 'Validation checks' },
  { name: 'Model degradation', desc: 'Prediction quality' },
];

export default function ChaosEngineeringScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const [selected, setSelected] = useState('CPU stress');
  const [requested, setRequested] = useState(false);

  const handleRequest = async () => {
    await api.injectFault({ fault_type: selected, target_service: 'payment-api-staging', duration_seconds: 120 });
    setRequested(true);
  };

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Chaos engineering</h1>
          <p>Build resilience through safe, controlled experiments.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      {/* Isolation banner */}
      <div className="alert-banner alert-success mb-4">
        <div style={{ color: 'var(--status-success)' }}>
          <div className="alert-label" style={{ color: 'var(--status-success)' }}>✓ ISOLATED ENVIRONMENT ONLY</div>
          <div style={{ color: 'var(--text-secondary)' }}>Fault injection is restricted to the approved staging sandbox. Production targets are blocked by policy.</div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.5fr 1fr', gap: 16 }}>
        {/* Scenarios */}
        <div className="card">
          <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Fault scenarios</div>
          <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 12 }}>Choose a controlled failure</div>
          {SCENARIOS.map(s => (
            <div
              key={s.name}
              onClick={() => setSelected(s.name)}
              style={{
                padding: '10px 12px', borderRadius: 8, marginBottom: 6, cursor: 'pointer',
                background: selected === s.name ? 'rgba(0,180,216,0.1)' : 'transparent',
                border: `1px solid ${selected === s.name ? 'rgba(0,180,216,0.35)' : 'transparent'}`,
                display: 'flex', justifyContent: 'space-between', alignItems: 'center'
              }}
            >
              <div>
                <div style={{ fontSize: 13, fontWeight: 500, color: selected === s.name ? 'var(--accent-cyan)' : 'var(--text-primary)' }}>{s.name}</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{s.desc}</div>
              </div>
              {selected === s.name && <span style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--accent-cyan)' }} />}
            </div>
          ))}
        </div>

        {/* Configure */}
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Configure experiment</div>
            <span className="badge badge-warning">Draft</span>
          </div>
          <div style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', marginBottom: 16 }}>CHAOS-2026-0019</div>

          <div className="form-field">
            <label className="form-label">Target service</label>
            <select className="select-input w-full"><option>payment-api-staging</option></select>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
            <div className="form-field">
              <label className="form-label">Failure type</label>
              <select className="select-input w-full" value={selected} onChange={e => setSelected(e.target.value)}>
                {SCENARIOS.map(s => <option key={s.name}>{s.name}</option>)}
              </select>
            </div>
            <div className="form-field">
              <label className="form-label">Environment</label>
              <select className="select-input w-full"><option>Staging sandbox</option></select>
            </div>
            <div className="form-field">
              <label className="form-label">Duration</label>
              <select className="select-input w-full"><option>120 seconds</option></select>
            </div>
            <div className="form-field">
              <label className="form-label">Intensity</label>
              <select className="select-input w-full"><option>60% CPU / 1 replica</option></select>
            </div>
          </div>

          <div style={{ marginTop: 12, marginBottom: 16 }}>
            <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>Safety restrictions</div>
            {[
              { text: 'Maximum blast radius: 1 replica', warn: false },
              { text: 'Abort if availability drops below 99%', warn: true },
              { text: 'Automatic cleanup after 120 seconds', warn: false },
              { text: 'Requires experiment operator permission', warn: false },
            ].map((r, i) => (
              <div key={i} style={{ fontSize: 12, color: r.warn ? 'var(--status-warning)' : 'var(--text-secondary)', marginBottom: 4 }}>
                ✓ {r.text}
              </div>
            ))}
          </div>

          {requested ? (
            <div style={{ background: 'rgba(63,185,80,0.1)', border: '1px solid rgba(63,185,80,0.3)', borderRadius: 8, padding: 12, textAlign: 'center', color: 'var(--status-success)', fontWeight: 600 }}>
              ✓ Experiment approval requested!
            </div>
          ) : (
            <button className="btn btn-primary w-full" style={{ justifyContent: 'center' }} onClick={handleRequest}>
              Review & request approval
            </button>
          )}
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 8 }}>Approval required before injection. No production access.</div>
          <div style={{ fontSize: 11, color: 'var(--status-warning)', marginTop: 2 }}>Emergency stop remains available throughout execution.</div>
        </div>

        {/* Latest experiment */}
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Latest experiment</div>
            <span className="badge badge-success">Passed</span>
          </div>
          <div style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', marginBottom: 12 }}>CHAOS-2026-0018</div>
          <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 2 }}>Container termination</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 14 }}>catalog-api · Staging · 21 Feb, 14:10 UTC</div>
          {[
            { label: 'Detection time', val: '2.4s' },
            { label: 'Investigation time', val: '8.1s' },
            { label: 'Remediation time', val: '12.8s' },
            { label: 'Full recovery', val: '26.2s' },
          ].map(r => (
            <div key={r.label} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, marginBottom: 8 }}>
              <span style={{ color: 'var(--text-secondary)' }}>{r.label}</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--text-primary)' }}>{r.val}</span>
            </div>
          ))}
          <div style={{ marginTop: 14, paddingTop: 12, borderTop: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>Experiment timeline</div>
            {[
              { ts: '14:10:00', msg: 'Fault injected', col: 'var(--accent-cyan)' },
              { ts: '14:10:02', msg: 'Anomaly detected', col: 'var(--accent-cyan)' },
              { ts: '14:10:10', msg: 'Container failure diagnosed', col: 'var(--accent-cyan)' },
              { ts: '14:10:23', msg: 'Replica replaced', col: 'var(--accent-cyan)' },
              { ts: '14:10:26', msg: 'Health verified · passed', col: 'var(--status-success)' },
            ].map((e, i) => (
              <div key={i} style={{ display: 'flex', gap: 10, fontSize: 12, marginBottom: 6 }}>
                <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', fontSize: 11 }}>{e.ts}</span>
                <span style={{ color: e.col }}>{e.msg}</span>
              </div>
            ))}
          </div>
          <button className="btn btn-ghost btn-sm w-full" style={{ justifyContent: 'center', marginTop: 12 }} onClick={() => onNavigate?.('experiments')}>Open evaluation report</button>
        </div>
      </div>
    </div>
  );
}
