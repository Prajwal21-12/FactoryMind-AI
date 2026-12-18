class MockRobotController:
    async def safe_maintenance_state(self,machine_id:str)->dict:
        return {"machine_id":machine_id,"state":"SAFE_MAINTENANCE_MODE","acknowledged":True,
                "system":"SIMULATED ROBOT CONTROLLER"}
