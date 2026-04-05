"""Serialization and output helpers."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from typing import Any

import click


def serialize(value: Any) -> Any:
    """Convert dataclasses to plain Python structures."""

    if is_dataclass(value) and not isinstance(value, type):
        return {key: serialize(item) for key, item in asdict(value).items()}
    if isinstance(value, list):
        return [serialize(item) for item in value]
    if isinstance(value, tuple):
        return [serialize(item) for item in value]
    if isinstance(value, dict):
        return {key: serialize(item) for key, item in value.items()}
    return value


def emit(value: Any, *, fmt: str) -> None:
    """Emit an object as text or JSON."""

    serialized = serialize(value)
    if fmt == "json":
        click.echo(json.dumps(serialized, ensure_ascii=False, separators=(",", ":")))
        return
    click.echo(json.dumps(serialized, ensure_ascii=False, indent=2, sort_keys=False))
