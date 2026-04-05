"""Quotation endpoints for Upbit public market data."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from upbit_cli.api.errors import UpbitTransportError
from upbit_cli.api.types import Candle, Orderbook, OrderbookUnit, Ticker, Trade

if TYPE_CHECKING:
    from upbit_cli.api.client import UpbitClient


class QuotationApi:
    """Read-only quotation API wrapper."""

    def __init__(self, client: UpbitClient) -> None:
        self._client = client

    def get_ticker(self, market: str) -> Ticker:
        payload = self._client.get(
            "/v1/ticker",
            params={"markets": market},
            rate_limit_group="quotation",
        )
        rows = _require_list(payload, endpoint="/v1/ticker")
        if not rows:
            raise UpbitTransportError(f"ticker response was empty for {market}")
        return _parse_ticker(rows[0])

    def get_candles_minutes(self, market: str, *, unit: int = 1, count: int = 200) -> list[Candle]:
        payload = self._client.get(
            f"/v1/candles/minutes/{unit}",
            params={"market": market, "count": count},
            rate_limit_group="quotation",
        )
        rows = _require_list(payload, endpoint=f"/v1/candles/minutes/{unit}")
        return [_parse_candle(row, unit=unit) for row in rows]

    def get_orderbook(self, market: str) -> Orderbook:
        payload = self._client.get(
            "/v1/orderbook",
            params={"markets": market},
            rate_limit_group="quotation",
        )
        rows = _require_list(payload, endpoint="/v1/orderbook")
        if not rows:
            raise UpbitTransportError(f"orderbook response was empty for {market}")
        return _parse_orderbook(rows[0])

    def get_trades_ticks(self, market: str, *, count: int = 50) -> list[Trade]:
        payload = self._client.get(
            "/v1/trades/ticks",
            params={"market": market, "count": count},
            rate_limit_group="quotation",
        )
        rows = _require_list(payload, endpoint="/v1/trades/ticks")
        return [_parse_trade(row) for row in rows]


def _require_list(payload: Any, *, endpoint: str) -> list[dict[str, Any]]:
    if not isinstance(payload, list):
        raise UpbitTransportError(f"{endpoint} did not return a list payload")
    rows: list[dict[str, Any]] = []
    for row in payload:
        if isinstance(row, dict):
            rows.append(row)
    return rows


def _parse_ticker(row: dict[str, Any]) -> Ticker:
    return Ticker(
        market=str(row["market"]),
        trade_price=_to_float(row.get("trade_price")),
        signed_change_price=_to_float(row.get("signed_change_price")),
        signed_change_rate=_to_float(row.get("signed_change_rate")),
        high_price=_to_float(row.get("high_price")),
        low_price=_to_float(row.get("low_price")),
        acc_trade_price_24h=_to_float(row.get("acc_trade_price_24h")),
        acc_trade_volume_24h=_to_float(row.get("acc_trade_volume_24h")),
        timestamp=_to_int(row.get("timestamp")),
    )


def _parse_candle(row: dict[str, Any], *, unit: int) -> Candle:
    return Candle(
        market=str(row["market"]),
        candle_date_time_utc=str(row["candle_date_time_utc"]),
        candle_date_time_kst=str(row["candle_date_time_kst"]),
        opening_price=_to_float(row.get("opening_price")),
        high_price=_to_float(row.get("high_price")),
        low_price=_to_float(row.get("low_price")),
        trade_price=_to_float(row.get("trade_price")),
        candle_acc_trade_price=_to_float(row.get("candle_acc_trade_price")),
        candle_acc_trade_volume=_to_float(row.get("candle_acc_trade_volume")),
        unit=unit,
        timestamp=_to_int(row.get("timestamp")),
    )


def _parse_orderbook(row: dict[str, Any]) -> Orderbook:
    units = row.get("orderbook_units")
    orderbook_units: list[OrderbookUnit] = []
    if isinstance(units, Sequence):
        for item in units:
            if not isinstance(item, dict):
                continue
            orderbook_units.append(
                OrderbookUnit(
                    ask_price=_to_float(item.get("ask_price")),
                    bid_price=_to_float(item.get("bid_price")),
                    ask_size=_to_float(item.get("ask_size")),
                    bid_size=_to_float(item.get("bid_size")),
                )
            )
    return Orderbook(
        market=str(row["market"]),
        timestamp=_to_int(row.get("timestamp")),
        total_ask_size=_to_float(row.get("total_ask_size")),
        total_bid_size=_to_float(row.get("total_bid_size")),
        orderbook_units=orderbook_units,
        level=_to_optional_float(row.get("level")),
    )


def _parse_trade(row: dict[str, Any]) -> Trade:
    return Trade(
        market=str(row["market"]),
        trade_price=_to_float(row.get("trade_price")),
        trade_volume=_to_float(row.get("trade_volume")),
        ask_bid=_to_optional_str(row.get("ask_bid")),
        trade_date_utc=_to_optional_str(row.get("trade_date_utc")),
        trade_time_utc=_to_optional_str(row.get("trade_time_utc")),
        timestamp=_to_int(row.get("timestamp")),
        sequential_id=_to_int(row.get("sequential_id")),
    )


def _to_float(value: Any) -> float:
    if value is None:
        return 0.0
    return float(value)


def _to_optional_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    return float(value)


def _to_int(value: Any) -> int | None:
    if value in (None, ""):
        return None
    return int(value)


def _to_optional_str(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value)
