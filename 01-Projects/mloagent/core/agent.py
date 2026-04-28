import asyncio
from typing import Any, Optional
from loguru import logger

from .handler import MessageHandler
from .router import Router


class Agent:
    def __init__(self, config: dict[str, Any]):
        self.config = config
        self.router = Router()
        self.handler = MessageHandler(config)
        self._running = False
        logger.info("MLO Agent initialized")

    async def start(self):
        self._running = True
        logger.info("MLO Agent started")
        while self._running:
            try:
                await self._process_queue()
                await asyncio.sleep(0.5)
            except Exception as e:
                logger.error(f"Error in main loop: {e}")

    async def stop(self):
        self._running = False
        logger.info("MLO Agent stopped")

    async def _process_queue(self):
        pass

    async def process_message(self, message: str, context: Optional[dict] = None) -> str:
        route = self.router.route(message)
        logger.debug(f"Routed to: {route}")
        response = await self.handler.handle(message, route, context)
        return response

    async def run_action(self, action: str, **kwargs) -> Any:
        handler = self.router.get_handler(action)
        if handler:
            return await handler(**kwargs)
        logger.warning(f"No handler for action: {action}")
        return None