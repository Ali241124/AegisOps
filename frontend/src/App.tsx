import { useState, useEffect } from 'react';
import './index.css';
import { api } from './api';

// Screen imports
import DashboardScreen from './screens/DashboardScreen';
import InfrastructureScreen from './screens/InfrastructureScreen';
import ServicesScreen from './screens/ServicesScreen';
import IncidentsScreen from './screens/IncidentsScreen';
import LogsTracesScreen from './screens/LogsTracesScreen';
import AIInvestigationScreen from './screens/AIInvestigationScreen';
import AgentControlScreen from './screens/AgentControlScreen';
import IncidentIntelligenceScreen from './screens/IncidentIntelligenceScreen';
import RemediationCenterScreen from './screens/RemediationCenterScreen';
import AutomationPoliciesScreen from './screens/AutomationPoliciesScreen';
import ApprovalQueueScreen from './screens/ApprovalQueueScreen';
import MLOpsScreen from './screens/MLOpsScreen';
import LLMOpsScreen from './screens/LLMOpsScreen';
import DataPipelinesScreen from './screens/DataPipelinesScreen';
import ChaosEngineeringScreen from './screens/ChaosEngineeringScreen';
import ExperimentsScreen from './screens/ExperimentsScreen';
import IntegrationsScreen from './screens/IntegrationsScreen';
import AuditSecurityScreen from './screens/AuditSecurityScreen';
import SettingsScreen from './screens/SettingsScreen';
import LoginScreen from './screens/LoginScreen';
import DependencyGraphScreen from './screens/DependencyGraphScreen';

export type Screen =
  | 'dashboard' | 'infrastructure' | 'services' | 'incidents' | 'logs'
  | 'ai-investigation' | 'agent-control' | 'incident-intelligence'
  | 'remediation' | 'automation-policies' | 'approval-queue'
  | 'mlops' | 'llmops' | 'data-pipelines'
  | 'chaos' | 'experiments'
  | 'integrations' | 'audit' | 'settings' | 'login'
  | 'dependency-graph';

const NAV = [
  { section: 'OVERVIEW', items: [
    { id: 'dashboard' as Screen, label: 'Dashboard', icon: 'grid' },
  ]},
  { section: 'OBSERVABILITY', items: [
    { id: 'infrastructure' as Screen, label: 'Infrastructure', icon: 'server' },
    { id: 'services' as Screen, label: 'Services', icon: 'layers' },
    { id: 'incidents' as Screen, label: 'Incidents', icon: 'triangle', badge: 3 },
    { id: 'logs' as Screen, label: 'Logs & Traces', icon: 'list' },
  ]},
  { section: 'INTELLIGENCE', items: [
    { id: 'ai-investigation' as Screen, label: 'AI Investigation', icon: 'search' },
    { id: 'agent-control' as Screen, label: 'Agent Control Center', icon: 'cpu' },
    { id: 'incident-intelligence' as Screen, label: 'Incident Intelligence', icon: 'bookmark' },
  ]},
  { section: 'AUTOMATION', items: [
    { id: 'remediation' as Screen, label: 'Remediation Center', icon: 'shield' },
    { id: 'automation-policies' as Screen, label: 'Automation Policies', icon: 'sliders' },
    { id: 'approval-queue' as Screen, label: 'Approval Queue', icon: 'check-circle' },
  ]},
  { section: 'AI OPERATIONS', items: [
    { id: 'mlops' as Screen, label: 'MLOps', icon: 'activity' },
    { id: 'llmops' as Screen, label: 'LLMOps', icon: 'diamond' },
    { id: 'data-pipelines' as Screen, label: 'Data Pipelines', icon: 'git-branch' },
  ]},
  { section: 'TESTING', items: [
    { id: 'chaos' as Screen, label: 'Chaos Engineering', icon: 'zap' },
    { id: 'experiments' as Screen, label: 'Experiments & Evaluation', icon: 'bar-chart' },
  ]},
  { section: 'ADMINISTRATION', items: [
    { id: 'integrations' as Screen, label: 'Integrations', icon: 'link' },
    { id: 'audit' as Screen, label: 'Audit & Security', icon: 'lock' },
    { id: 'settings' as Screen, label: 'Settings', icon: 'settings' },
    { id: 'dependency-graph' as Screen, label: 'Dependency Graph', icon: 'git-branch' },
  ]},
];

