import { api } from "../api/api-client.js";
import { mountShell, startRealtime } from "../app.js";
import { clearNode, drawJobBarChart, el, fmt, showToast, statusBadge } from "../components/ui.js";

mountShell("dashboard", "Dashboard", "Object Scraper / Overview");

let lastSummary = null;

function renderKpis(s) {
  const grid = document.getElementById("kpi-grid");
  clearNode(grid);
  const cards = [
    ["Total Products", s.total_products],
    ["Total Scraping Jobs", s.total_jobs],
    ["Successful Jobs", s.successful_jobs],
    ["Running Jobs", s.running_jobs],
    ["Pending Jobs", s.pending_jobs],
    ["Failed Jobs", s.failed_jobs],
    ["Success Rate", `${Number(s.success_rate || 0).toFixed(1)}%`],
    ["Browser", s.browser_status?.status || "Unknown"],
  ];
  for (const [label, value] of cards) {
    grid.appendChild(
      el("div", { class: "stat-card" }, [
        el("div", { class: "stat-label", text: label }),
        el("div", { class: "stat-value", text: String(value) }),
      ]),
    );
  }
  const sr = document.getElementById("success-rate-label");
  if (sr) sr.textContent = `Success Rate: ${Number(s.success_rate || 0).toFixed(1)}%`;
}

function renderBrowserStatus(b) {
  const panel = document.getElementById("browser-status-panel");
  clearNode(panel);
  panel.className = "";
  const kv = el("div", { class: "kv-grid" }, [
    el("div", { class: "kv-key", text: "Browser Status" }),
    el("div", { class: "kv-val" }, statusBadge(b.status)),
    el("div", { class: "kv-key", text: "Browser" }),
    el("div", { class: "kv-val", text: `${fmt(b.browser_name)} ${b.browser_version ? `(${b.browser_version})` : ""}` }),
    el("div", { class: "kv-key", text: "Profile" }),
    el("div", { class: "kv-val", text: fmt(b.profile_name) }),
    el("div", { class: "kv-key", text: "Profile Path" }),
    el("div", { class: "kv-val" }, el("code", { text: fmt(b.verified_profile_path || b.profile_path) })),
    el("div", { class: "kv-key", text: "Session" }),
    el("div", { class: "kv-val", text: fmt(b.session_mode) }),
  ]);
  panel.appendChild(kv);
  if (b.error_message) {
    panel.appendChild(el("div", { class: "alert alert-error", style: "margin-top:10px;", text: b.error_message }));
  }
  const side = document.getElementById("side-browser-status");
  if (side) side.textContent = `Browser: ${b.status}`;
}

function renderActivities(logs) {
  const slot = document.getElementById("activities-slot");
  clearNode(slot);
  if (!logs.length) {
    slot.className = "empty-state";
    slot.textContent = "No scraping activity yet. Enter a URL above to start your first job.";
    return;
  }
  slot.className = "table-wrap";
  const tbody = el("tbody");
  for (const lg of logs) {
    tbody.appendChild(
      el("tr", {}, [
        el("td", { text: lg.created_at }),
        el("td", {}, statusBadge(lg.level)),
        el("td", { text: lg.job_id ? `#${lg.job_id}` : "—" }),
        el("td", { text: lg.component }),
        el("td", { text: lg.message }),
      ]),
    );
  }
  slot.appendChild(
    el("table", { class: "data-table" }, [
      el("thead", {}, el("tr", {}, [
        el("th", { text: "Time (UTC)" }),
        el("th", { text: "Level" }),
        el("th", { text: "Job" }),
        el("th", { text: "Component" }),
        el("th", { text: "Message" }),
      ])),
      tbody,
    ]),
  );
}

async function refresh() {
  try {
    const [summary, activities] = await Promise.all([
      api.getDashboardSummary(),
      api.getDashboardActivities(20),
    ]);
    lastSummary = summary;
    renderKpis(summary);
    renderBrowserStatus(summary.browser_status);
    drawJobBarChart(document.getElementById("job-chart"), summary);
    renderActivities(activities);
  } catch (err) {
    showToast(`Failed to refresh dashboard: ${err.message}`, "error");
  }
}

document.getElementById("refresh-dashboard-btn").addEventListener("click", refresh);

document.getElementById("quick-scrape-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("quick-url-input");
  const btn = document.getElementById("quick-scrape-btn");
  const fb = document.getElementById("quick-scrape-feedback");
  const raw = input.value.trim();
  if (!raw) return;

  btn.disabled = true;
  fb.className = "muted";
  fb.textContent = "Submitting job...";
  try {
    const res = await api.createScrapingJob([raw]);
    input.value = "";
    fb.className = "alert alert-success";
    fb.textContent = `Job #${res.job.id} created (${res.job.status}). Monitoring live progress...`;
    showToast(`Scraping job #${res.job.id} started`, "success");
    await refresh();
  } catch (err) {
    fb.className = "alert alert-error";
    fb.textContent = err.message;
    showToast(err.message, "error");
  } finally {
    btn.disabled = false;
  }
});

window.addEventListener("resize", () => {
  if (lastSummary) drawJobBarChart(document.getElementById("job-chart"), lastSummary);
});

refresh();
startRealtime({
  onEvent: (evt) => {
    if (evt.type && (evt.type.startsWith("scraping.job.") || evt.type === "browser.status.changed")) {
      refresh();
    }
  },
  onFallbackPoll: refresh,
});
