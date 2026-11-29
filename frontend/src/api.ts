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
  getIncidents: () => request<{ incidents?: any[] }>('/api/v1/incidents'),
  approveAction: (incident_id: string, action: 'approve' | 'reject', operator = 'Jamie Davis') =>
    request('/api/v1/incidents/approve-action', {
      method: 'POST',
      body: JSON.stringify({ incident_id, action, operator }),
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
};
