"""Order commands."""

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

_ORDER_TYPE_CHOICES = click.Choice(["limit", "price", "market", "best"])
_ORDER_STATE_CHOICES = click.Choice(["open", "closed"])


def _mutating_order_command(name: str, *, side: str) -> click.Command:
    @click.command(name)
    @click.argument("market")
    @click.option("--price", type=str, help="Order price or total KRW for market buy")
    @click.option("--volume", type=str, help="Order volume")
    @click.option(
        "--type",
        "ord_type",
        type=_ORDER_TYPE_CHOICES,
        default="limit",
        show_default=True,
    )
    @click.option("--tif", "time_in_force", type=click.Choice(["ioc", "fok", "post_only"]))
    @click.option("--identifier", type=str)
    @click.option("--confirm", is_flag=True, help="Required for live order submission")
    @format_option()
    @click.pass_context
    def _command(
        ctx: click.Context,
        market: str,
        price: str | None,
        volume: str | None,
        ord_type: str,
        time_in_force: str | None,
        identifier: str | None,
        confirm: bool,
        format_override: str | None,
    ) -> None:
        """Submit an order."""

        def _callback() -> None:
            _validate_order_inputs(
                side=side,
                market=market,
                ord_type=ord_type,
                price=price,
                volume=volume,
                confirm=confirm,
            )
            with open_client(require_auth=True) as client:
                api = ExchangeApi(client)
                emit(
                    api.create_order(
                        market=market,
                        side=side,
                        ord_type=ord_type,
                        price=price,
                        volume=volume,
                        time_in_force=time_in_force,
                        identifier=identifier,
                    ),
                    fmt=resolve_format(ctx, format_override),
                )

        run_with_error_handling(ctx, format_override=format_override, callback=_callback)

    return _command


buy = _mutating_order_command("buy", side="bid")
sell = _mutating_order_command("sell", side="ask")


@click.command("order")
@click.argument("uuid", required=False)
@click.option("--identifier", type=str)
@format_option()
@click.pass_context
def order(
    ctx: click.Context,
    uuid: str | None,
    identifier: str | None,
    format_override: str | None,
) -> None:
    """Fetch one order by UUID or identifier."""

    def _callback() -> None:
        if not uuid and not identifier:
            raise click.UsageError("Provide an order UUID or --identifier.")
        with open_client(require_auth=True) as client:
            api = ExchangeApi(client)
            emit(
                api.get_order(uuid=uuid, identifier=identifier),
                fmt=resolve_format(ctx, format_override),
            )

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


@click.command("orders")
@click.option("--state", type=_ORDER_STATE_CHOICES, default="open", show_default=True)
@click.option("--market", type=str)
@click.option("--limit", type=click.IntRange(1, 100), default=20, show_default=True)
@format_option()
@click.pass_context
def orders(
    ctx: click.Context,
    state: str,
    market: str | None,
    limit: int,
    format_override: str | None,
) -> None:
    """List open or closed orders."""

    def _callback() -> None:
        with open_client(require_auth=True) as client:
            api = ExchangeApi(client)
            emit(
                api.list_orders(state=state, market=market, limit=limit),
                fmt=resolve_format(ctx, format_override),
            )

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


@click.command("cancel")
@click.argument("uuid", required=False)
@click.option("--identifier", type=str)
@format_option()
@click.pass_context
def cancel(
    ctx: click.Context,
    uuid: str | None,
    identifier: str | None,
    format_override: str | None,
) -> None:
    """Cancel one order by UUID or identifier."""

    def _callback() -> None:
        if not uuid and not identifier:
            raise click.UsageError("Provide an order UUID or --identifier.")
        with open_client(require_auth=True) as client:
            api = ExchangeApi(client)
            emit(
                api.cancel_order(uuid=uuid, identifier=identifier),
                fmt=resolve_format(ctx, format_override),
            )

    run_with_error_handling(ctx, format_override=format_override, callback=_callback)


def _validate_order_inputs(
    *,
    side: str,
    market: str,
    ord_type: str,
    price: str | None,
    volume: str | None,
    confirm: bool,
) -> None:
    del market
    if not confirm:
        raise click.UsageError("Refusing to submit a live order without --confirm.")
    if ord_type == "limit":
        if price is None or volume is None:
            raise click.UsageError("Limit orders require both --price and --volume.")
        return
    if ord_type == "price":
        if side != "bid":
            raise click.UsageError("Order type 'price' is only valid for buy orders.")
        if price is None or volume is not None:
            raise click.UsageError("Market buy orders require --price and no --volume.")
        return
    if ord_type == "market":
        if side != "ask":
            raise click.UsageError("Order type 'market' is only valid for sell orders.")
        if volume is None or price is not None:
            raise click.UsageError("Market sell orders require --volume and no --price.")
        return
    if side == "bid" and price is None:
        raise click.UsageError("Best buy orders require --price.")
    if side == "ask" and volume is None:
        raise click.UsageError("Best sell orders require --volume.")
