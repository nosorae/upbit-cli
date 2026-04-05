from __future__ import annotations

from contextlib import contextmanager

from click.testing import CliRunner

from upbit_cli.api.types import Balance, Candle, OrderChance, Ticker
from upbit_cli.cli.main import cli


@contextmanager
def _fake_client(*, require_auth: bool = False):
    del require_auth
    yield object()


def test_help_lists_new_subcommands() -> None:
    runner = CliRunner()

    result = runner.invoke(cli, ["--help"])

    assert result.exit_code == 0
    assert "bars" in result.output
    assert "order-chance" in result.output
    assert "balance" in result.output
    assert "buy" in result.output


def test_bars_supports_command_level_format(monkeypatch) -> None:
    class FakeQuotationApi:
        def __init__(self, _client: object) -> None:
            pass

        def get_candles_minutes(self, market: str, *, unit: int, count: int) -> list[Candle]:
            assert market == "KRW-BTC"
            assert unit == 1
            assert count == 1
            return [
                Candle(
                    market="KRW-BTC",
                    candle_date_time_utc="2026-04-01T00:00:00",
                    candle_date_time_kst="2026-04-01T09:00:00",
                    opening_price=100.0,
                    high_price=105.0,
                    low_price=99.0,
                    trade_price=104.0,
                    candle_acc_trade_price=10000.0,
                    candle_acc_trade_volume=5.0,
                    unit=1,
                    timestamp=1775000000000,
                )
            ]

    monkeypatch.setattr("upbit_cli.cli.quote.open_client", _fake_client)
    monkeypatch.setattr("upbit_cli.cli.quote.QuotationApi", FakeQuotationApi)
    runner = CliRunner()

    result = runner.invoke(cli, ["bars", "KRW-BTC", "--count", "1", "--format", "json"])

    assert result.exit_code == 0
    assert '"market": "KRW-BTC"' not in result.output
    assert '"market":"KRW-BTC"' in result.output


def test_global_format_option_still_works(monkeypatch) -> None:
    class FakeQuotationApi:
        def __init__(self, _client: object) -> None:
            pass

        def get_ticker(self, market: str) -> Ticker:
            assert market == "KRW-BTC"
            return Ticker(
                market=market,
                trade_price=100.0,
                signed_change_price=1.0,
                signed_change_rate=0.01,
                high_price=101.0,
                low_price=99.0,
                acc_trade_price_24h=100000.0,
                acc_trade_volume_24h=1000.0,
                timestamp=1775000000000,
            )

    monkeypatch.setattr("upbit_cli.cli.quote.open_client", _fake_client)
    monkeypatch.setattr("upbit_cli.cli.quote.QuotationApi", FakeQuotationApi)
    runner = CliRunner()

    result = runner.invoke(cli, ["--format", "json", "ticker", "KRW-BTC"])

    assert result.exit_code == 0
    assert '"trade_price":100.0' in result.output


def test_order_chance_returns_json(monkeypatch) -> None:
    class FakeExchangeApi:
        def __init__(self, _client: object) -> None:
            pass

        def get_order_chance(self, market: str) -> OrderChance:
            assert market == "KRW-ETH"
            return OrderChance(
                market="KRW-ETH",
                bid_fee=0.0005,
                ask_fee=0.0005,
                maker_bid_fee=0.0002,
                maker_ask_fee=0.0002,
                bid_types=["limit", "price", "best"],
                ask_types=["limit", "market", "best"],
                bid_balance=100000.0,
                ask_balance=1.0,
                bid_currency="KRW",
                ask_currency="ETH",
                min_total=5000.0,
                max_total=None,
            )

    monkeypatch.setattr("upbit_cli.cli.account.open_client", _fake_client)
    monkeypatch.setattr("upbit_cli.cli.account.ExchangeApi", FakeExchangeApi)
    runner = CliRunner()

    result = runner.invoke(cli, ["order-chance", "KRW-ETH", "--format", "json"])

    assert result.exit_code == 0
    assert '"min_total":5000.0' in result.output
    assert '"bid_types":["limit","price","best"]' in result.output


def test_balance_returns_json(monkeypatch) -> None:
    class FakeExchangeApi:
        def __init__(self, _client: object) -> None:
            pass

        def get_balances(self) -> list[Balance]:
            return [
                Balance(
                    currency="KRW",
                    balance=100000.0,
                    locked=0.0,
                    avg_buy_price=0.0,
                    avg_buy_price_modified=False,
                    unit_currency="KRW",
                )
            ]

    monkeypatch.setattr("upbit_cli.cli.account.open_client", _fake_client)
    monkeypatch.setattr("upbit_cli.cli.account.ExchangeApi", FakeExchangeApi)
    runner = CliRunner()

    result = runner.invoke(cli, ["balance", "--format", "json"])

    assert result.exit_code == 0
    assert '"currency":"KRW"' in result.output


def test_buy_requires_confirm() -> None:
    runner = CliRunner()

    result = runner.invoke(
        cli,
        [
            "buy",
            "KRW-BTC",
            "--price",
            "100000000",
            "--volume",
            "0.001",
            "--type",
            "limit",
        ],
    )

    assert result.exit_code != 0
    assert "--confirm" in result.output
