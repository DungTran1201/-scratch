/**
 * Safe DOM helpers preventing DOM XSS (strictly textContent / DOM nodes only).
 */
export function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [key, val] of Object.entries(attrs || {})) {
    if (val === null || val === undefined || val === false) continue;
    if (key === "class") {
      node.className = String(val);
    } else if (key === "text") {
      node.textContent = String(val);
    } else if (key.startsWith("on") && typeof val === "function") {
      node.addEventListener(key.slice(2).toLowerCase(), val);
    } else if (val === true) {
      node.setAttribute(key, "");
    } else {
      node.setAttribute(key, String(val));
    }
  }
  const list = Array.isArray(children) ? children : [children];
  for (const child of list) {
    if (child === null || child === undefined || child === false) continue;
    node.appendChild(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

export function clearNode(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

export function safeHttpUrl(raw) {
  if (!raw || typeof raw !== "string") return null;
  try {
    const parsed = new URL(raw);
    return parsed.protocol === "http:" || parsed.protocol === "https:" ? parsed.href : null;
  } catch (_) {
    return null;
  }
}

export function fmt(val, fallback = "—") {
  return val !== null && val !== undefined && String(val).trim() !== "" ? String(val) : fallback;
}

export function statusBadge(status) {
  const s = String(status || "").toUpperCase();
  let cls = "badge-neutral";
  if (["COMPLETED", "CONNECTED", "COMPLETE", "SUCCESS", "OK"].includes(s)) cls = "badge-success";
  else if (["RUNNING", "PENDING", "RECONNECTING", "PARTIAL"].includes(s)) cls = "badge-warning";
  else if (["FAILED", "ERROR", "LOCKED", "BLOCKED", "CHROMENOTFOUND"].includes(s)) cls = "badge-danger";
  else if (["CANCELLED", "DISCONNECTED", "NOT_CONFIGURED"].includes(s)) cls = "badge-info";
  return el("span", { class: `badge ${cls}`, text: status || "Unknown" });
}

export function showToast(message, variant = "info", durationMs = 4000) {
  let stack = document.getElementById("toast-stack");
  if (!stack) {
    stack = el("div", { id: "toast-stack", class: "toast-stack" });
    document.body.appendChild(stack);
  }
  const toast = el("div", { class: `toast ${variant}`, text: message });
  stack.appendChild(toast);
  setTimeout(() => toast.remove(), durationMs);
}

export function openModal(title, bodyNode) {
  closeModal();
  const backdrop = el("div", {
    id: "app-modal",
    class: "modal-backdrop",
    onClick: (e) => { if (e.target === backdrop) closeModal(); },
  }, [
    el("div", { class: "modal-box" }, [
      el("div", { class: "card-header" }, [
        el("h3", { class: "card-title", text: title }),
        el("button", { class: "btn btn-sm", text: "Close", onClick: closeModal }),
      ]),
      bodyNode,
    ]),
  ]);
  document.body.appendChild(backdrop);
}

export function closeModal() {
  const existing = document.getElementById("app-modal");
  if (existing) existing.remove();
}

export function confirmAction(message, onConfirm) {
  const body = el("div", {}, [
    el("p", { text: message }),
    el("div", { class: "btn-row" }, [
      el("button", {
        class: "btn btn-danger",
        text: "Confirm",
        onClick: async () => {
          closeModal();
          await onConfirm();
        },
      }),
      el("button", { class: "btn", text: "Cancel", onClick: closeModal }),
    ]),
  ]);
  openModal("Confirm Action", body);
}

/**
 * Offline Canvas bar chart (zero external CDN dependencies).
 */
export function drawJobBarChart(canvas, summary) {
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext("2d");
  const dpr = window.devicePixelRatio || 1;
  const width = canvas.clientWidth || 480;
  const height = 190;
  canvas.width = width * dpr;
  canvas.height = height * dpr;
  ctx.scale(dpr, dpr);

  const styles = getComputedStyle(document.documentElement);
  const textColor = styles.getPropertyValue("--text-muted").trim() || "#64748b";
  const gridColor = styles.getPropertyValue("--border").trim() || "#e2e8f0";

  const bars = [
    { label: "Succeeded", value: summary.successful_jobs || 0, color: styles.getPropertyValue("--success").trim() || "#059669" },
    { label: "Running", value: summary.running_jobs || 0, color: styles.getPropertyValue("--primary").trim() || "#2563eb" },
    { label: "Pending", value: summary.pending_jobs || 0, color: styles.getPropertyValue("--warning").trim() || "#d97706" },
    { label: "Failed", value: summary.failed_jobs || 0, color: styles.getPropertyValue("--danger").trim() || "#dc2626" },
  ];

  ctx.clearRect(0, 0, width, height);
  const maxVal = Math.max(1, ...bars.map((b) => b.value));
  const padTop = 24;
  const padBottom = 34;
  const chartH = height - padTop - padBottom;
  const slotW = width / bars.length;
  const barW = Math.min(68, slotW * 0.5);

  ctx.strokeStyle = gridColor;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(16, padTop + chartH);
  ctx.lineTo(width - 16, padTop + chartH);
  ctx.stroke();

  ctx.font = "12px system-ui, sans-serif";
  ctx.textAlign = "center";
  bars.forEach((bar, i) => {
    const cx = slotW * i + slotW / 2;
    const h = Math.round((bar.value / maxVal) * (chartH - 8));
    const y = padTop + chartH - h;
    ctx.fillStyle = bar.color;
    ctx.fillRect(cx - barW / 2, y, barW, h);
    ctx.fillStyle = textColor;
    ctx.fillText(String(bar.value), cx, y - 6);
    ctx.fillText(bar.label, cx, padTop + chartH + 20);
  });
}
