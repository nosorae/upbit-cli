"""CLI entry point."""

from __future__ import annotations

import click

from upbit_cli.cli.account import balance, order_chance
from upbit_cli.cli.order import buy, cancel, order, orders, sell
from upbit_cli.cli.quote import bars, orderbook, price, trades


@click.group()
@click.option("--format", "fmt", type=click.Choice(["text", "json"]), default="text")
@click.pass_context
def cli(ctx: click.Context, fmt: str) -> None:
    """Upbit CLI — command-line interface for Upbit exchange."""
    ctx.ensure_object(dict)
    ctx.obj["format"] = fmt


cli.add_command(price)
cli.add_command(price, "ticker")
cli.add_command(bars)
cli.add_command(orderbook)
cli.add_command(trades)
cli.add_command(balance)
cli.add_command(order_chance)
cli.add_command(buy)
cli.add_command(sell)
cli.add_command(order)
cli.add_command(orders)
cli.add_command(cancel)
