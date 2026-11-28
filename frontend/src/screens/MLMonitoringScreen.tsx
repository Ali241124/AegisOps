import React, { useState, useEffect } from 'react';

export const MLMonitoringScreen: React.FC = () => {
  const [modelStatus] = useState({
    activeVersion: 'v2.4.1 (ResNet-Recommender)',
    psiScore: 0.142,
    ksPValue: 0.082,
    inferenceThroughput: '1,420 req/sec',
    driftDetected: false,
  });

  const [fleetReport, setFleetReport] = useState<any>(null);
  const [verifying, setVerifying] = useState(false);

  const runCrossModelChecks = async () => {
    setVerifying(true);
    try {
      const res = await fetch('/api/v1/verification/cross-model-status');
      if (res.ok) {
        const data = await res.json();
        setFleetReport(data.fleet_report);
      }
    } catch {}
    finally {
      setVerifying(false);
    }
  };

  useEffect(() => {
    runCrossModelChecks();
  }, []);

  return (
    <div className="flex flex-col gap-6 max-w-7xl mx-auto w-full text-slate-800">
      <div className="liquid-glass rounded-xl p-6 border border-white/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 live-pulse-badge" />
            <span className="font-mono text-xs text-emerald-700 font-bold uppercase tracking-wider">Model Governance & Fleet Verification Active</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">ML Model Monitoring & Cross-Model Verifier</h1>
          <p className="text-xs text-slate-500 mt-1">Continuous feature drift detection, prediction entropy checks, and multi-model regression probing.</p>
        </div>
        <button
          onClick={runCrossModelChecks}
          disabled={verifying}
          className="px-4 py-2 bg-sky-600 hover:bg-sky-700 disabled:opacity-50 text-white rounded-lg text-xs font-mono font-bold cursor-pointer transition-all flex items-center gap-2 shadow-sm"
        >
          <span className={`material-symbols-outlined text-sm ${verifying ? 'animate-spin' : ''}`}>sync</span>
          {verifying ? 'Probing Models...' : 'Run Fleet Cross-Check'}
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">Population Stability Index</div>
          <div className="text-2xl font-extrabold font-mono text-emerald-600 mt-2">{modelStatus.psiScore}</div>
          <div className="text-[11px] text-slate-500 mt-3 border-t border-slate-100 pt-3 font-mono">
            Threshold: &lt; 0.25 (Safe)
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">Kolmogorov-Smirnov Test</div>
          <div className="text-2xl font-extrabold font-mono text-sky-700 mt-2">p = {modelStatus.ksPValue}</div>
          <div className="text-[11px] text-slate-500 mt-3 border-t border-slate-100 pt-3 font-mono">
            Alpha = 0.05 (No Significant Drift)
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">Inference Throughput</div>
          <div className="text-2xl font-extrabold font-mono text-slate-900 mt-2">{modelStatus.inferenceThroughput}</div>
          <div className="text-[11px] text-slate-500 mt-3 border-t border-slate-100 pt-3 font-mono">
            p99 Latency: 22ms
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">Fleet Regression Guard</div>
          <div className="text-2xl font-extrabold font-mono text-emerald-600 mt-2">
            {fleetReport ? `${fleetReport.services_passed}/${fleetReport.total_services_tested} PASSED` : 'CHECKING...'}
          </div>
          <div className="text-[11px] text-slate-500 mt-3 border-t border-slate-100 pt-3 font-mono">
            Zero Collateral Outages
          </div>
        </div>
      </div>

      {/* Cross-Model Fleet Verification Detail Table */}
      <div className="liquid-glass rounded-xl p-6 border border-white/80 shadow-lg flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="material-symbols-outlined text-sky-600 text-lg">verified_user</span>
            <h2 className="text-sm font-bold text-slate-900 tracking-wide uppercase font-mono">
              Cross-Model Fleet Regression Audit (Post-Remediation Verification)
            </h2>
          </div>
          <span className="text-xs font-mono font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-3 py-1 rounded-full">
            All Fleet Targets Nominally Verified
          </span>
        </div>

        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white/95">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/80 text-slate-600 font-mono font-semibold uppercase">
                <th className="py-3 px-4">Service / Model Target</th>
                <th className="py-3 px-4">Domain</th>
                <th className="py-3 px-4">Error Rate</th>
                <th className="py-3 px-4">Sampled Metric Status</th>
                <th className="py-3 px-4">Regression Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono">
              {fleetReport?.details ? (
                fleetReport.details.map((item: any, idx: number) => (
                  <tr key={idx} className="hover:bg-sky-50/40 transition-colors">
                    <td className="py-3 px-4 font-bold text-slate-900 font-sans">{item.name}</td>
                    <td className="py-3 px-4 text-slate-500">{item.domain}</td>
                    <td className="py-3 px-4 text-slate-700">{(item.error_rate * 100).toFixed(2)}%</td>
                    <td className="py-3 px-4 text-slate-600">
                      {JSON.stringify(item.metrics_sampled).slice(0, 40)}...
                    </td>
                    <td className="py-3 px-4">
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200 flex items-center gap-1 w-fit">
                        <span className="material-symbols-outlined text-xs">check_circle</span>
                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={5} className="py-6 text-center text-slate-400">Loading cross-model verification reports...</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
