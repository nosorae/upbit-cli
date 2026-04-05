"""Account-read commands."""

from __future__ import annotations

import click

from upbit_cli.api.exchange import ExchangeApi
from upbit_cli.cli._shared import (
    format_option,
    open_client,
    resolve_format,
    run_with_error_handling,
)
from upbit_cli.output.formatter import emit


@click.command("balance")
@format_option()
@click.pass_context
def balance(ctx: click.Context, format_override: str | None) -> None:
    """Fetch account balances."""

    def _callback() -> None:
        with open_client(require_auth=True) as client:
            api = ExchangeApi(client)
            emit(api.get_balances(), fmt=resolve_format(ctx, format_override))

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


@click.command("order-chance")
@click.argument("market")
@format_option()
@click.pass_context
def order_chance(ctx: click.Context, market: str, format_override: str | None) -> None:
    """Fetch fee/min-order/order-type metadata for one market."""

    def _callback() -> None:
        with open_client(require_auth=True) as client:
            api = ExchangeApi(client)
            emit(api.get_order_chance(market), fmt=resolve_format(ctx, format_override))

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)
