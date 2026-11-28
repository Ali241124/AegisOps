import React, { useState } from 'react';

export const IncidentsScreen: React.FC = () => {
  const [selectedIncident, setSelectedIncident] = useState('INC-2409');

  const incidents = [
    {
      id: 'INC-2409',
      title: 'Inference p95 latency spike (840ms)',
      component: 'Recommendation Service · Prometheus',
      severity: 'CRITICAL',
      status: 'Awaiting Approval',
      agent: 'Investigation',
      created: '10:30 UTC',
      timeline: [
        { time: '10:30', desc: 'Anomaly detected (p95 840ms)' },
        { time: '10:31', desc: 'Incident automatically created' },
        { time: '10:32', desc: 'Monitoring agent collected evidence' },
        { time: '10:33', desc: 'Investigation agent started root-cause analysis' },
      ],
      proposedAction: 'Scale inference replicas from 3 to 6 and re-route 30% traffic to fallback cluster.',
    },
    {
      id: 'INC-2408',
      title: 'Feature PSI drift > 0.25 on user_affinity',
      component: 'ML Inference Engine · Model Monitor',
      severity: 'HIGH',
      status: 'Remediated',
      agent: 'ML Diagnosis',
      created: '10:12 UTC',
      timeline: [
        { time: '10:12', desc: 'Feature drift threshold breached' },
        { time: '10:13', desc: 'Statistical profiler confirmed distribution shift' },
        { time: '10:14', desc: 'Reverted model checkpoint to v2.3.9' },
      ],
      proposedAction: 'Rollback model version to v2.3.9 and trigger retrain job.',
    },
    {
      id: 'INC-2407',
      title: 'PostgreSQL connection pool near saturation (94%)',
      component: 'PostgreSQL Primary · Connection Pooler',
      severity: 'MEDIUM',
      status: 'Resolved',
      agent: 'DB Healer',
      created: '09:45 UTC',
      timeline: [
        { time: '09:45', desc: 'Active connections 188/200' },
        { time: '09:46', desc: 'Terminated 12 idle zombie sessions' },
        { time: '09:47', desc: 'Connection pool restored to 42%' },
      ],
      proposedAction: 'Evict idle connections and tune pool timeout.',
    },
  ];

  const active = incidents.find(i => i.id === selectedIncident) || incidents[0];

  return (
    <div className="flex flex-col gap-6 max-w-7xl mx-auto w-full text-slate-800">
      {/* Incident Management Header */}
      <div className="liquid-glass rounded-xl p-6 border border-white/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500 live-pulse-badge" />
            <span className="font-mono text-xs text-rose-700 font-bold uppercase tracking-wider">Active Incident Queue</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">Incident Management</h1>
          <p className="text-xs text-slate-500 mt-1">Autonomous detection, root-cause diagnosis, policy validation, and closed-loop recovery.</p>
        </div>
        <div className="flex items-center gap-3">
          <span className="px-3 py-1 rounded-full text-xs font-mono font-bold bg-rose-50 text-rose-700 border border-rose-200">
            1 Critical
          </span>
          <span className="px-3 py-1 rounded-full text-xs font-mono font-bold bg-amber-50 text-amber-700 border border-amber-200">
            1 Awaiting Approval
          </span>
          <span className="px-3 py-1 rounded-full text-xs font-mono font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
            1 Resolved
          </span>
        </div>
      </div>

      {/* Main Grid: Incident List + Detail Pane */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Incident List */}
        <div className="lg:col-span-2 liquid-glass rounded-xl p-5 border border-white/80 shadow-lg flex flex-col gap-3">
          <h2 className="text-xs font-mono font-bold uppercase text-slate-500 tracking-wider">All Active & Historical Incidents</h2>
          <div className="flex flex-col gap-2.5">
            {incidents.map(inc => {
              const isSelected = inc.id === selectedIncident;
              return (
                <div
                  key={inc.id}
                  onClick={() => setSelectedIncident(inc.id)}
                  className={`p-4 rounded-xl border transition-all cursor-pointer ${
                    isSelected
                      ? 'bg-sky-50/80 border-sky-300 shadow-sm'
                      : 'bg-white/80 hover:bg-slate-50/80 border-slate-200/80'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-sky-700">{inc.id}</span>
                      <span className="text-slate-300">•</span>
                      <span className="text-xs font-medium text-slate-500">{inc.created}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          inc.severity === 'CRITICAL'
                            ? 'bg-rose-100 text-rose-700'
                            : inc.severity === 'HIGH'
                            ? 'bg-amber-100 text-amber-800'
                            : 'bg-slate-100 text-slate-700'
                        }`}
                      >
                        {inc.severity}
                      </span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-700">
                        {inc.status}
                      </span>
                    </div>
                  </div>
                  <h3 className="text-sm font-bold text-slate-900">{inc.title}</h3>
                  <div className="text-xs text-slate-500 mt-1 font-mono">{inc.component}</div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Selected Incident Detail Pane */}
        <div className="liquid-glass rounded-xl p-5 border border-white/80 shadow-lg flex flex-col gap-4">
          <div className="border-b border-slate-100 pb-3">
            <span className="text-[11px] font-mono font-bold text-sky-700 uppercase">{active.id} Detailed Analysis</span>
            <h3 className="text-base font-bold text-slate-900 mt-1">{active.title}</h3>
            <div className="flex items-center gap-2 mt-2">
              <span className="text-xs text-slate-500 font-mono">Assigned Agent:</span>
              <span className="text-xs font-bold font-mono text-sky-700">{active.agent}</span>
            </div>
          </div>

          <div>
            <h4 className="text-xs font-mono font-bold uppercase text-slate-500 mb-2.5">Autonomous Timeline</h4>
            <div className="flex flex-col gap-2 relative pl-4 border-l-2 border-slate-200">
              {active.timeline.map((step, idx) => (
                <div key={idx} className="relative">
                  <span className="absolute -left-[21px] top-1 w-2.5 h-2.5 rounded-full bg-sky-600" />
                  <span className="text-[11px] font-mono font-bold text-slate-500">{step.time}</span>
                  <p className="text-xs text-slate-700 font-medium">{step.desc}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-sky-50/80 border border-sky-200/80 rounded-xl p-3.5 mt-auto">
            <h4 className="text-xs font-mono font-bold text-sky-900 uppercase">Supervisor Recommended Action</h4>
            <p className="text-xs text-slate-700 mt-1 leading-relaxed">{active.proposedAction}</p>
            <div className="flex items-center gap-2 mt-3">
              <button className="flex-1 py-1.5 px-3 bg-sky-600 hover:bg-sky-700 text-white rounded-lg text-xs font-mono font-bold cursor-pointer transition-all shadow-sm">
                Approve & Execute
              </button>
              <button className="py-1.5 px-3 bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 rounded-lg text-xs font-mono font-semibold cursor-pointer transition-all">
                Reject
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
