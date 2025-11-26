"""Render BOE schema into C++ artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Mapping

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .schema import Schema


def _environment(template_dir: Path) -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(disabled_extensions=(".hpp", ".cpp", ".h", ".cc")),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    def _to_snake(value: str) -> str:
        result: list[str] = []
        for index, char in enumerate(value):
            if char.isupper() and index > 0 and not value[index - 1].isupper():
                result.append("_")
            result.append(char.lower())
        return "".join(result).replace(" ", "_")

    env.filters["snake"] = _to_snake
    env.filters["upper_snake"] = lambda value: env.filters["snake"](value).upper()
    env.filters["cpp_namespace"] = lambda value: value.replace("::", "_")
    return env


class TemplateRenderer:
    """Wrapper around Jinja environment with BOE-specific helpers."""

    def __init__(self, template_root: Path) -> None:
        self.template_root = template_root
        self.env = _environment(template_root)

    def render(self, template_name: str, context: Mapping[str, object]) -> str:
        template = self.env.get_template(template_name)
        return template.render(**context)


class ArtifactEmitter:
    """Persist rendered templates into the output directory."""

    def __init__(self, output_dir: Path, overwrite: bool = False) -> None:
        self.output_dir = output_dir
        self.overwrite = overwrite

    def write(self, relative_path: str, content: str) -> Path:
        target = self.output_dir / relative_path
        if target.exists() and not self.overwrite:
            raise FileExistsError(f"{target} already exists; use --force to overwrite")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target


class PreviewCollector:
    """Collect rendered artifacts without writing to disk."""

    def __init__(self) -> None:
        self.entries: list[tuple[str, str]] = []

    def add(self, relative_path: str, content: str) -> None:
        self.entries.append((relative_path, content))

    def __iter__(self):
        return iter(self.entries)


def render_artifacts(
    schema: Schema,
    renderer: TemplateRenderer,
    template_plan: Iterable[tuple[str, str]],
    output_dir: Path,
    overwrite: bool,
    dry_run: bool,
) -> list[tuple[str, Path | str]]:
    """Render the supplied template plan for the schema."""

    context = {"schema": schema}
    results: list[tuple[str, Path | str]] = []

    if dry_run:
        preview = PreviewCollector()
        for template_name, relative_path in template_plan:
            content = renderer.render(template_name, context)
            preview.add(relative_path, content)
            results.append((relative_path, content))
        return results

    emitter = ArtifactEmitter(output_dir=output_dir, overwrite=overwrite)
    for template_name, relative_path in template_plan:
        content = renderer.render(template_name, context)
        path = emitter.write(relative_path, content)
        results.append((relative_path, path))
    return results
