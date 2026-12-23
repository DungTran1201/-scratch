import { api } from "../api/api-client.js";
import { mountShell, startRealtime } from "../app.js";
import { clearNode, confirmAction, el, fmt, safeHttpUrl, showToast, statusBadge } from "../components/ui.js";

mountShell("scraping", "Scraping Manager", "Object Scraper / Jobs");

let selectedJobId = null;

function renderJobs(jobs) {
  const slot = document.getElementById("jobs-table-slot");
  clearNode(slot);
  if (!jobs.length) {
    slot.className = "empty-state";
    slot.textContent = "No scraping jobs yet. Paste URLs above and click Start Scraping Job.";
    return;
  }
  slot.className = "table-wrap";
  const tbody = el("tbody");
  for (const j of jobs) {
    const done = (j.completed_items || 0) + (j.failed_items || 0);
    const pct = j.total_items ? Math.round((done / j.total_items) * 100) : 0;
    tbody.appendChild(
      el("tr", {}, [
        el("td", { text: `#${j.id}` }),
        el("td", {}, statusBadge(j.status)),
        el("td", { style: "min-width:140px;" }, [
          el("div", { class: "progress-track" }, el("div", { class: "progress-fill", style: `width:${pct}%` })),
          el("div", { class: "muted", text: `${j.completed_items} ok / ${j.failed_items} fail of ${j.total_items} (${pct}%)` }),
        ]),
        el("td", { text: fmt(j.current_url) }),
        el("td", { text: fmt(j.started_at) }),
        el("td", { text: fmt(j.completed_at) }),
        el("td", { class: "btn-row" }, [
          el("button", { class: "btn btn-sm", text: "Details", onClick: () => selectJob(j.id) }),
          ["PENDING", "RUNNING"].includes(j.status)
            ? el("button", {
                class: "btn btn-sm btn-danger",
                text: "Cancel",
                onClick: () =>
                  confirmAction(`Cancel running job #${j.id}?`, async () => {
                    try {
                      await api.cancelScrapingJob(j.id);
                      showToast(`Cancellation requested for job #${j.id}`, "warning");
                      await refreshAll();
                    } catch (err) {
                      showToast(err.message, "error");
                    }
                  }),
              })
            : null,
        ]),
      ]),
    );
  }
  slot.appendChild(
    el("table", { class: "data-table" }, [
      el("thead", {}, el("tr", {}, [
        el("th", { text: "Job ID" }),
        el("th", { text: "Status" }),
        el("th", { text: "Progress" }),
        el("th", { text: "Current URL" }),
        el("th", { text: "Started At" }),
        el("th", { text: "Completed At" }),
        el("th", { text: "Actions" }),
      ])),
      tbody,
    ]),
  );
}

