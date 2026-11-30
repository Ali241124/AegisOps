// Services Screen
import { useState, useEffect } from 'react';
import { api } from '../api';

const DEFAULT_SERVICES = [
  { name: 'payment-api', tier: 'Tier-0', owner: 'Payments', replicas: '3 / 3', latency: '842 ms', errorRate: '2.4%', status: 'Degraded', col: 'var(--status-critical)' },
  { name: 'auth-service', tier: 'Tier-0', owner: 'Identity', replicas: '6 / 6', latency: '46 ms', errorRate: '0.01%', status: 'Healthy', col: 'var(--status-success)' },
  { name: 'fraud-detector', tier: 'Tier-1', owner: 'ML Platform', replicas: '4 / 4', latency: '92 ms', errorRate: '0.12%', status: 'Healthy', col: 'var(--status-success)' },
  { name: 'checkout-web', tier: 'Tier-0', owner: 'Storefront', replicas: '8 / 8', latency: '61 ms', errorRate: '0.05%', status: 'Healthy', col: 'var(--status-success)' },
  { name: 'event-stream', tier: 'Tier-1', owner: 'Data Core', replicas: '3 / 3', latency: '164 ms', errorRate: '0.8%', status: 'Warning', col: 'var(--status-warning)' },
];

export default function ServicesScreen() {
  const [services, setServices] = useState(DEFAULT_SERVICES);

  useEffect(() => {
    api.getInfrastructureServices().then(res => {
      if (res && res.services && res.services.length > 0) {
        setServices(res.services.map(s => ({
          name: s.name,
          tier: s.tier || 'Tier-0',
          owner: s.owner || 'Platform Team',
          replicas: s.replicas || '3 / 3',
          latency: s.latency || '50 ms',
          errorRate: s.error_rate || '0.00%',
          status: s.status,
          col: s.status === 'Degraded' ? 'var(--status-critical)' : s.status === 'Warning' ? 'var(--status-warning)' : 'var(--status-success)'
        })));
      }
    });
  }, []);

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Services</h1>
          <p>Service catalog, ownership, and real-time SLO status.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div className="card">
        <table className="data-table">
          <thead>
            <tr><th>Service</th><th>Tier</th><th>Owner</th><th>Replicas</th><th>p99 Latency</th><th>Error Rate</th><th>Status</th></tr>
          </thead>
          <tbody>
            {services.map(s => (
              <tr key={s.name}>
                <td><span className="mono">{s.name}</span></td>
                <td><span className="badge badge-neutral">{s.tier}</span></td>
                <td>{s.owner}</td>
                <td><span className="font-mono">{s.replicas}</span></td>
                <td><span className="font-mono">{s.latency}</span></td>
                <td><span className="font-mono">{s.errorRate}</span></td>
                <td><span style={{ color: s.col, fontWeight: 500 }}>● {s.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
