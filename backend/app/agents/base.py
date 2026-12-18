from abc import ABC, abstractmethod
from app.core.memory import MemoryStore
from app.core.message_bus import MessageBus
from app.core.schemas import AgentMessage

class BaseAgent(ABC):
    def __init__(self, name: str, bus: MessageBus, memory: MemoryStore):
        self.name, self.bus, self.memory = name, bus, memory
        self.status = "idle"
        self.reasoning_trace: list[str] = []
    async def trace(self, text: str, correlation_id: str = ""):
        self.reasoning_trace.append(text)
        self.reasoning_trace = self.reasoning_trace[-30:]
        await self.memory.remember(self.name, text, "reasoning", {"correlation_id": correlation_id})
    async def recall_context(self, limit: int = 5) -> list[dict]:
        return await self.memory.recall(self.name, limit=limit)
    async def emit(self, topic: str, message: AgentMessage):
        await self.bus.publish(topic, message)
    @abstractmethod
    async def start(self): ...
