# FactoryMind AI demo video (2–3 minutes)

## 0:00–0:20 — Introduction
**On screen:** Digital Twin dashboard, three production lines and system status.
**Narration:** “FactoryMind AI is an agentic smart-factory orchestration prototype. It connects simulated factory telemetry to four collaborating agents, maintenance knowledge and a human approval workflow.”

## 0:20–0:40 — Inject fault
**On screen:** Select CNC-01, choose bearing wear and click Inject fault, or click Demo Mode.
**Narration:** “I will introduce bearing wear on CNC-01. The simulator gradually increases vibration and temperature to represent a developing mechanical fault.”

## 0:40–1:05 — Monitoring
**On screen:** Machine changes state; open Agent Orchestration.
**Narration:** “The Monitoring Agent evaluates streaming telemetry and emits a typed anomaly event with evidence and a correlation ID.”

## 1:05–1:25 — Prediction and RAG
**On screen:** Agent messages and Knowledge & Memory.
**Narration:** “The Predictive Intelligence Agent estimates failure probability and remaining useful life using a transparent trend heuristic. It retrieves relevant maintenance SOPs from the local knowledge base.”

## 1:25–1:45 — Decision
**On screen:** Decision trace and recommended action.
**Narration:** “The Decision Agent applies YAML business rules, considers risk and downtime, and uses the configured reasoning provider. The offline provider makes this demonstration independent of network access.”

## 1:45–2:10 — Human approval
**On screen:** Approval queue; approve or reject.
**Narration:** “Critical actions require a human decision. The operator can approve or reject the recommendation. The decision is recorded in persistent agent memory.”

## 2:10–2:35 — Execution and digital twin
**On screen:** Execution result, Export USD, architecture page.
**Narration:** “After approval, mock CMMS, MES and robot-controller adapters acknowledge the workflow. The factory state can be exported as OpenUSD for inspection in Omniverse. These external system calls are simulated; the prototype does not control physical machinery.”
