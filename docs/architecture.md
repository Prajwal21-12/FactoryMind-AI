# Architecture

See the Mermaid architecture and sequence diagrams in the root README. The runtime is local-first: FastAPI owns the simulator, bus, agents and SQLite store; React receives state and agent messages over REST and WebSockets. Agent boundaries are explicit so a later adapter can wrap them with NeMo Agent Toolkit.
