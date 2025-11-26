from pathlib import Path

from boe_codegen.config_loader import load_schema


def test_load_schema_roundtrip(tmp_path: Path) -> None:
    sample = Path(__file__).resolve().parents[1] / "specs" / "cboe_boe_sample.yaml"
    schema = load_schema(sample)

    assert schema.exchange == "C1"
    assert schema.protocol == "BOE"
    assert schema.version == "2_12_70"
    assert len(schema.messages) == 2

    login = schema.messages[0]
    assert login.name == "LoginRequest"
    assert any(field.name == "Username" for field in login.fields)

    new_order = schema.messages[1]
    assert new_order.groups[0].name == "RoutingInstructions"
