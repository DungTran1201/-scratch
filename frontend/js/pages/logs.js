import { api } from "../api/api-client.js";
import { mountShell } from "../app.js";
import { clearNode, el, showToast, statusBadge } from "../components/ui.js";

mountShell("logs", "System Logs", "Object Scraper / Logs");

function renderLogs(logs) {
  const slot = document.getElementById("logs-table-slot");
  clearNode(slot);
  if (!logs.length) {
    slot.className = "empty-state";
    slot.textContent = "No matching logs found.";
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
        el("td", { text: lg.item_id ? `#${lg.item_id}` : "—" }),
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
        el("th", { text: "Item" }),
        el("th", { text: "Component" }),
        el("th", { text: "Message" }),
      ])),
      tbody,
    ]),
  );
}

async function loadLogs() {
  try {
    const level = document.getElementById("level-select").value;
    const jobId = document.getElementById("job-id-input").value.trim();
    const limit = Number(document.getElementById("limit-input").value) || 150;
    const logs = await api.getLogs({ level, jobId, limit });
    renderLogs(logs);
  } catch (err) {
    showToast(`Failed to load logs: ${err.message}`, "error");
  }
}

document.getElementById("logs-filter-form").addEventListener("submit", (e) => {
  e.preventDefault();
  loadLogs();
});
document.getElementById("refresh-logs-btn").addEventListener("click", loadLogs);
loadLogs();
