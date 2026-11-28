import React, { useState, useEffect } from 'react';
import { LiveConsole } from './LiveConsole';
import { InfrastructureScreen } from './screens/InfrastructureScreen';
import { IncidentsScreen } from './screens/IncidentsScreen';
import { InvestigationScreen } from './screens/InvestigationScreen';
import { ChaosScreen } from './screens/ChaosScreen';
import { MLMonitoringScreen } from './screens/MLMonitoringScreen';
import { GenericScreen } from './screens/GenericScreen';

interface NavItem {
  key: string;
  label: string;
  icon: string;
  badge?: number;
}

const NAV_ITEMS: NavItem[] = [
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

export const App: React.FC = () => {
  const [activeKey, setActiveKey] = useState<string>(() => {
    const hash = window.location.hash.replace('#/', '').replace('#', '');
    return NAV_ITEMS.some(n => n.key === hash) ? hash : 'overview';
  });
  const [collapsed, setCollapsed] = useState<boolean>(false);

  useEffect(() => {
    window.location.hash = `#/${activeKey}`;
  }, [activeKey]);

  useEffect(() => {
    const onHash = () => {
      const h = window.location.hash.replace('#/', '').replace('#', '');
      if (NAV_ITEMS.some(n => n.key === h) && h !== activeKey) {
        setActiveKey(h);
      }
    };
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, [activeKey]);

  const activeNav = NAV_ITEMS.find(n => n.key === activeKey) || NAV_ITEMS[0];

  const renderContent = () => {
    switch (activeKey) {
      case 'overview':
        return <LiveConsole />;
      case 'infrastructure':
        return <InfrastructureScreen />;
      case 'incidents':
        return <IncidentsScreen />;
      case 'investigation':
        return <InvestigationScreen />;
      case 'chaos':
        return <ChaosScreen />;
      case 'ml_monitoring':
        return <MLMonitoringScreen />;
      case 'orchestration':
        return (
          <GenericScreen
            title="Multi-Agent Orchestration"
            subtitle="DAG execution graphs, consensus protocols, and inter-agent communication channels."
            badge="Supervisory DAG Active"
            icon="hub"
            metric1={{ label: "Active Agents", value: "8 Agents", note: "1 Supervisor, 7 Workers" }}
            metric2={{ label: "Consensus Latency", value: "32ms", note: "p99 Agreement Time" }}
            metric3={{ label: "DAG Execution Status", value: "HEALTHY", note: "Zero Stalled Nodes" }}
            records={[
              { id: "DAG-01", col1: "Anomaly Detector Agent", col2: "Prometheus Stream", col3: "3.0s tick", status: "ONLINE" },
              { id: "DAG-02", col1: "Root Cause Diagnosis", col2: "Trace Graph", col3: "12ms inference", status: "ONLINE" },
              { id: "DAG-03", col1: "Policy Verifier Agent", col2: "Safety Boundary", col3: "Deterministic", status: "ONLINE" },
              { id: "DAG-04", col1: "Remediation Exec", col2: "Kube / Model API", col3: "Rollback capability", status: "IDLE" },
            ]}
          />
        );
      case 'remediation':
        return (
          <GenericScreen
            title="Autonomous Remediation & Self-Healing"
            subtitle="Closed-loop verification, dry-run simulations, and bounded safety rollbacks."
            badge="Remediation Supervisor"
            icon="healing"
            metric1={{ label: "Total Autonomous Actions", value: "48 Actions", note: "Last 24 Hours" }}
            metric2={{ label: "Verification Pass Rate", value: "100%", note: "Post-remediation check" }}
            metric3={{ label: "Rollback Triggers", value: "0 Failures", note: "Safety threshold 100%" }}
            records={[
              { id: "REM-89", col1: "Revert Model Checkpoint to v2.3.9", col2: "ML Recommendation", col3: "Drift detected", status: "VERIFIED" },
              { id: "REM-88", col1: "Scale inference replicas 3 -> 6", col2: "Compute Pool", col3: "Latency spike 840ms", status: "VERIFIED" },
              { id: "REM-87", col1: "Terminate 12 zombie DB connections", col2: "PostgreSQL Pool", col3: "Pool saturation 94%", status: "VERIFIED" },
            ]}
          />
        );
      case 'llm_observability':
        return (
          <GenericScreen
            title="LLM Observability & Multi-Provider Router"
            subtitle="Token budget accounting, semantic caching, provider fallback latency, and prompt eval."
            badge="LLM Gateway Active"
            icon="psychology"
            metric1={{ label: "Active Fallback", value: "Multi-Provider", note: "Gemini / Claude / Local" }}
            metric2={{ label: "Token Consumption", value: "142.8k Tokens", note: "Cached rate 41.2%" }}
            metric3={{ label: "LLM Error Rate", value: "0.00%", note: "Automatic circuit breaker" }}
            records={[
              { id: "LLM-401", col1: "Root-cause synthesis prompt", col2: "Primary Router", col3: "410 tokens / 320ms", status: "SUCCESS" },
              { id: "LLM-402", col1: "Policy validation assertion", col2: "Fast-path Local", col3: "120 tokens / 45ms", status: "SUCCESS" },
              { id: "LLM-403", col1: "Incident summary generation", col2: "Markdown Export", col3: "620 tokens / 480ms", status: "SUCCESS" },
            ]}
          />
        );
      case 'pipeline':
        return (
          <GenericScreen
            title="Data Pipeline & Streaming Telemetry"
            subtitle="Kafka consumer lag, feature store synchronization, batch extraction SLAs."
            badge="Pipeline Engine"
            icon="schema"
            metric1={{ label: "Streaming Ingestion", value: "24.5k msg/s", note: "Kafka partition 0..7" }}
            metric2={{ label: "Consumer Group Lag", value: "12 records", note: "Real-time sync" }}
            metric3={{ label: "SLA Adherence", value: "99.98%", note: "Zero dropped batches" }}
            records={[
              { id: "PIPE-10", col1: "User interaction feature ingest", col2: "Kafka -> Feast", col3: "1.2ms lag", status: "HEALTHY" },
              { id: "PIPE-11", col1: "Embedding vector indexer", col2: "Qdrant / PGVector", col3: "Batch 500", status: "HEALTHY" },
            ]}
          />
        );
      case 'memory':
        return (
          <GenericScreen
            title="Incident Intelligence & Associative Memory"
            subtitle="Historical failure pattern retrieval, vector embeddings of prior post-mortems, and runbooks."
            badge="Vector Memory DB"
            icon="memory"
            metric1={{ label: "Stored Runbooks", value: "312 Vectors", note: "Cosine index" }}
            metric2={{ label: "Similarity Search", value: "4.2ms", note: "Top-k match time" }}
            metric3={{ label: "Memory Retrieval Acc", value: "94.6%", note: "Exact failure match" }}
            records={[
              { id: "MEM-01", col1: "Recommendation Service Latency Pattern", col2: "High Affinity Match", col3: "Score: 0.94", status: "MATCHED" },
              { id: "MEM-02", col1: "Database Connection Pool Saturation", col2: "Postgres Runbook #4", col3: "Score: 0.88", status: "MATCHED" },
            ]}
          />
        );
      case 'experiments':
        return (
          <GenericScreen
            title="Experiments & Autonomous Evaluation"
            subtitle="Shadow evaluations, canary deployments, and benchmark comparisons against human on-call."
            badge="Canary Runner"
            icon="science"
            metric1={{ label: "Active Canary", value: "Canary-A (5%)", note: "Traffic slice" }}
            metric2={{ label: "MTTR Benchmark", value: "0.37s vs 32m", note: "98.8% improvement" }}
            metric3={{ label: "Hypothesis Accuracy", value: "96.4%", note: "Ground-truth verified" }}
            records={[
              { id: "EXP-01", col1: "Shadow Model Inference Comparison", col2: "v2.4.1 vs v2.4.2", col3: "Latency delta -14%", status: "RUNNING" },
              { id: "EXP-02", col1: "Autoscale Reaction Benchmark", col2: "Step 3 -> 6", col3: "1.2s total reaction", status: "PASSED" },
            ]}
          />
        );
      case 'audit_security':
        return (
          <GenericScreen
            title="Audit Logs & Cryptographic Security"
            subtitle="Immutable actor logs, RBAC enforcement records, and remediation signature verification."
            badge="Security Subsystem"
            icon="receipt_long"
            metric1={{ label: "Signed Operations", value: "1,248 Records", note: "HMAC / SHA-256 verified" }}
            metric2={{ label: "RBAC Rejections", value: "0 Violations", note: "Strict token policy" }}
            metric3={{ label: "Audit Hash Chain", value: "VALID", note: "No tampering detected" }}
            records={[
              { id: "SEC-901", col1: "JWT Bearer Token Issue: Admin", col2: "RBAC: admin", col3: "IP: 127.0.0.1", status: "AUTHORIZED" },
              { id: "SEC-902", col1: "Autonomous Remediation Executed", col2: "Agent: Supervisor", col3: "Target: Model v2.3.9", status: "SIGNED" },
            ]}
          />
        );
      case 'integrations':
        return (
          <GenericScreen
            title="Integrations & Webhook Subsystems"
            subtitle="Prometheus, Slack, PagerDuty, OpenTelemetry, Alertmanager, and cloud telemetry connect."
            badge="Connected Ecosystem"
            icon="extension"
            metric1={{ label: "Connected Sinks", value: "6 Endpoints", note: "Alertmanager / Slack / K8s" }}
            metric2={{ label: "Telemetry Ingress", value: "4.8k req/sec", note: "OpenTelemetry OTLP" }}
            metric3={{ label: "Webhook Reliability", value: "100%", note: "Retry backoff enabled" }}
            records={[
              { id: "INT-01", col1: "Prometheus Metric Scraper", col2: "HTTP /metrics", col3: "15s interval", status: "CONNECTED" },
              { id: "INT-02", col1: "PagerDuty Emergency Webhook", col2: "HTTPS Webhook", col3: "Latency 80ms", status: "CONNECTED" },
              { id: "INT-03", col1: "Slack Operational Channel", col2: "#aegis-alerts", col3: "Bot token active", status: "CONNECTED" },
            ]}
          />
        );
      case 'settings':
        return (
          <GenericScreen
            title="Settings & Platform Configuration"
            subtitle="Autonomous loops, sensitivity thresholds, telemetry retention, and API endpoints."
            badge="Configuration Engine"
            icon="settings"
            metric1={{ label: "Evaluation Frequency", value: "3.0 Seconds", note: "Autonomous daemon tick" }}
            metric2={{ label: "Remediation Mode", value: "Full Autonomous", note: "Safety dry-run enabled" }}
            metric3={{ label: "Database Engine", value: "PostgreSQL / SQLite", note: "Connected & Migration OK" }}
            records={[
              { id: "CFG-01", col1: "TARGET_MODEL_URL", col2: "http://localhost:8001", col3: "In-process fallback OK", status: "CONFIGURED" },
              { id: "CFG-02", col1: "ALERT_WEBHOOK_URL", col2: "Optional configured", col3: "HTTP POST payload", status: "CONFIGURED" },
            ]}
          />
        );
      default:
        return <LiveConsole />;
    }
  };

  return (
    <div
      className="flex h-screen w-screen overflow-hidden"
      style={{
        background: '#F8FAFC',
        color: '#0F172A',
        fontFamily: '"Inter", -apple-system, BlinkMacSystemFont, sans-serif'
      }}
    >
      {/* ── Spatial Liquid Glass Sidebar ── */}
      <aside
        style={{
          width: collapsed ? '64px' : '240px',
          minWidth: collapsed ? '64px' : '240px',
          background: 'rgba(255, 255, 255, 0.82)',
          backdropFilter: 'blur(24px) saturate(190%)',
          WebkitBackdropFilter: 'blur(24px) saturate(190%)',
          borderRight: '1px solid rgba(226, 232, 240, 0.8)',
          boxShadow: '4px 0 24px rgba(15, 23, 42, 0.04)',
          display: 'flex',
          flexDirection: 'column',
          transition: 'width 200ms cubic-bezier(0.16, 1, 0.3, 1), min-width 200ms cubic-bezier(0.16, 1, 0.3, 1)',
          zIndex: 30,
        }}
      >
        {/* Brand header */}
        <div
          style={{
            height: '52px',
            padding: '0 14px',
            borderBottom: '1px solid rgba(226, 232, 240, 0.8)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: collapsed ? 'center' : 'space-between',
            background: 'rgba(255, 255, 255, 0.5)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0 }}>
            <div
              style={{
                width: 30,
                height: 30,
                borderRadius: 6,
                background: '#FFFFFF',
                border: '1px solid rgba(226, 232, 240, 0.9)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                overflow: 'hidden',
                flexShrink: 0,
                boxShadow: '0 2px 8px rgba(15, 23, 42, 0.06)',
              }}
            >
              <img src="/logo.jpg" alt="AegisOps" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </div>
            {!collapsed && (
              <div style={{ minWidth: 0, overflow: 'hidden' }}>
                <div style={{ fontSize: 14, fontWeight: 700, color: '#0F172A', letterSpacing: '-0.3px', lineHeight: 1.2 }}>AegisOps</div>
                <div style={{ fontSize: 10, color: '#64748B', fontFamily: '"IBM Plex Mono", monospace' }}>REACT // 1.0.0</div>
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
              borderRadius: '6px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transition: 'all 150ms ease',
            }}
            onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.color = '#0284C7'; (e.currentTarget as HTMLElement).style.background = 'rgba(2, 132, 199, 0.08)'; }}
            onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.color = '#64748B'; (e.currentTarget as HTMLElement).style.background = 'transparent'; }}
          >
            <span className="material-symbols-outlined" style={{ fontSize: 18 }}>
              {collapsed ? 'chevron_right' : 'dock_to_left'}
            </span>
          </button>
        </div>

        {/* Environment Selector */}
        {!collapsed ? (
          <div style={{ padding: '10px 10px 4px' }}>
            <div
              style={{
                background: 'rgba(255, 255, 255, 0.9)',
                border: '1px solid rgba(226, 232, 240, 0.9)',
                boxShadow: '0 1px 3px rgba(15, 23, 42, 0.03)',
                borderRadius: 6,
                padding: '6px 10px',
                fontSize: 11,
                color: '#475569',
                fontFamily: '"IBM Plex Mono", monospace',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ display: 'inline-block', width: 6, height: 6, borderRadius: '50%', background: '#16A34A', boxShadow: '0 0 6px rgba(22, 163, 74, 0.4)' }} />
                <span style={{ fontWeight: 600 }}>prod-us-east-1</span>
              </div>
              <span style={{ fontSize: 10, color: '#16A34A', fontWeight: 600 }}>ONLINE</span>
            </div>
          </div>
        ) : (
          <div style={{ padding: '8px 0', display: 'flex', justifyContent: 'center' }}>
            <span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', background: '#16A34A', boxShadow: '0 0 6px rgba(22, 163, 74, 0.5)' }} title="prod-us-east-1 online" />
          </div>
        )}

        {/* Primary navigation list */}
        <nav style={{ flex: 1, overflowY: 'auto', padding: '8px 8px' }}>
          {NAV_ITEMS.map((item) => {
            const isActive = activeKey === item.key;
            return (
              <button
                key={item.key}
                onClick={() => setActiveKey(item.key)}
                title={collapsed ? item.label : undefined}
                className="spatial-nav-item"
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 9,
                  padding: collapsed ? '9px 0' : '7px 10px',
                  justifyContent: collapsed ? 'center' : 'flex-start',
                  borderRadius: 6,
                  border: isActive ? '1px solid rgba(2, 132, 199, 0.35)' : '1px solid transparent',
                  cursor: 'pointer',
                  background: isActive ? 'rgba(2, 132, 199, 0.08)' : 'transparent',
                  color: isActive ? '#0284C7' : '#475569',
                  boxShadow: isActive ? '0 2px 8px rgba(2, 132, 199, 0.08), inset 0 1px 1px #FFFFFF' : 'none',
                  fontSize: 12,
                  fontWeight: isActive ? 600 : 500,
                  textAlign: 'left',
                  marginBottom: 3,
                }}
                onMouseEnter={(e) => {
                  if (!isActive) {
                    (e.currentTarget as HTMLElement).style.background = 'rgba(241, 245, 249, 0.8)';
                    (e.currentTarget as HTMLElement).style.color = '#0F172A';
                  }
                }}
                onMouseLeave={(e) => {
                  if (!isActive) {
                    (e.currentTarget as HTMLElement).style.background = 'transparent';
                    (e.currentTarget as HTMLElement).style.color = '#475569';
                  }
                }}
              >
                <span
                  className="material-symbols-outlined"
                  style={{
                    fontSize: 18,
                    flexShrink: 0,
                    fontVariationSettings: isActive ? "'FILL' 1" : "'FILL' 0",
                    color: isActive ? '#0284C7' : '#94A3B8',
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
                      background: 'rgba(220, 38, 38, 0.1)',
                      border: '1px solid rgba(220, 38, 38, 0.3)',
                      color: '#DC2626',
                      fontSize: 10,
                      fontWeight: 700,
                      padding: '1px 6px',
                      borderRadius: 4,
                      lineHeight: '14px',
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
      <div style={{ flex: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column', background: 'transparent' }}>
        {/* Top Operational Bar (Liquid Glassmorphism) */}
        <header
          className="liquid-shimmer-border"
          style={{
            height: '52px',
            borderBottom: '1px solid rgba(226, 232, 240, 0.8)',
            background: 'rgba(255, 255, 255, 0.78)',
            backdropFilter: 'blur(24px) saturate(190%)',
            WebkitBackdropFilter: 'blur(24px) saturate(190%)',
            boxShadow: '0 4px 20px rgba(15, 23, 42, 0.03)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 24px',
            flexShrink: 0,
            zIndex: 20,
          }}
        >
          {/* Breadcrumb Hierarchy */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: 13 }}>
            <span style={{ color: '#64748B', fontWeight: 500 }}>AegisOps</span>
            <span style={{ color: '#CBD5E1' }}>/</span>
            <span style={{ color: '#0F172A', fontWeight: 700 }}>{activeNav.label}</span>
          </div>

          {/* Quick Technical Actions */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                background: 'rgba(255, 255, 255, 0.85)',
                border: '1px solid rgba(226, 232, 240, 0.9)',
                boxShadow: '0 1px 3px rgba(15, 23, 42, 0.04)',
                borderRadius: '6px',
                padding: '5px 12px',
                fontSize: 12,
                color: '#64748B',
              }}
            >
              <span className="material-symbols-outlined" style={{ fontSize: 15, color: '#94A3B8' }}>
                search
              </span>
              <span>Search incidents, logs, models...</span>
              <kbd style={{ fontSize: 10, background: '#F1F5F9', border: '1px solid #CBD5E1', padding: '1px 5px', borderRadius: 3, color: '#475569', fontFamily: '"IBM Plex Mono", monospace', fontWeight: 600 }}>
                Ctrl+K
              </kbd>
            </div>

            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '5px 10px',
                borderRadius: '6px',
                background: 'rgba(255, 255, 255, 0.85)',
                border: '1px solid rgba(226, 232, 240, 0.9)',
                boxShadow: '0 1px 3px rgba(15, 23, 42, 0.04)',
                color: '#475569',
                fontSize: 11,
                fontFamily: '"IBM Plex Mono", monospace',
                fontWeight: 600,
              }}
            >
              <span>WINDOW: 1H</span>
            </div>

            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '5px 10px',
                borderRadius: '6px',
                background: 'rgba(22, 163, 74, 0.08)',
                border: '1px solid rgba(22, 163, 74, 0.3)',
                boxShadow: '0 2px 6px rgba(22, 163, 74, 0.08)',
                color: '#16A34A',
                fontSize: 11,
                fontFamily: '"IBM Plex Mono", monospace',
                fontWeight: 700,
              }}
            >
              <span style={{ width: 6, height: 6, borderRadius: '50%', background: '#16A34A', display: 'inline-block', boxShadow: '0 0 6px rgba(22, 163, 74, 0.5)' }} />
              SLO 99.98%
            </div>
          </div>
        </header>

        {/* Dynamic Screen Viewport */}
        <div style={{ flex: 1, overflow: 'auto', height: '100%', background: 'transparent', padding: '24px' }}>
          <div key={activeKey} className="view-enter h-full">
            {renderContent()}
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;
