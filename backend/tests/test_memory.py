import pytest
from app.core.memory import MemoryStore

@pytest.mark.asyncio
async def test_memory_round_trip(tmp_path):
    store=MemoryStore(str(tmp_path/"memory.db"))
    await store.initialize()
    await store.remember("monitoring","vibration high","reasoning")
    rows=await store.recall("monitoring")
    assert rows[0]["content"]=="vibration high"
