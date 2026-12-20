const configuredApiBase =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.DEV ? "/api" : "https://linklite-backend-cyin.onrender.com/api");
const normalizedApiBase = configuredApiBase.replace(/\/+$/, "");
const API_BASE =
  /^https?:\/\//i.test(normalizedApiBase) && !normalizedApiBase.endsWith("/api")
    ? `${normalizedApiBase}/api`
    : normalizedApiBase;

function token() {
  return localStorage.getItem("linklite_token");
}

async function request(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token()) headers.Authorization = `Bearer ${token()}`;
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({ detail: "Unexpected server response" }));
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : "Request failed";
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }
  return data;
}

export const api = {
  register: (email, password) =>
    request("/auth/register", { method: "POST", body: JSON.stringify({ email, password }) }),
  login: (email, password) =>
    request("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  shorten: (original_url, custom_alias = null) =>
    request("/shorten", {
      method: "POST",
      body: JSON.stringify({ original_url, custom_alias: custom_alias || null }),
    }),
  listUrls: (page = 1, pageSize = 10, linkType = null) => {
    const query = new URLSearchParams({ page, page_size: pageSize });
    if (linkType) query.set("link_type", linkType);
    return request(`/urls?${query}`);
  },
  getUrl: (id) => request(`/urls/${id}`),
  deleteUrl: (id) => request(`/urls/${id}`, { method: "DELETE" }),
  analytics: (id) => request(`/analytics/${id}`),
  health: () => request("/health"),
};
