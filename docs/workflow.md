# Workflow

Telemetry is published to the `telemetry` topic. Monitoring emits `anomaly`, predictive emits `prediction`, decision emits `decision`, and orchestration emits `approval`, `execution` and `workflow`. Correlation IDs tie all messages from one incident together. Critical actions remain pending until an operator approves or rejects them.
