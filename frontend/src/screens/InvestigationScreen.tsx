import React, { useState } from 'react';

export const InvestigationScreen: React.FC = () => {
  const [selectedHypothesis, setSelectedHypothesis] = useState(0);

  const hypotheses = [
    { title: 'Feature Distribution Drift (user_affinity)', confidence: 96, evidence: 'KS-test p-value < 1e-4, PSI metric jumped from 0.08 to 0.32 in batch window #412.' },
    { title: 'Downstream Database Lock Contention', confidence: 42, evidence: 'Connection spikes observed on PG-01, but query queue latency remained < 25ms.' },
    { title: 'Memory Fragmentation / GC Stall', confidence: 18, evidence: 'Resident set size stable at 71%, no major garbage collection pauses recorded.' },
  ];

  return (
    <div className="flex flex-col gap-6 max-w-7xl mx-auto w-full text-slate-800">
      <div className="liquid-glass rounded-xl p-6 border border-white/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2.5 h-2.5 rounded-full bg-sky-500 live-pulse-badge" />
            <span className="font-mono text-xs text-sky-700 font-bold uppercase tracking-wider">AI Root Cause Engine</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">AI Investigation & Multi-Agent Diagnosis</h1>
          <p className="text-xs text-slate-500 mt-1">Automated hypothesis formulation, Bayesian causal graphs, and multimodal telemetry correlation.</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => {
              alert('AI Deep Correlation triggered across Jaeger distributed traces and Bayesian causal graphs.');
            }}
            className="px-3.5 py-2 bg-sky-600 hover:bg-sky-700 text-white rounded-lg text-xs font-mono font-bold cursor-pointer transition-all shadow-sm flex items-center gap-1.5"
          >
            <span className="material-symbols-outlined text-sm">psychology</span> Run Deep Correlation
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 liquid-glass rounded-xl p-5 border border-white/80 shadow-lg flex flex-col gap-4">
          <h2 className="text-xs font-mono font-bold uppercase text-slate-500 tracking-wider">Ranked Root-Cause Hypotheses</h2>
          <div className="flex flex-col gap-3">
            {hypotheses.map((h, idx) => (
              <div
                key={idx}
                onClick={() => setSelectedHypothesis(idx)}
                className={`p-4 rounded-xl border transition-all cursor-pointer ${selectedHypothesis === idx
                    ? 'bg-sky-50/80 border-sky-300 shadow-sm'
                    : 'bg-white/80 hover:bg-slate-50 border-slate-200'
                  }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-sm font-bold text-slate-900">{h.title}</h3>
                  <div className="flex items-center gap-1.5">
                    <span className="text-xs font-mono font-bold text-sky-700">{h.confidence}%</span>
                    <span className="text-[10px] font-mono text-slate-400">Confidence</span>
                  </div>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-1.5 mb-2 overflow-hidden">
                  <div className="bg-sky-600 h-1.5 rounded-full" style={{ width: `${h.confidence}%` }} />
                </div>
                <p className="text-xs text-slate-600 leading-relaxed font-sans">{h.evidence}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="liquid-glass rounded-xl p-5 border border-white/80 shadow-lg flex flex-col gap-4">
          <h2 className="text-xs font-mono font-bold uppercase text-slate-500 tracking-wider">Diagnostic Telemetry Snapshot</h2>
          <div className="bg-slate-900 text-emerald-400 p-4 rounded-xl font-mono text-xs overflow-x-auto leading-relaxed border border-slate-800">
            <div>[08:14:02.124] PROFILER: user_affinity p99=4.82 (base=1.12)</div>
            <div>[08:14:02.311] DRIFT: KS_2SAMP stat=0.481 pval=1.2e-09</div>
            <div>[08:14:03.002] TRACE: parent_span=0x8f2a trace_id=89b1c</div>
            <div>[08:14:03.450] CAUSE_GRAPH: Node[model_drift] -&gt; Node[latency_spike] (P=0.96)</div>
            <div>[08:14:04.100] SUPERVISOR: Formulated rollback remediation</div>
          </div>
          <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-xl">
            <div className="text-xs font-mono font-bold text-emerald-800 uppercase flex items-center gap-1">
              <span className="material-symbols-outlined text-sm">check_circle</span> Automated Resolution Path
            </div>
            <p className="text-xs text-slate-700 mt-1">Traffic re-routed to cold-standby model weights; production inference latency normalized to 18ms.</p>
          </div>
        </div>
      </div>
    </div>
  );
};
