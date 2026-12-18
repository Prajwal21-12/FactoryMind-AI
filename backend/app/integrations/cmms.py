from uuid import uuid4
from datetime import datetime, timezone

class MockCMMS:
    async def create_work_order(self,machine_id:str,description:str)->dict:
        return {"work_order_id":"WO-"+uuid4().hex[:8].upper(),"machine_id":machine_id,
                "description":description,"status":"open","created_at":datetime.now(timezone.utc).isoformat(),
                "system":"SIMULATED CMMS"}
