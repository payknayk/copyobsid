from typing import Any, Callable, Awaitable
from loguru import logger


class Router:
    def __init__(self):
        self.routes: dict[str, Callable[..., Awaitable[str]]] = {}
        self._setup_default_routes()

    def _setup_default_routes(self):
        self.route_patterns = {
            "obsidian": ["заметка", "note", "obsidian", "создай", "найди"],
            "ai": ["спроси", "回答", "ask", "поговори"],
            "task": ["задача", "task", "напомни", "todo"],
        }

    def route(self, message: str) -> str:
        message_lower = message.lower()
        for route, keywords in self.route_patterns.items():
            if any(kw in message_lower for kw in keywords):
                return route
        return "default"

    def register(self, route: str, handler: Callable[..., Awaitable[str]]):
        self.routes[route] = handler
        logger.info(f"Registered route: {route}")

    def get_handler(self, action: str) -> Callable[..., Awaitable[str]] | None:
        return self.routes.get(action)