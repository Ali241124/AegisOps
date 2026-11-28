import React, { useState, useEffect, useRef } from 'react';
import screensContent from './data/screensContent.json';
import { LiveConsole } from './LiveConsole';

interface ScreenData {
  title: string;
  icon: string;
  content: string;
  scripts: string[];
}

const SCREENS = screensContent as Record<string, ScreenData>;

const NAV_ITEMS = [
  { key: 'overview',          label: 'Operations Overview',       icon: 'dashboard' },
  { key: 'infrastructure',    label: 'Infrastructure Monitoring', icon: 'dns' },
  { key: 'incidents',         label: 'Incident Management',       icon: 'crisis_alert', badge: 3 },
  { key: 'investigation',     label: 'AI Investigation',          icon: 'manage_search' },
  { key: 'orchestration',     label: 'Multi-Agent Orchestration', icon: 'hub' },
  { key: 'remediation',       label: 'Autonomous Remediation',    icon: 'healing' },
  { key: 'ml_monitoring',     label: 'ML Model Monitoring',       icon: 'model_training' },
  { key: 'llm_observability', label: 'LLM Observability',         icon: 'psychology' },
  { key: 'pipeline',          label: 'Data Pipeline Monitoring',  icon: 'schema' },
  { key: 'chaos',             label: 'Chaos Engineering',         icon: 'bolt' },
  { key: 'memory',            label: 'Incident Intelligence & Mem.', icon: 'memory' },
  { key: 'experiments',       label: 'Experiments & Evaluation',  icon: 'science' },
  { key: 'audit_security',    label: 'Audit Logs & Security',     icon: 'receipt_long' },
  { key: 'integrations',      label: 'Integrations Center',       icon: 'extension' },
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
        }, 120);
      }
    });
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps
}

