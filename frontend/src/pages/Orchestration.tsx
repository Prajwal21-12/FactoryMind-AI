
import { Panel } from "../components/Panel";
import type { Agent, Message } from "../types";

const names = ["monitoring", "predictive", "decision", "orchestration"];

export function Orchestration({
  agents,
  messages,
}: {
  agents: Agent[];
  messages: Message[];
}) {
  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Panel title="AGENT NETWORK">
        <div className="grid gap-3 sm:grid-cols-2">
          {names.map((name) => {
            const agent = agents.find((item) => item.name === name);
            const traces = agent?.reasoning_trace ?? [];
            const latestReasoning =
              traces.length > 0
                ? traces[traces.length - 1]
                : "Waiting for telemetry events.";

            return (
              <div
                key={name}
                className="rounded-lg border border-industrial-border bg-industrial-elevated p-4"
              >
                <div className="flex items-center justify-between">
                  <b className="capitalize">{name} Agent</b>
                  <span className="text-[10px] text-industrial-green">
                    {agent?.status || "IDLE"}
                  </span>
                </div>

                <div className="mt-3 h-1 rounded bg-industrial-border">
                  <div className="h-1 w-full rounded bg-industrial-green" />
                </div>

                <p className="mt-3 text-xs text-industrial-muted">
                  {latestReasoning}
                </p>
              </div>
            );
          })}
        </div>

        <p className="mt-4 text-[10px] text-industrial-muted">
          Messages are routed over the in-process asynchronous pub/sub bus.
        </p>
      </Panel>

      <Panel title="LIVE MESSAGE LOG">
        <div className="max-h-[560px] space-y-2 overflow-auto">
          {messages.length ? (
            messages.map((message) => (
              <div
                key={message.message_id}
                className="rounded-md border border-industrial-border p-3"
              >
                <div className="flex justify-between text-xs">
                  <b>{message.sender}</b>
                  <span className="text-industrial-green">
                    {message.message_type}
                  </span>
                </div>

                <p className="mt-1 break-all font-mono text-[10px] text-industrial-muted">
                  corr: {message.correlation_id}
                </p>

                <p className="mt-2 text-xs text-slate-300">
                  {JSON.stringify(message.payload).slice(0, 260)}
                </p>
              </div>
            ))
          ) : (
            <p className="text-sm text-industrial-muted">
              No agent messages yet. Inject a fault to start collaboration.
            </p>
          )}
        </div>
      </Panel>
    </div>
  );
}
