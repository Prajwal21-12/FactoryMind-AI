
from __future__ import annotations

import random
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any


@dataclass
class Machine:
    machine_id: str
    name: str
    line: str
    kind: str
    x: float
    z: float
    temperature: float = 48.0
    vibration: float = 1.2
    rpm: float = 1500.0
    power_kw: float = 12.0
    pressure_bar: float = 6.0
    throughput: float = 100.0
    defect_rate: float = 0.8
    health_score: float = 98.0
    status: str = "running"
    fault: str | None = None
    fault_age: int = 0

    def telemetry(self) -> dict[str, Any]:
        return asdict(self) | {
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


class FactorySimulator:
    def __init__(self, seed: int = 42):
        self.seed = seed
        self.rng = random.Random(seed)

        specs = [
            ("CNC-01", "CNC Mill", "Line A", "cnc", -8, 0),
            ("CNC-02", "CNC Lathe", "Line A", "cnc", -4, 0),
            ("ROB-01", "Assembly Robot", "Line A", "robot", 0, 0),
            ("CON-01", "Line A Conveyor", "Line A", "conveyor", 4, 0),
            ("PRS-01", "Hydraulic Press", "Line B", "press", -8, 7),
            ("WLD-01", "Welding Robot", "Line B", "robot", -4, 7),
            ("ASM-01", "Assembly Station", "Line B", "assembly", 0, 7),
            ("CON-02", "Line B Conveyor", "Line B", "conveyor", 4, 7),
            ("PKG-01", "Packaging Machine", "Line C", "packaging", -8, 14),
            ("QC-01", "Vision QC Station", "Line C", "vision", -4, 14),
            ("SRT-01", "Sorting Robot", "Line C", "robot", 0, 14),
            ("INS-01", "Final Inspection", "Line C", "inspection", 4, 14),
        ]

        self.machines = {
            s[0]: Machine(*s) for s in specs
        }

        self.tick_count = 0
        self.running = True

    def inject_fault(self, machine_id: str, fault: str) -> dict:
        if machine_id not in self.machines:
            raise KeyError(f"Unknown machine: {machine_id}")

        allowed = {
            "bearing_wear",
            "overheating",
            "motor_overload",
            "conveyor_jam",
            "sensor_drift",
            "quality_spike",
            "cascading_failure",
        }

        if fault not in allowed:
            raise ValueError(f"Unsupported fault: {fault}")

        machine = self.machines[machine_id]
        machine.fault = fault
        machine.fault_age = 0

        if fault == "cascading_failure":
            for other in list(self.machines.values())[:4]:
                other.fault = "motor_overload"
                other.fault_age = 0

        return machine.telemetry()

    def random_chaos(self) -> dict:
        machine = self.rng.choice(list(self.machines.values()))
        faults = [
            "bearing_wear",
            "overheating",
            "motor_overload",
            "conveyor_jam",
            "sensor_drift",
            "quality_spike",
        ]
        return self.inject_fault(
            machine.machine_id,
            self.rng.choice(faults),
        )

    def reset(self) -> None:
        fresh = FactorySimulator(self.seed)
        self.machines = fresh.machines
        self.rng = fresh.rng
        self.tick_count = 0
        self.running = True

    def tick(self) -> list[dict]:
        self.tick_count += 1
        output = []

        for m in self.machines.values():
            noise = self.rng.gauss(0, 0.35)

            # Normal operating variation
            m.temperature = max(
                25, min(110, m.temperature + self.rng.gauss(0, 0.25))
            )
            m.vibration = max(
                0.2, min(8, m.vibration + self.rng.gauss(0, 0.025))
            )
            m.rpm = max(
                0, min(3000, m.rpm + self.rng.gauss(0, 8))
            )
            m.power_kw = max(
                1, min(30, m.power_kw + self.rng.gauss(0, 0.2))
            )
            m.pressure_bar = max(
                0, min(15, m.pressure_bar + self.rng.gauss(0, 0.025))
            )
            m.throughput = max(
                0, min(110, m.throughput + noise)
            )
            m.defect_rate = max(
                0.1, min(15, m.defect_rate + self.rng.gauss(0, 0.03))
            )

            # Gradual, bounded fault progression
            if m.fault:
                m.fault_age += 1
                age = m.fault_age

                if m.fault == "bearing_wear":
                    m.vibration = min(
                        6.5, m.vibration + 0.08 + age * 0.008
                    )
                    m.temperature = min(
                        95, m.temperature + 0.12 + age * 0.01
                    )
                    m.health_score = max(
                        12, m.health_score - 0.25
                    )

                elif m.fault == "overheating":
                    m.temperature = min(
                        105, m.temperature + 0.5 + age * 0.025
                    )
                    m.health_score = max(
                        10, m.health_score - 0.3
                    )

                elif m.fault == "motor_overload":
                    m.power_kw = min(
                        28, m.power_kw + 0.25 + age * 0.01
                    )
                    m.rpm = max(200, m.rpm - 5)
                    m.temperature = min(
                        100, m.temperature + 0.2
                    )
                    m.health_score = max(
                        10, m.health_score - 0.25
                    )

                elif m.fault == "conveyor_jam":
                    m.throughput = max(
                        0, m.throughput - 8
                    )
                    m.power_kw = min(
                        28, m.power_kw + 0.5
                    )
                    m.status = "degraded"
                    m.health_score = max(
                        10, m.health_score - 0.4
                    )

                elif m.fault == "sensor_drift":
                    m.temperature = min(
                        100, m.temperature + 0.3
                    )
                    m.health_score = max(
                        30, m.health_score - 0.05
                    )

                elif m.fault == "quality_spike":
                    m.defect_rate = min(
                        15, m.defect_rate + 0.6 + age * 0.02
                    )
                    m.health_score = max(
                        20, m.health_score - 0.12
                    )

            # Machine health and operating status
            m.health_score = max(
                0, min(100, m.health_score)
            )

            if (
                m.health_score < 45
                or m.temperature >= 95
                or m.vibration >= 5.5
                or m.status == "critical"
            ):
                m.status = "critical"
            elif m.health_score < 75 or m.fault:
                m.status = "degraded"
            else:
                m.status = "running"

            output.append(m.telemetry())

        return output

    def state(self) -> dict:
        return {
            "tick": self.tick_count,
            "machines": [
                m.telemetry() for m in self.machines.values()
            ],
            "lines": 3,
            "machine_count": len(self.machines),
        }
