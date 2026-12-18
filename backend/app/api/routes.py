
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.core.runtime import runtime
from app.config import settings


router = APIRouter()


class FaultRequest(BaseModel):
    machine_id: str
    fault_type: str


class ApprovalRequest(BaseModel):
    note: str = ""


@router.get("/factory/state")
async def factory_state():
    return await runtime.snapshot()


@router.get("/machines")
async def machines():
    return runtime.simulator.state()["machines"]


@router.get("/agents")
async def agents():
    return (await runtime.snapshot())["agents"]


@router.get("/messages")
async def messages():
    return (await runtime.snapshot())["messages"]


@router.get("/incidents")
async def incidents():
    return await runtime.memory.list_incidents()


@router.get("/memory")
async def memory(agent: str | None = None):
    return await runtime.memory.recall(agent)


@router.get("/knowledge")
async def knowledge(q: str = ""):
    return (
        runtime.retriever.search(q, 10)
        if q
        else runtime.retriever.all_documents()
    )


@router.get("/analytics")
async def analytics():
    state = runtime.simulator.state()
    machines = state["machines"]

    average_health = (
        sum(m["health_score"] for m in machines) / len(machines)
        if machines
        else 0
    )

    return {
        "oee_estimate": round(average_health, 1),
        "average_health": round(average_health, 1),
        "critical_machines": sum(
            m["status"] == "critical" for m in machines
        ),
        "degraded_machines": sum(
            m["status"] == "degraded" for m in machines
        ),
        "machine_count": len(machines),
        "tick": state["tick"],
    }


@router.post("/faults/inject")
async def inject_fault(request: FaultRequest):
    try:
        return await runtime.inject(
            request.machine_id,
            request.fault_type,
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/faults/random")
async def random_fault():
    return runtime.faults.random_chaos()


@router.post("/factory/reset")
async def reset_factory():
    # Reset simulated factory state.
    runtime.faults.reset()

    # Clear orchestration locks, approvals and in-memory results.
    runtime.orchestrator.reset_state()

    # Clear transient dashboard and message state.
    runtime.bus.clear()
    runtime.workflow.clear()
    runtime.last_telemetry = []

    return {
        "status": "reset",
        "factory": runtime.simulator.state(),
    }


@router.post("/simulation/start")
async def start_simulation():
    if runtime.running:
        return {"status": "already_running"}

    runtime.running = True

    import asyncio

    runtime.task = asyncio.create_task(
        runtime._simulation_loop()
    )

    return {"status": "started"}


@router.post("/simulation/stop")
async def stop_simulation():
    runtime.running = False

    if runtime.task:
        runtime.task.cancel()

        try:
            await runtime.task
        except asyncio.CancelledError:
            pass

        runtime.task = None

    return {"status": "stopped"}


@router.post("/demo/start")
async def demo_start():
    return await runtime.run_demo()


@router.post("/approvals/{approval_id}/approve")
async def approve(
    approval_id: str,
    request: ApprovalRequest,
):
    try:
        return await runtime.orchestrator.approve(
            approval_id,
            True,
            request.note,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/approvals/{approval_id}/reject")
async def reject(
    approval_id: str,
    request: ApprovalRequest,
):
    try:
        return await runtime.orchestrator.approve(
            approval_id,
            False,
            request.note,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/digital-twin/export")
async def export_usd():
    path = await runtime.export_usd()

    return FileResponse(
        path,
        filename="factorymind.usda",
        media_type="model/vnd.usda",
    )
