import { api } from "../api/api-client.js";
import { mountShell } from "../app.js";
import {
  clearNode,
  closeModal,
  confirmAction,
  el,
  fmt,
  openModal,
  safeHttpUrl,
  showToast,
  statusBadge,
} from "../components/ui.js";

mountShell("products", "Product Catalog", "Object Scraper / Catalog");

let currentPage = 1;
const pageSize = 20;
let totalItems = 0;

function updateExportLinks() {
  document.getElementById("export-csv-link").href = api.exportCsvUrl();
  document.getElementById("export-xlsx-link").href = api.exportXlsxUrl();
  document.getElementById("export-images-link").href = api.exportImagesCsvUrl();
}

function renderCategories(categories) {
  const select = document.getElementById("category-select");
  const current = select.value || "All";
  clearNode(select);
  select.appendChild(el("option", { value: "All", text: "All" }));
  for (const cat of categories || []) {
    select.appendChild(el("option", { value: cat, text: cat, selected: cat === current }));
  }
}

async function openProductDetail(productId) {
  try {
    const p = await api.getProduct(productId);
    const body = el("div", {});

    const safeImg = safeHttpUrl(p.primary_image_url);
    if (safeImg) {
      body.appendChild(el("div", { style: "margin-bottom:14px;" }, [
        el("img", { src: safeImg, alt: fmt(p.product_name, "Product image"), class: "detail-img" }),
      ]));
    }

    const sourceLink = safeHttpUrl(p.source_url);
    const finalLink = safeHttpUrl(p.final_url);

    body.appendChild(
      el("div", { class: "kv-grid", style: "margin-bottom:14px;" }, [
        el("div", { class: "kv-key", text: "Name" }),
        el("div", { class: "kv-val", text: fmt(p.product_name) }),
        el("div", { class: "kv-key", text: "Status" }),
        el("div", { class: "kv-val" }, statusBadge(p.scraping_status)),
        el("div", { class: "kv-key", text: "Category" }),
        el("div", { class: "kv-val", text: fmt(p.category) }),
        el("div", { class: "kv-key", text: "Material" }),
        el("div", { class: "kv-val", text: fmt(p.material) }),
        el("div", { class: "kv-key", text: "Dimensions" }),
        el("div", { class: "kv-val", text: fmt(p.dimensions) }),
        el("div", { class: "kv-key", text: "Weight" }),
        el("div", { class: "kv-val", text: fmt(p.weight) }),
        el("div", { class: "kv-key", text: "Color" }),
        el("div", { class: "kv-val", text: fmt(p.color) }),
        el("div", { class: "kv-key", text: "Source URL" }),
        el("div", { class: "kv-val" }, sourceLink ? el("a", { href: sourceLink, target: "_blank", rel: "noopener noreferrer", text: sourceLink }) : fmt(p.source_url)),
        el("div", { class: "kv-key", text: "Final URL" }),
        el("div", { class: "kv-val" }, finalLink ? el("a", { href: finalLink, target: "_blank", rel: "noopener noreferrer", text: finalLink }) : fmt(p.final_url)),
        el("div", { class: "kv-key", text: "Last Updated" }),
        el("div", { class: "kv-val", text: fmt(p.updated_at) }),
        el("div", { class: "kv-key", text: "Description" }),
        el("div", { class: "kv-val", text: fmt(p.description) }),
      ]),
    );

    if (p.product_features && p.product_features.length) {
      body.appendChild(el("h4", { text: "Product Features" }));
      body.appendChild(el("ul", {}, p.product_features.map((f) => el("li", { text: f }))));
    }

    if (p.attribute_sources && Object.keys(p.attribute_sources).length) {
      body.appendChild(el("h4", { text: "Attribute Extraction Sources" }));
      body.appendChild(el("pre", { class: "code-box", text: JSON.stringify(p.attribute_sources, null, 2) }));
    }

    if (p.images && p.images.length) {
      body.appendChild(el("h4", { text: `Images (${p.images.length})` }));
      body.appendChild(
        el("ul", {}, p.images.map((img) => {
          const href = safeHttpUrl(img.image_url);
          return el("li", {}, [
            href ? el("a", { href, target: "_blank", rel: "noopener noreferrer", text: href }) : document.createTextNode(img.image_url),
            document.createTextNode(` (${img.source}${img.is_primary ? ", primary" : ""})`),
          ]);
        })),
      );
    }

    body.appendChild(
      el("div", { class: "btn-row", style: "margin-top:16px;" }, [
        el("button", {
          class: "btn btn-primary",
          text: "Retry Scraping This URL",
          onClick: async () => {
            try {
              const res = await api.createScrapingJob([p.source_url]);
              closeModal();
              showToast(`Created retry job #${res.job.id}`, "success");
            } catch (err) {
              showToast(err.message, "error");
            }
          },
        }),
        el("a", { class: "btn", href: api.exportXlsxUrl([p.id]), text: "Export XLSX" }),
        el("button", {
          class: "btn btn-danger",
          text: "Delete Product",
          onClick: () =>
            confirmAction(`Delete product "${fmt(p.product_name, p.source_url)}"?`, async () => {
              try {
                await api.deleteProduct(p.id);
                showToast("Product deleted", "success");
                loadProducts();
              } catch (err) {
                showToast(err.message, "error");
              }
            }),
        }),
      ]),
    );

    openModal(`Product #${p.id}: ${fmt(p.product_name, "Untitled")}`, body);
  } catch (err) {
    showToast(`Could not load product: ${err.message}`, "error");
  }
}

