"""Integration tests for FastAPI REST API, OpenAPI, WebSocket hub, and HTML static assets."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from object_scraper.config.settings import load_settings
from object_scraper.domain.models import PageFetchResult
from object_scraper.main import create_app

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


class _OfflineFakeFetcher:
    def fetch_url(self, url: str, *, timeout_ms: int) -> PageFetchResult:
        html = (FIXTURES / "product_jsonld.html").read_text(encoding="utf-8")
        return PageFetchResult(
            initial_url=url,
            final_url=f"{url}?ref=final",
            http_status=200,
            html=html,
            page_title="Ghế Công Thái Học X1",
        )


def _make_settings(tmp_path: Path):
    return load_settings(
        env_override={
            "OBJECT_SCRAPER_DB_PATH": str(tmp_path / "api_test.db"),
            "OBJECT_SCRAPER_EXPORT_DIR": str(tmp_path / "exports"),
            "OBJECT_SCRAPER_IMAGES_DIR": str(tmp_path / "images"),
            "OBJECT_SCRAPER_LOG_DIR": str(tmp_path / "logs"),
            "SCRAPER_BROWSER_PROFILE_DIR": str(tmp_path / "profile"),
            "SCRAPER_HEADLESS": "false",
            "SCRAPER_DOMAIN_DELAY_SECONDS": "0",
            "GOOGLE_CREDENTIALS_PATH": "",
            "GOOGLE_SHEETS_DEFAULT_SPREADSHEET_ID": "",
        }
    )


@pytest.mark.integration
def test_fastapi_endpoints_openapi_static_and_websocket(tmp_path: Path) -> None:
    app = create_app(_make_settings(tmp_path))

    with TestClient(app) as client:
        # Replace Playwright fetcher with offline fake inside worker for isolation
        app.state.container.worker.scraper = _OfflineFakeFetcher()

        # 1. System health, info & OpenAPI
        h = client.get("/api/v1/system/health")
        assert h.status_code == 200
        assert h.json()["status"] == "ok"

        info = client.get("/api/v1/system/info")
        assert info.status_code == 200
        assert "HTML5" in info.json()["frontend_stack"]
        assert info.json()["google_sheets_configured"] is False

        spec = client.get("/openapi.json")
        assert spec.status_code == 200
        paths = spec.json()["paths"]
        assert "/api/v1/scraping/jobs" in paths
        assert "/api/v1/browser/launch" in paths
        assert "/api/v1/exports/products/xlsx" in paths

        # 2. Pure HTML5/CSS3/Vanilla JS static frontend serving
        for page in (
            "/",
            "/pages/dashboard.html",
            "/pages/products.html",
            "/pages/scraping.html",
            "/pages/browser-settings.html",
            "/pages/integrations.html",
            "/pages/logs.html",
            "/js/api/api-client.js",
            "/js/websocket/ws-client.js",
            "/css/main.css",
        ):
            res = client.get(page)
            assert res.status_code == 200, f"Static asset missing: {page}"

        # 3. Browser endpoints (non-launch safe checks)
        assert client.get("/api/v1/browser/status").status_code == 200
        b_cfg = client.get("/api/v1/browser/config")
        assert b_cfg.status_code == 200
        assert "profile_path" in b_cfg.json()
        assert client.post("/api/v1/browser/detect").status_code == 200
        init_res = client.post("/api/v1/browser/initialize").json()
        assert init_res["initialized"] is True
        assert init_res["lock_state"] == "AVAILABLE"
        diag = client.post("/api/v1/browser/diagnostics").json()
        assert "health" in diag
        assert "sandbox_status" in diag
        assert "external_profile_processes" in diag
        assert diag["profile_config"]["lock_state"] == "AVAILABLE"
        assert diag["health"]["lock_state"] == "AVAILABLE"
        assert diag["health"]["profile_locked"] is False

        # 4. SSRF & invalid URL rejection (HTTP 400)
        bad = client.post(
            "/api/v1/scraping/jobs",
            json={"urls": ["http://127.0.0.1/secret", "http://169.254.169.254/meta"]},
        )
        assert bad.status_code == 400
        assert len(bad.json()["detail"]["errors"]) == 2

        bad_scheme = client.post("/api/v1/scraping/jobs", json={"urls": ["file:///etc/passwd"]})
        assert bad_scheme.status_code == 400

        # 5. Unknown job/product returns 404
        assert client.get("/api/v1/scraping/jobs/9999").status_code == 404
        assert client.post("/api/v1/scraping/jobs/9999/cancel").status_code == 404
        assert client.post("/api/v1/scraping/jobs/9999/retry").status_code == 404
        assert client.get("/api/v1/products/9999").status_code == 404
        assert client.delete("/api/v1/products/9999").status_code == 404

        # 6. WebSocket connects and emits structured event schema
        with client.websocket_connect("/ws/events") as ws:
            welcome = ws.receive_json()
            assert welcome["type"] == "system.notification"
            assert welcome["event_id"]
            assert isinstance(welcome["seq"], int)
            ws.send_text("ping")
            pong = ws.receive_json()
            assert pong["type"] == "system.pong"
            assert pong["seq"] > welcome["seq"]

        # 7. Create scraping job via API -> worker completes -> product & exports work
        created = client.post(
            "/api/v1/scraping/jobs",
            json={"urls": ["https://shop.example.com/product/chair-x1"]},
        )
        assert created.status_code == 202
        job_id = created.json()["job"]["id"]
        assert app.state.container.scraping_service.wait_for_job(job_id, timeout=15.0) is True

        detail = client.get(f"/api/v1/scraping/jobs/{job_id}").json()
        assert detail["job"]["status"] == "COMPLETED"
        assert (
            detail["items"][0]["final_url"] == "https://shop.example.com/product/chair-x1?ref=final"
        )

        # 8. Dashboard summary & activities
        summary = client.get("/api/v1/dashboard/summary").json()
        assert summary["total_products"] == 1
        assert summary["successful_jobs"] == 1
        assert len(client.get("/api/v1/dashboard/activities").json()) >= 1
        assert len(client.get("/api/v1/system/logs?limit=20").json()) >= 1

        # 9. Product Catalog list, search, detail & retry
        prods = client.get("/api/v1/products?search=Gh%E1%BA%BF").json()
        assert prods["total"] == 1
        pid = prods["items"][0]["id"]
        assert client.get(f"/api/v1/products/{pid}").status_code == 200
        assert (
            client.post(
                f"/api/v1/scraping/jobs/{job_id}/retry", json={"include_permanent": False}
            ).status_code
            == 200
        )

        # 10. CSV & XLSX exports preserve Vietnamese UTF-8
        csv_res = client.get("/api/v1/exports/products/csv")
        assert csv_res.status_code == 200
        assert "Ghế" in csv_res.content.decode("utf-8-sig")

        xlsx_res = client.get("/api/v1/exports/products/xlsx")
        assert xlsx_res.status_code == 200
        wb = load_workbook(io.BytesIO(xlsx_res.content))
        ws_prod = wb["Products"]
        headers = [c.value for c in ws_prod[1]]
        row_vals = [c.value for c in ws_prod[2]]
        exported = dict(zip(headers, row_vals, strict=True))
        assert "Ghế" in str(exported["product_name"])

        assert client.get("/api/v1/exports/images/csv").status_code == 200
        assert client.get("/api/v1/exports/jobs/csv").status_code == 200

        # 11. Google Sheets optional independence
        gs_status = client.get("/api/v1/integrations/google-sheets/status").json()
        assert gs_status["configured"] is False
        gs_save = client.put(
            "/api/v1/integrations/google-sheets/config",
            json={"spreadsheet_id": "", "worksheet_name": "Products", "credentials_path": ""},
        )
        assert gs_save.status_code == 200
        assert client.post("/api/v1/integrations/google-sheets/test").json()["ok"] is False
        assert (
            client.post("/api/v1/integrations/google-sheets/sync").json()["status"]
            == "NOT_CONFIGURED"
        )
        assert client.get("/api/v1/integrations/google-sheets/history").status_code == 200

        # 12. Product delete
        assert client.delete(f"/api/v1/products/{pid}").status_code == 204
        assert client.get("/api/v1/products").json()["total"] == 0
