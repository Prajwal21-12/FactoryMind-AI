
import { useState } from "react";
import { FactoryScene } from "../scenes/FactoryScene";
import { Panel, Stat } from "../components/Panel";
import type { Machine } from "../types";

export function DigitalTwin({
  machines,
  onFault,
}: {
  machines: Machine[];
  onFault: (id: string, fault: string) => void;
}) {
  const [selected, setSelected] = useState<Machine | null>(null);
  const [low, setLow] = useState(false);
  const [fault, setFault] = useState("bearing_wear");

  const active = machines.filter((m) => m.status !== "running").length;

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">
        <Stat label="Connected machines" value={machines.length} />
        <Stat label="Production lines" value="03" />
        <Stat
          label="Active alerts"
          value={active}
          tone={active ? "text-red-400" : "text-industrial-green"}
        />
        <Stat
          label="Factory health"
          value={
            machines.length
              ? Math.round(
                  machines.reduce((a, m) => a + m.health_score, 0) /
                    machines.length
                )
              : "—"
          }
          unit="%"
        />
      </div>

      <Panel
        title="LIVE FACTORY DIGITAL TWIN"
        action={
          <button
            onClick={() => setLow(!low)}
            className="rounded-md border border-industrial-border px-3 py-1 text-xs"
          >
            {low ? "High quality" : "Low quality"}
          </button>
        }
      >
        <FactoryScene
          machines={machines}
          onSelect={setSelected}
          lowQuality={low}
        />

        <div className="mt-3 flex flex-wrap gap-3 text-[10px] text-industrial-muted">
          <span>
            ● <b className="text-green-400">RUNNING</b>
          </span>
          <span>
            ● <b className="text-amber-400">DEGRADED</b>
          </span>
          <span>
            ● <b className="text-red-400">CRITICAL</b>
          </span>
          <span className="ml-auto">
            SIMULATED 3D TWIN · SELECT A MACHINE
          </span>
        </div>
      </Panel>

      <Panel title="FAULT INJECTION CONTROL">
        <div className="flex flex-wrap gap-2">
          <select
            className="industrial-input"
            value={fault}
            onChange={(e) => setFault(e.target.value)}
          >
            {[
              "bearing_wear",
              "overheating",
              "motor_overload",
              "conveyor_jam",
              "sensor_drift",
              "quality_spike",
              "cascading_failure",
            ].map((f) => (
              <option key={f} value={f}>
                {f.replace(/_/g, " ")}
              </option>
            ))}
          </select>

          <select id="fault-machine" className="industrial-input">
            {machines.map((m) => (
              <option key={m.machine_id} value={m.machine_id}>
                {m.machine_id} · {m.name}
              </option>
            ))}
          </select>

          <button
            className="industrial-button text-sm"
            onClick={() => {
              const machineSelect = document.getElementById(
                "fault-machine"
              ) as HTMLSelectElement | null;

              if (machineSelect?.value) {
                onFault(machineSelect.value, fault);
              }
            }}
          >
            Inject fault
          </button>
        </div>
      </Panel>

      {selected && (
        <Panel
          title={`MACHINE DETAIL · ${selected.machine_id}`}
          action={
            <button
              className="text-xs text-industrial-green"
              onClick={() => setSelected(null)}
            >
              Close
            </button>
          }
        >
          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <Stat
              label="Temperature"
              value={selected.temperature.toFixed(1)}
              unit="°C"
            />
            <Stat
              label="Vibration"
              value={selected.vibration.toFixed(2)}
              unit="mm/s"
            />
            <Stat label="RPM" value={Math.round(selected.rpm)} />
            <Stat
              label="Health"
              value={selected.health_score.toFixed(0)}
              unit="%"
            />
          </div>

          <p className="mt-3 text-xs text-industrial-muted">
            Line {selected.line} · {selected.kind} · {selected.status} ·{" "}
            {selected.fault || "No injected fault"}
          </p>
        </Panel>
      )}
    </div>
  );
}
