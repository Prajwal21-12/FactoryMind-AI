import asyncio
import logging
from collections import defaultdict
from typing import Awaitable, Callable
from app.core.schemas import AgentMessage

logger = logging.getLogger(__name__)
Handler = Callable[[AgentMessage], Awaitable[None]]

class MessageBus:
    """In-process asynchronous pub/sub bus. Handlers are isolated from publishers."""
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Handler]] = defaultdict(list)
        self._history: list[AgentMessage] = []
        self._lock = asyncio.Lock()

    def subscribe(self, topic: str, handler: Handler) -> None:
        if handler not in self._subscribers[topic]:
            self._subscribers[topic].append(handler)

    async def publish(self, topic: str, message: AgentMessage) -> None:
        async with self._lock:
            self._history.append(message)
            self._history = self._history[-500:]
            handlers = list(self._subscribers.get(topic, [])) + list(self._subscribers.get("*", []))
        for handler in handlers:
            try:
                await handler(message)
            except Exception:
                logger.exception("Message handler failed on topic %s", topic)

    def history(self, limit: int = 100) -> list[AgentMessage]:
        return self._history[-limit:]

    def clear(self) -> None:
        self._history.clear()
