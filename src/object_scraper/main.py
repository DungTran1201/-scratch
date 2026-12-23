"""FastAPI application entrypoint wiring lifespan, REST API, WebSocket, and StaticFiles."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from object_scraper.api.routes import (
    browser,
    dashboard,
    exports,
    google_sheets,
    products,
    scraping,
    system,
)
from object_scraper.api.websocket.hub import WebSocketHub
from object_scraper.application.services import AppContainer
from object_scraper.config.settings import AppSettings, load_settings


def create_app(settings: AppSettings | None = None) -> FastAPI:
    """Create the FastAPI application instance with clean Frontend/Backend separation."""
    cfg = settings or load_settings()
    ws_hub = WebSocketHub()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        ws_hub.bind_loop(asyncio.get_running_loop())
        container = AppContainer(cfg, event_callback=ws_hub.publish_from_thread)
        app.state.container = container
        app.state.ws_hub = ws_hub
        try:
            yield
        finally:
            container.browser_manager.shutdown()
            container.db.dispose()

    app = FastAPI(
        title="Object Scraper Dashboard API",
        version="0.1.0",
        description=(
            "FastAPI backend for Object Scraper Dashboard (Google Chrome Stable + Playwright, "
            "SQLAlchemy + SQLite WAL, pure HTML5/CSS3/Vanilla JS frontend)."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(cfg.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register modular versioned REST routers under /api/v1
    api_prefix = "/api/v1"
    for rtr in (
        system.router,
        browser.router,
        scraping.router,
        products.router,
        dashboard.router,
        exports.router,
        google_sheets.router,
    ):
        app.include_router(rtr, prefix=api_prefix)

    @app.websocket("/ws/events")
    async def websocket_events(websocket: WebSocket) -> None:
        await ws_hub.connect(websocket)
        try:
            await websocket.send_json(
                ws_hub.make_event("system.notification", {"message": "WebSocket connected"})
            )
            while True:
                # Keep socket alive; respond to simple client pings.
                msg = await websocket.receive_text()
                if msg.strip().lower() == "ping":
                    await websocket.send_json(ws_hub.make_event("system.pong", {}))
        except WebSocketDisconnect:
            ws_hub.disconnect(websocket)
        except Exception:
            ws_hub.disconnect(websocket)

    frontend_dir: Path = cfg.repo_root / "frontend"
    if frontend_dir.is_dir():

        @app.get("/", include_in_schema=False)
        def serve_index() -> FileResponse:
            return FileResponse(frontend_dir / "index.html")

        app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")

    return app


app = create_app()
