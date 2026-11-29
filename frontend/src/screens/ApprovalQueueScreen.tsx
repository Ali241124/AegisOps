// Approval Queue Screen
import { useState } from 'react';

export default function ApprovalQueueScreen() {
  const [items, setItems] = useState([
    { id: 'APR-0042', inc: 'INC-2026-0042', action: 'Rolling restart payment-api (1 pod)', risk: 'Medium (42/100)', requester: 'Remediation Agent', status: 'Pending' },
    { id: 'APR-0041', inc: 'INC-2026-0041', action: 'Switch fraud-detector to fallback v3.1', risk: 'Low (18/100)', requester: 'ML Diagnosis Agent', status: 'Pending' },
  ]);

  const handleDecision = (id: string, status: string) => {
    setItems(prev => prev.map(it => it.id === id ? { ...it, status } : it));
  };

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Approval queue</h1>
          <p>Human-in-the-loop sign-off for production actions.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">DEMO DATA</span></div>
      </div>

      <div className="card">
        <table className="data-table">
          <thead>
            <tr><th>ID</th><th>Incident</th><th>Proposed action</th><th>Risk</th><th>Requester</th><th>Decision</th></tr>
          </thead>
          <tbody>
            {items.map(it => (
              <tr key={it.id}>
                <td><span className="mono">{it.id}</span></td>
                <td><span className="mono">{it.inc}</span></td>
                <td style={{ fontWeight: 500 }}>{it.action}</td>
                <td><span className="badge badge-warning">{it.risk}</span></td>
                <td>{it.requester}</td>
                <td>
                  {it.status === 'Pending' ? (
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button className="btn btn-primary btn-sm" onClick={() => handleDecision(it.id, 'Approved')}>Approve</button>
                      <button className="btn btn-danger btn-sm" onClick={() => handleDecision(it.id, 'Rejected')}>Reject</button>
                    </div>
                  ) : (
                    <span className={`badge ${it.status === 'Approved' ? 'badge-success' : 'badge-critical'}`}>{it.status}</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
