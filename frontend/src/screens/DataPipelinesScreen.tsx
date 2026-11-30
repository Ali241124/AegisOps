// Data Pipelines - Screen 09
import { useState, useEffect } from 'react';
import { api } from '../api';

const DEFAULT_PIPELINES = [
  { name: 'transactions-etl', status: 'Failed', success: '98.4%', duration: '2m 48s', quality: '96.2%', freshness: '6m ago', statusColor: 'var(--status-critical)' },
  { name: 'feature-engineering', status: 'Healthy', success: '99.8%', duration: '1m 14s', quality: '99.9%', freshness: '42s ago', statusColor: 'var(--status-success)' },
  { name: 'model-training-data', status: 'Healthy', success: '100%', duration: '4m 12s', quality: '99.8%', freshness: '2m ago', statusColor: 'var(--status-success)' },
  { name: 'analytics-rollup', status: 'Healthy', success: '99.6%', duration: '52s', quality: '99.4%', freshness: '18s ago', statusColor: 'var(--status-success)' },
];

export default function DataPipelinesScreen() {
  const [pipelines, setPipelines] = useState(DEFAULT_PIPELINES);
  const [retrying, setRetrying] = useState(false);
  const [retrySuccess, setRetrySuccess] = useState(false);

  const stages = [
    { name: 'Source Ingest', status: 'done', time: '14s' },
    { name: 'Kafka Buffer', status: 'done', time: '8s' },
    { name: 'Spark ETL Transform', status: 'failed', time: '1m 42s (Failed)' },
    { name: 'Feature Store Write', status: 'pending', time: '–' },
  ];

  useEffect(() => {
    api.getDataPipelines().then((res: any) => {
      if (res && res.pipelines && res.pipelines.length > 0) {
        setPipelines(res.pipelines.map((p: any) => ({
          ...p,
          statusColor: p.status === 'Failed' ? 'var(--status-critical)' : 'var(--status-success)'
        })));
      }
    });
  }, []);

  const handleRetry = () => {
    setRetrying(true);
    setTimeout(() => {
      setRetrying(false);
      setRetrySuccess(true);
      setPipelines(prev => prev.map(p => p.name === 'transactions-etl' ? { ...p, status: 'Healthy', statusColor: 'var(--status-success)', freshness: 'Just now' } : p));
      setTimeout(() => setRetrySuccess(false), 4000);
    }, 1200);
  };

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Data pipelines</h1>
          <p>End-to-end visibility from ingestion to delivery.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div className="stat-grid stat-grid-5 mb-4">
        {[
          { label: 'Active pipelines', val: '12', col: 'val-white' },
          { label: 'Success rate', val: '99.2%', col: 'val-green' },
          { label: 'Failed runs', val: '02', col: 'val-red' },
          { label: 'Avg duration', val: '2m 48s', col: 'val-white' },
          { label: 'Data freshness', val: '42 sec', col: 'val-green' },
        ].map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className={`stat-value ${s.col}`}>{s.val}</div>
          </div>
        ))}
      </div>

      {/* Pipeline DAG */}
      <div className="card mb-4">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <div>
            <code style={{ fontSize: 16, fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--text-primary)' }}>transactions-etl</code>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>Production · Scheduled every 5 minutes · 1.2M records processed</div>
          </div>
          <span className="badge badge-critical">Run #8241 · Failed</span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 12, margin: '16px 0', overflowX: 'auto' }}>
          {stages.map((st: { name: string; status: string; time: string }, i: number) => (
            <div key={st.name} style={{ display: 'flex', alignItems: 'center', gap: 12, flex: 1 }}>
              <div style={{
                flex: 1,
                background: 'var(--bg-elevated)',
                border: `1px solid ${st.status === 'failed' ? 'rgba(248,81,73,0.4)' : st.status === 'done' ? 'rgba(63,185,80,0.3)' : 'var(--border-subtle)'}`,
                borderRadius: 8, padding: '12px 14px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                  <span style={{
                    width: 7, height: 7, borderRadius: '50%',
                    background: st.status === 'failed' ? 'var(--status-critical)' : st.status === 'done' ? 'var(--status-success)' : 'var(--text-muted)'
                  }} />
                  <span style={{ fontSize: 13, fontWeight: 600, color: st.status === 'failed' ? 'var(--status-critical)' : 'var(--text-primary)' }}>{st.name}</span>
                </div>
                <div style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>{st.time}</div>
              </div>
              {i < stages.length - 1 && <span style={{ color: 'var(--text-muted)' }}>→</span>}
            </div>
          ))}
        </div>

        <div style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
          Dependency: PostgreSQL → Redis → Feature store &nbsp;/&nbsp; Schema contract v4.2
        </div>
      </div>

      {/* Bottom grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div className="card">
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12 }}>Pipeline inventory</div>
            <table className="data-table">
              <thead>
                <tr><th>Pipeline</th><th>Status</th><th>Success</th><th>Duration</th><th>Quality</th><th>Freshness</th></tr>
              </thead>
              <tbody>
                {pipelines.map(p => (
                  <tr key={p.name}>
                    <td><span className="mono">{p.name}</span></td>
                    <td><span style={{ color: p.statusColor, fontWeight: 500 }}>{p.status}</span></td>
                    <td>{p.success}</td>
                    <td><span style={{ fontFamily: 'var(--font-mono)', fontSize: 12 }}>{p.duration}</span></td>
                    <td>{p.quality}</td>
                    <td><span style={{ fontSize: 12, color: 'var(--text-muted)' }}>{p.freshness}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>Data quality checks</div>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 6 }}>
              Completeness 96.2% &nbsp;&nbsp; Validity 98.8% &nbsp;&nbsp; Uniqueness 100%
            </div>
            <div style={{ fontSize: 12, color: 'var(--status-warning)', fontFamily: 'var(--font-mono)' }}>
              248 records quarantined · Upstream owner notified · Contract v4.2
            </div>
          </div>
        </div>

        {/* Failure detail */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--status-critical)', marginBottom: 8 }}>Transform stage failed</div>
            <div style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: 'var(--status-critical)', marginBottom: 12 }}>SCHEMA_VALIDATION_ERROR</div>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: 16 }}>
              Column <code style={{ color: 'var(--accent-cyan)' }}>payment_method</code> received an unexpected null value in 248 records. Downstream loading was safely paused.
            </div>
            <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>Retry history</div>
            {[
              { ts: '09:40:12', msg: 'Attempt 1 · schema mismatch' },
              { ts: '09:41:12', msg: 'Attempt 2 · schema mismatch' },
              { ts: '09:42:12', msg: 'Retries paused · operator review' },
            ].map((r, i) => (
              <div key={i} style={{ display: 'flex', gap: 10, fontSize: 12, marginBottom: 6 }}>
                <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>{r.ts}</span>
                <span style={{ color: 'var(--text-secondary)' }}>{r.msg}</span>
              </div>
            ))}
          </div>
          <div style={{ marginTop: 16 }}>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 12 }}>Quarantined records available for review. No invalid data reached production tables.</div>
            {retrySuccess ? (
              <div style={{ background: 'rgba(63,185,80,0.1)', border: '1px solid rgba(63,185,80,0.3)', borderRadius: 6, padding: '8px 12px', textAlign: 'center', color: 'var(--status-success)', fontSize: 12, fontWeight: 600 }}>
                ✓ Stage retried successfully. Pipeline resumed.
              </div>
            ) : (
              <button className="btn btn-ghost btn-sm" style={{ color: 'var(--accent-cyan)', width: '100%', justifyContent: 'center' }} onClick={handleRetry} disabled={retrying}>
                {retrying ? 'Retrying stage...' : 'Review & retry stage →'}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
