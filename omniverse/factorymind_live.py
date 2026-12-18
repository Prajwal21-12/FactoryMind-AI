"""Run inside an NVIDIA Omniverse Kit Python environment.

Open the generated USDA file, then call apply_machine_state(stage, payload)
from your Kit extension or a local event bridge. This script intentionally
does not pretend to provide Nucleus live-sync without a configured server.
"""
from pxr import Usd, UsdGeom, Gf, Sdf

USD_PATH = "data/factorymind.usda"

def open_stage(path=USD_PATH):
    stage = Usd.Stage.Open(path)
    if stage is None:
        raise RuntimeError(f"Unable to open USD stage: {path}")
    return stage

def apply_machine_state(stage, payload):
    machine_id = payload["machine_id"]
    prim = stage.GetPrimAtPath(f"/Factory/ProductionLines/{payload['line'].replace(' ', '_')}/{machine_id}")
    if not prim or not prim.IsValid():
        raise ValueError(f"Machine prim not found: {machine_id}")
    for key in ("status", "temperature", "vibration", "health_score"):
        if key in payload:
            attr = prim.GetAttribute(f"factorymind:{key}")
            if attr:
                attr.Set(payload[key])
    status = payload.get("status", "running")
    color = (0.15, 0.75, 0.2) if status == "running" else (0.95, 0.55, 0.05)
    if status == "critical":
        color = (0.95, 0.1, 0.08)
    prim.CreateAttribute("primvars:displayColor", Sdf.ValueTypeNames.Color3fArray, custom=True).Set([Gf.Vec3f(*color)])
    stage.GetRootLayer().Save()

if __name__ == "__main__":
    stage = open_stage()
    print("FactoryMind USD stage loaded:", stage.GetRootLayer().identifier)
