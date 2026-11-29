import { useState } from 'react';
import './index.css';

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

type Screen =
  | 'dashboard' | 'infrastructure' | 'services' | 'incidents' | 'logs'
  | 'ai-investigation' | 'agent-control' | 'incident-intelligence'
  | 'remediation' | 'automation-policies' | 'approval-queue'
  | 'mlops' | 'llmops' | 'data-pipelines'
  | 'chaos' | 'experiments'
  | 'integrations' | 'audit' | 'settings' | 'login';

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
    user: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z',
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
    case 'infrastructure': return <InfrastructureScreen />;
    case 'services': return <ServicesScreen />;
    case 'incidents': return <IncidentsScreen />;
    case 'logs': return <LogsTracesScreen />;
    case 'ai-investigation': return <AIInvestigationScreen />;
    case 'agent-control': return <AgentControlScreen />;
    case 'incident-intelligence': return <IncidentIntelligenceScreen />;
    case 'remediation': return <RemediationCenterScreen />;
    case 'automation-policies': return <AutomationPoliciesScreen />;
    case 'approval-queue': return <ApprovalQueueScreen />;
    case 'mlops': return <MLOpsScreen />;
    case 'llmops': return <LLMOpsScreen />;
    case 'data-pipelines': return <DataPipelinesScreen />;
    case 'chaos': return <ChaosEngineeringScreen />;
    case 'experiments': return <ExperimentsScreen />;
    case 'integrations': return <IntegrationsScreen />;
    case 'audit': return <AuditSecurityScreen />;
    case 'settings': return <SettingsScreen />;
    default: return <DashboardScreen onNavigate={setScreen} />;
  }
}

export default function App() {
  const [screen, setScreen] = useState<Screen>('dashboard');
  const [loggedIn, setLoggedIn] = useState(false);

  if (!loggedIn) {
    return <LoginScreen onLogin={() => setLoggedIn(true)} />;
  }

  return (
    <div className="app-shell" style={{ flexDirection: 'column' }}>
      {/* Top Bar */}
      <div className="topbar">
        <div className="topbar-logo">
          <div className="topbar-logo-icon">A</div>
          <div>
            <div>AegisOps</div>
            <div className="topbar-logo-sub">ML_ACI // 1.0.0</div>
          </div>
        </div>
        <div style={{ width: 1, height: 24, background: 'var(--border-subtle)', flexShrink: 0 }} />
        <button className="btn-ghost btn-sm" style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '4px 8px' }}>
          <NavIcon name="menu" />
        </button>
        <div className="topbar-breadcrumb">
          <span>Workspace</span>
          <span>/</span>
          <span className="current">{BREADCRUMB[screen] ?? screen}</span>
        </div>
        <div className="topbar-search">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{ width: 13, height: 13 }}>
            <circle cx="11" cy="11" r="8" /><path d="M21 21l-4.3-4.3" />
          </svg>
          <span>Search anything...</span>
          <kbd>Ctrl K</kbd>
        </div>
        <div className="topbar-env">
          <span className="dot dot-status dot-green" />
          <span style={{ fontSize: 12, fontWeight: 500 }}>Production</span>
          <span style={{ color: 'var(--text-muted)', fontSize: 11 }}>↓</span>
        </div>
        <div className="topbar-status">
          <span className="dot dot-status dot-green" />
          <span>All systems observed</span>
        </div>
        <div className="topbar-actions">
          <div className="topbar-icon-btn">
            <NavIcon name="bell" />
          </div>
          <div
            className="topbar-avatar"
            onClick={() => setScreen('settings')}
            title="Settings"
          >JD</div>
        </div>
      </div>

      {/* Body */}
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {/* Sidebar */}
        <div className="sidebar">
          <div className="sidebar-workspace">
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
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', color: 'var(--text-secondary)', fontSize: 12 }}>
              <div style={{ width: 28, height: 28, borderRadius: '50%', background: 'var(--accent-cyan)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 11, fontWeight: 700, color: '#000' }}>JD</div>
              <div>
                <div style={{ fontWeight: 500, color: 'var(--text-primary)' }}>Jamie Davis</div>
                <div style={{ fontSize: 10, color: 'var(--text-muted)' }}>Workspace admin</div>
              </div>
            </div>
            <div style={{ marginTop: 10, display: 'flex', alignItems: 'center', gap: 8, fontSize: 12, color: 'var(--text-secondary)', cursor: 'pointer' }}>
              <span>❓ Help & documentation</span>
            </div>
          </div>
        </div>

        {/* Main */}
        <div className="main-wrapper">
          <div className="main-content">
            {renderContent(screen, setScreen)}
          </div>
        </div>
      </div>
    </div>
  );
}
