# FactoryMind AI

**Agentic Smart Factory Intelligence & Digital Twin Orchestration Platform**

FactoryMind AI is a local-first industrial intelligence prototype that demonstrates how multiple specialized AI agents can collaborate to monitor simulated factory operations, predict equipment failures, recommend corrective actions and coordinate maintenance workflows with human approval.

The system combines a Python/FastAPI backend, a deterministic factory simulator, four collaborating agents, local maintenance knowledge retrieval, persistent agent memory, a React dashboard and a browser-based 3D digital twin.

It is designed as a conceptual and functional prototype for an intelligent smart factory using NVIDIA AI infrastructure and Omniverse integration concepts.


## Live Deployment

FactoryMind AI is deployed and publicly accessible:

- **Live frontend:** https://factory-mind-ai-ten.vercel.app/
- **Backend API:** https://factorymind-ai-1.onrender.com
- **Interactive API documentation:** https://factorymind-ai-1.onrender.com/docs
- **Backend health check:** https://factorymind-ai-1.onrender.com/api/health

The React/Vite frontend is hosted on Vercel and the FastAPI backend is hosted on Render. The frontend uses the `VITE_API_URL` environment variable to connect to the backend.

> **Demo note:** The deployed application uses simulated factory equipment and mock industrial integrations. The current LLM mode is offline unless an optional supported model provider is configured. The browser-based digital twin is not a live NVIDIA Omniverse connection.


---

## 1. Project Objective

The objective of FactoryMind AI is to demonstrate an Agentic AI orchestration system for industrial environments.

The platform demonstrates how intelligent agents can:

- Monitor simulated industrial equipment.
- Detect abnormal operating conditions.
- Predict possible equipment failures.
- Retrieve relevant maintenance procedures.
- Evaluate and rank corrective actions.
- Request human approval for high-risk decisions.
- Coordinate simulated maintenance workflows.
- Maintain historical context and agent memory.
- Represent factory operations in a digital twin.

## 2. Key Features

| Feature | Implementation status | Description |
|---|---|---|
| Four specialized AI agents | Implemented | Monitoring, Predictive, Decision and Orchestration |
| Agent communication | Implemented | Asynchronous typed message bus |
| Factory simulation | Implemented | 12 simulated machines across 3 production lines |
| Fault injection | Implemented | Bearing wear, overheating, motor overload, conveyor jam, sensor drift, quality spike and cascading failure |
| Predictive maintenance | Implemented | Failure probability and remaining useful life estimates |
| Maintenance knowledge retrieval | Implemented | Local retrieval across 10 maintenance SOPs |
| Persistent agent memory | Implemented | SQLite-based memory and incident records |
| Human approval workflow | Implemented | Approval and rejection of high- and critical-severity actions |
| Duplicate workflow prevention | Implemented | Per-machine active workflow lock |
| Mock industrial integrations | Simulated | CMMS, MES and robot controller |
| Live dashboard | Implemented | React frontend with real-time WebSocket updates |
| Browser digital twin | Implemented | React Three Fiber factory visualization |
| OpenUSD export | Implemented | USDA scene export |
| NVIDIA NIM adapter | Implemented adapter | Requires a valid NVIDIA API key and available model identifier |
| NVIDIA NeMo integration | Planned | Future agent development and evaluation integration |
| NVIDIA Omniverse live synchronization | Planned | Future live digital twin synchronization |
| NVIDIA Isaac Sim | Planned | Optional future robotics simulation |

## 3. System Architecture

FactoryMind AI follows a modular multi-agent architecture.

```mermaid
flowchart TD
    SIM[Factory Simulator]
    BUS[Async Message Bus]
    MON[Monitoring Agent]
    PRED[Predictive Intelligence Agent]
    DEC[Decision-Making Agent]
    ORCH[Execution and Orchestration Agent]
    GATE{Human Approval Required?}
    HUMAN[Operator Approval Queue]
    CMMS[Mock CMMS]
    MES[Mock MES]
    ROBOT[Mock Robot Controller]
    MEM[(SQLite Agent Memory)]
    RAG[Maintenance Knowledge Base]
    USD[OpenUSD Export]
    API[FastAPI Backend]
    WS[WebSocket]
    UI[React Dashboard]
    TWIN[3D Digital Twin]

    SIM --> BUS
    BUS --> MON
    MON --> PRED
    RAG --> PRED
    PRED --> DEC
    DEC --> ORCH
    ORCH --> GATE
    GATE -->|Yes| HUMAN
    GATE -->|No| CMMS
    HUMAN -->|Approve| CMMS
    HUMAN -->|Reject| MEM
    CMMS --> MES
    MES --> ROBOT
    ROBOT --> MEM
    ORCH --> MEM
    BUS --> API
    API --> WS
    WS --> UI
    UI --> TWIN
    SIM --> USD
```

