// Automation Policies Screen
export default function AutomationPoliciesScreen() {
  const policies = [
    { id: 'PRD-SAFE-02', name: 'Production Pod Restart', scope: 'Production · Kubernetes', approval: 'Human required', rollback: 'Auto on error > 1%', status: 'Enforced' },
    { id: 'STG-AUTO-01', name: 'Staging Auto-Scale', scope: 'Staging · All services', approval: 'Autonomous', rollback: 'Auto after 5m', status: 'Enforced' },
    { id: 'ML-DRIFT-04', name: 'Model Shadow Rollback', scope: 'Production · ML Inference', approval: 'Human required', rollback: 'Previous registry tag', status: 'Enforced' },
  ];

  return (
    <div>
      <div className="page-header">
        <div className="page-header-left">
          <h1>Automation policies</h1>
          <p>Guardrails, blast-radius limits, and approval rules.</p>
        </div>
        <div className="page-header-right"><span className="demo-badge">LIVE // ACTIVE</span></div>
      </div>

      <div className="card">
        <table className="data-table">
          <thead>
            <tr><th>Policy ID</th><th>Name</th><th>Scope</th><th>Approval</th><th>Rollback</th><th>Status</th></tr>
          </thead>
          <tbody>
            {policies.map(p => (
              <tr key={p.id}>
                <td><span className="mono">{p.id}</span></td>
                <td style={{ fontWeight: 500 }}>{p.name}</td>
                <td>{p.scope}</td>
                <td><span className={`badge ${p.approval === 'Autonomous' ? 'badge-cyan' : 'badge-warning'}`}>{p.approval}</span></td>
                <td><span className="font-mono" style={{ fontSize: 12 }}>{p.rollback}</span></td>
                <td><span className="badge badge-success">{p.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