const BREADCRUMB: Partial<Record<Screen, string>> = {
  dashboard: 'Executive overview',
  infrastructure: 'Infrastructure monitoring',
  services: 'Services',
  incidents: 'Incident management',
  logs: 'Logs & Traces',
  'ai-investigation': 'AI investigation',
  'agent-control': 'Agent control center',
  'incident-intelligence': 'Incident intelligence',
  remediation: 'Remediation center',
  'automation-policies': 'Automation policies',
  'approval-queue': 'Approval queue',
  mlops: 'MLOps monitoring',
  llmops: 'LLMOps monitoring',
  'data-pipelines': 'Data pipelines',
  chaos: 'Chaos engineering',
  experiments: 'Experiments & evaluation',
  integrations: 'Integrations',
  audit: 'Audit & security',
  settings: 'Settings',
  'dependency-graph': 'Service Dependency Graph',
};

function NavIcon({ name }: { name: string }) {
  const icons: Record<string, string> = {
    grid: 'M3 3h7v7H3V3zm11 0h7v7h-7V3zM3 14h7v7H3v-7zm11 0h7v7h-7v-7z',
    server: 'M2 3h20v6H2V3zm0 12h20v6H2v-6zm18-9h2v3h-2V6zm0 12h2v3h-2v-3zM2 9v6',
    layers: 'M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5',
    triangle: 'M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z',
    list: 'M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01',
    search: 'M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16zm10 2l-5.3-5.3',
    cpu: 'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 6a4 4 0 1 1 0 8 4 4 0 0 1 0-8z',
    bookmark: 'M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z',
    shield: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z',
    sliders: 'M4 21v-7m0-4V3M12 21V12m0-4V3M20 21v-9m0-4V3M1 14h6m5-5h6m3 5h6',
    'check-circle': 'M22 11.08V12a10 10 0 1 1-5.93-9.14M22 4L12 14.01l-3-3',
    activity: 'M22 12h-4l-3 9L9 3l-3 9H2',
    diamond: 'M12 2l9 10-9 10L3 12 12 2z',
    'git-branch': 'M6 3v12M18 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM18 9a9 9 0 0 1-9 9',
    zap: 'M13 2L3 14h9l-1 8 10-12h-9l1-8z',
    'bar-chart': 'M12 20V10M18 20V4M6 20v-6',
    link: 'M15 7h3a5 5 0 0 1 0 10h-3m-6 0H6A5 5 0 0 1 6 7h3M8 12h8',
    lock: 'M19 11H5a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7a2 2 0 0 0-2-2zM7 11V7a5 5 0 0 1 10 0v4',
    settings: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z',
    menu: 'M3 12h18M3 6h18M3 18h18',
    bell: 'M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9M13.73 21a2 2 0 0 1-3.46 0',
  };
  const d = icons[name] || icons['grid'];
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" style={{ width: 15, height: 15, flexShrink: 0 }}>
      <path d={d} />
    </svg>
  );
}

function renderContent(screen: Screen, setScreen: (s: Screen) => void) {
  switch (screen) {
    case 'dashboard': return <DashboardScreen onNavigate={setScreen} />;
    case 'infrastructure': return <InfrastructureScreen onNavigate={setScreen} />;
    case 'services': return <ServicesScreen />;
    case 'incidents': return <IncidentsScreen onNavigate={setScreen} />;
    case 'logs': return <LogsTracesScreen />;
    case 'ai-investigation': return <AIInvestigationScreen onNavigate={setScreen} />;
    case 'agent-control': return <AgentControlScreen onNavigate={setScreen} />;
    case 'incident-intelligence': return <IncidentIntelligenceScreen onNavigate={setScreen} />;
    case 'remediation': return <RemediationCenterScreen />;
    case 'automation-policies': return <AutomationPoliciesScreen />;
    case 'approval-queue': return <ApprovalQueueScreen />;
    case 'mlops': return <MLOpsScreen />;
    case 'llmops': return <LLMOpsScreen />;
    case 'data-pipelines': return <DataPipelinesScreen />;
    case 'chaos': return <ChaosEngineeringScreen onNavigate={setScreen} />;
    case 'experiments': return <ExperimentsScreen />;
    case 'integrations': return <IntegrationsScreen />;
    case 'audit': return <AuditSecurityScreen />;
    case 'settings': return <SettingsScreen onNavigate={setScreen} />;
    case 'dependency-graph': return <DependencyGraphScreen />;
    default: return <DashboardScreen onNavigate={setScreen} />;
  }
}