### Architecture Components

**Factory Simulator**

Generates simulated machine telemetry, equipment conditions and operational abnormalities.

**Agent Communication Layer**

An asynchronous in-process publish/subscribe message bus routes typed agent messages with correlation IDs.

**Agent Intelligence Layer**

Four specialized agents process machine data, predictive information, business rules and maintenance workflows.

**Knowledge and Memory Layer**

A local maintenance knowledge base provides relevant SOPs. SQLite stores persistent agent memories, incidents, approvals and execution outcomes.

**Orchestration Layer**

Coordinates workflows and requires human approval for high- and critical-severity maintenance decisions.

**Digital Twin Layer**

The React Three Fiber visualization represents the simulated factory. OpenUSD provides an export format for future Omniverse interoperability.

## 4. Specialized AI Agents

### Agent 1: Monitoring Agent

Responsibilities:

- Monitors simulated factory telemetry.
- Analyses temperature, vibration, RPM, power and other sensor readings.
- Detects abnormal operating conditions.
- Assigns anomaly severity.
- Suppresses repeated anomaly events where appropriate.

Example output:

`Detected bearing vibration elevated on CNC-01; severity=critical.`

### Agent 2: Predictive Intelligence Agent

Responsibilities:

- Analyses machine performance and operating conditions.
- Estimates failure probability.
- Estimates remaining useful life (RUL).
- Retrieves relevant maintenance procedures.
- Uses historical agent memory for context.

Example output:

`Estimated failure probability 99%, remaining useful life approximately 1.2 hours.`

These estimates are prototype outputs and are not validated industrial predictions.

### Agent 3: Decision-Making Agent

Responsibilities:

- Evaluates predictive reports.
- Applies predefined YAML business rules.
- Considers failure probability and anomaly severity.
- Generates and ranks corrective actions.
- Uses the configured LLM provider for reasoning support.

Example corrective actions:

1. Controlled maintenance inspection and bearing/lubrication verification.
2. Derate the machine and increase monitoring.
3. Stop the affected machine and escalate to the maintenance lead.

### Agent 4: Execution and Orchestration Agent

Responsibilities:

- Coordinates maintenance workflows.
- Maintains approval requests.
- Supports operator approval and rejection.
- Prevents duplicate active workflows for the same machine.
- Sends simulated commands to connected systems.
- Records workflow outcomes in persistent memory.

High- and critical-severity incidents require human approval in the current prototype.

The machine-level workflow lock remains active after successful execution until the factory is reset. Reset clears transient orchestration state but does not erase historical persistent memory.

## 5. Agent Workflow

```mermaid
sequenceDiagram
    participant S as Factory Simulator
    participant M as Monitoring Agent
    participant P as Predictive Agent
    participant R as Maintenance RAG
    participant D as Decision Agent
    participant O as Orchestration Agent
    participant H as Human Operator
    participant X as Mock Industrial Systems
    participant DB as SQLite Memory

    S->>M: Machine telemetry
    M->>P: Anomaly detected
    P->>P: Analyse machine condition
    P->>R: Retrieve maintenance procedures
    R-->>P: Relevant SOP documents
    P->>D: Prediction report and RUL
    D->>D: Apply business rules
    D->>O: Ranked corrective actions
    O->>O: Check active workflow and approval policy

    alt High or critical severity
        O->>H: Human approval request
        H->>O: Approve or reject
    else Lower-risk action
        O->>O: Apply configured policy
    end

    opt Approved workflow
        O->>X: Simulated maintenance commands
        X-->>O: Simulated acknowledgements
    end

    O->>DB: Store approval and execution outcome
```

## 6. NVIDIA Technology Mapping

The project is designed around NVIDIA's AI and digital twin ecosystem. The following table distinguishes implemented capabilities from planned integrations.

| NVIDIA technology | Proposed role | FactoryMind status |
|---|---|---|
| NVIDIA NIM | Deploy and serve AI models through model-serving APIs | Optional adapter implemented |
| NVIDIA NeMo | Agent development, orchestration and evaluation | Planned |
| NVIDIA Nemotron | Reasoning and industrial decision support | Configurable model direction; actual model availability must be verified |
| NVIDIA Embedding Models | Semantic knowledge retrieval and RAG | Planned; local lexical retrieval implemented |
| NVIDIA Omniverse | Collaborative industrial digital twin environment | Integration target |
| OpenUSD | Interoperable 3D scene representation | USDA export implemented |
| NVIDIA Isaac Sim | Physics-based robotics and sensor simulation | Optional future integration |

### NVIDIA NIM

NVIDIA NIM can provide model-serving infrastructure for the reasoning and decision-support components.

FactoryMind includes an optional NVIDIA NIM provider adapter. It requires valid credentials and a model identifier supported by the account.