export const App: React.FC = () => {
  const [activeKey, setActiveKey] = useState<string>(() => {
    const hash = window.location.hash.replace('#/', '').replace('#', '');
    return SCREENS[hash] ? hash : 'overview';
  });
  const [collapsed, setCollapsed] = useState<boolean>(false);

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
      style={{
        background: '#0B0F14',
        color: '#E5EAF0',
        fontFamily: '"Inter", -apple-system, BlinkMacSystemFont, sans-serif'
      }}
    >
      {/* ── Persistent Industrial Sidebar ── */}
      <aside
        style={{
          width: collapsed ? '64px' : '230px',
          minWidth: collapsed ? '64px' : '230px',
          background: 'rgba(16, 23, 32, 0.85)',
          backdropFilter: 'blur(20px) saturate(180%)',
          WebkitBackdropFilter: 'blur(20px) saturate(180%)',
          borderRight: '1px solid rgba(255, 255, 255, 0.08)',
          boxShadow: '4px 0 24px rgba(0, 0, 0, 0.4)',
          display: 'flex',
          flexDirection: 'column',
          transition: 'width 180ms cubic-bezier(0.2, 0, 0, 1), min-width 180ms cubic-bezier(0.2, 0, 0, 1)',
          zIndex: 30,
        }}
      >
        {/* Brand header */}
        <div
          style={{
            height: '48px',
            padding: '0 12px',
            borderBottom: '1px solid #1E293B',
            display: 'flex',
            alignItems: 'center',
            justifyContent: collapsed ? 'center' : 'space-between',
            background: '#101720',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0 }}>
            <div
              style={{
                width: 28,
                height: 28,
                borderRadius: 4,
                background: '#151D27',
                border: '1px solid #2D3D52',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                overflow: 'hidden',
                flexShrink: 0,
              }}
            >
              <img src="/logo.jpg" alt="AegisOps" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </div>
            {!collapsed && (
              <div style={{ minWidth: 0, overflow: 'hidden' }}>
                <div style={{ fontSize: 13, fontWeight: 700, color: '#E5EAF0', letterSpacing: '-0.3px', lineHeight: 1.2 }}>AegisOps</div>
                <div style={{ fontSize: 10, color: '#94A3B8', fontFamily: '"IBM Plex Mono", monospace' }}>CORE // 0.9.0</div>
              </div>
            )}
          </div>
          <button
            type="button"
            onClick={() => setCollapsed(!collapsed)}
            aria-label="Toggle navigation panel"
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            style={{
              background: 'transparent',
              border: 'none',
              cursor: 'pointer',
              color: '#64748B',
              padding: '4px',
              borderRadius: '4px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
            onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.color = '#22C5E5'; }}
            onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.color = '#64748B'; }}
          >
            <span className="material-symbols-outlined" style={{ fontSize: 18 }}>
              {collapsed ? 'chevron_right' : 'dock_to_left'}
            </span>
          </button>
        </div>

        {/* Environment Selector */}
        {!collapsed ? (
          <div style={{ padding: '8px 10px 4px' }}>
            <div
              style={{
                background: '#151D27',
                border: '1px solid #202D3D',
                borderRadius: 4,
                padding: '5px 8px',
                fontSize: 11,
                color: '#94A3B8',
                fontFamily: '"IBM Plex Mono", monospace',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ display: 'inline-block', width: 6, height: 6, borderRadius: '50%', background: '#22C55E' }} />
                <span>prod-us-east-1</span>
              </div>
              <span style={{ fontSize: 10, color: '#64748B' }}>ONLINE</span>
            </div>
          </div>
        ) : (
          <div style={{ padding: '8px 0', display: 'flex', justifyContent: 'center' }}>
            <span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', background: '#22C55E' }} title="prod-us-east-1 online" />
          </div>
        )}

        {/* Primary navigation list */}
        <nav style={{ flex: 1, overflowY: 'auto', padding: '6px 6px' }}>
          {NAV_ITEMS.map((item) => {
            const isActive = activeKey === item.key;
            return (
              <button
                key={item.key}
                onClick={() => setActiveKey(item.key)}
                title={collapsed ? item.label : undefined}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 8,
                  padding: collapsed ? '8px 0' : '6px 8px',
                  justifyContent: collapsed ? 'center' : 'flex-start',
                  borderRadius: 4,
                  border: isActive ? '1px solid rgba(34, 197, 229, 0.4)' : '1px solid transparent',
                  cursor: 'pointer',
                  background: isActive ? 'rgba(34, 197, 229, 0.12)' : 'transparent',
                  color: isActive ? '#22C5E5' : '#94A3B8',
                  fontSize: 12,
                  fontWeight: isActive ? 600 : 400,
                  textAlign: 'left',
                  marginBottom: 2,
                  transition: 'background 120ms ease-out, color 120ms ease-out, border-color 120ms ease-out',
                }}
                onMouseEnter={(e) => {
                  if (!isActive) {
                    (e.currentTarget as HTMLElement).style.background = '#151D27';
                    (e.currentTarget as HTMLElement).style.color = '#E5EAF0';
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
                    fontSize: 17,
                    flexShrink: 0,
                    fontVariationSettings: isActive ? "'FILL' 1" : "'FILL' 0",
                    color: isActive ? '#22C5E5' : '#64748B',
                  }}
                >
                  {item.icon}
                </span>
                {!collapsed && (
                  <span style={{ flex: 1, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {item.label}
                  </span>
                )}
                {!collapsed && item.badge && (
                  <span
                    style={{
                      background: 'rgba(239, 68, 68, 0.15)',
                      border: '1px solid rgba(239, 68, 68, 0.5)',
                      color: '#EF4444',
                      fontSize: 10,
                      fontWeight: 600,
                      padding: '1px 5px',
                      borderRadius: 3,
                      lineHeight: '13px',
                      fontFamily: '"IBM Plex Mono", monospace'
                    }}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </aside>

      {/* ── Main Workspace ── */}
      <div style={{ flex: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column', background: '#0B0F14' }}>
        {/* Top Operational Bar */}
        <header
          className="liquid-shimmer-border"
          style={{
            height: '48px',
            borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
            background: 'rgba(16, 23, 32, 0.75)',
            backdropFilter: 'blur(24px) saturate(190%)',
            WebkitBackdropFilter: 'blur(24px) saturate(190%)',
            boxShadow: '0 4px 20px rgba(0, 0, 0, 0.35)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 20px',
            flexShrink: 0,
            zIndex: 20,
          }}
        >
          {/* Breadcrumb Hierarchy */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: 13 }}>
            <span style={{ color: '#64748B', fontWeight: 500 }}>AegisOps</span>
            <span style={{ color: '#334155' }}>/</span>
            <span style={{ color: '#E5EAF0', fontWeight: 600 }}>{screen.title || 'Overview'}</span>
          </div>

          {/* Quick Technical Actions */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            {/* Search Box */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                background: '#151D27',
                border: '1px solid #202D3D',
                borderRadius: '4px',
                padding: '4px 10px',
                fontSize: 12,
                color: '#94A3B8',
              }}
            >
              <span className="material-symbols-outlined" style={{ fontSize: 14, color: '#64748B' }}>
                search
              </span>
              <span>Search incidents, logs, models...</span>
              <kbd style={{ fontSize: 10, background: '#1B2633', border: '1px solid #2D3D52', padding: '1px 5px', borderRadius: 2, color: '#94A3B8', fontFamily: '"IBM Plex Mono", monospace' }}>
                Ctrl+K
              </kbd>
            </div>

            {/* Time window selector */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '4px 8px',
                borderRadius: '4px',
                background: '#151D27',
                border: '1px solid #202D3D',
                color: '#94A3B8',
                fontSize: 11,
                fontFamily: '"IBM Plex Mono", monospace',
              }}
            >
              <span>WINDOW: 1H</span>
            </div>

            {/* SLO badge */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '4px 8px',
                borderRadius: '4px',
                background: 'rgba(34, 197, 94, 0.1)',
                border: '1px solid rgba(34, 197, 94, 0.4)',
                color: '#22C55E',
                fontSize: 11,
                fontFamily: '"IBM Plex Mono", monospace',
                fontWeight: 600,
              }}
            >
              <span style={{ width: 6, height: 6, borderRadius: '50%', background: '#22C55E', display: 'inline-block' }} />
              SLO 99.98%
            </div>
          </div>
        </header>

        {/* Dynamic Screen Viewport */}
        <div style={{ flex: 1, overflow: 'auto', height: '100%', background: '#0B0F14' }}>
          {activeKey === 'overview' ? (
            <LiveConsole />
          ) : (
            <div
              ref={contentRef}
              key={activeKey}
              className="aegis-screen-content"
              style={{ height: '100%', background: '#0B0F14' }}
              dangerouslySetInnerHTML={{ __html: screen.content }}
            />
          )}
        </div>
      </div>
    </div>
  );
};

export default App;
