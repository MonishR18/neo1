/** Empty string = same-origin + Vite proxy in dev (gateway :8090, UI :8080). */
const API_URL = import.meta.env.VITE_API_URL ?? "";
const AUTH_URL = import.meta.env.VITE_AUTH_URL ?? "";

export type ApiError = { detail?: string; message?: string };

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("maara_token");
}

export function setToken(token: string) {
  localStorage.setItem("maara_token", token);
}

export function clearToken() {
  localStorage.removeItem("maara_token");
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  base: string = API_URL,
): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(`${base}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = (await res.json().catch(() => ({}))) as ApiError;
    throw new Error(err.detail ?? err.message ?? `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export interface AuthTokenResponse {
  access_token: string;
  refresh_token: string;
  expires_in: number;
}

export interface Workflow {
  id: string;
  name: string;
  description?: string;
  goal: string;
  status: string;
  metadata?: Record<string, unknown>;
  created_at: string;
}

export interface OrchestrationResult {
  correlation_id: string;
  status: string;
  result?: Record<string, unknown>;
}

export const api = {
  health: () => request<{ status: string }>("/health"),

  register: (email: string, password: string, full_name?: string) =>
    request<{ id: string; email: string }>(
      "/auth/register",
      {
        method: "POST",
        body: JSON.stringify({ email, password, full_name, roles: ["admin"] }),
      },
      AUTH_URL,
    ),

  login: (email: string, password: string) =>
    request<AuthTokenResponse>(
      "/auth/token",
      { method: "POST", body: JSON.stringify({ email, password }) },
      AUTH_URL,
    ),

  createWorkflow: (name: string, goal: string, description?: string) =>
    request<Workflow>("/api/v1/workflows", {
      method: "POST",
      body: JSON.stringify({ name, goal, description, metadata: {} }),
    }),

  startWorkflow: (workflowId: string, input_context: Record<string, unknown> = {}) =>
    request<OrchestrationResult>(`/api/v1/workflows/${workflowId}/start`, {
      method: "POST",
      body: JSON.stringify({ workflow_id: workflowId, input_context }),
    }),

  memorySearch: (query: string, top_k = 8) =>
    request<Array<{ id: string; content: string; memory_type: string; score: number }>>(
      "/api/v1/memory/search",
      { method: "POST", body: JSON.stringify({ query, top_k }) },
    ),

  ragQuery: (query: string) =>
    request<{ answer: string; chunks: unknown[]; citations: unknown[] }>("/api/v1/rag/query", {
      method: "POST",
      body: JSON.stringify({ query, top_k: 8, include_citations: true }),
    }),

  events: (workflowId?: string) => {
    const q = workflowId ? `?workflow_id=${workflowId}` : "";
    return request<Array<{ event_type: string; payload: Record<string, unknown>; created_at: string }>>(
      `/observability/events${q}`,
      {},
      import.meta.env.VITE_OBSERVABILITY_URL ?? "http://localhost:8089",
    ).catch(() => [] as Array<{ event_type: string; payload: Record<string, unknown>; created_at: string }>);
  },
};
