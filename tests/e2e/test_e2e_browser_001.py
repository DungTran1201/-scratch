"""CRITICAL E2E ACCEPTANCE TEST: E2E-BROWSER-001 (FastAPI + Pure HTML/JS + Chrome Stable).

Runs the real Uvicorn FastAPI server serving the pure HTML5/CSS3/Vanilla JS frontend,
connects a real WebSocket client to /ws/events, launches real Google Chrome Stable
with the isolated persistent profile (%LOCALAPPDATA%\\ObjectScraper\\BrowserProfile),
verifies chrome://version #profile_path, navigates a controlled local HTTP 302 redirect
URL via POST /api/v1/scraping/jobs, verifies WebSocket realtime events, SQLite via
SQLAlchemy, Product Catalog API, XLSX export round-trip, live HTML Dashboard rendering,
and persistent Chrome profile cookie survival across restart.
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import httpx
import pytest
import uvicorn
import websockets
from openpyxl import load_workbook

from object_scraper.common.errors import BrowserProfileLockError
from object_scraper.config.settings import load_settings
from object_scraper.domain.enums import BrowserStatus, ProfileLockState
from object_scraper.infrastructure.browser import BrowserManager
from object_scraper.main import create_app

EVIDENCE_DIR = Path(__file__).resolve().parents[2] / "docs" / "05-testing" / "evidence"

_PRODUCT_HTML = """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <title>Ghế Ergonomic MVP V0.1 | Controlled Test Store</title>
  <meta name="description" content="Sản phẩm kiểm thử E2E nội bộ với tiếng Việt UTF-8." />
  <meta property="og:title" content="Ghế Ergonomic MVP V0.1" />
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Product",
    "name": "Ghế Ergonomic MVP V0.1",
    "description": "Ghế kiểm thử cục bộ hỗ trợ lưng và tựa đầu 3D.",
    "category": "Nội thất kiểm thử",
    "material": "Lưới thoáng khí & Nhôm đúc",
    "color": "Xám bạc",
    "weight": {"value": "15.2", "unitText": "kg"},
    "width": {"value": "66", "unitText": "cm"},
    "height": {"value": "122", "unitText": "cm"},
    "image": ["/images/chair.png"]
  }
  </script>
</head>
<body style="font-family: sans-serif; padding: 24px;">
  <main>
    <h1>Ghế Ergonomic MVP V0.1</h1>
    <p>Chất liệu: Lưới thoáng khí &amp; Nhôm đúc — Màu: Xám bạc — Trọng lượng: 15.2 kg</p>
    <ul class="product-features">
      <li>Tựa đầu điều chỉnh 3D</li>
      <li>Bánh xe êm chống xước sàn</li>
    </ul>
    <img src="/images/chair.png" alt="Ghế Ergonomic MVP V0.1" width="160" height="160" />
  </main>