export default function App() {
  const [screen, setScreen] = useState<Screen>('dashboard');
  const [loggedIn, setLoggedIn] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [env, setEnv] = useState<'Production' | 'Staging' | 'Development'>('Production');
  const [envMenuOpen, setEnvMenuOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [notifOpen, setNotifOpen] = useState(false);
  const [backendOnline, setBackendOnline] = useState<boolean | null>(null);
  const [notifications, setNotifications] = useState([
    { id: 1, title: 'INC-2026-0042: DB Pool Exhaustion', desc: 'payment-api awaiting human approval', time: '2m ago', unread: true, target: 'remediation' as Screen },
    { id: 2, title: 'INC-2026-0041: Inference Latency', desc: 'fraud-detector diagnosed by ML Agent', time: '10m ago', unread: true, target: 'ai-investigation' as Screen },
    { id: 3, title: 'CHAOS-2026-0018 Passed', desc: 'catalog-api recovered in 26.2s', time: '1h ago', unread: false, target: 'chaos' as Screen },
  ]);

  useEffect(() => {
    api.getHealth().then(res => setBackendOnline(!!res));
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setSearchOpen(v => !v);
      }
      if (e.key === 'Escape') {
        setSearchOpen(false);
        setNotifOpen(false);
        setEnvMenuOpen(false);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  if (!loggedIn) {
    return <LoginScreen onLogin={() => setLoggedIn(true)} />;
  }

  const allNavItems = NAV.flatMap(g => g.items);
  const filteredNav = allNavItems.filter(i => i.label.toLowerCase().includes(searchQuery.toLowerCase()));
  const unreadCount = notifications.filter(n => n.unread).length;

  return (
    <div className="app-shell" style={{ flexDirection: 'column' }}>
      {/* Top Bar */}
      <div className="topbar" style={{ position: 'relative', zIndex: 30 }}>
        <div className="topbar-logo" style={{ cursor: 'pointer' }} onClick={() => setScreen('dashboard')}>
          <div className="topbar-logo-icon">A</div>
          <div>
            <div>AegisOps</div>
            <div className="topbar-logo-sub">ML_ACI // 1.0.0</div>
          </div>
        </div>
        <div style={{ width: 1, height: 24, background: 'var(--border-subtle)', flexShrink: 0 }} />
        <button
          className="btn-ghost btn-sm"
          style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '4px 8px' }}
          onClick={() => setSidebarOpen(v => !v)}
          title="Toggle navigation"
        >
          <NavIcon name="menu" />
        </button>
        <div className="topbar-breadcrumb">
          <span>Workspace</span>
          <span>/</span>
          <span className="current">{BREADCRUMB[screen] ?? screen}</span>
        </div>

        {/* Search trigger */}
        <div className="topbar-search" onClick={() => setSearchOpen(true)} style={{ cursor: 'pointer' }}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{ width: 13, height: 13 }}>
            <circle cx="11" cy="11" r="8" /><path d="M21 21l-4.3-4.3" />
          </svg>
          <span>Search anything...</span>
          <kbd>Ctrl K</kbd>
        </div>

        {/* Environment selector */}
        <div style={{ position: 'relative' }}>
          <div className="topbar-env" onClick={() => setEnvMenuOpen(v => !v)}>
            <span className="dot dot-status" style={{ background: env === 'Production' ? 'var(--status-success)' : env === 'Staging' ? 'var(--status-warning)' : 'var(--accent-cyan)' }} />
            <span style={{ fontSize: 12, fontWeight: 500 }}>{env}</span>
            <span style={{ color: 'var(--text-muted)', fontSize: 11 }}>↓</span>
          </div>
          {envMenuOpen && (
            <div style={{ position: 'absolute', top: '110%', right: 0, width: 160, background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 8, padding: 6, boxShadow: 'var(--shadow-lift)', zIndex: 50 }}>
              {(['Production', 'Staging', 'Development'] as const).map(e => (
                <div
                  key={e}
                  onClick={() => { setEnv(e); setEnvMenuOpen(false); }}
                  style={{ padding: '7px 10px', borderRadius: 6, fontSize: 12, cursor: 'pointer', background: env === e ? 'var(--accent-cyan-dim)' : 'transparent', color: env === e ? 'var(--accent-cyan)' : 'var(--text-primary)' }}
                >
                  {e}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="topbar-status" title={backendOnline ? 'Connected to FastAPI backend' : 'Demo mode (backend offline)'}>
          <span className="dot dot-status" style={{ background: backendOnline ? 'var(--status-success)' : 'var(--status-warning)' }} />
          <span>{backendOnline ? 'Backend live' : 'Demo mode'}</span>
        </div>

        <div className="topbar-actions" style={{ position: 'relative' }}>
          <div className="topbar-icon-btn" onClick={() => setNotifOpen(v => !v)} title="Notifications" style={{ position: 'relative' }}>
            <NavIcon name="bell" />
            {unreadCount > 0 && (
              <span style={{ position: 'absolute', top: -3, right: -3, width: 14, height: 14, borderRadius: '50%', background: 'var(--status-critical)', color: '#fff', fontSize: 9, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                {unreadCount}
              </span>
            )}
          </div>
          {notifOpen && (
            <div style={{ position: 'absolute', top: '115%', right: 0, width: 320, background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 10, padding: 12, boxShadow: 'var(--shadow-lift)', zIndex: 50 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
                <span style={{ fontSize: 13, fontWeight: 600 }}>Notifications</span>
                <button className="btn btn-ghost btn-sm" style={{ fontSize: 11, padding: '2px 8px' }} onClick={() => setNotifications(n => n.map(x => ({ ...x, unread: false })))}>Mark all read</button>
              </div>
              {notifications.map(n => (
                <div
                  key={n.id}
                  onClick={() => { setScreen(n.target); setNotifOpen(false); }}
                  style={{ padding: '8px 10px', borderRadius: 6, marginBottom: 6, cursor: 'pointer', background: n.unread ? 'var(--accent-cyan-dim)' : 'var(--bg-elevated)' }}
                >
                  <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-primary)' }}>{n.title}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{n.desc}</div>
                  <div style={{ fontSize: 10, color: 'var(--text-muted)', marginTop: 2 }}>{n.time}</div>
                </div>
              ))}
            </div>
          )}
          <div className="topbar-avatar" onClick={() => setScreen('settings')} title="Settings">JD</div>
        </div>
      </div>

      {/* Command Palette Modal */}
      {searchOpen && (
        <div
          onClick={() => setSearchOpen(false)}
          style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)', display: 'flex', alignItems: 'flex-start', justifyContent: 'center', paddingTop: 90, zIndex: 100 }}
        >
          <div
            onClick={e => e.stopPropagation()}
            style={{ width: 520, background: 'var(--bg-surface)', border: '1px solid var(--border-strong)', borderRadius: 12, padding: 14, boxShadow: 'var(--shadow-lift)' }}
          >
            <input
              autoFocus
              className="form-input"
              placeholder="Jump to screen, incident, or service..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              style={{ marginBottom: 10 }}
            />
            <div style={{ maxHeight: 300, overflowY: 'auto' }}>
              {filteredNav.map(item => (
                <div
                  key={item.id}
                  onClick={() => { setScreen(item.id); setSearchOpen(false); setSearchQuery(''); }}
                  style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 10px', borderRadius: 6, cursor: 'pointer', color: 'var(--text-primary)' }}
                  onMouseEnter={e => (e.currentTarget.style.background = 'var(--bg-elevated)')}
                  onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}
                >
                  <NavIcon name={item.icon} />
                  <span style={{ fontSize: 13 }}>{item.label}</span>
                  <span style={{ marginLeft: 'auto', fontSize: 11, color: 'var(--text-muted)' }}>Screen</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Body */}
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {sidebarOpen && (
          <div className="sidebar">
            <div className="sidebar-workspace" onClick={() => setScreen('settings')}>
              <span>⬡ Acme Engineering</span>
              <span style={{ fontSize: 11 }}>∨</span>
            </div>
            {NAV.map(group => (
              <div key={group.section}>
                <div className="sidebar-category">{group.section}</div>
                {group.items.map(item => (
                  <div
                    key={item.id}
                    className={`sidebar-item${screen === item.id ? ' active' : ''}`}
                    onClick={() => setScreen(item.id)}
                  >
                    <NavIcon name={item.icon} />
                    <span>{item.label}</span>
                    {item.badge ? <span className="badge" style={{ marginLeft: 'auto', background: 'var(--status-critical)', color: '#fff', fontSize: 10, fontWeight: 600, borderRadius: 10, padding: '1px 6px' }}>{item.badge}</span> : null}
                  </div>
                ))}
              </div>
            ))}
            <div style={{ marginTop: 'auto', borderTop: '1px solid var(--border-subtle)', padding: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', color: 'var(--text-secondary)', fontSize: 12 }} onClick={() => setScreen('settings')}>
                <div style={{ width: 28, height: 28, borderRadius: '50%', background: 'var(--accent-cyan)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 11, fontWeight: 700, color: '#000' }}>JD</div>
                <div>
                  <div style={{ fontWeight: 500, color: 'var(--text-primary)' }}>Jamie Davis</div>
                  <div style={{ fontSize: 10, color: 'var(--text-muted)' }}>Workspace admin</div>
                </div>
              </div>
            </div>
          </div>
        )}

        <div className="main-wrapper">
          <div className="main-content">
            {renderContent(screen, setScreen)}
          </div>
        </div>
      </div>
    </div>
  );
}
