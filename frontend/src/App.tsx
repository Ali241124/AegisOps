import React, { useState, useEffect, useRef } from 'react';
import screensContent from './data/screensContent.json';

interface ScreenData {
  title: string;
  icon: string;
  content: string;
  scripts: string[];
}

const SCREENS = screensContent as Record<string, ScreenData>;

const NAV_ITEMS = [
  { key: 'overview',          label: 'Operations Overview',       icon: 'dashboard' },
  { key: 'infrastructure',    label: 'Infrastructure Monitoring', icon: 'lan' },
  { key: 'incidents',         label: 'Incident Management',       icon: 'warning',      badge: 3 },
  { key: 'investigation',     label: 'AI Investigation',          icon: 'manage_search' },
  { key: 'orchestration',     label: 'Multi-Agent Orchestration', icon: 'account_tree' },
  { key: 'remediation',       label: 'Autonomous Remediation',    icon: 'build' },
  { key: 'ml_monitoring',     label: 'ML Model Monitoring',       icon: 'model_training' },
  { key: 'llm_observability', label: 'LLM Observability',         icon: 'psychology' },
  { key: 'pipeline',          label: 'Data Pipeline Monitoring',  icon: 'schema' },
  { key: 'chaos',             label: 'Chaos Engineering',         icon: 'bolt' },
  { key: 'memory',            label: 'Incident Intelligence & Mem.', icon: 'memory' },
  { key: 'experiments',       label: 'Experiments & Evaluation',  icon: 'science' },
  { key: 'audit_security',    label: 'Audit Logs & Security',     icon: 'security' },
  { key: 'integrations',      label: 'Integrations Center',       icon: 'hub' },
  { key: 'settings',          label: 'Settings & Configuration',  icon: 'settings' },
];

