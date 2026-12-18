# FactoryMind AI — Submission Summary

**Project:** FactoryMind AI — Agentic Smart Factory Intelligence & Digital Twin Orchestration  
**Challenge:** Building an Agentic AI Orchestration System using NVIDIA Infrastructure & Omniverse  
**Prototype mode:** Local-first, offline-capable demonstration

## Problem and solution

FactoryMind models a three-line manufacturing facility with twelve simulated assets. A typed asynchronous message bus connects four specialized agents: Monitoring detects abnormal sensor patterns; Predictive Intelligence estimates failure probability and remaining useful life while retrieving maintenance procedures; Decision-Making ranks corrective actions using safety-first YAML business rules and a configurable reasoning provider; Execution & Orchestration routes critical actions through human approval and then calls simulated factory-system adapters.

## Demonstrated capabilities

- Live simulated telemetry and seven fault-injection types.
- Four collaborating agents with correlation IDs and visible reasoning traces.
- SQLite-backed agent memory, incident records and human feedback.
- Local maintenance knowledge retrieval over ten realistic SOP documents.
- Offline deterministic reasoning, with an optional NVIDIA NIM-compatible model adapter.
- Human approval for critical actions and simulated CMMS/MES/robot-controller execution.
- Interactive React Three Fiber factory scene and OpenUSD stage export.
- FastAPI REST/WebSocket backend and Docker deployment option.

## NVIDIA ecosystem mapping

NIM is represented by an optional OpenAI-compatible model-serving adapter. Nemotron can be selected as the configured reasoning model when available in the NVIDIA API Catalog. NeMo Agent Toolkit is the planned agent lifecycle/orchestration/evaluation integration. NVIDIA embedding models have an optional NIM embedding adapter; local lexical retrieval is the offline fallback. OpenUSD authoring is implemented. Omniverse Kit script and Nucleus connection guidance are supplied, while actual Nucleus live synchronization and Isaac Sim physics are future integrations.

## Honest scope

The browser digital twin is a Three.js visualization, not Omniverse. CMMS, MES and robot-controller calls are simulated and do not operate physical equipment. The remaining-useful-life estimate is a transparent heuristic, not a certified prognostic model. Critical production safety must remain enforced by independent safety-rated systems.

## Run and evaluate

Follow `SETUP.md`, start the backend and frontend, inject bearing wear on CNC-01 or run Demo Mode, inspect the agent message log, review the approval queue, and export the USDA stage. Backend verification in the build sandbox: Python compilation passed; pytest passed 5 tests with 1 dependency-gated API test skipped. Frontend build was not verified because package installation could not complete in the network-restricted sandbox.