function renderTable(data) {
  const slot = document.getElementById("products-table-slot");
  clearNode(slot);
  totalItems = data.total;
  document.getElementById("product-count-label").textContent = `(${data.total})`;
  const totalPages = Math.max(1, Math.ceil(data.total / pageSize));
  document.getElementById("page-indicator").textContent = `Page ${currentPage} / ${totalPages}`;
  document.getElementById("prev-page-btn").disabled = currentPage <= 1;
  document.getElementById("next-page-btn").disabled = currentPage >= totalPages;

  if (!data.items.length) {
    slot.className = "empty-state";
    slot.textContent = "No products match your filter. Run a scraping job to populate the catalog.";
    return;
  }

  slot.className = "table-wrap";
  const tbody = el("tbody");
  for (const p of data.items) {
    const thumbUrl = safeHttpUrl(p.primary_image_url);
    const srcUrl = safeHttpUrl(p.source_url);
    tbody.appendChild(
      el("tr", {}, [
        el("td", {}, thumbUrl ? el("img", { class: "thumb", src: thumbUrl, alt: fmt(p.product_name, "thumb") }) : el("span", { class: "muted", text: "—" })),
        el("td", {}, [
          el("strong", { text: fmt(p.product_name, "(missing name)") }),
          srcUrl ? el("div", { class: "muted" }, el("a", { href: srcUrl, target: "_blank", rel: "noopener noreferrer", text: srcUrl.length > 48 ? `${srcUrl.slice(0, 48)}…` : srcUrl })) : null,
        ]),
        el("td", { text: fmt(p.category) }),
        el("td", { text: fmt(p.material) }),
        el("td", { text: fmt(p.dimensions) }),
        el("td", { text: fmt(p.weight) }),
        el("td", { text: fmt(p.color) }),
        el("td", {}, statusBadge(p.scraping_status)),
        el("td", { text: fmt(p.updated_at) }),
        el("td", {}, el("button", { class: "btn btn-sm", text: "View", onClick: () => openProductDetail(p.id) })),
      ]),
    );
  }
  slot.appendChild(
    el("table", { class: "data-table" }, [
      el("thead", {}, el("tr", {}, [
        el("th", { text: "Image" }),
        el("th", { text: "Product / Source" }),
        el("th", { text: "Category" }),
        el("th", { text: "Material" }),
        el("th", { text: "Dimensions" }),
        el("th", { text: "Weight" }),
        el("th", { text: "Color" }),
        el("th", { text: "Status" }),
        el("th", { text: "Updated" }),
        el("th", { text: "Actions" }),
      ])),
      tbody,
    ]),
  );
}

async function loadProducts() {
  try {
    const data = await api.listProducts({
      search: document.getElementById("search-input").value.trim(),
      category: document.getElementById("category-select").value,
      status: document.getElementById("status-select").value,
      sortBy: document.getElementById("sort-select").value,
      sortDesc: document.getElementById("sort-select").value === "updated_at",
      page: currentPage,
      pageSize,
    });
    renderCategories(data.categories);
    renderTable(data);
  } catch (err) {
    showToast(`Failed to load products: ${err.message}`, "error");
  }
}

document.getElementById("filter-form").addEventListener("submit", (e) => {
  e.preventDefault();
  currentPage = 1;
  loadProducts();
});
document.getElementById("prev-page-btn").addEventListener("click", () => {
  if (currentPage > 1) {
    currentPage -= 1;
    loadProducts();
  }
});
document.getElementById("next-page-btn").addEventListener("click", () => {
  if (currentPage * pageSize < totalItems) {
    currentPage += 1;
    loadProducts();
  }
});

updateExportLinks();
loadProducts();
