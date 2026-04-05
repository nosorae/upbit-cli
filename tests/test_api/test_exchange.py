from __future__ import annotations

import httpx

from upbit_cli.api.auth import JWTBuilder
from upbit_cli.api.client import UpbitClient
from upbit_cli.api.exchange import ExchangeApi
from upbit_cli.config import UpbitConfig


class StaticJWTBuilder(JWTBuilder):
    def build_auth_header(self, query=None):  # type: ignore[override]
        del query
        return {"Authorization": "Bearer test-token"}


def test_get_order_chance_extracts_minimum_and_fees() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/orders/chance"
        assert request.headers["Authorization"] == "Bearer test-token"
        return httpx.Response(
            200,
            json={
                "bid_fee": "0.0005",
                "ask_fee": "0.0005",
                "maker_bid_fee": "0.0002",
                "maker_ask_fee": "0.0002",
                "bid_types": ["limit", "price", "best"],
                "ask_types": ["limit", "market", "best"],
                "market": {
                    "id": "KRW-ETH",
                    "bid": {"currency": "KRW", "min_total": "5000"},
                    "ask": {"currency": "ETH", "min_total": "5000"},
                },
                "bid_account": {"currency": "KRW", "balance": "120000.5"},
                "ask_account": {"currency": "ETH", "balance": "0.35"},
            },
        )

    config = UpbitConfig(access_key="a", secret_key="b", base_url="https://api.upbit.com")
    with UpbitClient(
        config,
        transport=httpx.MockTransport(handler),
        jwt_builder=StaticJWTBuilder(config),
    ) as client:
        api = ExchangeApi(client)
        chance = api.get_order_chance("KRW-ETH")

    assert chance.market == "KRW-ETH"
    assert chance.bid_fee == 0.0005
    assert chance.maker_ask_fee == 0.0002
    assert chance.min_total == 5000.0
    assert chance.bid_types == ["limit", "price", "best"]


def test_get_order_chance_falls_back_to_nested_order_types() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/orders/chance"
        return httpx.Response(
            200,
            json={
                "bid_fee": "0.0005",
                "ask_fee": "0.0005",
                "maker_bid_fee": "0.0005",
                "maker_ask_fee": "0.0005",
                "market": {
                    "id": "KRW-ETH",
                    "bid": {"currency": "KRW", "min_total": "5000"},
                    "ask": {"currency": "ETH", "min_total": "5000"},
                    "bid_types": ["best_fok", "best_ioc", "limit", "price"],
                    "ask_types": ["best_fok", "best_ioc", "limit", "market"],
                },
                "bid_account": {"currency": "KRW", "balance": "120000.5"},
                "ask_account": {"currency": "ETH", "balance": "0.35"},
            },
        )

    config = UpbitConfig(access_key="a", secret_key="b", base_url="https://api.upbit.com")
    with UpbitClient(
        config,
        transport=httpx.MockTransport(handler),
        jwt_builder=StaticJWTBuilder(config),
    ) as client:
        api = ExchangeApi(client)
        chance = api.get_order_chance("KRW-ETH")

    assert chance.bid_types == ["best_fok", "best_ioc", "limit", "price"]
    assert chance.ask_types == ["best_fok", "best_ioc", "limit", "market"]


def test_create_order_posts_and_parses_order() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/orders"
        payload = request.read().decode("utf-8")
        assert '"market":"KRW-BTC"' in payload
        assert '"side":"bid"' in payload
        return httpx.Response(
            201,
            json={
                "uuid": "order-1",
                "market": "KRW-BTC",
                "side": "bid",
                "ord_type": "limit",
                "state": "wait",
                "price": "100000000",
                "volume": "0.001",
                "remaining_volume": "0.001",
                "reserved_fee": "50",
                "remaining_fee": "50",
                "paid_fee": "0",
                "locked": "100050",
                "executed_volume": "0",
                "trades_count": 0,
                "created_at": "2026-04-01T09:00:00+09:00",
            },
        )

    config = UpbitConfig(access_key="a", secret_key="b", base_url="https://api.upbit.com")
    with UpbitClient(
        config,
        transport=httpx.MockTransport(handler),
        jwt_builder=StaticJWTBuilder(config),
    ) as client:
        api = ExchangeApi(client)
        order = api.create_order(
            market="KRW-BTC",
            side="bid",
            ord_type="limit",
            price="100000000",
            volume="0.001",
        )

    assert order.uuid == "order-1"
    assert order.state == "wait"
    assert order.volume == 0.001
