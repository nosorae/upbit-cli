"""Exchange endpoints for authenticated Upbit account and order flows."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from upbit_cli.api.errors import UpbitTransportError
from upbit_cli.api.types import Balance, Order, OrderChance

if TYPE_CHECKING:
    from upbit_cli.api.client import UpbitClient


class ExchangeApi:
    """Authenticated account and order wrapper."""

    def __init__(self, client: UpbitClient) -> None:
        self._client = client

    def get_balances(self) -> list[Balance]:
        payload = self._client.get("/v1/accounts", auth=True, rate_limit_group="exchange")
        rows = _require_list(payload, endpoint="/v1/accounts")
        return [_parse_balance(row) for row in rows]

    def get_order_chance(self, market: str) -> OrderChance:
        payload = self._client.get(
            "/v1/orders/chance",
            params={"market": market},
            auth=True,
            rate_limit_group="exchange",
        )
        if not isinstance(payload, dict):
            raise UpbitTransportError("/v1/orders/chance did not return an object payload")
        return _parse_order_chance(payload)

    def create_order(
        self,
        *,
        market: str,
        side: str,
        ord_type: str,
        volume: str | None = None,
        price: str | None = None,
        time_in_force: str | None = None,
        identifier: str | None = None,
    ) -> Order:
        payload = self._client.post(
            "/v1/orders",
            body={
                "market": market,
                "side": side,
                "ord_type": ord_type,
                "volume": volume,
                "price": price,
                "time_in_force": time_in_force,
                "identifier": identifier,
            },
            auth=True,
            rate_limit_group="order",
        )
        if not isinstance(payload, dict):
            raise UpbitTransportError("/v1/orders did not return an object payload")
        return _parse_order(payload)

    def get_order(self, *, uuid: str | None = None, identifier: str | None = None) -> Order:
        payload = self._client.get(
            "/v1/order",
            params={"uuid": uuid, "identifier": identifier},
            auth=True,
            rate_limit_group="exchange",
        )
        if not isinstance(payload, dict):
            raise UpbitTransportError("/v1/order did not return an object payload")
        return _parse_order(payload)

    def list_orders(
        self,
        *,
        state: str = "open",
        market: str | None = None,
        limit: int = 20,
    ) -> list[Order]:
        path = "/v1/orders/open" if state == "open" else "/v1/orders/closed"
        payload = self._client.get(
            path,
            params={"market": market, "limit": limit},
            auth=True,
            rate_limit_group="exchange",
        )
        rows = _require_list(payload, endpoint=path)
        return [_parse_order(row) for row in rows]

    def cancel_order(self, *, uuid: str | None = None, identifier: str | None = None) -> Order:
        payload = self._client.delete(
            "/v1/order",
            params={"uuid": uuid, "identifier": identifier},
            auth=True,
            rate_limit_group="order",
        )
        if not isinstance(payload, dict):
            raise UpbitTransportError("/v1/order cancel did not return an object payload")
        return _parse_order(payload)


def _require_list(payload: Any, *, endpoint: str) -> list[dict[str, Any]]:
    if not isinstance(payload, list):
        raise UpbitTransportError(f"{endpoint} did not return a list payload")
    rows: list[dict[str, Any]] = []
    for row in payload:
        if isinstance(row, dict):
            rows.append(row)
    return rows


def _parse_balance(row: dict[str, Any]) -> Balance:
    return Balance(
        currency=str(row["currency"]),
        balance=_to_float(row.get("balance")),
        locked=_to_float(row.get("locked")),
        avg_buy_price=_to_float(row.get("avg_buy_price")),
        avg_buy_price_modified=bool(row.get("avg_buy_price_modified")),
        unit_currency=_to_optional_str(row.get("unit_currency")),
    )


def _parse_order_chance(row: dict[str, Any]) -> OrderChance:
    market_info = _dict_or_empty(row.get("market"))
    bid_info = _dict_or_empty(market_info.get("bid"))
    ask_info = _dict_or_empty(market_info.get("ask"))
    bid_account = _dict_or_empty(row.get("bid_account"))
    ask_account = _dict_or_empty(row.get("ask_account"))
    return OrderChance(
        market=str(market_info.get("id", "")),
        bid_fee=_to_optional_float(row.get("bid_fee")),
        ask_fee=_to_optional_float(row.get("ask_fee")),
        maker_bid_fee=_to_optional_float(row.get("maker_bid_fee")),
        maker_ask_fee=_to_optional_float(row.get("maker_ask_fee")),
        bid_types=_to_str_list(row.get("bid_types"))
        or _to_str_list(market_info.get("bid_types")),
        ask_types=_to_str_list(row.get("ask_types"))
        or _to_str_list(market_info.get("ask_types")),
        bid_balance=_to_optional_float(bid_account.get("balance")),
        ask_balance=_to_optional_float(ask_account.get("balance")),
        bid_currency=_to_optional_str(bid_account.get("currency")),
        ask_currency=_to_optional_str(ask_account.get("currency")),
        min_total=_coalesce_float(bid_info.get("min_total"), ask_info.get("min_total")),
        max_total=_coalesce_float(bid_info.get("max_total"), ask_info.get("max_total")),
    )


def _parse_order(row: dict[str, Any]) -> Order:
    return Order(
        uuid=str(row["uuid"]),
        market=str(row["market"]),
        side=str(row["side"]),
        ord_type=str(row["ord_type"]),
        state=str(row["state"]),
        price=_to_optional_float(row.get("price")),
        volume=_to_optional_float(row.get("volume")),
        remaining_volume=_to_optional_float(row.get("remaining_volume")),
        reserved_fee=_to_optional_float(row.get("reserved_fee")),
        remaining_fee=_to_optional_float(row.get("remaining_fee")),
        paid_fee=_to_optional_float(row.get("paid_fee")),
        locked=_to_optional_float(row.get("locked")),
        executed_volume=_to_optional_float(row.get("executed_volume")),
        trades_count=_to_optional_int(row.get("trades_count")),
        created_at=_to_optional_str(row.get("created_at")),
        time_in_force=_to_optional_str(row.get("time_in_force")),
        identifier=_to_optional_str(row.get("identifier")),
    )


def _to_float(value: Any) -> float:
    if value is None:
        return 0.0
    return float(value)


def _to_optional_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    return float(value)


def _to_optional_int(value: Any) -> int | None:
    if value in (None, ""):
        return None
    return int(value)


def _to_optional_str(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value)


def _coalesce_float(*values: Any) -> float | None:
    for value in values:
        converted = _to_optional_float(value)
        if converted is not None:
            return converted
    return None


def _dict_or_empty(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {}


def _to_str_list(value: Any) -> list[str]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes, bytearray)):
        return []
    return [str(item) for item in value]
