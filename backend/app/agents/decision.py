from pathlib import Path
import yaml
from app.agents.base import BaseAgent
from app.core.schemas import AgentMessage, MessageType
from app.llm.factory import get_llm_provider

class DecisionAgent(BaseAgent):
    def __init__(self,*args,rules_path="rules/business_rules.yaml",**kwargs):
        super().__init__("decision",*args,**kwargs)
        self.rules=yaml.safe_load(Path(rules_path).read_text(encoding="utf-8"))
        self.llm=get_llm_provider()
        self.bus.subscribe("prediction",self.handle)
    async def start(self): self.status="idle"
    async def handle(self,message:AgentMessage):
        d=message.payload; a=d["anomaly"]; probability=d["failure_probability"]
        critical=a["severity"]=="critical" or probability>=self.rules["approval"]["critical_probability"]
        action="Controlled maintenance inspection and bearing/lubrication verification" if "vibration" in a["anomaly_type"] else "Reduce load and perform controlled equipment inspection"
        prior = await self.recall_context(5)
        llm_text=await self.llm.generate("You are a conservative industrial maintenance decision assistant.",
            f"Machine {a['machine_name']}, anomaly {a['anomaly_type']}, probability {probability:.2f}.")
        alternatives=[
          {"title":action,"confidence":.91,"risk":"medium","estimated_cost_usd":850,"downtime_minutes":45,"requires_approval":critical,"rationale":llm_text},
          {"title":"Derate machine and increase monitoring","confidence":.72,"risk":"medium","estimated_cost_usd":120,"downtime_minutes":10,"requires_approval":False,"rationale":"Temporary containment only; does not repair the underlying fault."},
          {"title":"Stop affected machine and escalate to maintenance lead","confidence":.86,"risk":"low","estimated_cost_usd":450,"downtime_minutes":90,"requires_approval":True,"rationale":"Conservative isolation option for unresolved or worsening conditions."}
        ]
        for item in alternatives:
            item["description"]=item["rationale"]
        await self.trace(f"Applied safety-first business rules and consulted {len(prior)} prior decision memories. Ranked {len(alternatives)} actions; critical approval={critical}.",message.correlation_id)
        payload={"machine_id":a["machine_id"],"machine_name":a["machine_name"],"severity":a["severity"],
                 "failure_probability":probability,"rul_hours":d["rul_hours"],"recommendations":alternatives,
                 "selected_action":alternatives[0],"retrieved_sources":d["retrieved_sources"],"documents":d["documents"],
                 "anomaly":a,"rationale":llm_text}
        await self.emit("decision",AgentMessage(correlation_id=message.correlation_id,sender=self.name,
            message_type=MessageType.DECISION,payload=payload))
