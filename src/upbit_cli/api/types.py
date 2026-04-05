"""DTOs for upbit-cli."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Market:
    market: str
    korean_name: str
    english_name: str
    market_warning: str | None = None


@dataclass(frozen=True)
class Ticker:
    market: str
    trade_price: float
    signed_change_price: float
    signed_change_rate: float
    high_price: float
    low_price: float
    acc_trade_price_24h: float
    acc_trade_volume_24h: float
    timestamp: int | None = None


@dataclass(frozen=True)
class Candle:
    market: str
    candle_date_time_utc: str
    candle_date_time_kst: str
    opening_price: float
    high_price: float
    low_price: float
    trade_price: float
    candle_acc_trade_price: float
    candle_acc_trade_volume: float
    unit: int | None = None
    timestamp: int | None = None


@dataclass(frozen=True)
class OrderbookUnit:
    ask_price: float
    bid_price: float
    ask_size: float
    bid_size: float


@dataclass(frozen=True)
class Orderbook:
    market: str
    timestamp: int | None
    total_ask_size: float
    total_bid_size: float
    orderbook_units: list[OrderbookUnit] = field(default_factory=list)
    level: float | None = None


@dataclass(frozen=True)
class Trade:
    market: str
    trade_price: float
    trade_volume: float
    ask_bid: str | None
    trade_date_utc: str | None
    trade_time_utc: str | None
    timestamp: int | None
    sequential_id: int | None


@dataclass(frozen=True)
class Balance:
    currency: str
    balance: float
    locked: float
    avg_buy_price: float
    avg_buy_price_modified: bool
    unit_currency: str | None = None


@dataclass(frozen=True)
class OrderChance:
    market: str
    bid_fee: float | None
    ask_fee: float | None
    maker_bid_fee: float | None
    maker_ask_fee: float | None
    bid_types: list[str]
    ask_types: list[str]
    bid_balance: float | None
    ask_balance: float | None
    bid_currency: str | None
    ask_currency: str | None
    min_total: float | None
    max_total: float | None


@dataclass(frozen=True)
class Order:
    uuid: str
    market: str
    side: str
    ord_type: str
    state: str
    price: float | None
    volume: float | None
    remaining_volume: float | None
    reserved_fee: float | None
    remaining_fee: float | None
    paid_fee: float | None
    locked: float | None
    executed_volume: float | None
    trades_count: int | None
    created_at: str | None
    time_in_force: str | None = None
    identifier: str | None = None
