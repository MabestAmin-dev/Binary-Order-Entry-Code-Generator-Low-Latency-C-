"""YAML loader for BOE schema definitions."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import yaml

from .schema import (
    EnumConstraint,
    Field,
    FieldCategory,
    Group,
    Message,
    ParamGroup,
    RangeConstraint,
    Schema,
)


def _category(value: str | None) -> FieldCategory:
    if value is None:
        return FieldCategory.REQUIRED
    try:
        return FieldCategory(value)
    except ValueError as exc:  # pragma: no cover - defensive guard
        raise ValueError(f"Unknown field category '{value}'") from exc


def _enum_constraint(data: Dict[str, Any] | None) -> Optional[EnumConstraint]:
    if not data:
        return None
    values = data.get("values")
    if values is None:
        raise ValueError("enum constraint requires 'values'")
    return EnumConstraint(tuple(values))


def _range_constraint(data: Dict[str, Any] | None) -> Optional[RangeConstraint]:
    if not data:
        return None
    minimum = data.get("min")
    maximum = data.get("max")
    if minimum is None or maximum is None:
        raise ValueError("range constraint requires 'min' and 'max'")
    return RangeConstraint(int(minimum), int(maximum))


def _fields(entries: Iterable[Dict[str, Any]]) -> List[Field]:
    fields: List[Field] = []
    for entry in entries or []:
        field_obj = Field(
            name=str(entry["name"]),
            type=str(entry["type"]),
            size=int(entry["size"]),
            category=_category(entry.get("category")),
            description=entry.get("description"),
            default=entry.get("default"),
            enum=_enum_constraint(entry.get("enum")),
            range=_range_constraint(entry.get("range")),
        )
        fields.append(field_obj)
    return fields


def _groups(entries: Iterable[Dict[str, Any]]) -> List[Group]:
    groups: List[Group] = []
    for entry in entries or []:
        group_obj = Group(
            name=str(entry["name"]),
            min_occurs=int(entry.get("min_occurs", 0)),
            max_occurs=int(entry["max_occurs"]) if entry.get("max_occurs") else None,
            description=entry.get("description"),
            fields=_fields(entry.get("fields", [])),
        )
        groups.append(group_obj)
    return groups


def _param_groups(entries: Iterable[Dict[str, Any]]) -> List[ParamGroup]:
    params: List[ParamGroup] = []
    for entry in entries or []:
        params.append(
            ParamGroup(
                name=str(entry["name"]),
                description=entry.get("description"),
                fields=_fields(entry.get("fields", [])),
            )
        )
    return params


def load_schema(path: str | Path) -> Schema:
    """Load and validate a schema from a YAML document."""

    location = Path(path)
    with location.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)

    if not isinstance(payload, dict):
        raise ValueError("Schema root must be a mapping")

    schema = Schema(
        exchange=str(payload["exchange"]),
        protocol=str(payload["protocol"]),
        version=str(payload["version"]),
        namespace=str(payload.get("namespace", "boe")),
        messages=[],
    )

    for message_entry in payload.get("messages", []):
        message = Message(
            name=str(message_entry["name"]),
            msg_type=int(message_entry["msg_type"], 0)
            if isinstance(message_entry["msg_type"], str)
            else int(message_entry["msg_type"]),
            description=message_entry.get("description"),
            fields=_fields(message_entry.get("fields", [])),
            groups=_groups(message_entry.get("groups", [])),
            param_groups=_param_groups(message_entry.get("param_groups", [])),
        )
        schema.messages.append(message)

    schema.validate()
    return schema
