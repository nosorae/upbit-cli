"""Shared CLI helpers."""

from __future__ import annotations

import json
from collections.abc import Callable
from contextlib import contextmanager
from typing import Any, TypeVar

import click

from upbit_cli.api.client import UpbitClient
from upbit_cli.api.errors import UpbitError
from upbit_cli.config import ConfigurationError, load_config
from upbit_cli.core.rate_limiter import GroupRateLimiter

_CommandFn = TypeVar("_CommandFn", bound=Callable[..., Any])


def format_option() -> Callable[[_CommandFn], _CommandFn]:
    return click.option("--format", "format_override", type=click.Choice(["text", "json"]))


def resolve_format(ctx: click.Context, format_override: str | None) -> str:
    root = ctx.find_root()
    if format_override is not None:
        return format_override
    if root.obj is None:
        return "text"
    return str(root.obj.get("format", "text"))


@contextmanager
def open_client(*, require_auth: bool = False) -> Any:
    client = UpbitClient(
        config=load_config(require_auth=require_auth),
        rate_limiter=GroupRateLimiter(),
    )
    try:
        yield client
    finally:
        client.close()


def run_with_error_handling(
    ctx: click.Context,
    *,
    format_override: str | None,
    callback: Callable[[], None],
) -> None:
    try:
        callback()
    except click.ClickException:
        raise
    except (ConfigurationError, UpbitError) as exc:
        if resolve_format(ctx, format_override) == "json":
            click.echo(json.dumps({"error": str(exc)}, ensure_ascii=False), err=True)
            raise click.exceptions.Exit(1) from exc
        raise click.ClickException(str(exc)) from exc
