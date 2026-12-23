/**
 * Shared application shell: sidebar navigation, header, theme toggle, and realtime status badge.
 */
import { api } from "./api/api-client.js";
import { clearNode, el, statusBadge } from "./components/ui.js";
import { RealtimeClient } from "./websocket/ws-client.js";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", href: "/pages/dashboard.html" },
  { id: "products", label: "Product Catalog", href: "/pages/products.html" },
  { id: "scraping", label: "Scraping Manager", href: "/pages/scraping.html" },
  { id: "browser", label: "Browser Settings", href: "/pages/browser-settings.html" },
  { id: "integrations", label: "Google Sheets", href: "/pages/integrations.html" },
  { id: "logs", label: "System Logs", href: "/pages/logs.html" },
];

export function initTheme() {
  const saved = localStorage.getItem("os_theme") || "light";
  document.documentElement.setAttribute("data-theme", saved);
}

function toggleTheme() {
  const cur = document.documentElement.getAttribute("data-theme") || "light";
  const next = cur === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("os_theme", next);
}

export function mountShell(activePage, title, breadcrumb) {
  initTheme();
  const sidebarHost = document.getElementById("sidebar-host");
  const headerHost = document.getElementById("header-host");

  if (sidebarHost) {
    clearNode(sidebarHost);
    sidebarHost.className = "sidebar";
    const navLinks = NAV_ITEMS.map((item) =>
      el("a", {
        class: `nav-link${item.id === activePage ? " active" : ""}`,
        href: item.href,
        text: item.label,
      }),
    );
    sidebarHost.appendChild(
      el("div", { class: "brand" }, [
        el("img", { src: "/assets/icons/logo.svg", alt: "Object Scraper logo" }),
        el("div", {}, [
          el("div", { class: "brand-title", text: "Object Scraper" }),
          el("div", { class: "brand-sub", text: "V0.1 · FastAPI + Chrome" }),
        ]),
      ]),
    );
    sidebarHost.appendChild(el("nav", { class: "nav-list" }, navLinks));
    sidebarHost.appendChild(
      el("div", { class: "sidebar-footer" }, [
        el("div", { id: "side-ws-status", class: "muted", text: "Realtime: ready" }),
        el("div", { id: "side-browser-status", class: "muted", text: "Browser: checking..." }),
      ]),
    );
  }

  if (headerHost) {
    clearNode(headerHost);
    headerHost.className = "topbar";
    headerHost.appendChild(
      el("div", {}, [
        el("div", { class: "breadcrumb", text: breadcrumb }),
        el("h1", { class: "page-title", text: title }),
      ]),
    );
    headerHost.appendChild(
      el("div", { class: "topbar-actions" }, [
        el("span", { id: "api-health-slot" }, statusBadge("checking")),
        el("a", { class: "btn btn-sm", href: "/docs", target: "_blank", rel: "noopener", text: "OpenAPI" }),
        el("button", { class: "btn btn-sm", text: "Theme", onClick: toggleTheme }),
      ]),
    );
  }

  // Ping health + browser status for shell indicators
  api.getHealth()
    .then(() => {
      const slot = document.getElementById("api-health-slot");
      if (slot) {
        clearNode(slot);
        slot.appendChild(statusBadge("OK"));
      }
    })
    .catch(() => {
      const slot = document.getElementById("api-health-slot");
      if (slot) {
        clearNode(slot);
        slot.appendChild(statusBadge("ERROR"));
      }
    });

  api.getBrowserStatus()
    .then((b) => {
      const elSide = document.getElementById("side-browser-status");
      if (elSide) elSide.textContent = `Browser: ${b.status}`;
    })
    .catch(() => {});
}

export function startRealtime({ onEvent, onFallbackPoll }) {
  const client = new RealtimeClient({
    onEvent,
    onFallbackPoll,
    onStatusChange: (status) => {
      const wsEl = document.getElementById("side-ws-status");
      if (wsEl) wsEl.textContent = `Realtime: ${status}`;
    },
  });
  client.start();
  window.addEventListener("beforeunload", () => client.stop());
  return client;
}
