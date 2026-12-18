from pathlib import Path
import pytest

def test_business_rules_are_safety_first():
    yaml = pytest.importorskip("yaml")
    rules = yaml.safe_load(Path("rules/business_rules.yaml").read_text(encoding="utf-8"))
    assert rules["approval"]["critical_probability"] < 1
    assert rules["safety"]["never_bypass_interlocks"] is True
    assert rules["safety"]["safety_risk_requires_human"] is True
