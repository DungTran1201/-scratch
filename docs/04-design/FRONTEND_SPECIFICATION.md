# Frontend Specification – Pure HTML5 + CSS3 + Vanilla JS

- **Stack**: HTML5, CSS3 (Light/Dark CSS variables, responsive CSS Grid), Vanilla JavaScript ES Modules, Fetch API, WebSocket API, Canvas 2D API (zero CDN, zero React/Vue/Angular/Next.js).
- **Root**: `frontend/` served directly by FastAPI `StaticFiles`.

## 1. Pages
| Page | URL | JS Module | Features |
| --- | --- | --- | --- |
| Entrypoint | `/` (`index.html`) | inline redirect | Redirects to `/pages/dashboard.html` |
| Dashboard | `/pages/dashboard.html` | `js/pages/dashboard.js` | 8 KPI cards, Browser Profile Status, offline Canvas Job chart, Quick Scrape form, Recent Activities, live WebSocket + 3s fallback polling |
| Product Catalog | `/pages/products.html` | `js/pages/products.js` | Search, Category/Status filter, Sort, Pagination, detail modal (image, URLs, sources, retry, export, delete confirmed), CSV/XLSX/Images exports |
| Scraping Manager | `/pages/scraping.html` | `js/pages/scraping.js` | Multi-URL submit, live job table + progress bar, item table (`initial_url` → `final_url`), logs, Cancel (confirmed), Retry Transient/All (confirmed), Jobs CSV export. **No Pause/Resume buttons** (backend does not support safe checkpoint pause). |
| Browser Settings | `/pages/browser-settings.html` | `js/pages/browser-settings.js` | Chrome executable/version/profile status, Detect, Initialize, Launch, Verify `chrome://version`, Diagnostics JSON, Close (confirmed), manual Google login guide |
| Google Sheets | `/pages/integrations.html` | `js/pages/integrations.js` | Optional config save, Test Connection, Sync Now, Force Full Resync (confirmed), Sync History |
| System Logs | `/pages/logs.html` | `js/pages/logs.js` | Redacted logs filter by level, job ID, limit |

## 2. Shared Modules
- `js/api/api-client.js`: Centralized Fetch API client for all `/api/v1/*` endpoints.
- `js/websocket/ws-client.js`: `RealtimeClient` with exponential backoff reconnect, `event_id` deduplication, monotonic `seq` ordering guard, and 3s REST polling fallback.
- `js/components/ui.js`: Safe DOM builders (`el()`, `clearNode()`, `safeHttpUrl()`, `statusBadge()`, `showToast()`, `openModal()`, `confirmAction()`, `drawJobBarChart()`).
- `js/app.js`: Shared sidebar/topbar shell, Light/Dark theme persistence (`localStorage`), API health + browser status indicators.

## 3. Security Rules
- Zero DOM XSS sinks (`innerHTML`, `outerHTML`, `document.write`) — 100% `textContent` and DOM nodes.
- All rendered external URLs pass `safeHttpUrl()` (`http:`/`https:` allowlist only) with `rel="noopener noreferrer"`.
- Zero external CDN dependencies required.