### NVIDIA NeMo

NeMo can support future development, evaluation and optimization of the specialized agent workflows.

### NVIDIA Nemotron

Nemotron models are a potential reasoning layer for industrial decision support. A supported model must be selected from the NVIDIA API Catalog.

### NVIDIA Embedding Models

NVIDIA embedding models could improve semantic search over maintenance documents. The current prototype uses lightweight local lexical retrieval.

### NVIDIA Omniverse

Omniverse is the intended environment for future collaborative digital twin visualization and synchronization.

### OpenUSD

FactoryMind exports a USDA scene representation of the simulated factory. This creates a foundation for interoperability with USD-compatible tools.

### NVIDIA Isaac Sim

Isaac Sim could extend the prototype with physics-based robotics simulation, sensor simulation and robot-cell testing. It is not implemented in the current prototype.

Useful resources:

- NVIDIA Developer: https://developer.nvidia.com/
- NVIDIA API Catalog: https://build.nvidia.com/
- NVIDIA API Documentation: https://docs.api.nvidia.com/
- OpenUSD: https://openusd.org/

## 7. Digital Twin

FactoryMind includes a browser-based 3D digital twin built using React Three Fiber.

The visualization represents:

- Simulated production machines.
- Three production lines.
- Machine health and operating conditions.
- Equipment status and alerts.
- Machine selection and inspection.
- Simulated fault conditions.

The project also supports OpenUSD scene export.

**Important distinction:** The current browser-based digital twin is not an NVIDIA Omniverse application. Live Omniverse synchronization requires additional Kit, Nucleus and integration components.

## 8. Maintenance Knowledge Base and RAG

The local maintenance knowledge base contains ten industrial SOP documents:

1. CNC Spindle Bearing Maintenance
2. Machine Thermal Management SOP
3. Electric Motor Overload Response
4. Conveyor Jam Recovery
5. Industrial Robot Cell Safety
6. Vision Quality Inspection Troubleshooting
7. Preventive Maintenance Planning
8. Lockout and Tagout Standard
9. Critical Spare Parts Guidance
10. Post-Repair Verification Checklist

The Predictive Intelligence Agent retrieves relevant procedures to support maintenance recommendations.

The current implementation uses local lexical retrieval rather than a production vector database.

## 9. Persistent Agent Memory

FactoryMind uses SQLite-based persistent memory to retain operational context.

The memory system stores:

- Agent reasoning traces.
- Fault injection events.
- Predictive reports.
- Human approval and rejection feedback.
- Workflow execution outcomes.
- Historical incident information.

This allows agents to consult previous operational context during subsequent decisions.

## 10. Human-in-the-Loop Safety

FactoryMind incorporates an operator approval queue.

High- and critical-severity maintenance decisions require human approval before execution.

The operator can:

- Review the affected machine.
- Review anomaly severity.
- Inspect failure probability and RUL estimates.
- Review the recommended corrective action.
- Approve the workflow.
- Reject the workflow.

Duplicate active workflows for the same machine are suppressed. Successful execution keeps the machine locked against additional work orders until a reset.

**Safety limitation:** All CMMS, MES and robot-controller integrations are simulated. The prototype does not control physical equipment. Real industrial deployments require independent safety-rated controls, validated procedures and authorized operator supervision.

## 11. Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11 |
| API | FastAPI |
| Agent communication | Asynchronous publish/subscribe message bus |
| Data validation | Pydantic |
| Agent memory | SQLite |
| Knowledge retrieval | Local lexical retrieval |
| AI provider | Offline provider and optional NVIDIA NIM adapter |
| Frontend | React, TypeScript and Vite |
| 3D visualization | Three.js and React Three Fiber |
| Real-time communication | WebSockets |
| Scene representation | OpenUSD / USDA |
| Configuration | YAML |
| Development environment | VS Code |

## 12. Requirements

- Python 3.11
- Node.js 20 or later
- npm
- Windows 10/11, Linux or macOS
- Git

Optional:

- NVIDIA API key for the NIM provider.
- `usd-core` for USD authoring.
- NVIDIA Omniverse Kit and Nucleus for future live synchronization.
- NVIDIA Isaac Sim for optional robotics simulation.

The browser-based digital twin does not require an NVIDIA GPU.

## 13. Installation and Quick Start

See `SETUP.md` for detailed setup instructions.

### Backend

Open a terminal in the backend directory.

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the backend:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### Frontend

Open another terminal in the frontend directory:

```powershell
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

## 14. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health |
| GET | `/api/factory/state` | Factory snapshot |
| GET | `/api/machines` | Machine information |
| GET | `/api/agents` | Agent status |
| GET | `/api/messages` | Message history |
| GET | `/api/incidents` | Incident history |
| GET | `/api/memory` | Persistent agent memory |
| GET | `/api/knowledge` | Maintenance knowledge base |
| GET | `/api/analytics` | Factory analytics |
| POST | `/api/faults/inject` | Inject a machine fault |
| POST | `/api/faults/random` | Random fault injection |
| POST | `/api/factory/reset` | Reset simulated factory and transient workflow state |
| POST | `/api/simulation/start` | Start simulation |
| POST | `/api/simulation/stop` | Stop simulation |
| POST | `/api/demo/start` | Run demonstration scenario |
| POST | `/api/approvals/{approval_id}/approve` | Approve maintenance action |
| POST | `/api/approvals/{approval_id}/reject` | Reject maintenance action |
| GET | `/api/digital-twin/export` | Export OpenUSD scene |

WebSocket endpoints:

- `/ws/factory`
- `/ws/agents`
- `/ws/workflow`

## 15. Demonstration Scenario

A recommended demonstration uses a bearing-wear fault on CNC-01.

1. Start the backend and frontend.
2. Open the Digital Twin dashboard.
3. Reset the factory simulation.
4. Select CNC-01.
5. Inject the `bearing_wear` fault.
6. Observe the Monitoring Agent identify abnormal vibration.
7. Observe the Predictive Agent estimate failure probability and remaining useful life.
8. Observe the Decision Agent rank corrective actions.
9. Open the operator approval queue.
10. Approve the critical maintenance recommendation.
11. Observe the simulated execution confirmation.
12. Open Knowledge & Memory and inspect the stored work-order outcome.
13. Export the OpenUSD scene.

This scenario demonstrates the complete monitoring-to-decision-to-human-approval workflow.

## 16. Testing

From the backend directory, with the virtual environment activated:

```powershell
python -m compileall app
pytest -q
```

The test suite should be used to verify the message bus, simulator, retrieval and memory components.

Additional validation recommended before production use:

- API endpoint testing.
- Approval and rejection testing.
- Duplicate workflow and execution testing.
- Simulation reset testing.
- WebSocket reconnect testing.
- Long-running simulation testing.
- USD export validation in a compatible viewer.

Do not treat a test as passed unless it has actually been executed and verified.

## 17. Analytics and Evaluation

The dashboard reports simulated machine health, equipment status and simulation ticks.

The displayed OEE estimate is a proxy calculated from mean simulated machine health. It is not a standards-compliant Overall Equipment Effectiveness measurement.

The predictive failure probability and remaining useful life values are prototype estimates, not validated industrial predictions.

A production evaluation should measure:

- Anomaly detection precision and recall.
- False-positive and false-negative rates.
- Time to detect.
- Time to decision.
- Approval response time.
- Work-order duplication rate.
- Mean Time Between Failures (MTBF).
- Mean Time To Repair (MTTR).
- Production downtime avoided.

No measured production-performance benchmarks are claimed by this prototype.

## 18. Repository Structure

```text
factorymind-ai/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── core/
│   │   ├── digital_twin/
│   │   ├── integrations/
│   │   ├── llm/
│   │   ├── rag/
│   │   └── simulator/
│   ├── knowledge_base/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── omniverse/
│
├── docs/
│
├── SETUP.md
├── README.md
└── LICENSE
```

## 19. Limitations and Future Enhancements

Current limitations:

- Factory telemetry is simulated.
- Industrial system integrations are mock implementations.
- The predictive model uses prototype heuristics.
- Knowledge retrieval uses local lexical matching.
- The browser digital twin is not a live Omniverse scene.
- NVIDIA NeMo and Isaac Sim integrations are not implemented.
- The message bus operates within a single backend process.
- The workflow lock is in-memory and resets with factory reset or backend restart.
- Historical memory persists separately in SQLite.

Future enhancements:

1. Integrate validated machine-learning predictive-maintenance models.
2. Add NVIDIA embedding models for semantic retrieval.
3. Integrate NVIDIA NeMo for agent development and evaluation.
4. Deploy supported Nemotron models through NVIDIA NIM.
5. Add live OpenUSD synchronization with NVIDIA Omniverse.
6. Integrate NVIDIA Isaac Sim for robotics simulation.
7. Introduce a durable message broker for distributed agent communication.
8. Add role-based access control and audit logging.
9. Implement persistent workflow idempotency and recovery.
10. Integrate validated industrial data sources and safety systems.

## 20. Conclusion

FactoryMind AI demonstrates a modular Agentic AI architecture for smart-factory operations.

By combining specialized agents, simulated industrial telemetry, predictive maintenance reasoning, knowledge retrieval, persistent memory, human approval and digital twin visualization, the project illustrates how intelligent agents can collaborate to support industrial decision-making.

The prototype provides a foundation for future integration with NVIDIA AI infrastructure, Omniverse and industrial automation systems.

---

## License

MIT License. See `LICENSE` for details.
