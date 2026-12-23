"""FastAPI dependency providers."""

from __future__ import annotations

from fastapi import Request

from object_scraper.api.websocket.hub import WebSocketHub
from object_scraper.application.services import AppContainer


def get_container(request: Request) -> AppContainer:
    container: AppContainer = request.app.state.container
    return container


def get_ws_hub(request: Request) -> WebSocketHub:
    hub: WebSocketHub = request.app.state.ws_hub
    return hub
