export async function api<T = any>(path: string, body?: object, method = body ? "POST" : "GET"): Promise<T> {
  const token = sessionStorage.getItem("token");
  const res = await fetch("/api" + path, {
    method,
    headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body && JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${res.status}). Check your input and the backend log.`);
  return data;
}
