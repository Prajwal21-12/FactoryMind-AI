import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.runtime import runtime

router=APIRouter()

@router.websocket("/ws/factory")
@router.websocket("/ws/agents")
@router.websocket("/ws/workflow")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    queue=asyncio.Queue(maxsize=250)
    runtime.clients.add(queue)
    try:
        await websocket.send_json({"kind":"snapshot","data":await runtime.snapshot()})
        while True:
            item=await queue.get()
            await websocket.send_json(item)
    except WebSocketDisconnect:
        pass
    finally:
        runtime.clients.discard(queue)
