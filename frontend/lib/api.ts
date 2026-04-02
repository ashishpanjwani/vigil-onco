const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Treatment {
  agent: string;
  type: string;
  site?: string;
  cumulative_dose_mg_m2?: number;
}

export interface ScreeningItem {
  id: number;
  survivor_id: number;
  test_name: string;
  system: string;
  frequency_months: number;
  due_date: string;
  last_completed: string | null;
  status: "current" | "overdue" | "upcoming";
  rationale: string;
  guideline_ref: string;
}

export interface Notification {
  id: number;
  survivor_id: number;
  channel: string;
  sent_at: string;
  message_body: string;
  status: string;
}

export interface Survivor {
  id: number;
  name: string;
  dob: string;
  diagnosis: string;
  treatment_history: Treatment[];
  guardian_name: string;
  guardian_email: string;
  survivor_email: string;
  screenings: ScreeningItem[];
  overdue_count: number;
  upcoming_count: number;
  fertility_counseling: boolean;
  age_alerts: string[];
  created_at: string;
}

export interface Stats {
  total_survivors: number;
  overdue_survivors: number;
  overdue_tests: number;
  upcoming_tests: number;
  notifications_sent: number;
}

async function fetchJSON<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options?.headers ?? {}) },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${path} failed (${res.status}): ${text}`);
  }
  return res.json();
}

export const api = {
  stats: () => fetchJSON<Stats>("/api/stats"),

  survivors: () =>
    fetchJSON<{ survivors: Survivor[] }>("/api/survivors").then((r) => r.survivors),

  survivor: (id: number) => fetchJSON<Survivor>(`/api/survivors/${id}`),

  overdue: () =>
    fetchJSON<{ survivors: Survivor[]; total: number }>("/api/overdue"),

  query: (question: string) =>
    fetchJSON<{ answer: string; question: string }>("/api/query", {
      method: "POST",
      body: JSON.stringify({ question }),
    }),

  notify: (survivorId: number) =>
    fetchJSON<{ status: string }>(`/api/notify/${survivorId}`, { method: "POST" }),

  notifyBulk: () =>
    fetchJSON<{ sent: number; total_processed: number }>("/api/notify/bulk", { method: "POST" }),

  notifications: (survivorId: number) =>
    fetchJSON<{ notifications: Notification[] }>(`/api/survivors/${survivorId}/notifications`).then(
      (r) => r.notifications
    ),

  scpUrl: (survivorId: number) => `${BASE}/api/survivors/${survivorId}/scp`,
};
