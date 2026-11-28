import React, { useState } from 'react';

export const ChaosScreen: React.FC = () => {
  const [runningScenario, setRunningScenario] = useState<string | null>(null);
  const [chaosLog, setChaosLog] = useState<string[]>(['[IDLE] Ready to inject experimental failure scenarios.']);

  const scenarios = [
    { id: 'drift', name: 'Feature Distribution Drift', desc: 'Synthesizes sudden feature drift in recommendation input vector to test Kolmogorov-Smirnov detector.', category: 'MLOps' },
    { id: 'llm_outage', name: 'LLM Gateway 503 Cascading Failure', desc: 'Simulates upstream primary provider outage with timeout failovers to test multi-provider router.', category: 'LLMOps' },
    { id: 'latency', name: 'Network Stall (1.8s delay)', desc: 'Injects socket-level latency on backend microservice connection pool to trigger circuit breakers.', category: 'Network' },
    { id: 'memory_leak', name: 'Progressive Memory Exhaustion', desc: 'Allocates uncollected heap objects to verify OOM killer prevention and pod restart policy.', category: 'Compute' },
    { id: 'network_partition', name: 'Split-Brain Partition', desc: 'Drops 100% of packets between orchestrator and state node to evaluate partition tolerance.', category: 'Resilience' },
  ];

  const handleRun = async (id: string, name: string) => {
    setRunningScenario(id);
    setChaosLog(prev => [`[INJECT] Triggering ${name}...`, ...prev]);
    try {
      const res = await fetch('/api/v1/chaos/inject', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario: id }),
      });
      if (res.ok) {
        const data = await res.json();
        setChaosLog(prev => [`[SUCCESS] Remediated incidents: ${data.remediated_incidents?.length || 0}`, ...prev]);
      } else {
        setChaosLog(prev => [`[ERROR] Fault injected but backend returned ${res.status}`, ...prev]);
      }
    } catch {
      setChaosLog(prev => [`[FAIL] Could not connect to API on port 8000`, ...prev]);
    } finally {
      setRunningScenario(null);
    }
  };

  return (
    <div className="flex flex-col gap-6 max-w-7xl mx-auto w-full text-slate-800">
      <div className="liquid-glass rounded-xl p-6 border border-white/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500 live-pulse-badge" />
            <span className="font-mono text-xs text-rose-700 font-bold uppercase tracking-wider">Resilience Testing</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">Chaos Engineering Lab</h1>
          <p className="text-xs text-slate-500 mt-1">Stress-test autonomous recovery agents by injecting realistic production faults and network partitions.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 flex flex-col gap-3">
          <h2 className="text-xs font-mono font-bold uppercase text-slate-500 tracking-wider">Failure Injection Catalog</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {scenarios.map(sc => (
              <div key={sc.id} className="spatial-card liquid-glass rounded-xl p-5 border border-white/80 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-slate-100 text-slate-700">
                      {sc.category}
                    </span>
                    <span className="material-symbols-outlined text-rose-600 text-lg">bolt</span>
                  </div>
                  <h3 className="text-sm font-bold text-slate-900">{sc.name}</h3>
                  <p className="text-xs text-slate-500 mt-1.5 leading-relaxed">{sc.desc}</p>
                </div>
                <button
                  onClick={() => handleRun(sc.id, sc.name)}
                  disabled={runningScenario !== null}
                  className="mt-4 w-full py-2 bg-slate-900 hover:bg-slate-800 text-white rounded-lg text-xs font-mono font-bold cursor-pointer transition-all shadow-sm flex items-center justify-center gap-2"
                >
                  <span className="material-symbols-outlined text-sm text-cyan-400">play_arrow</span>
                  {runningScenario === sc.id ? 'Injecting Fault...' : 'Execute Chaos Test'}
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="liquid-glass rounded-xl p-5 border border-white/80 shadow-lg flex flex-col gap-3">
          <h2 className="text-xs font-mono font-bold uppercase text-slate-500 tracking-wider">Experiment Audit Console</h2>
          <div className="bg-slate-900 text-emerald-400 p-4 rounded-xl font-mono text-xs overflow-y-auto max-h-96 leading-relaxed border border-slate-800 flex flex-col gap-1">
            {chaosLog.map((log, idx) => (
              <div key={idx}>{log}</div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
