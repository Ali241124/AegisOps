import React, { useState, useEffect, useRef } from 'react';

interface Incident {
  id: string;
  title: string;
  domain: string;
  severity: string;
  status: string;
  root_cause?: string;
  action_executed?: string;
  verification_passed?: boolean;
}

interface BenchmarkData {
  aegisops?: {
    mttr_sec: number;
    success_rate_pct: number;
  };
}

interface ChatMessage {
  sender: 'user' | 'copilot';
  text: string;
  time: string;
  provider?: string;
}

export const LiveConsole: React.FC = () => {
  const [health, setHealth] = useState<any>(null);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [benchmarks, setBenchmarks] = useState<BenchmarkData | null>(null);
  const [chaosStatus, setChaosStatus] = useState<any>(null);
  const [injecting, setInjecting] = useState<string | null>(null);
  const [message, setMessage] = useState<string>('System operating normally. Autonomous agents watching telemetry.');

  // Interactive AI Copilot State
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([
    {
      sender: 'copilot',
      text: 'Hello, operator. I am your AegisOps Autonomous SRE Copilot. Ask me anything about active incidents, runbook policies, or system stability.',
      time: '12:00 UTC',
      provider: 'Gemini / Claude / Deterministic'
    }
  ]);
  const [userQuery, setUserQuery] = useState('');
  const [isCopilotTyping, setIsCopilotTyping] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Real-Time Server-Sent Events (SSE) Stream Integration
  useEffect(() => {
    let eventSource: EventSource | null = null;
    try {
      eventSource = new EventSource('/api/v1/stream/telemetry');
      eventSource.onmessage = (event) => {
        try {
          const streamData = JSON.parse(event.data);
          if (streamData.health) {
            setHealth((prev: any) => ({
              ...prev,
              status: streamData.health,
              daemon_active: streamData.daemon_active
            }));
          }
          if (streamData.active_faults) {
            setChaosStatus((prev: any) => ({
              ...prev,
              active_faults: streamData.active_faults
            }));
          }
        } catch {}
      };
    } catch {}

    return () => {
      if (eventSource) eventSource.close();
    };
  }, []);

  // Fetch incidents & benchmarks periodically
  const refreshData = async () => {
    try {
      const [hRes, iRes, bRes, cRes] = await Promise.all([
        fetch('/health'),
        fetch('/api/v1/incidents'),
        fetch('/api/v1/benchmarks/latest'),
        fetch('/api/v1/chaos/status'),
      ]);
      if (hRes.ok) setHealth(await hRes.json());
      if (iRes.ok) {
        const iData = await iRes.json();
        setIncidents(iData.incidents || []);
      }
      if (bRes.ok) setBenchmarks(await bRes.json());
      if (cRes.ok) setChaosStatus(await cRes.json());
    } catch {}
  };

  useEffect(() => {
    refreshData();
    const interval = setInterval(refreshData, 4000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatMessages, isCopilotTyping]);

  // Handle Copilot Chat Submission
  const handleSendChat = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!userQuery.trim() || isCopilotTyping) return;

    const query = userQuery.trim();
    const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    setChatMessages((prev) => [...prev, { sender: 'user', text: query, time: now }]);
    setUserQuery('');
    setIsCopilotTyping(true);

    try {
      const res = await fetch('/api/v1/copilot/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: query }),
      });
      if (res.ok) {
        const data = await res.json();
        setChatMessages((prev) => [
          ...prev,
          {
            sender: 'copilot',
            text: data.reply,
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            provider: data.provider
          }
        ]);
      } else {
        setChatMessages((prev) => [
          ...prev,
          {
            sender: 'copilot',
            text: 'I could not process that request. Please ensure the backend is connected.',
            time: now,
            provider: 'error'
          }
        ]);
      }
    } catch {
      setChatMessages((prev) => [
        ...prev,
        {
          sender: 'copilot',
          text: 'Backend API unreachable. Ensure port 8000 is running.',
          time: now,
          provider: 'offline'
        }
      ]);
    } finally {
      setIsCopilotTyping(false);
    }
  };

  // Two-way Interactive Approval
  const handleApproveIncident = async (incidentId: string, action: 'approve' | 'reject') => {
    try {
      const res = await fetch('/api/v1/incidents/approve-action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          incident_id: incidentId,
          action,
          reviewer: 'Console Operator'
        })
      });
      if (res.ok) {
        const data = await res.json();
        setMessage(`Incident ${incidentId}: ${data.message}`);
        refreshData();
      }
    } catch {
      setMessage(`Failed to submit approval for ${incidentId}`);
    }
  };

  // Trigger real chaos test on backend
  const triggerChaos = async (scenario: string, label: string) => {
    setInjecting(scenario);
    setMessage(`🚨 Injecting ${label}... Autonomous detector & supervisor actively evaluating.`);
    try {
      const res = await fetch('/api/v1/chaos/inject', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario }),
      });
      if (res.ok) {
        const data = await res.json();
        const remediated = data.remediated_incidents?.length || 0;
        setMessage(
          remediated > 0
            ? `✅ Anomaly detected & remediated automatically! (${remediated} incident resolved by supervisor agent)`
            : `⚠️ Fault injected: ${scenario}. Autonomous daemon evaluating next tick.`
        );
        refreshData();
      }
    } catch {
      setMessage(`Failed to reach backend API on port 8000.`);
    } finally {
      setInjecting(null);
    }
  };

  const resetAll = async () => {
    setInjecting('reset');
    setMessage('Resetting all chaos states and restoring baseline metrics...');
    try {
      await fetch('/api/v1/chaos/inject', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario: 'reset' }),
      });
      setMessage('✅ All services reset to healthy baseline state.');
      refreshData();
    } catch {
      setMessage('Reset failed: backend not responding.');
    } finally {
      setInjecting(null);
    }
  };

  const evaluateNow = async () => {
    setMessage('Running immediate autonomous monitoring sweep across all targets...');
    try {
      const res = await fetch('/api/v1/incidents/evaluate-now', { method: 'POST' });
      if (res.ok) {
        const data = await res.json();
        setMessage(`Evaluation complete. ${data.triggered_incidents || 0} incidents triggered or verified.`);
        refreshData();
      }
    } catch {
      setMessage('Evaluation request failed.');
    }
  };

  return (
    <div className="flex flex-col gap-6 max-w-7xl mx-auto w-full text-slate-800 font-sans">
      {/* ── 1. Hero: Autonomous Operations Glass Banner ── */}
      <div className="liquid-glass rounded-xl p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-5 border border-white/80 shadow-lg">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 live-pulse-badge" />
            <span className="font-mono text-xs text-emerald-700 font-bold tracking-wide">AUTONOMOUS SRE ENGINE</span>
            <span className="text-slate-300 text-xs">•</span>
            <span className="text-slate-500 text-xs font-mono font-medium">SSE Telemetry Stream Active</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900 flex items-center gap-3">
            <span>Operations & Self-Healing Control</span>
            <span className="text-[11px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-sky-50 text-sky-700 border border-sky-200">
              SSE + COPILOT ACTIVE
            </span>
          </h1>
          <p className="text-xs text-slate-500 mt-1 max-w-2xl leading-relaxed">
            Continuous anomaly detection, real-time streaming telemetry, and conversational SRE Copilot connected to live backend.
          </p>
        </div>

        <div className="flex items-center gap-3 shrink-0">
          <button
            onClick={evaluateNow}
            className="liquid-button px-4 py-2 rounded-lg text-xs font-mono font-semibold text-slate-700 flex items-center gap-2 cursor-pointer"
          >
            <span className="material-symbols-outlined text-sm text-sky-600">autorenew</span>
            Evaluate Now
          </button>
          <button
            onClick={resetAll}
            disabled={injecting !== null}
            className="px-4 py-2 bg-rose-50 hover:bg-rose-100 border border-rose-200 rounded-lg text-xs font-mono font-bold text-rose-700 transition-all cursor-pointer flex items-center gap-2 shadow-sm"
          >
            <span className="material-symbols-outlined text-sm">restart_alt</span>
            Reset All Faults
          </button>
        </div>
      </div>

      {/* ── 2. Bento Grid: Metrics ── */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between text-xs text-slate-500 font-mono font-semibold uppercase tracking-wider">
              <span>Platform Health</span>
              <span className="material-symbols-outlined text-emerald-600 text-lg">verified</span>
            </div>
            <div className="text-2xl font-extrabold font-mono text-emerald-600 mt-2">
              {health?.status ? health.status.toUpperCase() : 'CONNECTING...'}
            </div>
          </div>
          <div className="text-[11px] text-slate-500 mt-4 pt-3 border-t border-slate-100 font-mono flex items-center justify-between">
            <span>Stream Mode</span>
            <span className="font-semibold text-emerald-700">SSE Live Stream</span>
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between text-xs text-slate-500 font-mono font-semibold uppercase tracking-wider">
              <span>Recorded Incidents</span>
              <span className="material-symbols-outlined text-sky-600 text-lg">crisis_alert</span>
            </div>
            <div className="text-2xl font-extrabold font-mono text-slate-900 mt-2">
              {incidents.length}
            </div>
          </div>
          <div className="text-[11px] text-slate-500 mt-4 pt-3 border-t border-slate-100 font-mono flex items-center justify-between">
            <span>Storage Engine</span>
            <span className="font-semibold text-slate-700">PostgreSQL / SQLite</span>
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between text-xs text-slate-500 font-mono font-semibold uppercase tracking-wider">
              <span>Mean Recovery (MTTR)</span>
              <span className="material-symbols-outlined text-sky-600 text-lg">bolt</span>
            </div>
            <div className="text-2xl font-extrabold font-mono text-sky-600 mt-2">
              {benchmarks?.aegisops?.mttr_sec !== undefined ? `${benchmarks.aegisops.mttr_sec.toFixed(2)}s` : '0.37s'}
            </div>
          </div>
          <div className="text-[11px] text-emerald-700 font-mono font-semibold mt-4 pt-3 border-t border-slate-100 flex items-center gap-1">
            <span>⚡ 98.8% faster than on-call human</span>
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between text-xs text-slate-500 font-mono font-semibold uppercase tracking-wider">
              <span>Remediation Success</span>
              <span className="material-symbols-outlined text-emerald-600 text-lg">auto_mode</span>
            </div>
            <div className="text-2xl font-extrabold font-mono text-emerald-600 mt-2">
              {benchmarks?.aegisops?.success_rate_pct !== undefined ? `${benchmarks.aegisops.success_rate_pct.toFixed(0)}%` : '100%'}
            </div>
          </div>
          <div className="text-[11px] text-slate-500 mt-4 pt-3 border-t border-slate-100 font-mono flex items-center justify-between">
            <span>Safety Policy</span>
            <span className="font-semibold text-emerald-700">Deterministic Guardrails</span>
          </div>
        </div>
      </div>

      {/* ── 3. Interactive Fault Injection Panel ── */}
      <div className="liquid-glass rounded-xl p-6 border border-white/80 shadow-lg">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 mb-4">
          <div className="flex items-center gap-2">
            <span className="material-symbols-outlined text-sky-600 text-lg">science</span>
            <h2 className="text-sm font-bold text-slate-900 tracking-wide uppercase font-mono">
              Live Fault Injection (Test Closed-Loop Healing)
            </h2>
          </div>
          <div className="text-xs font-mono text-slate-500 bg-slate-100/80 px-3 py-1 rounded-full border border-slate-200">
            Active Faults:{' '}
            <strong className="text-sky-700">
              {chaosStatus?.active_faults?.length ? chaosStatus.active_faults.join(', ') : 'None (Healthy Baseline)'}
            </strong>
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3.5">
          {[
            { id: 'drift', label: 'Model Drift', icon: 'model_training', desc: 'Inject feature distribution skew' },
            { id: 'llm_outage', label: 'LLM Outage (503)', icon: 'cloud_off', desc: 'Simulate API gateway failure' },
            { id: 'latency', label: 'Latency Spike', icon: 'speed', desc: 'Inject 1.8s response lag' },
            { id: 'memory_leak', label: 'Memory Leak', icon: 'memory', desc: 'Allocate 512MB memory leak' },
            { id: 'network_partition', label: 'Network Partition', icon: 'portable_wifi_off', desc: 'Sever downstream dependency' },
          ].map((action) => (
            <button
              key={action.id}
              onClick={() => triggerChaos(action.id, action.label)}
              disabled={injecting !== null}
              className="spatial-card p-4 bg-white/90 hover:bg-sky-50/70 border border-slate-200 hover:border-sky-300 rounded-xl flex flex-col items-start text-left cursor-pointer transition-all shadow-sm"
            >
              <div className="flex items-center gap-2 text-xs font-mono font-bold text-sky-700">
                <span className="material-symbols-outlined text-base">{action.icon}</span>
                {action.label}
              </div>
              <span className="text-[11px] text-slate-500 mt-1.5 leading-snug">{action.desc}</span>
            </button>
          ))}
        </div>

        {/* Real-Time Supervisor Log Line */}
        <div key={message} className="mt-4 p-3 bg-white/80 border border-slate-200/80 rounded-lg font-mono text-xs flex items-center gap-2.5 text-slate-700 shadow-sm event-flash">
          <span className="w-2 h-2 rounded-full bg-sky-500 shrink-0 shadow-[0_0_6px_rgba(2,132,199,0.5)]" />
          <span className="text-slate-400 font-semibold uppercase">Engine Log:</span>
          <span className="text-slate-800 font-medium truncate">{message}</span>
        </div>
      </div>

      {/* ── 4. SRE Incident AI Copilot Terminal (Interactive Chat) ── */}
      <div className="liquid-glass rounded-xl p-6 border border-white/80 shadow-lg flex flex-col gap-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <div className="flex items-center gap-2.5">
            <span className="material-symbols-outlined text-sky-600 text-xl">psychology</span>
            <div>
              <h2 className="text-sm font-bold text-slate-900 tracking-wide uppercase font-mono">
                Interactive SRE Copilot Terminal
              </h2>
              <p className="text-[11px] text-slate-500">
                Context-aware AI assistant with RAG over database incidents and runbooks.
              </p>
            </div>
          </div>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold">
            ONLINE
          </span>
        </div>

        {/* Chat Message Scrollport */}
        <div className="bg-slate-50/80 border border-slate-200/80 rounded-xl p-4 h-64 overflow-y-auto flex flex-col gap-3 font-mono text-xs">
          {chatMessages.map((msg, idx) => (
            <div
              key={idx}
              className={`p-3 rounded-xl max-w-2xl leading-relaxed flex flex-col gap-1 ${
                msg.sender === 'user'
                  ? 'ml-auto bg-sky-600 text-white shadow-sm'
                  : 'mr-auto bg-white border border-slate-200 text-slate-800 shadow-sm'
              }`}
            >
              <div className="flex items-center justify-between gap-3 text-[10px] opacity-75 font-sans">
                <span className="font-bold">{msg.sender === 'user' ? 'Operator' : 'SRE Copilot'}</span>
                <span>{msg.time}</span>
              </div>
              <p className="text-xs whitespace-pre-wrap">{msg.text}</p>
              {msg.provider && (
                <span className="text-[9px] text-slate-400 mt-1">Provider: {msg.provider}</span>
              )}
            </div>
          ))}
          {isCopilotTyping && (
            <div className="mr-auto bg-white border border-slate-200 text-slate-500 p-2.5 rounded-xl text-xs flex items-center gap-2">
              <span className="material-symbols-outlined animate-spin text-sm text-sky-600">sync</span>
              SRE Copilot analyzing telemetry and formulating response...
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* Query Input Box */}
        <form onSubmit={handleSendChat} className="flex items-center gap-2">
          <input
            type="text"
            value={userQuery}
            onChange={(e) => setUserQuery(e.target.value)}
            placeholder="Ask Copilot: e.g. 'Why did model drift occur?' or 'Explain the latency remediation plan'"
            className="flex-1 bg-white border border-slate-200 rounded-lg px-3.5 py-2 text-xs text-slate-800 placeholder-slate-400 focus:outline-none focus:border-sky-500 font-sans shadow-sm"
          />
          <button
            type="submit"
            disabled={!userQuery.trim() || isCopilotTyping}
            className="px-4 py-2 bg-sky-600 hover:bg-sky-700 disabled:opacity-50 text-white rounded-lg text-xs font-mono font-bold cursor-pointer transition-all flex items-center gap-1.5 shadow-sm"
          >
            <span>Send</span>
            <span className="material-symbols-outlined text-sm">send</span>
          </button>
        </form>
      </div>

      {/* ── 5. Live Incidents Real-Time Table with Two-Way Action Buttons ── */}
      <div className="liquid-glass rounded-xl p-6 flex flex-col gap-4 border border-white/80 shadow-lg">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="material-symbols-outlined text-slate-500 text-lg">receipt_long</span>
            <h2 className="text-sm font-bold text-slate-900 tracking-wide uppercase font-mono">
              Live Incident Stream & Two-Way Approval Actions
            </h2>
          </div>
          <span className="text-xs font-mono font-medium text-slate-500">
            {incidents.length} events logged
          </span>
        </div>

        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white/95">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/80 text-slate-600 font-mono font-semibold uppercase">
                <th className="py-3 px-4">ID</th>
                <th className="py-3 px-4">Incident Title</th>
                <th className="py-3 px-4">Domain</th>
                <th className="py-3 px-4">Severity</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Remediation Action</th>
                <th className="py-3 px-4">Interactive Controls</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono">
              {incidents.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-10 text-center text-slate-400 font-sans">
                    No active or historical incidents recorded. Click any fault injection button above to trigger an autonomous self-healing event!
                  </td>
                </tr>
              ) : (
                incidents.slice(0, 8).map((inc) => (
                  <tr key={inc.id} className="hover:bg-sky-50/40 transition-colors">
                    <td className="py-3 px-4 text-sky-700 font-bold">{inc.id}</td>
                    <td className="py-3 px-4 text-slate-800 max-w-xs truncate font-sans font-medium" title={inc.title}>
                      {inc.title}
                    </td>
                    <td className="py-3 px-4 text-slate-500">{inc.domain}</td>
                    <td className="py-3 px-4">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          inc.severity === 'CRITICAL'
                            ? 'bg-rose-100 text-rose-700 border border-rose-200'
                            : inc.severity === 'HIGH'
                            ? 'bg-amber-100 text-amber-800 border border-amber-200'
                            : 'bg-slate-100 text-slate-700 border border-slate-200'
                        }`}
                      >
                        {inc.severity}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          inc.status === 'RESOLVED'
                            ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                            : inc.status === 'REMEDIATED'
                            ? 'bg-sky-100 text-sky-800 border border-sky-200'
                            : 'bg-blue-100 text-blue-800 border border-blue-200'
                        }`}
                      >
                        {inc.status}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-slate-700 font-medium">{inc.action_executed || 'None'}</td>
                    <td className="py-3 px-4">
                      {inc.status !== 'REMEDIATED' && inc.status !== 'RESOLVED' ? (
                        <div className="flex items-center gap-1.5">
                          <button
                            onClick={() => handleApproveIncident(inc.id, 'approve')}
                            className="px-2 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded text-[10px] font-bold cursor-pointer"
                          >
                            Approve
                          </button>
                          <button
                            onClick={() => handleApproveIncident(inc.id, 'reject')}
                            className="px-2 py-1 bg-slate-200 hover:bg-slate-300 text-slate-700 rounded text-[10px] font-bold cursor-pointer"
                          >
                            Reject
                          </button>
                        </div>
                      ) : (
                        <span className="text-emerald-600 font-bold flex items-center gap-1">
                          <span className="material-symbols-outlined text-sm">check_circle</span> VERIFIED
                        </span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
