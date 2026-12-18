import pytest
from app.core.message_bus import MessageBus
from app.core.schemas import AgentMessage, MessageType

@pytest.mark.asyncio
async def test_publish_delivers_message():
    bus=MessageBus(); received=[]
    async def handler(msg): received.append(msg)
    bus.subscribe("topic",handler)
    message=AgentMessage(sender="test",message_type=MessageType.STATUS,payload={"ok":True})
    await bus.publish("topic",message)
    assert received == [message]
    assert bus.history()[0].message_id == message.message_id
