import { api } from "../api/api-client.js";
import { mountShell } from "../app.js";
import { clearNode, confirmAction, el, fmt, showToast, statusBadge } from "../components/ui.js";

mountShell("integrations", "Google Sheets Integration", "Object Scraper / Integrations");

function showFeedback(text, variant = "info") {
  const slot = document.getElementById("sheets-feedback-slot");
  clearNode(slot);
  slot.appendChild(el("div", { class: `alert alert-${variant}`, text }));
}

function renderStatus(cfg) {
  const badge = document.getElementById("sheets-status-badge");
  clearNode(badge);
  badge.appendChild(statusBadge(cfg.configured ? "CONNECTED" : "NOT_CONFIGURED"));
  document.getElementById("spreadsheet-id").value = cfg.spreadsheet_id || "";
  document.getElementById("worksheet-name").value = cfg.worksheet_name || "Products";
  document.getElementById("credentials-path").value = cfg.credentials_path || "";
}

function renderHistory(rows) {
  const slot = document.getElementById("sheets-history-slot");
  clearNode(slot);
  if (!rows.length) {
    slot.className = "empty-state";
    slot.textContent = "No Google Sheets sync runs recorded yet.";
    return;
  }
  slot.className = "table-wrap";
  const tbody = el("tbody");
  for (const r of rows) {
    tbody.appendChild(
      el("tr", {}, [
        el("td", { text: `#${r.id}` }),
        el("td", {}, statusBadge(r.status)),
        el("td", { text: r.sync_mode }),
        el("td", { text: `${r.spreadsheet_id} / ${r.worksheet_name}` }),
        el("td", { text: `${r.inserted_count} ins · ${r.updated_count} upd · ${r.skipped_count} skip · ${r.failed_count} fail` }),
        el("td", { text: fmt(r.error_message) }),
        el("td", { text: fmt(r.started_at) }),
      ]),
    );
  }
  slot.appendChild(
    el("table", { class: "data-table" }, [
      el("thead", {}, el("tr", {}, [
        el("th", { text: "ID" }),
        el("th", { text: "Status" }),
        el("th", { text: "Mode" }),
        el("th", { text: "Target" }),
        el("th", { text: "Summary" }),
        el("th", { text: "Error" }),
        el("th", { text: "Started At" }),
      ])),
      tbody,
    ]),
  );
}

async function refresh() {
  try {
    const [status, history] = await Promise.all([api.getSheetsStatus(), api.getSheetsHistory(50)]);
    renderStatus(status);
    renderHistory(history);
  } catch (err) {
    showToast(`Failed to load Google Sheets status: ${err.message}`, "error");
  }
}

document.getElementById("sheets-config-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api.saveSheetsConfig({
      spreadsheet_id: document.getElementById("spreadsheet-id").value.trim(),
      worksheet_name: document.getElementById("worksheet-name").value.trim() || "Products",
      credentials_path: document.getElementById("credentials-path").value.trim(),
    });
    renderStatus(res);
    showFeedback("Configuration saved locally in SQLite app_configuration.", "success");
    showToast("Google Sheets settings saved", "success");
  } catch (err) {
    showFeedback(err.message, "error");
  }
});

document.getElementById("test-sheets-btn").addEventListener("click", async () => {
  try {
    const res = await api.testSheetsConnection();
    showFeedback(res.message, res.ok ? "success" : "warning");
  } catch (err) {
    showFeedback(err.message, "error");
  }
});

document.getElementById("sync-sheets-btn").addEventListener("click", async () => {
  try {
    const r = await api.syncSheets(false);
    showFeedback(
      `Sync ${r.status}: ${r.inserted_count} inserted, ${r.updated_count} updated, ${r.skipped_count} skipped, ${r.failed_count} failed.${r.error_message ? ` (${r.error_message})` : ""}`,
      r.status === "SUCCESS" ? "success" : "warning",
    );
    await refresh();
  } catch (err) {
    showFeedback(err.message, "error");
  }
});

document.getElementById("force-sync-btn").addEventListener("click", () => {
  confirmAction("Force a full resync of all products to Google Sheets?", async () => {
    try {
      const r = await api.syncSheets(true);
      showFeedback(`Full resync ${r.status}: ${r.inserted_count} inserted, ${r.updated_count} updated.`, r.status === "SUCCESS" ? "success" : "warning");
      await refresh();
    } catch (err) {
      showFeedback(err.message, "error");
    }
  });
});

document.getElementById("refresh-history-btn").addEventListener("click", refresh);
refresh();
