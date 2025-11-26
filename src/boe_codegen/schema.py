"""Domain model for Binary Order Entry schema definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Sequence


class FieldCategory(str, Enum):
    """Enumeration of supported field categories."""

    CONSTANT = "constant"
    REQUIRED = "required"
    OPTIONAL = "optional"


@dataclass(slots=True)
class EnumConstraint:
    """Constraint that restricts a field to a set of literal values."""

    values: Sequence[int | str]


@dataclass(slots=True)
class RangeConstraint:
    """Constraint that restricts a numeric field to an inclusive range."""

    minimum: int
    maximum: int

    def validate(self) -> None:
        if self.minimum > self.maximum:
            raise ValueError("RangeConstraint minimum cannot exceed maximum")


@dataclass(slots=True)
class Field:
    """Represents a protocol field."""

    name: str
    type: str
    size: int
    category: FieldCategory = FieldCategory.REQUIRED
    description: str | None = None
    default: int | str | None = None
    enum: Optional[EnumConstraint] = None
    range: Optional[RangeConstraint] = None

    def validate(self) -> None:
        if self.category is FieldCategory.CONSTANT and self.default is None:
            raise ValueError(f"Constant field {self.name} requires a default value")
        if self.range:
            self.range.validate()
        if self.enum and not self.enum.values:
            raise ValueError(f"Enum constraint on {self.name} must define values")


@dataclass(slots=True)
class Group:
    """Describes a repeating group."""

    name: str
    fields: List[Field]
    min_occurs: int = 0
    max_occurs: Optional[int] = None
    description: str | None = None

    def validate(self) -> None:
        if self.min_occurs < 0:
            raise ValueError("Group min_occurs must be non-negative")
        if self.max_occurs is not None and self.max_occurs < self.min_occurs:
            raise ValueError("Group max_occurs must be >= min_occurs")
        for field in self.fields:
            field.validate()


@dataclass(slots=True)
class ParamGroup:
    """Optional parameter bundle that can appear within a message."""

    name: str
    fields: List[Field]
    description: str | None = None

    def validate(self) -> None:
        for field in self.fields:
            field.validate()


@dataclass(slots=True)
class Message:
    """A BOE message definition."""

    name: str
    msg_type: int
    description: str | None = None
    fields: List[Field] = field(default_factory=list)
    groups: List[Group] = field(default_factory=list)
    param_groups: List[ParamGroup] = field(default_factory=list)

    def validate(self) -> None:
        seen = set()
        for fld in self.fields:
            if fld.name in seen:
                raise ValueError(f"Duplicate field name {fld.name} in message {self.name}")
            seen.add(fld.name)
            fld.validate()
        for grp in self.groups:
            if grp.name in seen:
                raise ValueError(
                    f"Duplicate group name {grp.name} in message {self.name}"
                )
            seen.add(grp.name)
            grp.validate()
        for param in self.param_groups:
            if param.name in seen:
                raise ValueError(
                    f"Duplicate param group name {param.name} in message {self.name}"
                )
            seen.add(param.name)
            param.validate()


@dataclass(slots=True)
class Schema:
    """Top-level schema metadata and message collection."""

    exchange: str
    protocol: str
    version: str
    messages: List[Message]
    namespace: str = "boe"

    def validate(self) -> None:
        if not self.exchange:
            raise ValueError("exchange is required")
        if not self.protocol:
            raise ValueError("protocol is required")
        if not self.version:
            raise ValueError("version is required")
        if not self.messages:
            raise ValueError("schema must define at least one message")
        msg_types = set()
        for msg in self.messages:
            if msg.msg_type in msg_types:
                raise ValueError(f"Duplicate msg_type {msg.msg_type}")
            msg_types.add(msg.msg_type)
            msg.validate()
