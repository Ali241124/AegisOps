// Login Screen - Screen 20
interface Props { onLogin: () => void; }

export default function LoginScreen({ onLogin }: Props) {
  return (
    <div className="login-page">
      <div className="login-left">
        <div className="login-grid" />
        <div className="login-left-content">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 36, height: 36, background: 'var(--accent-cyan)', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: 18, color: '#000' }}>A</div>
            <span style={{ fontSize: 20, fontWeight: 700 }}>AegisOps</span>
          </div>
          <div className="login-tagline">
            Autonomy, with <span>accountability.</span>
          </div>
          <p style={{ marginTop: 16, fontSize: 14, color: 'var(--text-secondary)', maxWidth: 380, lineHeight: 1.6 }}>
            An intelligent protective layer for the systems your business depends on.
          </p>
          <div className="login-bullets">
            {[
              { n: '01', t: 'Observe everything.' },
              { n: '02', t: 'Understand the cause.' },
              { n: '03', t: 'Recover with confidence.' },
            ].map(b => (
              <div key={b.n} className="login-bullet">
                <span className="login-bullet-num">{b.n}</span>
                <span>{b.t}</span>
              </div>
            ))}
          </div>
        </div>
        <div style={{ position: 'relative', zIndex: 1, fontSize: 10, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', letterSpacing: '0.08em' }}>
          AUTONOMOUS AI OPERATIONS & SELF-HEALING PLATFORM
        </div>
      </div>
      <div className="login-right">
        <div className="login-form">
          <div style={{ marginBottom: 24 }}>
            <div style={{ fontSize: 10, fontFamily: 'var(--font-mono)', color: 'var(--accent-cyan)', letterSpacing: '0.08em', marginBottom: 16 }}>DEMO WORKSPACE</div>
            <h2>Welcome back</h2>
            <p>Sign in to your engineering control center.</p>
          </div>
          <button className="btn-sso" onClick={onLogin}>Continue with single sign-on</button>
          <div className="divider">or use your workspace account</div>
          <div className="form-field">
            <label className="form-label">Work email</label>
            <input className="form-input" placeholder="jamie@acme.example" type="email" />
          </div>
          <div className="form-field">
            <label className="form-label">Password</label>
            <input className="form-input" placeholder="••••••••••••" type="password" />
            <div style={{ textAlign: 'right', marginTop: 6, fontSize: 11, color: 'var(--text-muted)', cursor: 'pointer' }}>Forgot password?</div>
          </div>
          <button className="btn-login" onClick={onLogin}>Enter demo workspace →</button>
          <div style={{ textAlign: 'center', marginTop: 12, fontSize: 11, color: 'var(--text-muted)' }}>
            Protected by SSO · Role-based access · Encrypted sessions
          </div>
          <div style={{ marginTop: 32, fontSize: 11, color: 'var(--text-muted)', textAlign: 'center', lineHeight: 2 }}>
            This prototype uses demonstration data only.<br />
            <span style={{ color: 'var(--accent-cyan)', cursor: 'pointer' }}>Privacy</span>
            {' · '}
            <span style={{ color: 'var(--accent-cyan)', cursor: 'pointer' }}>Security</span>
            {' · '}
            <span style={{ color: 'var(--accent-cyan)', cursor: 'pointer' }}>Documentation</span>
          </div>
        </div>
      </div>
    </div>
  );
}
