// Tiny API client for the Appointly backend.
// Uses the Vite dev proxy, so all paths are relative (/api/...).

const TOKEN_KEY = "appointly.tokens";

export function getTokens() {
  try {
    return JSON.parse(localStorage.getItem(TOKEN_KEY)) || null;
  } catch {
    return null;
  }
}

export function setTokens(tokens) {
  if (tokens) localStorage.setItem(TOKEN_KEY, JSON.stringify(tokens));
  else localStorage.removeItem(TOKEN_KEY);
}

export class ApiError extends Error {
  constructor(status, data) {
    super(`API ${status}`);
    this.status = status;
    this.data = data; // DRF error body, e.g. {phone: ["..."]}
  }
}

async function refreshAccess() {
  const tokens = getTokens();
  if (!tokens?.refresh) return false;
  const res = await fetch("/api/auth/token/refresh/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh: tokens.refresh }),
  });
  if (!res.ok) {
    setTokens(null);
    return false;
  }
  const data = await res.json();
  setTokens({ ...tokens, access: data.access, refresh: data.refresh ?? tokens.refresh });
  return true;
}

export async function api(path, { method = "GET", body, retry = true } = {}) {
  const tokens = getTokens();
  const headers = { "Content-Type": "application/json" };
  if (tokens?.access) headers.Authorization = `Bearer ${tokens.access}`;

  const res = await fetch(path, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && retry && (await refreshAccess())) {
    return api(path, { method, body, retry: false });
  }
  if (res.status === 204) return null;

  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}

export async function login(username, password) {
  const res = await fetch("/api/auth/token/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data);
  setTokens(data);
  return data;
}

export function logout() {
  setTokens(null);
}

// Flatten a DRF error body into readable lines.
export function errorLines(err) {
  if (!(err instanceof ApiError) || !err.data) return ["Something went wrong."];
  if (typeof err.data === "string") return [err.data];
  if (err.data.detail) return [String(err.data.detail)];
  return Object.entries(err.data).map(
    ([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(" ") : msgs}`
  );
}