</body>
</html>"""

_TINY_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
    b"\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82"
)


class _ControlledTestHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/old-chair":
            self.send_response(302)
            self.send_header("Location", "/product/ergonomic-chair")
            self.end_headers()
        elif self.path == "/product/ergonomic-chair":
            data = _PRODUCT_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/images/chair.png":
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(_TINY_PNG)))
            self.end_headers()
            self.wfile.write(_TINY_PNG)
        elif self.path == "/set-session":
            body = b"<html><body><h1 id='s'>Session Set</h1></body></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Set-Cookie", "os_persist_test=ok_v01; Max-Age=3600; Path=/")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/check-session":
            cookie_hdr = self.headers.get("Cookie") or ""
            body = f"<html><body><pre id='c'>{cookie_hdr}</pre></body></html>".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _wait_health(base_url: str, timeout: float = 15.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            r = httpx.get(f"{base_url}/api/v1/system/health", timeout=2.0)
            if r.status_code == 200:
                return
        except httpx.HTTPError:
            time.sleep(0.15)
            continue
        time.sleep(0.15)
    raise RuntimeError(f"FastAPI server failed to become healthy at {base_url}")


def _start_ws_listener(
    ws_url: str, events: list[dict[str, Any]], stop_evt: threading.Event
) -> threading.Thread:
    ready_evt = threading.Event()

    async def _listen() -> None:
        async with websockets.connect(ws_url) as ws:
            ready_evt.set()
            while not stop_evt.is_set():
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=0.3)
                    events.append(json.loads(raw))
                except TimeoutError:
                    continue
                except Exception:
                    break

    t = threading.Thread(target=lambda: asyncio.run(_listen()), daemon=True)
    t.start()
    assert ready_evt.wait(timeout=10.0), "WebSocket listener did not connect in time"
    return t


@pytest.mark.e2e
def test_e2e_browser_001_fastapi_html_chrome_stable_pipeline(tmp_path: Path) -> None:
    # Start controlled local product target HTTP server
    target_server = ThreadingHTTPServer(("127.0.0.1", 0), _ControlledTestHandler)
    target_port = target_server.server_address[1]
    threading.Thread(target=target_server.serve_forever, daemon=True).start()

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    profile_dir = Path(os.environ["LOCALAPPDATA"]) / "ObjectScraper" / "BrowserProfile"
    api_port = _free_port()
    base_url = f"http://127.0.0.1:{api_port}"

    settings = load_settings(
        env_override={
            "API_HOST": "127.0.0.1",
            "API_PORT": str(api_port),
            "CORS_ORIGINS": base_url,
            "OBJECT_SCRAPER_DB_PATH": str(tmp_path / "e2e_fastapi.db"),
            "OBJECT_SCRAPER_EXPORT_DIR": str(tmp_path / "exports"),
            "OBJECT_SCRAPER_IMAGES_DIR": str(tmp_path / "images"),
            "OBJECT_SCRAPER_LOG_DIR": str(tmp_path / "logs"),
            "SCRAPER_BROWSER_PROFILE_DIR": str(profile_dir),
            "SCRAPER_HEADLESS": "false",
            "SCRAPER_ALLOW_LOCALHOST_FOR_TESTS": "true",
            "SCRAPER_DOMAIN_DELAY_SECONDS": "0",
            "GOOGLE_CREDENTIALS_PATH": "",
            "GOOGLE_SHEETS_DEFAULT_SPREADSHEET_ID": "",
        }
    )

    app = create_app(settings)
    uv_config = uvicorn.Config(app, host="127.0.0.1", port=api_port, log_level="warning")
    uv_server = uvicorn.Server(uv_config)
    api_thread = threading.Thread(target=uv_server.run, daemon=True)
    api_thread.start()

    ws_events: list[dict[str, Any]] = []
    ws_stop = threading.Event()
    ws_thread: threading.Thread | None = None
    verified_profile_path: str | None = None

    try:
        _wait_health(base_url)

        # 1. Verify OpenAPI & pure HTML5/CSS3/Vanilla JS frontend serving
        with httpx.Client(base_url=base_url, timeout=30.0) as client:
            assert client.get("/api/v1/system/health").json()["status"] == "ok"
            assert "/api/v1/browser/launch" in client.get("/openapi.json").json()["paths"]
            dash_html = client.get("/pages/dashboard.html")
            assert dash_html.status_code == 200
            assert "Object Scraper" in dash_html.text

            # 2. Connect real WebSocket client
            ws_thread = _start_ws_listener(
                f"ws://127.0.0.1:{api_port}/ws/events", ws_events, ws_stop
            )

            # 3. Launch real sandboxed Google Chrome Stable via FastAPI (DEF-CHROME-001)
            launch_res = client.post("/api/v1/browser/launch")
            assert launch_res.status_code == 200
            b_status = launch_res.json()
            assert b_status["status"] == BrowserStatus.CONNECTED.value, b_status
            assert b_status["executable_path"] is not None
            assert "Google\\Chrome\\Application\\chrome.exe" in b_status["executable_path"]
            verified_profile_path = b_status["verified_profile_path"]
            assert verified_profile_path is not None
            assert str(profile_dir).lower() in verified_profile_path.lower()
            # Sandbox verification: --no-sandbox MUST NOT appear in chrome://version command line
            assert b_status["sandbox_enabled"] is True, b_status
            assert b_status["has_no_sandbox_flag"] is False, b_status
            assert "--no-sandbox" not in b_status["launch_args"], b_status["launch_args"]
            # Ownership verification (DEF-PROFILE-001): app-owned != external lock!
            assert b_status["active_context"] is True
            assert b_status["profile_locked"] is False
            assert b_status["lock_state"] == ProfileLockState.OWNED_BY_APPLICATION.value

            # Diagnostics endpoint MUST agree on ownership & sandbox state
            diag_res = client.post("/api/v1/browser/diagnostics").json()
            assert diag_res["profile_config"]["profile_locked"] is False
            assert (
                diag_res["profile_config"]["lock_state"]
                == ProfileLockState.OWNED_BY_APPLICATION.value
            )
            assert diag_res["sandbox_status"] == "Enabled"
            assert diag_res["health"]["active_context"] is True
            assert diag_res["health"]["profile_locked"] is False
            assert diag_res["health"]["status"] == BrowserStatus.CONNECTED.value

            # Scenario 3: External BrowserManager MUST refuse second launch & lazy navigate
            ext_bm = BrowserManager(
                profile_name="External Competitor",
                profile_dir=profile_dir,
                chrome_executable_path=settings.chrome_executable_path,
                headless=False,
            )
            try:
                ext_health = ext_bm.launch(verify_via_version_page=False)
                assert ext_health.status == BrowserStatus.LOCKED
                assert ext_health.profile_locked is True
                assert ext_health.lock_state == ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS
                assert ext_health.active_context is False
                # Lazy navigate_and_capture() must ALSO respect external lock check!
                with pytest.raises(BrowserProfileLockError):
                    ext_bm.navigate_and_capture(
                        f"http://127.0.0.1:{target_port}/product/ergonomic-chair"
                    )
            finally:
                ext_bm.shutdown()

            # 4. Capture product screenshot + set persistent session cookie via real Chrome context
            def _capture_product_and_cookie() -> None:
                ctx = app.state.container.browser_manager._session.context
                pg = ctx.new_page()
                try:
                    pg.goto(
                        f"http://127.0.0.1:{target_port}/product/ergonomic-chair",
                        wait_until="domcontentloaded",
                    )
                    pg.screenshot(
                        path=str(EVIDENCE_DIR / "e2e_browser_001_product.png"), full_page=True
                    )
                    pg.goto(
                        f"http://127.0.0.1:{target_port}/set-session", wait_until="domcontentloaded"
                    )
                finally:
                    pg.close()

            app.state.container.browser_manager._dispatch(_capture_product_and_cookie, timeout=30.0)

            # 5. Submit redirect URL -> FastAPI -> worker -> Chrome -> SQLAlchemy
            initial_url = f"http://127.0.0.1:{target_port}/old-chair"
            expected_final = f"http://127.0.0.1:{target_port}/product/ergonomic-chair"
            create_res = client.post("/api/v1/scraping/jobs", json={"urls": [initial_url]})
            assert create_res.status_code == 202
            job_id = create_res.json()["job"]["id"]

            deadline = time.monotonic() + 45.0
            detail: dict[str, Any] = {}
            while time.monotonic() < deadline:
                detail = client.get(f"/api/v1/scraping/jobs/{job_id}").json()
                if detail["job"]["status"] in ("COMPLETED", "FAILED", "CANCELLED"):
                    break
                time.sleep(0.25)

            assert detail["job"]["status"] == "COMPLETED", detail
            assert detail["job"]["completed_items"] == 1
            assert detail["items"][0]["initial_url"] == initial_url
            assert detail["items"][0]["final_url"] == expected_final

            # 6. Wait briefly and assert WebSocket realtime events arrived
            time.sleep(0.4)
            event_types = {e.get("type") for e in ws_events}
            assert "scraping.job.created" in event_types, event_types
            assert "scraping.job.started" in event_types, event_types
            assert "scraping.job.completed" in event_types, event_types
            assert "browser.status.changed" in event_types, event_types

            # 7. Verify Product Catalog API & Vietnamese UTF-8
            prods = client.get("/api/v1/products?search=Ergonomic").json()
            assert prods["total"] == 1
            prod = prods["items"][0]
            assert prod["product_name"] == "Ghế Ergonomic MVP V0.1"
            assert prod["material"] == "Lưới thoáng khí & Nhôm đúc"
            assert prod["color"] == "Xám bạc"
            assert prod["weight"] == "15.2 kg"
            assert prod["source_url"] == initial_url
            assert prod["final_url"] == expected_final

            # 8. Capture live HTML5 Dashboard screenshot populated by real FastAPI data
            def _capture_html_dashboard() -> None:
                ctx = app.state.container.browser_manager._session.context
                pg = ctx.new_page()
                try:
                    pg.set_viewport_size({"width": 1366, "height": 900})
                    pg.goto(f"{base_url}/pages/dashboard.html", wait_until="networkidle")
                    pg.wait_for_selector("#kpi-grid .stat-card", timeout=10000)
                    pg.screenshot(path=str(EVIDENCE_DIR / "e2e_html_dashboard.png"), full_page=True)
                    pg.goto(f"{base_url}/pages/products.html", wait_until="networkidle")
                    pg.wait_for_selector("table.data-table tbody tr", timeout=10000)
                    pg.screenshot(path=str(EVIDENCE_DIR / "e2e_html_products.png"), full_page=True)
                    pg.goto(f"{base_url}/pages/browser-settings.html", wait_until="networkidle")
                    pg.wait_for_selector("#browser-kv-slot .kv-key", timeout=10000)
                    pg.screenshot(
                        path=str(EVIDENCE_DIR / "e2e_html_browser_settings.png"), full_page=True
                    )
                finally:
                    pg.close()

            app.state.container.browser_manager._dispatch(_capture_html_dashboard, timeout=30.0)

            # 9. Export XLSX via FastAPI & verify Vietnamese UTF-8 round-trip
            xlsx_res = client.get("/api/v1/exports/products/xlsx")
            assert xlsx_res.status_code == 200
            (EVIDENCE_DIR / "e2e_browser_001_export.xlsx").write_bytes(xlsx_res.content)
            wb = load_workbook(io.BytesIO(xlsx_res.content))
            ws = wb["Products"]
            headers = [c.value for c in ws[1]]
            row_vals = [c.value for c in ws[2]]
            exported = dict(zip(headers, row_vals, strict=True))
            assert exported["product_name"] == "Ghế Ergonomic MVP V0.1"
            assert exported["final_url"] == expected_final

            # 10. Close browser cleanly via API
            close_res = client.post("/api/v1/browser/close")
            assert close_res.status_code == 200
            assert close_res.json()["active_context"] is False
    finally:
        ws_stop.set()
        if ws_thread is not None:
            ws_thread.join(timeout=3.0)
        uv_server.should_exit = True
        api_thread.join(timeout=10.0)

    # 11. Relaunch Chrome in a brand new BrowserManager to verify profile & cookie persistence
    bm2 = BrowserManager(
        profile_name=settings.browser_profile_name,
        profile_dir=profile_dir,
        chrome_executable_path=settings.chrome_executable_path,
        headless=False,
    )
    try:
        h2 = bm2.launch(verify_via_version_page=True)
        assert h2.status == BrowserStatus.CONNECTED
        assert h2.verified_profile_path == verified_profile_path

        def _check_and_clear_cookie() -> str:
            ctx = bm2._session.context
            pg = ctx.new_page()
            try:
                pg.goto(
                    f"http://127.0.0.1:{target_port}/check-session", wait_until="domcontentloaded"
                )
                cookie_text = pg.locator("#c").inner_text()
                ctx.clear_cookies(name="os_persist_test")
                return cookie_text
            finally:
                pg.close()

        cookie_echo = bm2._dispatch(_check_and_clear_cookie, timeout=20.0)
        assert "os_persist_test=ok_v01" in cookie_echo, f"Cookie did not persist: {cookie_echo!r}"
    finally:
        bm2.shutdown()
        target_server.shutdown()
        target_server.server_close()
