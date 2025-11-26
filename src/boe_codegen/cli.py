"""Command line interface for the BOE code generator."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional

import typer
from rich.console import Console
from rich.table import Table

from .config_loader import load_schema
from .generator import GenerationPlan, execute_plan

cli = typer.Typer(help="Generate C++ BOE codecs from YAML specifications")
console = Console()


@cli.command()
def generate(
    config: Path = typer.Option(..., exists=True, readable=True, help="Path to YAML schema"),
    out: Path = typer.Option(Path("build"), help="Output directory root"),
    preview: bool = typer.Option(False, "--preview", help="Render without writing to disk"),
    force: bool = typer.Option(False, "--force", help="Overwrite existing files"),
    filter_message: Optional[str] = typer.Option(
        None,
        "--filter-message",
        help="Only generate artifacts for a specific message name",
    ),
) -> None:
    """Generate code for the supplied schema."""

    dry_run = preview

    schema = load_schema(config)

    messages = schema.messages
    if filter_message:
        messages = [msg for msg in messages if msg.name == filter_message]
        if not messages:
            raise typer.BadParameter(f"Message '{filter_message}' not found in schema")

    plan = GenerationPlan(
        schema=schema,
        messages=messages,
        output_dir=out,
        overwrite=force,
        dry_run=dry_run,
    )

    template_root = Path(__file__).parent / "templates"
    artifacts = execute_plan(plan, template_root)

    table = Table(title="BOE Generation Preview" if dry_run else "BOE Artifacts")
    table.add_column("Artifact")
    table.add_column("Destination")
    for relative_path, destination in artifacts:
        table.add_row(relative_path, str(destination))
    console.print(table)


def app() -> None:  # pragma: no cover - CLI entrypoint
    cli()
