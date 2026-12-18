
from datetime import datetime

from app.agents.base import BaseAgent
from app.core.schemas import AgentMessage, MessageType
from app.integrations.cmms import MockCMMS
from app.integrations.mes import MockMES
from app.integrations.robot_controller import MockRobotController


class OrchestrationAgent(BaseAgent):
    def __init__(self, *args, **kwargs):
        super().__init__("orchestration", *args, **kwargs)

        self.cmms = MockCMMS()
        self.mes = MockMES()
        self.robot = MockRobotController()

        self.pending = {}
        self.results = []

        # One active workflow per machine until factory reset.
        self.active_machines = {}

        self.bus.subscribe("decision", self.handle_decision)

    async def start(self):
        self.status = "idle"

    def reset_state(self):
        """Clear workflow locks and pending approvals after factory reset."""
        self.pending.clear()
        self.active_machines.clear()
        self.results.clear()

    async def handle_decision(self, message: AgentMessage):
        d = message.payload
        machine_id = d["machine_id"]
        severity = d["severity"]

        existing = self.active_machines.get(machine_id)

        # An executed or executing workflow blocks further work orders.
        if existing and existing["status"] in {"executing", "executed"}:
            await self.trace(
                f"Duplicate workflow suppressed for {machine_id}; "
                "an active maintenance workflow already exists.",
                message.correlation_id,
            )
            return

        action = d["selected_action"]

        # High and critical anomalies always require human approval.
        requires_approval = bool(
            action["requires_approval"]
            or severity in {"high", "critical"}
            or action["estimated_cost_usd"] >= 1000
        )

        # Update an existing pending approval instead of creating another.
        if existing and existing["status"] == "pending_approval":
            approval_id = existing["approval_id"]
            record = self.pending.get(approval_id)

            if record:
                severity_rank = {"low": 0, "medium": 1, "high": 2, "critical": 3}

                if severity_rank.get(severity, 0) > severity_rank.get(
                    record["severity"], 0
                ):
                    record["severity"] = severity
                    record["failure_probability"] = d["failure_probability"]
                    record["rul_hours"] = d["rul_hours"]
                    record["action"] = action
                    record["recommendations"] = d["recommendations"]
                    record["retrieved_sources"] = d["retrieved_sources"]
                    record["documents"] = d["documents"]

                    await self.emit(
                        "approval",
                        AgentMessage(
                            correlation_id=record["correlation_id"],
                            sender=self.name,
                            message_type=MessageType.APPROVAL,
                            payload=record,
                        ),
                    )

                await self.trace(
                    f"Existing approval retained for {machine_id}; "
                    "duplicate approval was not created.",
                    message.correlation_id,
                )
                return

        approval_id = message.correlation_id

        record = {
            "approval_id": approval_id,
            "correlation_id": message.correlation_id,
            "machine_id": machine_id,
            "machine_name": d["machine_name"],
            "severity": severity,
            "action": action,
            "recommendations": d["recommendations"],
            "failure_probability": d["failure_probability"],
            "rul_hours": d["rul_hours"],
            "retrieved_sources": d["retrieved_sources"],
            "documents": d["documents"],
            "status": "pending_approval" if requires_approval else "approved",
            "created_at": message.timestamp.isoformat(),
        }

        self.active_machines[machine_id] = {
            "approval_id": approval_id,
            "status": "pending_approval" if requires_approval else "approved",
        }

        prior = await self.recall_context(5)

        await self.trace(
            f"Workflow staged for {machine_id}; "
            f"{'human approval required' if requires_approval else 'auto-approved by policy'}. "
            f"Consulted {len(prior)} orchestration memories.",
            message.correlation_id,
        )

        if requires_approval:
            self.pending[approval_id] = record

            await self.emit(
                "approval",
                AgentMessage(
                    correlation_id=message.correlation_id,
                    sender=self.name,
                    message_type=MessageType.APPROVAL,
                    payload=record,
                ),
            )
        else:
            await self.execute(record)

    async def approve(self, approval_id: str, approved: bool, note: str = ""):
        if approval_id not in self.pending:
            raise KeyError("Approval request not found")

        record = self.pending.pop(approval_id)
        machine_id = record["machine_id"]

        record["status"] = "approved" if approved else "rejected"

        await self.memory.remember(
            self.name,
            f"Human {'approved' if approved else 'rejected'}: "
            f"{record['action']['title']}. {note}",
            "human_feedback",
            {"approval_id": approval_id},
        )

        if approved:
            await self.execute(record)
        else:
            self.active_machines.pop(machine_id, None)
            self.results.append(record)

            await self.emit(
                "workflow",
                AgentMessage(
                    correlation_id=record["correlation_id"],
                    sender=self.name,
                    message_type=MessageType.WORKFLOW,
                    payload={
                        "step": "rejected",
                        "status": "rejected",
                        "machine_id": machine_id,
                        "note": note,
                    },
                ),
            )

        return record

    async def execute(self, record):
        machine_id = record["machine_id"]
        active = self.active_machines.get(machine_id)

        # Final idempotency guard before creating a work order.
        if active and active["status"] in {"executing", "executed"}:
            return record

        self.active_machines[machine_id] = {
            "approval_id": record["approval_id"],
            "status": "executing",
        }

        try:
            work_order = await self.cmms.create_work_order(
                machine_id,
                record["action"]["title"],
            )

            await self.mes.hold_or_derate(machine_id)

            robot_result = await self.robot.safe_maintenance_state(machine_id)

            result = {
                "machine_id": machine_id,
                "status": "executed",
                "work_order": work_order,
                "mes": "production hold/derate command accepted",
                "robot_controller": robot_result,
                "action": record["action"],
                "completed_at": datetime.now().isoformat(),
            }

            record["status"] = "executed"
            record["execution"] = result

            self.results.append(record)

            self.active_machines[machine_id]["status"] = "executed"

            await self.memory.remember(
                self.name,
                f"Executed {record['action']['title']} for {machine_id}; "
                f"work order {work_order['work_order_id']}.",
                "outcome",
            )

            await self.emit(
                "execution",
                AgentMessage(
                    correlation_id=record["correlation_id"],
                    sender=self.name,
                    message_type=MessageType.EXECUTION,
                    payload=result,
                ),
            )

            await self.emit(
                "workflow",
                AgentMessage(
                    correlation_id=record["correlation_id"],
                    sender=self.name,
                    message_type=MessageType.WORKFLOW,
                    payload={
                        "step": "execute",
                        "status": "completed",
                        "machine_id": machine_id,
                        "work_order": work_order,
                    },
                ),
            )

            return record

        except Exception:
            # Allow a retry if execution failed before completion.
            self.active_machines.pop(machine_id, None)
            raise
