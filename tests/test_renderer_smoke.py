from pathlib import Path

from boe_codegen.config_loader import load_schema
from boe_codegen.generator import GenerationPlan, execute_plan


def test_preview_generation(tmp_path: Path) -> None:
    schema_path = Path(__file__).resolve().parents[1] / "specs" / "cboe_boe_sample.yaml"
    schema = load_schema(schema_path)

    plan = GenerationPlan(
        schema=schema,
        messages=schema.messages,
        output_dir=tmp_path,
        overwrite=True,
        dry_run=True,
    )

    template_root = Path(__file__).resolve().parents[1] / "src" / "boe_codegen" / "templates"
    artifacts = execute_plan(plan, template_root)

    assert len(artifacts) == 5
    for relative_path, content in artifacts:
        assert relative_path.endswith(('.hpp', '.cpp'))
        assert isinstance(content, str)
        assert content
