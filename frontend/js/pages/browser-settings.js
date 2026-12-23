import { api } from "../api/api-client.js";
import { mountShell, startRealtime } from "../app.js";
import { clearNode, confirmAction, el, fmt, showToast, statusBadge } from "../components/ui.js";

mountShell("browser", "Browser Settings", "Object Scraper / Browser");

function renderBrowserStatus(b) {
  const badgeSlot = document.getElementById("browser-status-badge");
  clearNode(badgeSlot);
  badgeSlot.appendChild(statusBadge(b.status));

  const kvSlot = document.getElementById("browser-kv-slot");
  clearNode(kvSlot);
  kvSlot.className = "kv-grid";
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Browser Status" }));
  kvSlot.appendChild(el("div", { class: "kv-val", text: b.status }));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Browser Name" }));
  kvSlot.appendChild(el("div", { class: "kv-val", text: fmt(b.browser_name) }));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Chrome Executable" }));
  kvSlot.appendChild(el("div", { class: "kv-val" }, el("code", { text: fmt(b.executable_path) })));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Browser Version" }));
  kvSlot.appendChild(el("div", { class: "kv-val", text: fmt(b.browser_version) }));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Profile Name" }));
  kvSlot.appendChild(el("div", { class: "kv-val", text: fmt(b.profile_name) }));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Configured Profile Path" }));
  kvSlot.appendChild(el("div", { class: "kv-val" }, el("code", { text: fmt(b.profile_path) })));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Verified chrome://version Path" }));
  kvSlot.appendChild(el("div", { class: "kv-val" }, el("code", { text: fmt(b.verified_profile_path) })));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Session Mode" }));
  kvSlot.appendChild(el("div", { class: "kv-val", text: fmt(b.session_mode) }));
  kvSlot.appendChild(el("div", { class: "kv-key", text: "Active Context" }));
  kvSlot.appendChild(el("div", { class: "kv-val", text: b.active_context ? "Yes" : "No" }));

  const alertSlot = document.getElementById("browser-alert-slot");
  clearNode(alertSlot);
  if (b.error_message) {
    alertSlot.appendChild(
      el("div", { class: "alert alert-error" }, [
        el("strong", { text: `${b.error_message} ` }),
        b.remediation_hint ? document.createTextNode(b.remediation_hint) : null,
      ]),
    );
  }
  const side = document.getElementById("side-browser-status");
  if (side) side.textContent = `Browser: ${b.status}`;
}

async function refresh() {
  try {
    renderBrowserStatus(await api.getBrowserStatus());
  } catch (err) {
    showToast(`Browser status error: ${err.message}`, "error");
  }
}

async function runAction(btnId, fn, onSuccess) {
  const btn = document.getElementById(btnId);
  btn.disabled = true;
  try {
    const res = await fn();
    onSuccess(res);
  } catch (err) {
    showToast(err.message, "error");
  } finally {
    btn.disabled = false;
  }
}

document.getElementById("detect-chrome-btn").addEventListener("click", () =>
  runAction("detect-chrome-btn", () => api.detectChrome(), (r) => {
    showToast(r.found ? `Detected Chrome ${r.version || ""}` : `Chrome not found: ${r.error}`, r.found ? "success" : "error");
    refresh();
  }),
);

document.getElementById("init-profile-btn").addEventListener("click", () =>
  runAction("init-profile-btn", () => api.initBrowserProfile(), (r) => {
    showToast(r.is_locked ? `Profile locked: ${r.lock_reason}` : `Profile ready at ${r.profile_path}`, r.is_locked ? "warning" : "success");
    refresh();
  }),
);

document.getElementById("launch-chrome-btn").addEventListener("click", () =>
  runAction("launch-chrome-btn", () => api.launchBrowser(), (r) => {
    renderBrowserStatus(r);
    showToast(r.status === "Connected" ? "Google Chrome Stable launched" : `Launch issue: ${r.error_message || r.status}`, r.status === "Connected" ? "success" : "error");
  }),
);

document.getElementById("verify-profile-btn").addEventListener("click", () =>
  runAction("verify-profile-btn", () => api.verifyBrowserProfile(), (r) => {
    renderBrowserStatus(r);
    showToast(r.verified_profile_path ? `Verified: ${r.verified_profile_path}` : (r.error_message || "Verification incomplete"), r.verified_profile_path ? "success" : "warning");
  }),
);

document.getElementById("diagnostics-btn").addEventListener("click", () =>
  runAction("diagnostics-btn", () => api.browserDiagnostics(), (r) => {
    document.getElementById("diagnostics-card").hidden = false;
    document.getElementById("diagnostics-output").textContent = JSON.stringify(r, null, 2);
  }),
);

document.getElementById("hide-diagnostics-btn").addEventListener("click", () => {
  document.getElementById("diagnostics-card").hidden = true;
});

document.getElementById("close-chrome-btn").addEventListener("click", () => {
  confirmAction("Close the managed Google Chrome automation window?", () =>
    runAction("close-chrome-btn", () => api.closeBrowser(), (r) => {
      renderBrowserStatus(r);
      showToast("Managed browser closed", "info");
    }),
  );
});

refresh();
startRealtime({
  onEvent: (evt) => {
    if (evt.type === "browser.status.changed") refresh();
  },
  onFallbackPoll: refresh,
});
