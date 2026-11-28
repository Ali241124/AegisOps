import React, { useState } from 'react';

export const InfrastructureScreen: React.FC = () => {
  const [filter, setFilter] = useState<'all' | 'critical' | 'warning' | 'healthy'>('all');

  const services = [
    { name: 'Recommendation Service (v2.4.1)', domain: 'ML Inference', cpu: '78.2%', ram: '84.1%', latency: '840ms', status: 'CRITICAL', uptime: '99.12%' },
    { name: 'FastAPI Edge Gateway', domain: 'Networking', cpu: '34.5%', ram: '42.0%', latency: '14ms', status: 'HEALTHY', uptime: '99.99%' },
    { name: 'PostgreSQL Primary (v16.1)', domain: 'Storage & DB', cpu: '56.0%', ram: '68.4%', latency: '8ms', status: 'HEALTHY', uptime: '99.98%' },
    { name: 'Redis Cache Cluster', domain: 'In-Memory DB', cpu: '22.1%', ram: '45.3%', latency: '1.2ms', status: 'HEALTHY', uptime: '99.99%' },
    { name: 'Feature Store Daemon', domain: 'Data Pipeline', cpu: '64.8%', ram: '71.2%', latency: '120ms', status: 'WARNING', uptime: '99.85%' },
    { name: 'Kafka Ingestion Broker', domain: 'Streaming', cpu: '48.9%', ram: '55.0%', latency: '22ms', status: 'HEALTHY', uptime: '99.95%' },
  ];

  const filtered = services.filter(s => {
    if (filter === 'all') return true;
    return s.status.toLowerCase() === filter;
  });

  return (
    <div className="flex flex-col gap-6 max-w-7xl mx-auto w-full text-slate-800">
      {/* Infrastructure Observability Header */}
      <div className="liquid-glass rounded-xl p-6 border border-white/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 live-pulse-badge" />
            <span className="font-mono text-xs text-emerald-700 font-bold uppercase tracking-wider">Cluster Status: Synchronized</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">Infrastructure Observability</h1>
          <p className="text-xs text-slate-500 mt-1">Real-time compute, memory saturation, container health, and connection telemetry.</p>
        </div>
        <div className="flex items-center gap-2">
          {(['all', 'healthy', 'warning', 'critical'] as const).map(f => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1.5 rounded-lg text-xs font-mono font-bold uppercase cursor-pointer transition-all ${
                filter === f
                  ? 'bg-sky-600 text-white shadow-sm'
                  : 'bg-white/80 hover:bg-slate-100 border border-slate-200 text-slate-600'
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {/* Bento Telemetry Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">Compute Load (Cluster)</div>
          <div className="text-2xl font-extrabold font-mono text-slate-900 mt-2">61.4% Avg</div>
          <div className="text-[11px] text-slate-500 mt-3 flex items-center justify-between font-mono border-t border-slate-100 pt-3">
            <span>Peak Core</span>
            <span className="text-rose-600 font-bold">Node-03 (92.4%)</span>
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">Memory Allocation</div>
          <div className="text-2xl font-extrabold font-mono text-slate-900 mt-2">72.8% RAM</div>
          <div className="text-[11px] text-slate-500 mt-3 flex items-center justify-between font-mono border-t border-slate-100 pt-3">
            <span>Buffer Free</span>
            <span className="text-emerald-600 font-bold">34.2 GB Available</span>
          </div>
        </div>

        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">Network I/O & Sockets</div>
          <div className="text-2xl font-extrabold font-mono text-sky-700 mt-2">1.42 Gbps</div>
          <div className="text-[11px] text-slate-500 mt-3 flex items-center justify-between font-mono border-t border-slate-100 pt-3">
            <span>Open Connections</span>
            <span className="text-slate-700 font-bold">148 / 200 Max</span>
          </div>
        </div>
      </div>

      {/* Services Table */}
      <div className="liquid-glass rounded-xl p-6 border border-white/80 shadow-lg">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-bold text-slate-900 tracking-wide uppercase font-mono">Service Fleet Status</h2>
          <span className="text-xs font-mono text-slate-500">{filtered.length} active instances</span>
        </div>
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white/95">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/80 text-slate-600 font-mono font-semibold uppercase">
                <th className="py-3 px-4">Service Instance</th>
                <th className="py-3 px-4">Type</th>
                <th className="py-3 px-4">CPU</th>
                <th className="py-3 px-4">Memory</th>
                <th className="py-3 px-4">p95 Latency</th>
                <th className="py-3 px-4">Uptime</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono">
              {filtered.map((s, idx) => (
                <tr key={idx} className="hover:bg-sky-50/40 transition-colors">
                  <td className="py-3 px-4 font-bold text-slate-800 font-sans">{s.name}</td>
                  <td className="py-3 px-4 text-slate-500">{s.domain}</td>
                  <td className="py-3 px-4 text-slate-700">{s.cpu}</td>
                  <td className="py-3 px-4 text-slate-700">{s.ram}</td>
                  <td className="py-3 px-4 text-sky-700 font-bold">{s.latency}</td>
                  <td className="py-3 px-4 text-slate-500">{s.uptime}</td>
                  <td className="py-3 px-4">
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                        s.status === 'CRITICAL'
                          ? 'bg-rose-100 text-rose-700 border border-rose-200'
                          : s.status === 'WARNING'
                          ? 'bg-amber-100 text-amber-800 border border-amber-200'
                          : 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                      }`}
                    >
                      {s.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