function renderJobDetail(detail) {
  const card = document.getElementById("job-detail-card");
  card.hidden = false;
  const { job, items, logs } = detail;
  document.getElementById("job-detail-title").textContent = `Job #${job.id} — ${job.status}`;

  const actions = document.getElementById("job-detail-actions");
  clearNode(actions);
  if (["PENDING", "RUNNING"].includes(job.status)) {
    actions.appendChild(
      el("button", {
        class: "btn btn-sm btn-danger",
        text: "Cancel Job",
        onClick: () =>
          confirmAction(`Cancel job #${job.id}?`, async () => {
            await api.cancelScrapingJob(job.id);
            await refreshAll();
          }),
      }),
    );
  }
  actions.appendChild(
    el("button", {
      class: "btn btn-sm",
      text: "Retry Transient",
      onClick: async () => {
        try {
          const r = await api.retryScrapingJob(job.id, false);
          showToast(`Reset ${r.reset_items} transient item(s) for retry`, "success");
          await refreshAll();
        } catch (err) {
          showToast(err.message, "error");
        }
      },
    }),
  );
  actions.appendChild(
    el("button", {
      class: "btn btn-sm",
      text: "Retry All Failed",
      onClick: () =>
        confirmAction(`Retry all failed items (including permanent errors) in job #${job.id}?`, async () => {
          const r = await api.retryScrapingJob(job.id, true);
          showToast(`Reset ${r.reset_items} failed item(s) for retry`, "success");
          await refreshAll();
        }),
    }),
  );

  const progSlot = document.getElementById("job-progress-slot");
  clearNode(progSlot);
  const done = (job.completed_items || 0) + (job.failed_items || 0);
  const pct = job.total_items ? Math.round((done / job.total_items) * 100) : 0;
  progSlot.appendChild(el("div", { class: "progress-track" }, el("div", { class: "progress-fill", style: `width:${pct}%` })));
  if (job.error_summary) {
    progSlot.appendChild(el("div", { class: "alert alert-error", style: "margin-top:8px;", text: job.error_summary }));
  }

  const itemsSlot = document.getElementById("job-items-slot");
  clearNode(itemsSlot);
  itemsSlot.className = "table-wrap";
  const itBody = el("tbody");
  for (const it of items) {
    const initHref = safeHttpUrl(it.initial_url);
    const finHref = safeHttpUrl(it.final_url);
    itBody.appendChild(
      el("tr", {}, [
        el("td", { text: `#${it.id}` }),
        el("td", {}, statusBadge(it.status)),
        el("td", {}, initHref ? el("a", { href: initHref, target: "_blank", rel: "noopener noreferrer", text: initHref }) : fmt(it.initial_url)),
        el("td", {}, finHref ? el("a", { href: finHref, target: "_blank", rel: "noopener noreferrer", text: finHref }) : fmt(it.final_url)),
        el("td", { text: `${it.attempts}` }),
        el("td", { text: fmt(it.http_status) }),
        el("td", { text: it.error_message ? `${it.error_type || "error"}: ${it.error_message}` : "—" }),
      ]),
    );
  }
  itemsSlot.appendChild(
    el("table", { class: "data-table" }, [
      el("thead", {}, el("tr", {}, [
        el("th", { text: "Item" }),
        el("th", { text: "Status" }),
        el("th", { text: "Initial URL" }),
        el("th", { text: "Final URL" }),
        el("th", { text: "Attempts" }),
        el("th", { text: "HTTP" }),
        el("th", { text: "Error" }),
      ])),
      itBody,
    ]),
  );

  const logsSlot = document.getElementById("job-logs-slot");
  clearNode(logsSlot);
  if (!logs.length) {
    logsSlot.className = "empty-state";
    logsSlot.textContent = "No logs recorded for this job yet.";
    return;
  }
  logsSlot.className = "table-wrap";
  const lgBody = el("tbody");
  for (const lg of logs) {
    lgBody.appendChild(
      el("tr", {}, [
        el("td", { text: lg.created_at }),
        el("td", {}, statusBadge(lg.level)),
        el("td", { text: lg.component }),
        el("td", { text: lg.message }),
      ]),
    );
  }
  logsSlot.appendChild(
    el("table", { class: "data-table" }, [
      el("thead", {}, el("tr", {}, [
        el("th", { text: "Time" }),
        el("th", { text: "Level" }),
        el("th", { text: "Component" }),
        el("th", { text: "Message" }),
      ])),
      lgBody,
    ]),
  );
}

async function selectJob(jobId) {
  selectedJobId = jobId;
  try {
    const detail = await api.getScrapingJob(jobId);
    renderJobDetail(detail);
  } catch (err) {
    showToast(`Failed to load job #${jobId}: ${err.message}`, "error");
  }
}

async function refreshAll() {
  try {
    const jobs = await api.listScrapingJobs(50);
    renderJobs(jobs);
    if (selectedJobId) {
      const detail = await api.getScrapingJob(selectedJobId);
      renderJobDetail(detail);
    }
  } catch (err) {
    showToast(`Failed to refresh jobs: ${err.message}`, "error");
  }
}

document.getElementById("create-job-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const textarea = document.getElementById("urls-textarea");
  const errBox = document.getElementById("create-job-error");
  const btn = document.getElementById("start-job-btn");
  clearNode(errBox);

  const urls = textarea.value
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean);
  if (!urls.length) {
    errBox.appendChild(el("div", { class: "alert alert-warning", text: "Please enter at least one HTTP/HTTPS URL." }));
    return;
  }

  btn.disabled = true;
  try {
    const res = await api.createScrapingJob(urls);
    textarea.value = "";
    selectedJobId = res.job.id;
    showToast(`Job #${res.job.id} created (${urls.length} URL(s))`, "success");
    renderJobDetail(res);
    await refreshAll();
  } catch (err) {
    errBox.appendChild(el("div", { class: "alert alert-error", text: err.message }));
    showToast(err.message, "error");
  } finally {
    btn.disabled = false;
  }
});

document.getElementById("refresh-jobs-btn").addEventListener("click", refreshAll);

refreshAll();
startRealtime({
  onEvent: (evt) => {
    if (evt.type && evt.type.startsWith("scraping.job.")) {
      refreshAll();
    }
  },
  onFallbackPoll: refreshAll,
});
