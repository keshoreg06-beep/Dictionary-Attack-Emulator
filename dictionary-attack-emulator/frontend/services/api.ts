const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api";

export function getWsUrl(): string {
  if (typeof window !== "undefined") {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${protocol}//127.0.0.1:8000/api/attack/ws`;
  }
  return "ws://127.0.0.1:8000/api/attack/ws";
}

// ---------------- Dashboard ----------------
export async function fetchDashboardSummary() {
  const res = await fetch(`${API_BASE_URL}/dashboard/summary`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch dashboard summary");
  return res.json();
}

// ---------------- Authentication & Defenses ----------------
export async function fetchDefenses() {
  const res = await fetch(`${API_BASE_URL}/auth/defenses`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch defense statuses");
  return res.json();
}

export async function updateDefenses(config: any) {
  const res = await fetch(`${API_BASE_URL}/auth/defenses`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(config),
  });
  if (!res.ok) throw new Error("Failed to update defense configuration");
  return res.json();
}

export async function resetDefenses() {
  const res = await fetch(`${API_BASE_URL}/auth/reset`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to reset defense state");
  return res.json();
}

export async function getTargetUser() {
  const res = await fetch(`${API_BASE_URL}/auth/target-user`, { cache: "no-store" });
  return res.json();
}

export async function updateTargetUser(payload: { username: string; password: string }) {
  const res = await fetch(`${API_BASE_URL}/auth/target-user`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

// ---------------- Attack Simulation ----------------
export async function startAttack(payload: {
  username?: string;
  target_url?: string;
  custom_words?: string;
  delay_ms?: number;
  stop_on_success?: boolean;
}) {
  const res = await fetch(`${API_BASE_URL}/attack/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to start attack execution");
  return res.json();
}

export async function stopAttack() {
  const res = await fetch(`${API_BASE_URL}/attack/stop`, {
    method: "POST",
  });
  return res.json();
}

export async function getAttackStatus() {
  const res = await fetch(`${API_BASE_URL}/attack/status`, { cache: "no-store" });
  return res.json();
}

export async function getWordlistInfo() {
  const res = await fetch(`${API_BASE_URL}/attack/wordlists`, { cache: "no-store" });
  return res.json();
}

// ---------------- Experiments (A/B Benchmark) ----------------
export async function fetchExperiments(limit = 20, offset = 0) {
  const res = await fetch(`${API_BASE_URL}/experiments/?limit=${limit}&offset=${offset}`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch experiments");
  return res.json();
}

export async function runExperimentSuite(payload: {
  suite_name?: string;
  target_username?: string;
}) {
  const res = await fetch(`${API_BASE_URL}/experiments/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to run experiment suite");
  return res.json();
}

export async function deleteExperiment(id: number) {
  const res = await fetch(`${API_BASE_URL}/experiments/${id}`, {
    method: "DELETE",
  });
  return res.json();
}

// ---------------- Security Audit Logs ----------------
export async function fetchLogs(params?: {
  limit?: number;
  offset?: number;
  status?: string;
  username?: string;
}) {
  const query = new URLSearchParams();
  if (params?.limit) query.append("limit", params.limit.toString());
  if (params?.offset) query.append("offset", params.offset.toString());
  if (params?.status && params.status !== "ALL") query.append("status", params.status);
  if (params?.username) query.append("username", params.username);

  const res = await fetch(`${API_BASE_URL}/logs/?${query.toString()}`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch logs");
  return res.json();
}

export async function fetchLogStats() {
  const res = await fetch(`${API_BASE_URL}/logs/stats`, { cache: "no-store" });
  return res.json();
}

export async function clearAllLogs() {
  const res = await fetch(`${API_BASE_URL}/logs/clear`, {
    method: "DELETE",
  });
  return res.json();
}

// ---------------- Offline Cracking Lab ----------------
export async function generateHash(plainText: string, algorithm = "md5", salt?: string) {
  const res = await fetch(`${API_BASE_URL}/offline/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ plain_text: plainText, algorithm, salt }),
  });
  return res.json();
}

export async function crackHashOffline(payload: {
  target_hash: string;
  algorithm?: string;
  salt?: string;
  custom_words?: string;
}) {
  const res = await fetch(`${API_BASE_URL}/offline/crack`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function getSampleHashes() {
  const res = await fetch(`${API_BASE_URL}/offline/samples`, { cache: "no-store" });
  return res.json();
}

export async function runSaltComparison(password: string) {
  const res = await fetch(`${API_BASE_URL}/offline/salt-demo`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password }),
  });
  return res.json();
}
