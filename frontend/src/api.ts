const API_BASE = import.meta.env.VITE_API_BASE ?? '';
export type User = { id: number; email: string; role: 'admin' | 'engineer' | 'viewer' };
export type WorkItem = { id: number; title: string; description: string; severity: string; status: string; created_at: string };
export type Proposal = { id: number; work_item_id: number; summary: string; rationale: string; suggested_action: string; status: string; decision_note?: string | null };

async function request<T>(path: string, token?: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init.headers ?? {}),
    },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed (${response.status})`);
  }
  return response.status === 204 ? (undefined as T) : response.json();
}

export const api = {
  login: (email: string, password: string) => request<{ access_token: string; user: User }>('/api/auth/login', undefined, { method: 'POST', body: JSON.stringify({ email, password }) }),
  items: (token: string) => request<WorkItem[]>('/api/work-items', token),
  createItem: (token: string, data: { title: string; description: string; severity: string }) => request<WorkItem>('/api/work-items', token, { method: 'POST', body: JSON.stringify(data) }),
  proposals: (token: string) => request<Proposal[]>('/api/agent/proposals', token),
  propose: (token: string, itemId: number) => request<Proposal>(`/api/agent/proposals?work_item_id=${itemId}`, token, { method: 'POST' }),
  decide: (token: string, id: number, decision: 'approved' | 'rejected') => request<Proposal>(`/api/agent/proposals/${id}/decision`, token, { method: 'POST', body: JSON.stringify({ decision, note: 'Reviewed in the operations dashboard' }) }),
};
