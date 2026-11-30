// Shared API client for AegisOps FastAPI backend
const BASE = '';

async function request<T>(path: string, options?: RequestInit): Promise<T | null> {
  try {
    const res = await fetch(`${BASE}${path}`, {
      headers: { 'Content-Type': 'application/json', ...(options?.headers || {}) },
      ...options,
    });
    if (!res.ok) return null;
    return (await res.json()) as T;
  } catch {
    return null;
  }
}

export const api = {
  getHealth: () => request<{ status: string }>('/health'),
  getIncidents: () => request<{ total_incidents: number; incidents?: any[] }>('/api/v1/incidents'),
  approveAction: (incident_id: string, action: 'approve' | 'reject', reviewer = 'Jamie Davis') =>
    request('/api/v1/incidents/approve-action', {
      method: 'POST',
      body: JSON.stringify({ incident_id, action, reviewer }),
    }),
  getSettings: () => request<Record<string, any>>('/api/v1/settings/config'),
  updateSettings: (payload: Record<string, any>) =>
    request('/api/v1/settings/config', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  copilotChat: (message: string, incident_id?: string) =>
    request<{ reply?: string; response?: string }>('/api/v1/copilot/chat', {
      method: 'POST',
      body: JSON.stringify({ message, incident_id }),
    }),
  getCrossModelStatus: () => request<any>('/api/v1/verification/cross-model-status'),
  injectFault: (payload: { fault_type: string; target_service: string; duration_seconds?: number }) =>
    request('/api/v1/chaos/inject', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getInfrastructureServices: () => request<{ total_services: number; fleet_verification: any; services: any[] }>('/api/v1/infrastructure/services'),
  getDataPipelines: () => request<{ total_pipelines: number; pipelines: any[] }>('/api/v1/pipelines'),
  getAuditLogs: (limit = 50) => request<{ total_events: number; logs: any[] }>(`/api/v1/audit/logs?limit=${limit}`),
  getTelemetryTraces: (limit = 50) => request<{ total_spans: number; spans: any[] }>(`/api/v1/telemetry/traces?limit=${limit}`),
  getIncidentMemory: () => request<{ total_memory_records: number; records: any[] }>('/api/v1/memory'),
};
