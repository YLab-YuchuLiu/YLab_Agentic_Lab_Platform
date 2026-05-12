"""Core data models for command-block based lab automation."""

from __future__ import annotations

import time
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any


def _request_id() -> str:
    return uuid.uuid4().hex[:12]


@dataclass
class DataContext:
    """Sample and experiment context carried with a command."""

    sample_label: str = ""
    sample_codes: dict[str, str] = field(default_factory=dict)
    temperature_c: float | None = None
    thickness_um: float | None = None
    electrode_diameter_mm: float | None = None
    comment: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "DataContext":
        return cls(**(data or {}))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CommandBlock:
    """Atomic experimental instruction submitted by an agent or script."""

    instrument: str
    action: str
    params: dict[str, Any] = field(default_factory=dict)
    description: str = ""
    request_id: str = field(default_factory=_request_id)
    timeout_s: float = 30.0
    data_context: DataContext = field(default_factory=DataContext)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CommandBlock":
        payload = dict(data)
        payload["data_context"] = DataContext.from_dict(payload.get("data_context"))
        return cls(**payload)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data


@dataclass
class Measurement:
    """Single recorded measurement point."""

    instrument: str
    quantity: str
    value: float
    unit: str
    request_id: str
    timestamp_s: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CommandResult:
    """Result returned after a command block is executed."""

    request_id: str
    instrument: str
    action: str
    status: str
    measurements: list[Measurement] = field(default_factory=list)
    output: dict[str, Any] = field(default_factory=dict)
    error: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["measurements"] = [m.to_dict() for m in self.measurements]
        return data

