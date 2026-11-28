import React from 'react';

interface GenericScreenProps {
  title: string;
  subtitle: string;
  badge: string;
  icon: string;
  metric1: { label: string; value: string; note: string };
  metric2: { label: string; value: string; note: string };
  metric3: { label: string; value: string; note: string };
  records: Array<{ id: string; col1: string; col2: string; col3: string; status: string }>;
}

export const GenericScreen: React.FC<GenericScreenProps> = ({
  title,
  subtitle,
  badge,
  icon,
  metric1,
  metric2,
  metric3,
  records,
}) => {
  return (
    <div className="flex flex-col gap-6 max-w-7xl mx-auto w-full text-slate-800">
      <div className="liquid-glass rounded-xl p-6 border border-white/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2.5 h-2.5 rounded-full bg-sky-500 live-pulse-badge" />
            <span className="font-mono text-xs text-sky-700 font-bold uppercase tracking-wider">{badge}</span>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">{title}</h1>
          <p className="text-xs text-slate-500 mt-1">{subtitle}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">{metric1.label}</div>
          <div className="text-2xl font-extrabold font-mono text-slate-900 mt-2">{metric1.value}</div>
          <div className="text-[11px] text-slate-500 mt-3 border-t border-slate-100 pt-3 font-mono">{metric1.note}</div>
        </div>
        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">{metric2.label}</div>
          <div className="text-2xl font-extrabold font-mono text-sky-700 mt-2">{metric2.value}</div>
          <div className="text-[11px] text-slate-500 mt-3 border-t border-slate-100 pt-3 font-mono">{metric2.note}</div>
        </div>
        <div className="spatial-card liquid-glass rounded-xl p-5 border border-white/80">
          <div className="text-xs text-slate-500 font-mono font-bold uppercase">{metric3.label}</div>
          <div className="text-2xl font-extrabold font-mono text-emerald-600 mt-2">{metric3.value}</div>
          <div className="text-[11px] text-slate-500 mt-3 border-t border-slate-100 pt-3 font-mono">{metric3.note}</div>
        </div>
      </div>

      <div className="liquid-glass rounded-xl p-6 border border-white/80 shadow-lg">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <span className="material-symbols-outlined text-slate-500 text-lg">{icon}</span>
            <h2 className="text-sm font-bold text-slate-900 tracking-wide uppercase font-mono">Telemetry & Record Stream</h2>
          </div>
          <span className="text-xs font-mono text-slate-500">{records.length} items logged</span>
        </div>
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white/95">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/80 text-slate-600 font-mono font-semibold uppercase">
                <th className="py-3 px-4">Identifier</th>
                <th className="py-3 px-4">Primary Attribute</th>
                <th className="py-3 px-4">Target / Channel</th>
                <th className="py-3 px-4">Telemetry Metric</th>
                <th className="py-3 px-4">State</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono">
              {records.map((r, idx) => (
                <tr key={idx} className="hover:bg-sky-50/40 transition-colors">
                  <td className="py-3 px-4 text-sky-700 font-bold">{r.id}</td>
                  <td className="py-3 px-4 text-slate-800 font-sans font-medium">{r.col1}</td>
                  <td className="py-3 px-4 text-slate-500">{r.col2}</td>
                  <td className="py-3 px-4 text-slate-700">{r.col3}</td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">
                      {r.status}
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
