// Approval Queue Screen
import { useState, useEffect } from 'react';
import { api } from '../api';

export default function ApprovalQueueScreen() {
  const [items, setItems] = useState([
    { id: 'APR-0042', inc: 'INC-2026-0042', action: 'Rolling restart payment-api (1 pod)', risk: 'Medium (42/100)', requester: 'Remediation Agent', status: 'Pending' },
    { id: 'APR-0041', inc: 'INC-2026-0041', action: 'Switch fraud-detector to fallback v3.1', risk: 'Low (18/100)', requester: 'ML Diagnosis Agent', status: 'Pending' },
  ]);

  useEffect(() => {
    api.getIncidents().then(res => {
      if (res && res.incidents) {
        const pending = res.incidents.filter((inc: any) => inc.status === 'PENDING_APPROVAL');
        if (pending.length > 0) {
          setItems(pending.map((inc: any, idx: number) => ({
            id: `APR-00${43 + idx}`,
            inc: inc.id,
            action: inc.remediation_plan?.proposed_action || 'Execute safety-verified remediation',
            risk: inc.evidence?.safety_evaluation?.risk_level || 'Medium (42/100)',
            requester: 'SafetyGatekeeper',
            status: 'Pending'
          })));
        }
      }
    });
  }, []);

  const handleDecision = async (id: string, status: string) => {
    const item = items.find(it => it.id === id);
    if (item && item.inc) {
      await api.approveAction(item.inc, status === 'Approved' ? 'approve' : 'reject');
    }
    setItems(prev => prev.map(it => it.id === id ? { ...it, status } : it));
  };

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Approval queue</h1>
          <p>Human-in-the-loop sign-off for production actions.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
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
