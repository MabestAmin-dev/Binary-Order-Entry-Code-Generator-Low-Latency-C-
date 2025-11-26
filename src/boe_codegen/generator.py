"""Core code-generation orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence

from .renderer import TemplateRenderer, render_artifacts
from .schema import Message, Schema


@dataclass(slots=True)
class GenerationPlan:
    """Represents a requested generation operation."""

    schema: Schema
    messages: Sequence[Message]
    output_dir: Path
    overwrite: bool = False
    dry_run: bool = False

    def template_plan(self) -> List[tuple[str, str]]:
        relative_root = Path("codecs") / self.schema.exchange / self.schema.protocol / self.schema.version

        artifacts = [
            ("boe_messages.hpp.j2", str(relative_root / "BOE_Messages.hpp")),
            ("boe_encoder.hpp.j2", str(relative_root / "BOE_Encoder.hpp")),
            ("boe_decoder.hpp.j2", str(relative_root / "BOE_Decoder.hpp")),
            ("boe_stream.hpp.j2", str(relative_root / "BOE_Stream.hpp")),
            ("test.cpp.j2", str(relative_root / "test.cpp")),
        ]
        return artifacts


def execute_plan(plan: GenerationPlan, template_root: Path) -> List[tuple[str, Path | str]]:
    """Run the generation plan and return artifact metadata."""

    renderer = TemplateRenderer(template_root)
    schema_subset = Schema(
        exchange=plan.schema.exchange,
        protocol=plan.schema.protocol,
        version=plan.schema.version,
        namespace=plan.schema.namespace,
        messages=list(plan.messages),
    )
    schema_subset.validate()

    return render_artifacts(
        schema=schema_subset,
        renderer=renderer,
        template_plan=plan.template_plan(),
        output_dir=plan.output_dir,
        overwrite=plan.overwrite,
        dry_run=plan.dry_run,
    )
