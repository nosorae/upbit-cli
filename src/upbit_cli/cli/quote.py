"""Quotation commands."""

from __future__ import annotations

import click

from upbit_cli.api.quotation import QuotationApi
from upbit_cli.api.types import Orderbook
from upbit_cli.cli._shared import (
    format_option,
    open_client,
    resolve_format,
    run_with_error_handling,
)
from upbit_cli.output.formatter import emit


@click.command("price")
@click.argument("market")
@format_option()
@click.pass_context
def price(ctx: click.Context, market: str, format_override: str | None) -> None:
    """Fetch the latest ticker snapshot for one market."""

    def _callback() -> None:
        with open_client() as client:
            api = QuotationApi(client)
            emit(api.get_ticker(market), fmt=resolve_format(ctx, format_override))

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


@click.command("bars")
@click.argument("market")
@click.option("--unit", type=click.IntRange(1, 240), default=1, show_default=True)
@click.option("--count", type=click.IntRange(1, 200), default=200, show_default=True)
@format_option()
@click.pass_context
def bars(
    ctx: click.Context,
    market: str,
    unit: int,
    count: int,
    format_override: str | None,
) -> None:
    """Fetch minute candles."""

    def _callback() -> None:
        with open_client() as client:
            api = QuotationApi(client)
            emit(
                api.get_candles_minutes(market, unit=unit, count=count),
                fmt=resolve_format(ctx, format_override),
            )

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


@click.command("orderbook")
@click.argument("market")
@click.option("--count", type=click.IntRange(1, 30), default=15, show_default=True)
@format_option()
@click.pass_context
def orderbook(
    ctx: click.Context,
    market: str,
    count: int,
    format_override: str | None,
) -> None:
    """Fetch the market orderbook."""

    def _callback() -> None:
        with open_client() as client:
            api = QuotationApi(client)
            snapshot = api.get_orderbook(market)
            emit(_slice_orderbook(snapshot, count=count), fmt=resolve_format(ctx, format_override))

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


@click.command("trades")
@click.argument("market")
@click.option("--count", type=click.IntRange(1, 200), default=50, show_default=True)
@format_option()
@click.pass_context
def trades(
    ctx: click.Context,
    market: str,
    count: int,
    format_override: str | None,
) -> None:
    """Fetch recent trade ticks."""

    def _callback() -> None:
        with open_client() as client:
            api = QuotationApi(client)
            emit(
                api.get_trades_ticks(market, count=count),
                fmt=resolve_format(ctx, format_override),
            )

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


def _slice_orderbook(orderbook: Orderbook, *, count: int) -> Orderbook:
    return Orderbook(
        market=orderbook.market,
        timestamp=orderbook.timestamp,
        total_ask_size=orderbook.total_ask_size,
        total_bid_size=orderbook.total_bid_size,
        orderbook_units=orderbook.orderbook_units[:count],
        level=orderbook.level,
    )
