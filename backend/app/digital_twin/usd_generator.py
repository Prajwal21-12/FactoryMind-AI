from pathlib import Path
from typing import Iterable
import re


def safe_name(value: str) -> str:
    name = re.sub(r"[^A-Za-z0-9_]", "_", str(value))
    if not name or name[0].isdigit():
        name = f"Machine_{name}"
    return name


def generate_usda_text(machines: list[dict], path: Path) -> None:
    lines = [
        "#usda 1.0",
        "(",
        '    defaultPrim = "Factory"',
        '    upAxis = "Z"',
        ")",
        "",
        'def Xform "Factory" {',
        '    def Xform "ProductionLines" {',
    ]

    for line in ("Line_A", "Line_B", "Line_C"):
        lines.append(f'        def Xform "{line}" {{')

        for item in machines:
            machine_line = str(item.get("line", "")).replace(" ", "_")
            if machine_line != line:
                continue

            machine_id = safe_name(item.get("machine_id", "Unknown"))
            status = str(item.get("status", "running"))
            alert = str(item.get("alert_level", status))

            lines.extend([
                f'            def Cube "{machine_id}" {{',
                "                double size = 1.8",
                f'                double3 xformOp:translate = ({float(item.get("x", 0))}, 0.9, {float(item.get("z", 0))})',
                '                uniform token[] xformOpOrder = ["xformOp:translate"]',
                f'                custom string factorymind:status = "{status}"',
                f'                custom double factorymind:temperature = {float(item.get("temperature", 0))}',
                f'                custom double factorymind:vibration = {float(item.get("vibration", 0))}',
                f'                custom double factorymind:health_score = {float(item.get("health_score", 100))}',
                f'                custom string factorymind:alert_level = "{alert}"',
                "            }",
            ])

        lines.append("        }")

    lines.extend(["    }", "}", ""])

    path.write_text("\n".join(lines), encoding="utf-8")


def generate_factory_usd(
    machines: Iterable[dict],
    output_path: str = "data/factorymind.usda",
) -> str:
    machine_list = list(machines)

    path = Path(output_path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        from pxr import Usd, UsdGeom, Gf, Sdf

        stage = Usd.Stage.CreateNew(str(path))

        if stage is None:
            raise RuntimeError("Unable to create USD stage")

        UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)

        UsdGeom.Xform.Define(stage, "/Factory")
        UsdGeom.Xform.Define(stage, "/Factory/ProductionLines")

        for line in ("Line_A", "Line_B", "Line_C"):
            UsdGeom.Xform.Define(
                stage,
                f"/Factory/ProductionLines/{line}",
            )

        for item in machine_list:
            line = str(item.get("line", "")).replace(" ", "_")

            if line not in ("Line_A", "Line_B", "Line_C"):
                line = "Line_A"

            machine_id = safe_name(item.get("machine_id", "Unknown"))
            prim_path = f"/Factory/ProductionLines/{line}/{machine_id}"

            prim = UsdGeom.Cube.Define(stage, prim_path)
            prim.CreateSizeAttr(1.8)

            prim.AddTranslateOp().Set(
                Gf.Vec3d(
                    float(item.get("x", 0)),
                    0.9,
                    float(item.get("z", 0)),
                )
            )

            usd_prim = prim.GetPrim()

            attributes = {
                "status": (item.get("status", "running"), Sdf.ValueTypeNames.String),
                "temperature": (float(item.get("temperature", 0)), Sdf.ValueTypeNames.Double),
                "vibration": (float(item.get("vibration", 0)), Sdf.ValueTypeNames.Double),
                "health_score": (float(item.get("health_score", 100)), Sdf.ValueTypeNames.Double),
                "alert_level": (item.get("alert_level", item.get("status", "normal")), Sdf.ValueTypeNames.String),
            }

            for key, (value, value_type) in attributes.items():
                attr = usd_prim.CreateAttribute(
                    f"factorymind:{key}",
                    value_type,
                    custom=True,
                )
                attr.Set(value)

            status = item.get("status", "running")

            if status == "critical":
                color = (0.95, 0.12, 0.08)
            elif status == "degraded":
                color = (0.95, 0.55, 0.05)
            else:
                color = (0.12, 0.72, 0.18)

            prim.CreateDisplayColorAttr([Gf.Vec3f(*color)])

        stage.GetRootLayer().Save()

        if not path.exists() or path.stat().st_size == 0:
            raise RuntimeError("USD file was not saved")

        return str(path)

    except ImportError:
        generate_usda_text(machine_list, path)

    if not path.exists() or path.stat().st_size == 0:
        raise RuntimeError("USDA export generated an empty file")

    return str(path)


def update_factory_usd(
    machines: Iterable[dict],
    output_path: str = "data/factorymind.usda",
) -> str:
    return generate_factory_usd(machines, output_path)