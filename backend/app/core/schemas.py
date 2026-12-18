from __future__ import annotations
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4
from pydantic import BaseModel, Field

class MessageType(str, Enum):
    TELEMETRY = "telemetry"
    ANOMALY = "anomaly_detected"
    PREDICTION = "prediction_report"
    DECISION = "decision_report"
    APPROVAL = "approval_request"
    APPROVAL_RESULT = "approval_result"
    EXECUTION = "execution_result"
    STATUS = "agent_status"
    WORKFLOW = "workflow_update"

class AgentMessage(BaseModel):
    message_id: str = Field(default_factory=lambda: str(uuid4()))
    correlation_id: str = Field(default_factory=lambda: str(uuid4()))
    sender: str
    receiver: str = "broadcast"
    message_type: MessageType
    payload: dict[str, Any]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MachineTelemetry(BaseModel):
    machine_id: str
    machine_name: str
    line: str
    temperature: float
    vibration: float
    rpm: float
    power_kw: float
    pressure_bar: float
    throughput: float
    defect_rate: float
    health_score: float
    status: str = "running"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AnomalyReport(BaseModel):
    machine_id: str
    severity: str
    anomaly_type: str
    score: float
    evidence: dict[str, float]
    explanation: str

class PredictionReport(BaseModel):
    machine_id: str
    failure_probability: float
    rul_hours: float
    recommendation: str
    retrieved_sources: list[dict[str, str]]
    rationale: str

class ActionRecommendation(BaseModel):
    action_id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    description: str
    confidence: float
    risk: str
    estimated_cost_usd: float
    downtime_minutes: int
    requires_approval: bool
    rationale: str

class Incident(BaseModel):
    incident_id: str = Field(default_factory=lambda: str(uuid4()))
    correlation_id: str
    machine_id: str
    machine_name: str
    severity: str
    anomaly_type: str
    status: str = "detected"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
