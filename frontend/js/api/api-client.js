/**
 * Centralized REST API client for Object Scraper Dashboard (Vanilla JS, Fetch API).
 * All API URLs live here — never scatter raw fetch URLs across page scripts.
 */
const API_BASE = "/api/v1";

async function request(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }
  const resp = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (resp.status === 204) {
    return null;
  }
  const contentType = resp.headers.get("content-type") || "";
  const isJson = contentType.includes("application/json");
  const data = isJson ? await resp.json() : await resp.text();
  if (!resp.ok) {
    const detail =
      isJson && data && typeof data === "object"
        ? data.detail?.message || (typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail))
        : String(data || resp.statusText);
    const err = new Error(detail || `HTTP ${resp.status}`);
    err.status = resp.status;
    err.payload = data;
    throw err;
  }
  return data;
}

export const api = {
  // System
  getHealth: () => request("/system/health"),
  getSystemInfo: () => request("/system/info"),
  getLogs: ({ jobId = "", level = "ALL", limit = 150 } = {}) => {
    const qs = new URLSearchParams({ limit: String(limit) });
    if (level && level !== "ALL") qs.set("level", level);
    if (jobId) qs.set("job_id", String(jobId));
    return request(`/system/logs?${qs.toString()}`);
  },

  // Browser
  getBrowserStatus: () => request("/browser/status"),
  getBrowserConfig: () => request("/browser/config"),
  detectChrome: () => request("/browser/detect", { method: "POST" }),
  initBrowserProfile: () => request("/browser/initialize", { method: "POST" }),
  launchBrowser: () => request("/browser/launch", { method: "POST" }),
  closeBrowser: () => request("/browser/close", { method: "POST" }),
  verifyBrowserProfile: () => request("/browser/verify", { method: "POST" }),
  browserDiagnostics: () => request("/browser/diagnostics", { method: "POST" }),

  // Dashboard
  getDashboardSummary: () => request("/dashboard/summary"),
  getDashboardActivities: (limit = 20) => request(`/dashboard/activities?limit=${limit}`),

  // Scraping
  createScrapingJob: (urls) =>
    request("/scraping/jobs", { method: "POST", body: JSON.stringify({ urls }) }),
  listScrapingJobs: (limit = 50) => request(`/scraping/jobs?limit=${limit}`),
  getScrapingJob: (jobId) => request(`/scraping/jobs/${jobId}`),
  cancelScrapingJob: (jobId) => request(`/scraping/jobs/${jobId}/cancel`, { method: "POST" }),
  retryScrapingJob: (jobId, includePermanent = false) =>
    request(`/scraping/jobs/${jobId}/retry`, {
      method: "POST",
      body: JSON.stringify({ include_permanent: includePermanent }),
    }),

  // Products
  listProducts: ({ search = "", category = "", status = "", sortBy = "updated_at", sortDesc = true, page = 1, pageSize = 20 } = {}) => {
    const qs = new URLSearchParams({
      search,
      sort_by: sortBy,
      sort_desc: String(sortDesc),
      page: String(page),
      page_size: String(pageSize),
    });
    if (category && category !== "All") qs.set("category", category);
    if (status && status !== "All") qs.set("status", status);
    return request(`/products?${qs.toString()}`);
  },
  getProduct: (id) => request(`/products/${id}`),
  deleteProduct: (id) => request(`/products/${id}`, { method: "DELETE" }),

  // Exports (download URLs)
  exportCsvUrl: (ids = []) =>
    `${API_BASE}/exports/products/csv${ids.length ? `?ids=${ids.join(",")}` : ""}`,
  exportXlsxUrl: (ids = []) =>
    `${API_BASE}/exports/products/xlsx${ids.length ? `?ids=${ids.join(",")}` : ""}`,
  exportImagesCsvUrl: (ids = []) =>
    `${API_BASE}/exports/images/csv${ids.length ? `?ids=${ids.join(",")}` : ""}`,
  exportJobsCsvUrl: () => `${API_BASE}/exports/jobs/csv`,

  // Google Sheets
  getSheetsStatus: () => request("/integrations/google-sheets/status"),
  saveSheetsConfig: (cfg) =>
    request("/integrations/google-sheets/config", { method: "PUT", body: JSON.stringify(cfg) }),
  testSheetsConnection: () => request("/integrations/google-sheets/test", { method: "POST" }),
  syncSheets: (force = false) =>
    request(`/integrations/google-sheets/sync?force=${String(force)}`, { method: "POST" }),
  getSheetsHistory: (limit = 50) => request(`/integrations/google-sheets/history?limit=${limit}`),
};
