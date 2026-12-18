
from app.agents.base import BaseAgent
from app.core.schemas import AgentMessage, MessageType


class MonitoringAgent(BaseAgent):
    def __init__(self, *args, **kwargs):
        super().__init__("monitoring", *args, **kwargs)

        self.baselines = {}
        self.active_incidents = {}

        self.bus.subscribe("telemetry", self.handle)

    async def start(self):
        self.status = "idle"

    async def handle(self, message: AgentMessage):
        d = message.payload
        mid = d["machine_id"]

        baseline = self.baselines.setdefault(
            mid,
            {
                "temperature": 48.0,
                "vibration": 1.2,
                "power_kw": 12.0,
            },
        )

        deviations = {}

        for key in baseline:
            value = float(d.get(key, baseline[key]))
            deviations[key] = value - baseline[key]
            baseline[key] = baseline[key] * 0.98 + value * 0.02

        reasons = []

        if d["vibration"] > 2.8 or deviations["vibration"] > 1.0:
            reasons.append("bearing vibration elevated")

        if d["temperature"] > 82:
            reasons.append("machine temperature above 82 C")

        if d["power_kw"] > 23:
            reasons.append("motor power draw elevated")

        if d["throughput"] < 55:
            reasons.append("throughput dropped")

        if d["defect_rate"] > 4:
            reasons.append("quality defect rate elevated")

        if d["status"] == "critical":
            reasons.append("machine entered critical status")

        # Clear incident tracking after recovery.
        if not reasons:
            self.active_incidents.pop(mid, None)
            return

        severity = (
            "critical"
            if d["temperature"] > 95
            or d["vibration"] > 5
            or d["status"] == "critical"
            else "high"
        )

        severity_rank = {"high": 1, "critical": 2}

        previous = self.active_incidents.get(mid)

        # Suppress duplicates, but allow severity escalation.
        if previous and severity_rank[severity] <= severity_rank[previous]:
            return

        self.active_incidents[mid] = severity

        prior = await self.recall_context(3)

        await self.trace(
            f"Detected {', '.join(reasons)} on {mid}; "
            f"severity={severity}. Compared with "
            f"{len(prior)} prior monitoring memories.",
            message.correlation_id,
        )

        await self.memory.save_incident(
            message.correlation_id,
            mid,
            severity,
            "detected",
            {"anomaly": reasons, "evidence": d},
        )

        payload = {
            "machine_id": mid,
            "machine_name": d["name"],
            "line": d["line"],
            "severity": severity,
            "anomaly_type": ", ".join(reasons),
            "score": min(1.0, 0.55 + len(reasons) * 0.12),
            "evidence": {
                k: float(d[k])
                for k in (
                    "temperature",
                    "vibration",
                    "power_kw",
                    "throughput",
                    "defect_rate",
                    "health_score",
                )
            },
        }

        await self.emit(
            "anomaly",
            AgentMessage(
                correlation_id=message.correlation_id,
                sender=self.name,
                message_type=MessageType.ANOMALY,
                payload=payload,
            ),
        )
