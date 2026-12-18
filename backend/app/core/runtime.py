
import asyncio

from app.config import settings
from app.core.message_bus import MessageBus
from app.core.memory import MemoryStore
from app.core.schemas import AgentMessage, MessageType

from app.simulator.factory import FactorySimulator
from app.simulator.fault_injector import FaultInjector

from app.rag.retriever import LocalRetriever

from app.agents.monitoring import MonitoringAgent
from app.agents.predictive import PredictiveAgent
from app.agents.decision import DecisionAgent
from app.agents.orchestration import OrchestrationAgent

from app.digital_twin.usd_generator import generate_factory_usd


class Runtime:
    def __init__(self):
        self.bus = MessageBus()
        self.memory = MemoryStore(settings.database_path)

        self.simulator = FactorySimulator(settings.simulation_seed)
        self.faults = FaultInjector(self.simulator)

        self.retriever = LocalRetriever("knowledge_base")

        self.agents = [
            MonitoringAgent(self.bus, self.memory),
            PredictiveAgent(
                self.bus,
                self.memory,
                retriever=self.retriever,
            ),
            DecisionAgent(self.bus, self.memory),
            OrchestrationAgent(self.bus, self.memory),
        ]

        self.orchestrator = self.agents[-1]

        self.task = None
        self.running = False

        self.clients = set()
        self.last_telemetry = []
        self.workflow = []

        self.bus.subscribe("*", self._broadcast)

    async def start(self):
        await self.memory.initialize()

        for agent in self.agents:
            await agent.start()

        self.running = True
        self.task = asyncio.create_task(self._simulation_loop())

    async def stop(self):
        self.running = False

        if self.task:
            self.task.cancel()

            try:
                await self.task
            except asyncio.CancelledError:
                pass

            self.task = None

    async def _broadcast(self, message):
        data = {
            "kind": "message",
            "message": message.model_dump(mode="json"),
        }

        for queue in list(self.clients):
            try:
                queue.put_nowait(data)
            except asyncio.QueueFull:
                pass

    async def _simulation_loop(self):
        while self.running:
            telemetry = self.simulator.tick()
            self.last_telemetry = telemetry

            for item in telemetry:
                payload = item | {"name": item["name"]}

                await self.bus.publish(
                    "telemetry",
                    AgentMessage(
                        sender="factory_simulator",
                        message_type=MessageType.TELEMETRY,
                        payload=payload,
                    ),
                )

            await asyncio.sleep(settings.simulation_interval)

    async def inject(self, machine_id, fault_type):
        data = self.faults.inject(machine_id, fault_type)

        await self.memory.remember(
            "factory_simulator",
            f"Injected {fault_type} on {machine_id}",
            "fault_injection",
            data,
        )

        return data

    async def snapshot(self):
        state = self.simulator.state()

        state["agents"] = [
            {
                "name": agent.name,
                "status": agent.status,
                "reasoning_trace": agent.reasoning_trace[-8:],
            }
            for agent in self.agents
        ]

        state["pending_approvals"] = list(
            self.orchestrator.pending.values()
        )

        state["messages"] = [
            message.model_dump(mode="json")
            for message in self.bus.history(60)
        ]

        state["workflow"] = self.workflow[-50:]
        state["llm_mode"] = settings.llm_provider

        return state

    async def export_usd(self):
        state = self.simulator.state()

        return generate_factory_usd(
            state["machines"],
            "data/factorymind.usda",
        )

    async def run_demo(self):
        # Reset simulator and orchestration state.
        self.faults.reset()
        self.orchestrator.reset_state()

        self.bus.clear()
        self.workflow.clear()
        self.last_telemetry = []

        # Inject a demonstration fault.
        await self.inject("CNC-01", "bearing_wear")

        # Advance simulated fault to trigger monitoring.
        for _ in range(18):
            telemetry = self.simulator.tick()

            self.last_telemetry = telemetry

            for item in telemetry:
                await self.bus.publish(
                    "telemetry",
                    AgentMessage(
                        sender="factory_simulator",
                        message_type=MessageType.TELEMETRY,
                        payload=item | {"name": item["name"]},
                    ),
                )

        return await self.snapshot()


runtime = Runtime()
