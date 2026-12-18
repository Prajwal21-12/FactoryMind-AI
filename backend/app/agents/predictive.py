from app.agents.base import BaseAgent
from app.core.schemas import AgentMessage, MessageType

class PredictiveAgent(BaseAgent):
    def __init__(self,*args,retriever,**kwargs):
        super().__init__("predictive",*args,**kwargs); self.retriever=retriever
        self.bus.subscribe("anomaly",self.handle)
    async def start(self): self.status="idle"
    async def handle(self,message:AgentMessage):
        d=message.payload; ev=d["evidence"]
        probability=min(.99,max(.12,(100-ev["health_score"])/100 + max(0,ev["vibration"]-1.2)*.28 + max(0,ev["temperature"]-55)*.008))
        rul=max(.5, round((1-probability)*120,1))
        docs=self.retriever.search(d["anomaly_type"]+" "+d["machine_name"]+" maintenance",4)
        sources=[{"id":x["id"],"title":x["title"]} for x in docs]
        recommendation="Inspect bearings and lubrication" if "vibration" in d["anomaly_type"] else "Inspect machine and verify operating envelope"
        prior = await self.recall_context(5)
        await self.trace(f"Estimated failure probability {probability:.0%}, remaining useful life ~{rul}h; retrieved {len(docs)} SOPs and consulted {len(prior)} prior predictive memories.",message.correlation_id)
        payload={"machine_id":d["machine_id"],"failure_probability":round(probability,3),"rul_hours":rul,
                 "recommendation":recommendation,"retrieved_sources":sources,"rationale":"Trend-based heuristic using health, vibration and temperature; not a certified prognostic model.","anomaly":d,"documents":docs}
        await self.emit("prediction",AgentMessage(correlation_id=message.correlation_id,sender=self.name,
            message_type=MessageType.PREDICTION,payload=payload))
