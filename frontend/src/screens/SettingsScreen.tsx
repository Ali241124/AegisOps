// Settings - Screen 15
import { useState } from 'react';
import { api } from '../api';

const SECTIONS = [
  'General settings', 'Workspace configuration', 'Monitoring thresholds', 'Anomaly detection',
  'AI providers', 'Agent settings', 'Remediation policies', 'Approval requirements',
  'Notifications', 'Security settings', 'User management'
];

export default function SettingsScreen({ onNavigate }: { onNavigate?: (s: any) => void }) {
  const [activeSec, setActiveSec] = useState('General settings');
  const [saved, setSaved] = useState(false);

  const handleSave = async () => {
    await api.updateSettings({ workspace_name: 'Acme Engineering', sensitivity: 'Balanced' });
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Settings</h1>
          <p>Configure the boundaries of your autonomous workspace.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '220px 1fr', gap: 20 }}>
        {/* Left nav */}
        <div className="card" style={{ padding: '12px 0', height: 'fit-content' }}>
          <div style={{ padding: '4px 16px 8px', fontSize: 10, fontWeight: 600, color: 'var(--text-muted)', letterSpacing: '0.08em' }}>WORKSPACE</div>
          {SECTIONS.map(sec => (
            <div
              key={sec}
              onClick={() => setActiveSec(sec)}
              style={{
                padding: '8px 16px', fontSize: 13, cursor: 'pointer',
                color: activeSec === sec ? 'var(--accent-cyan)' : 'var(--text-secondary)',
                background: activeSec === sec ? 'var(--accent-cyan-dim)' : 'transparent',
                borderLeft: `2px solid ${activeSec === sec ? 'var(--accent-cyan)' : 'transparent'}`,
                fontWeight: activeSec === sec ? 500 : 400,
              }}
            >
              {sec}
            </div>
          ))}
          <div style={{ marginTop: 16, padding: '14px 16px 4px', borderTop: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>Enterprise plan</div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 2 }}>27 seats · SSO enabled</div>
            <span className="badge badge-success" style={{ marginTop: 8 }}>EU data residency</span>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 10, lineHeight: 1.4 }}>Configuration changes are recorded in the audit log.</div>
          </div>
        </div>

        {/* Right content */}
        <div>
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 16, fontWeight: 600, color: 'var(--text-primary)' }}>Workspace & operational guardrails</div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>Only workspace administrators can change production policies.</div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
            <div className="card">
              <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 14 }}>General</div>
              <div className="form-field">
                <label className="form-label">Workspace name</label>
                <input className="form-input" defaultValue="Acme Engineering" />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
                <div className="form-field">
                  <label className="form-label">Workspace ID</label>
                  <input className="form-input" defaultValue="acme-engineering" />
                </div>
                <div className="form-field">
                  <label className="form-label">Default timezone</label>
                  <input className="form-input" defaultValue="UTC +00:00" />
                </div>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 8 }}>
                <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>Region &nbsp;&nbsp;<strong style={{ color: 'var(--text-primary)' }}>Europe · eu-west-1</strong></span>
                <span className="badge badge-cyan">Enterprise</span>
              </div>
            </div>

            <div className="card">
              <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 14 }}>Monitoring & anomaly detection</div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
                <div className="form-field">
                  <label className="form-label">CPU warning threshold</label>
                  <input className="form-input" defaultValue="80%" />
                </div>
                <div className="form-field">
                  <label className="form-label">Memory warning threshold</label>
                  <input className="form-input" defaultValue="85%" />
                </div>
                <div className="form-field">
                  <label className="form-label">Detection sensitivity</label>
                  <select className="select-input w-full"><option>Balanced ↓</option></select>
                </div>
                <div className="form-field">
                  <label className="form-label">Observation interval</label>
                  <select className="select-input w-full"><option>15 seconds ↓</option></select>
                </div>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 8 }}>
                <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Adaptive baseline learning</span>
                <input type="checkbox" defaultChecked style={{ accentColor: 'var(--accent-cyan)', width: 16, height: 16 }} />
              </div>
            </div>

            <div className="card">
              <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 14 }}>AI providers & agent access</div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
                <div className="form-field">
                  <label className="form-label">Primary provider</label>
                  <select className="select-input w-full"><option>OpenAI ↓</option></select>
                </div>
                <div className="form-field">
                  <label className="form-label">Fallback provider</label>
                  <select className="select-input w-full"><option>Ollama · private ↓</option></select>
                </div>
              </div>
              <div className="form-field">
                <label className="form-label">Credential reference</label>
                <input className="form-input font-mono" defaultValue="vault://aegisops/providers/openai" style={{ fontSize: 12 }} />
              </div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 10 }}>Secrets are managed in your vault and never displayed.</div>
              <button className="btn btn-ghost btn-sm w-full" style={{ justifyContent: 'center' }} onClick={() => onNavigate?.('agent-control')}>Configure 7 agents</button>
            </div>

            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
                <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>Remediation & approval policy</div>
                <span className="badge badge-success">Enforced</span>
              </div>
              {[
                'Human approval for production',
                'Scoped, short-lived agent credentials',
                'Require rollback plan',
                'Emergency stop available',
              ].map(p => (
                <div key={p} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
                  <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{p}</span>
                  <input type="checkbox" defaultChecked style={{ accentColor: 'var(--accent-cyan)', width: 16, height: 16 }} />
                </div>
              ))}
              <div style={{ fontSize: 11, color: 'var(--status-warning)', marginTop: 8 }}>Agents cannot bypass these safety controls.</div>
            </div>
          </div>

          <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontSize: 12, color: 'var(--status-success)' }}>✓ SSO + MFA required &nbsp;&nbsp; <span style={{ color: 'var(--text-muted)' }}>27 workspace members · Alerts: Slack + email · Audit retention: 365 days</span></div>
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              {saved && <span style={{ fontSize: 12, color: 'var(--status-success)' }}>✓ Saved</span>}
              <button className="btn btn-ghost btn-sm" onClick={() => setSaved(false)}>Discard changes</button>
              <button className="btn btn-primary btn-sm" onClick={handleSave}>Save changes</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
