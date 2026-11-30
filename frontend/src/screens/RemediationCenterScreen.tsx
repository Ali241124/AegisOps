// Remediation Center - Screen 06
import { useState } from 'react';
import { api } from '../api';

export default function RemediationCenterScreen() {
  const [action, setAction] = useState<'approve' | 'reject' | 'stopped' | 'info' | null>(null);

  const handleDecision = async (decision: 'approve' | 'reject') => {
    await api.approveAction('INC-2026-0042', decision);
    setAction(decision);
  };

  const steps = [
    { n: '01', label: 'Validate policy', detail: 'RB-018 / PRD-SAFE-02' },
    { n: '02', label: 'Require approval', detail: 'Workspace operator' },
    { n: '03', label: 'Restart service', detail: 'Rolling restart · 1 pod' },
    { n: '04', label: 'Verify recovery', detail: 'Errors < 0.5% for 120s' },
    { n: '05', label: 'Complete or roll back', detail: 'Automatic rollback on failure' },
  ];

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Remediation center</h1>
          <p>Controlled recovery, with a human in command.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      {/* Stats */}
      <div className="stat-grid stat-grid-5 mb-4">
        {[
          { label: 'Pending approval', val: '03', col: 'val-yellow' },
          { label: 'Executing', val: '00', col: 'val-white' },
          { label: 'Successful', val: '142', col: 'val-green' },
          { label: 'Failed', val: '02', col: 'val-red' },
          { label: 'Rollbacks', val: '01', col: 'val-white' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`}>{s.val}</div>
          </div>
        ))}
      </div>

      {/* Safeguards banner */}
      <div className="alert-banner alert-cyan mb-4">
        <div>
          <div className="alert-label cyan" style={{ color: 'var(--accent-cyan)' }}>⊛ PRODUCTION SAFEGUARDS</div>
          <div>Scoped permissions · Human approval · Policy validation · Automatic rollback</div>
        </div>
        <button className="btn btn-danger btn-sm" style={{ marginLeft: 'auto', flexShrink: 0 }} onClick={() => setAction('stopped')}>Emergency stop</button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, marginBottom: 16 }}>
        {/* Recovery plan */}
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 16 }}>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Recommended recovery</div>
            <span className="badge badge-warning">Awaiting approval</span>
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginBottom: 12 }}>
            INC-2026-0042 &nbsp;/&nbsp; <code style={{ color: 'var(--accent-cyan)' }}>payment-api</code>
          </div>
          <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 8 }}>
            Restart the unhealthy payment-api service
          </div>
          <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 16, lineHeight: 1.6 }}>
            Root cause: unreleased database connections after deployment v2.8.1.<br />
            Restart one unhealthy pod at a time using runbook RB-018. Healthy replicas continue serving traffic. The restart contains impact; a code fix is still required.
          </div>
          {[
            { label: 'Risk score', val: '42 / 100 · Medium', valColor: 'var(--status-warning)' },
            { label: 'Expected outcome', val: 'Pool capacity restored', valColor: 'var(--status-success)' },
            { label: 'Permissions', val: 'k8s:restart · payment-api only', valColor: 'var(--text-primary)', mono: true },
            { label: 'Rollback', val: 'Available · previous ReplicaSet', valColor: 'var(--status-success)', mono: true },
          ].map(r => (
            <div key={r.label} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, marginBottom: 8 }}>
              <span style={{ color: 'var(--text-secondary)' }}>{r.label}</span>
              <span style={{ color: r.valColor, fontFamily: r.mono ? 'var(--font-mono)' : undefined, fontWeight: 500, fontSize: r.mono ? 12 : 13 }}>{r.val}</span>
            </div>
          ))}

          <div style={{ marginTop: 16 }}>
            <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 10 }}>Execution plan</div>
            {steps.map(s => (
              <div key={s.n} style={{ display: 'flex', gap: 12, marginBottom: 8, alignItems: 'center' }}>
                <span style={{ fontSize: 11, color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)', fontWeight: 600, minWidth: 20 }}>{s.n}</span>
                <span style={{ fontSize: 13, color: 'var(--text-primary)', flex: 1 }}>{s.label}</span>
                <span style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{s.detail}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Safety assessment + control */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div className="card">
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12 }}>Safety assessment</div>
            {[
              { text: 'Target service allowlisted', ok: true },
              { text: 'Blast radius: 1 pod / 3 replicas', ok: true },
              { text: 'Change window validated', ok: true },
              { text: 'Rollback plan available', ok: true },
              { text: 'Human approval required', ok: false, warn: true },
            ].map((item, i) => (
              <div key={i} style={{ fontSize: 13, color: item.warn ? 'var(--status-warning)' : 'var(--status-success)', marginBottom: 6 }}>
                {item.ok ? '✓' : '!'} {item.text}
              </div>
            ))}
            <div style={{ marginTop: 12, borderTop: '1px solid var(--border-subtle)', paddingTop: 12 }}>
              <div className="inline-label mb-2">RISK CLASSIFICATION</div>
              <div style={{ display: 'flex', gap: 8 }}>
                {['Low', 'Medium', 'High', 'Critical'].map(r => (
                  <span key={r} style={{ padding: '4px 10px', borderRadius: 4, fontSize: 12, fontWeight: 500, background: r === 'Medium' ? 'rgba(210,153,34,0.2)' : 'var(--bg-elevated)', color: r === 'Medium' ? 'var(--status-warning)' : 'var(--text-muted)', border: `1px solid ${r === 'Medium' ? 'rgba(210,153,34,0.4)' : 'var(--border-subtle)'}` }}>{r}</span>
                ))}
              </div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 8 }}>No agent can bypass production approval.</div>
            </div>
          </div>

          <div className="card">
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>You are in control</div>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 16 }}>
              Review the scoped plan before approving.<br />
              This is a simulation; no infrastructure is changed.
            </div>
            {action === 'approve' ? (
              <div style={{ background: 'rgba(63,185,80,0.1)', border: '1px solid rgba(63,185,80,0.3)', borderRadius: 8, padding: 12, textAlign: 'center', color: 'var(--status-success)', fontWeight: 600 }}>
                ✓ Remediation approved. Execution starting...
              </div>
            ) : action === 'reject' ? (
              <div style={{ background: 'rgba(248,81,73,0.1)', border: '1px solid rgba(248,81,73,0.3)', borderRadius: 8, padding: 12, textAlign: 'center', color: 'var(--status-critical)', fontWeight: 600 }}>
                ✗ Action rejected.
              </div>
            ) : action === 'stopped' ? (
              <div style={{ background: 'rgba(248,81,73,0.1)', border: '1px solid rgba(248,81,73,0.3)', borderRadius: 8, padding: 12, textAlign: 'center', color: 'var(--status-critical)', fontWeight: 600 }}>
                ⚠ Emergency stop activated. Execution halted.
              </div>
            ) : action === 'info' ? (
              <div style={{ background: 'rgba(0,180,216,0.1)', border: '1px solid rgba(0,180,216,0.3)', borderRadius: 8, padding: 12, textAlign: 'center', color: 'var(--accent-cyan)', fontWeight: 600 }}>
                ℹ Additional telemetry requested from Investigation Agent.
              </div>
            ) : (
              <>
                <button className="btn btn-primary w-full" style={{ marginBottom: 8, justifyContent: 'center' }} onClick={() => handleDecision('approve')}>
                  Review & approve →
                </button>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
                  <button className="btn btn-danger" style={{ justifyContent: 'center' }} onClick={() => handleDecision('reject')}>Reject</button>
                  <button className="btn btn-ghost" style={{ justifyContent: 'center' }} onClick={() => setAction('info')}>Request more information</button>
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