/** Re-run inline scripts whenever screen content changes */
function useRunScripts(contentRef: React.RefObject<HTMLDivElement | null>, scripts: string[], key: string) {
  useEffect(() => {
    if (!contentRef.current) return;
    scripts.forEach((code) => {
      try {
        const fn = new Function(code); // eslint-disable-line no-new-func
        fn();
      } catch {
        // script may rely on DOM not ready yet - retry once
        setTimeout(() => {
          try { new Function(code)(); } catch {} // eslint-disable-line no-new-func
        }, 100);
      }
    });
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps
}

export const App: React.FC = () => {
  const [activeKey, setActiveKey] = useState<string>(() => {
    const hash = window.location.hash.replace('#/', '').replace('#', '');
    return SCREENS[hash] ? hash : 'overview';
  });

  const contentRef = useRef<HTMLDivElement>(null);
  const screen = SCREENS[activeKey] || SCREENS['overview'];

  useRunScripts(contentRef, screen.scripts, activeKey);

  // Sync hash <-> state
  useEffect(() => {
    window.location.hash = `#/${activeKey}`;
  }, [activeKey]);

  useEffect(() => {
    const onHash = () => {
      const h = window.location.hash.replace('#/', '').replace('#', '');
      if (SCREENS[h] && h !== activeKey) setActiveKey(h);
    };
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, [activeKey]);

  // Intercept clicks on <a> tags inside screen content
  useEffect(() => {
    const el = contentRef.current;
    if (!el) return;
    const handleClick = (e: MouseEvent) => {
      const anchor = (e.target as Element).closest('a');
      if (!anchor) return;
      const href = anchor.getAttribute('href');
      if (!href || href.startsWith('http') || href.startsWith('//') || href === '#') return;
      // Map href to screen key
      const raw = href.replace('.html', '').replace('../', '').replace('#/', '').replace('#', '').trim().toLowerCase();
      const aliasMap: Record<string, string> = {
        'ml-monitoring': 'ml_monitoring',
        'llm-observability': 'llm_observability',
        'data-pipeline': 'pipeline',
        'audit-security': 'audit_security',
        'audit': 'audit_security',
      };
      const key = aliasMap[raw] || (SCREENS[raw] ? raw : '');
      if (key) {
        e.preventDefault();
        e.stopPropagation();
        setActiveKey(key);
      }
    };
    el.addEventListener('click', handleClick, true);
    return () => el.removeEventListener('click', handleClick, true);
  }, [activeKey]);

  return (
    <div
      className="flex h-screen w-screen overflow-hidden"
      style={{ background: '#090D14', fontFamily: '"Inter", sans-serif' }}
    >
      {/* ── Sidebar ── */}
      <aside
        style={{
          width: '224px',
          minWidth: '224px',
          background: '#0C111B',
          borderRight: '1px solid #263244',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
        }}
      >
        {/* Logo */}
        <div
          style={{
            padding: '16px 16px 12px',
            borderBottom: '1px solid #1E293B',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
          }}
        >
          <div
            style={{
              width: 36,
              height: 36,
              borderRadius: 8,
              background: '#090D14',
              border: '1px solid #3B82F6',
              boxShadow: '0 0 10px rgba(59, 130, 246, 0.3)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              overflow: 'hidden',
              flexShrink: 0,
            }}
          >
            <img src="/logo.jpg" alt="AegisOps Logo" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          </div>
          <div>
            <div style={{ fontSize: 13, fontWeight: 700, color: '#F1F5F9', letterSpacing: '-0.2px' }}>AegisOps</div>
            <div style={{ fontSize: 11, color: '#94A3B8', fontWeight: 400 }}>Autonomous AIOps</div>
          </div>
        </div>

        {/* Environment pill */}
        <div style={{ padding: '10px 12px 8px' }}>
          <div
            style={{
              background: '#111827',
              border: '1px solid #263244',
              borderRadius: 6,
              padding: '6px 10px',
              fontSize: 11,
              color: '#94A3B8',
              display: 'flex',
              alignItems: 'center',
              gap: 6,
            }}
          >
            <span
              className="material-symbols-outlined"
              style={{ fontSize: 14, color: '#10B981', fontVariationSettings: "'FILL' 1" }}
            >
              circle
            </span>
            prod-ai-core-us-east
          </div>
        </div>

        {/* Nav items */}
        <nav style={{ flex: 1, overflowY: 'auto', padding: '4px 8px' }}>
          {NAV_ITEMS.map((item) => {
            const isActive = activeKey === item.key;
            return (
              <button
                key={item.key}
                onClick={() => setActiveKey(item.key)}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                  padding: '7px 10px',
                  borderRadius: 6,
                  border: 'none',
                  cursor: 'pointer',
                  background: isActive ? '#1E3A5F' : 'transparent',
                  color: isActive ? '#93C5FD' : '#94A3B8',
                  fontSize: 13,
                  fontWeight: isActive ? 600 : 400,
                  textAlign: 'left',
                  marginBottom: 1,
                  transition: 'background 120ms ease-out, color 120ms ease-out',
                }}
                onMouseEnter={(e) => {
                  if (!isActive) {
                    (e.currentTarget as HTMLElement).style.background = '#1E293B';
                    (e.currentTarget as HTMLElement).style.color = '#F1F5F9';
                  }
                }}
                onMouseLeave={(e) => {
                  if (!isActive) {
                    (e.currentTarget as HTMLElement).style.background = 'transparent';
                    (e.currentTarget as HTMLElement).style.color = '#94A3B8';
                  }
                }}
              >
                <span
                  className="material-symbols-outlined"
                  style={{
                    fontSize: 18,
                    flexShrink: 0,
                    fontVariationSettings: isActive ? "'FILL' 1" : "'FILL' 0",
                    color: isActive ? '#3B82F6' : '#64748B',
                  }}
                >
                  {item.icon}
                </span>
                <span style={{ flex: 1, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {item.label}
                </span>
                {item.badge && (
                  <span
                    style={{
                      background: '#EF4444',
                      color: '#fff',
                      fontSize: 10,
                      fontWeight: 700,
                      padding: '1px 5px',
                      borderRadius: 999,
                      lineHeight: '14px',
                    }}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        {/* Status footer */}
        <div
          style={{
            padding: '10px 12px',
            borderTop: '1px solid #1E293B',
            display: 'flex',
            alignItems: 'center',
            gap: 6,
            fontSize: 11,
            color: '#10B981',
            fontWeight: 600,
            letterSpacing: '0.4px',
          }}
        >
          <span
            className="material-symbols-outlined"
            style={{ fontSize: 10, fontVariationSettings: "'FILL' 1" }}
          >
            circle
          </span>
          AUTONOMOUS ACTIVE &nbsp;
          <span style={{ color: '#475569', fontWeight: 400 }}>v0.3.5</span>
        </div>
      </aside>

      {/* ── Main content area ── */}
      <div style={{ flex: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
        <div
          ref={contentRef}
          key={activeKey}
          className="aegis-screen-content"
          style={{ flex: 1, overflow: 'auto', height: '100%' }}
          dangerouslySetInnerHTML={{ __html: screen.content }}
        />
      </div>
    </div>
  );
};

export default App;
