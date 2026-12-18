class MockMES:
    async def hold_or_derate(self,machine_id:str)->dict:
        return {"machine_id":machine_id,"command":"DERATE_OR_HOLD","accepted":True,"system":"SIMULATED MES"}
