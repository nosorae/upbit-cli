from __future__ import annotations

import httpx

from upbit_cli.api.client import UpbitClient
from upbit_cli.api.quotation import QuotationApi
from upbit_cli.config import UpbitConfig


def test_get_candles_minutes_parses_official_fields() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/candles/minutes/1"
        assert request.url.params["market"] == "KRW-BTC"
        return httpx.Response(
            200,
            json=[
                {
                    "market": "KRW-BTC",
                    "candle_date_time_utc": "2026-04-01T00:00:00",
                    "candle_date_time_kst": "2026-04-01T09:00:00",
                    "opening_price": 100.0,
                    "high_price": 110.0,
                    "low_price": 95.0,
                    "trade_price": 105.0,
                    "candle_acc_trade_price": 1000000.0,
                    "candle_acc_trade_volume": 12.5,
                    "timestamp": 1775000000000,
                }
            ],
            headers={"Remaining-Req": "group=quotation; min=599; sec=9"},
        )

    config = UpbitConfig(base_url="https://api.upbit.com")
    with UpbitClient(config, transport=httpx.MockTransport(handler)) as client:
        api = QuotationApi(client)
        candles = api.get_candles_minutes("KRW-BTC", unit=1, count=1)

    assert len(candles) == 1
    assert candles[0].market == "KRW-BTC"
    assert candles[0].trade_price == 105.0
    assert candles[0].unit == 1


def test_get_orderbook_parses_units() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/orderbook"
        return httpx.Response(
            200,
            json=[
                {
                    "market": "KRW-ETH",
                    "timestamp": 1775000000000,
                    "total_ask_size": 10.5,
                    "total_bid_size": 12.7,
                    "orderbook_units": [
                        {
                            "ask_price": 1000.0,
                            "bid_price": 999.0,
                            "ask_size": 1.25,
                            "bid_size": 2.5,
                        }
                    ],
                }
            ],
        )

    config = UpbitConfig(base_url="https://api.upbit.com")
    with UpbitClient(config, transport=httpx.MockTransport(handler)) as client:
        api = QuotationApi(client)
        orderbook = api.get_orderbook("KRW-ETH")

    assert orderbook.market == "KRW-ETH"
    assert len(orderbook.orderbook_units) == 1
    assert orderbook.orderbook_units[0].bid_price == 999.0
