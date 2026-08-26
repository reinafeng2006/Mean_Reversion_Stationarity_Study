from __future__ import annotations

from unittest.mock import Mock, call

import pandas as pd
import pytest

from data import download_prices


def _sina_frame(dates=("2024-01-02", "2024-01-03")) -> pd.DataFrame:
    count = len(dates)
    return pd.DataFrame(
        {
            "date": list(dates),
            "open": [10.0, 10.2][:count],
            "high": [10.4, 10.5][:count],
            "low": [9.9, 10.0][:count],
            "close": [10.1, 10.3][:count],
            "volume": [1000.0, 1200.0][:count],
            "amount": [10100.0, 12360.0][:count],
            "outstanding_share": [1_000_000.0, 1_000_000.0][:count],
            "turnover": [0.001, 0.0012][:count],
        }
    )


@pytest.mark.parametrize(
    ("ticker", "expected"),
    [("000001.SZ", "sz000001"), ("600519.SH", "sh600519")],
)
def test_ticker_conversion_for_sina(ticker: str, expected: str) -> None:
    assert download_prices.ticker_to_akshare_symbol(ticker, provider="sina") == expected


@pytest.mark.parametrize("ticker", ["000001", "430047.BJ"])
def test_ticker_conversion_rejects_unsupported_ticker(ticker: str) -> None:
    with pytest.raises(ValueError, match="Invalid A-share ticker"):
        download_prices.ticker_to_akshare_symbol(ticker)


def test_provider_cannot_fall_back() -> None:
    with pytest.raises(ValueError, match="only 'sina' is allowed"):
        download_prices.ticker_to_akshare_symbol("000001.SZ", provider="eastmoney")


def test_output_schema_and_sina_call(monkeypatch, tmp_path) -> None:
    client = Mock(return_value=_sina_frame())
    monkeypatch.setattr(download_prices.ak, "stock_zh_a_daily", client)
    status = download_prices.download_stock_daily(
        "000001.SZ",
        "2024-01-02",
        "2024-01-03",
        provider="sina",
        adjustment="qfq",
        output_dir=tmp_path,
        backoff_seconds=0,
    )
    assert status["success"] is True
    assert status["provider"] == "sina"
    assert status["adjustment"] == "qfq"
    saved = pd.read_parquet(tmp_path / "000001.SZ.parquet")
    assert list(saved.columns) == download_prices.OUTPUT_COLUMNS
    assert pd.api.types.is_datetime64_any_dtype(saved["date"])
    assert saved["date"].is_monotonic_increasing
    assert saved["ticker"].eq("000001.SZ").all()
    assert saved["provider"].eq("sina").all()
    assert saved["adjustment"].eq("qfq").all()
    client.assert_called_once_with(
        symbol="sz000001",
        start_date="20240102",
        end_date="20240103",
        adjust="qfq",
    )


def test_open_ended_request_uses_sina_maximum(monkeypatch, tmp_path) -> None:
    client = Mock(return_value=_sina_frame())
    monkeypatch.setattr(download_prices.ak, "stock_zh_a_daily", client)
    status = download_prices.download_stock_daily(
        "600519.SH",
        start_date="2015-01-01",
        end_date=None,
        output_dir=tmp_path,
        backoff_seconds=0,
    )
    assert status["success"] is True
    client.assert_called_once_with(
        symbol="sh600519",
        start_date="20150101",
        end_date=download_prices.SINA_OPEN_END_DATE,
        adjust="qfq",
    )


def test_duplicate_dates_are_rejected(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(
        download_prices.ak,
        "stock_zh_a_daily",
        Mock(return_value=_sina_frame(("2024-01-02", "2024-01-02"))),
    )
    status = download_prices.download_stock_daily(
        "000001.SZ",
        "2024-01-02",
        "2024-01-03",
        output_dir=tmp_path,
        backoff_seconds=0,
    )
    assert status["success"] is False
    assert "duplicate dates" in status["error"]
    assert not (tmp_path / "000001.SZ.parquet").exists()


def test_existing_open_ended_file_skips_download(monkeypatch, tmp_path) -> None:
    existing = download_prices.normalize_price_frame(_sina_frame(), ticker="000001.SZ")
    existing.to_parquet(tmp_path / "000001.SZ.parquet", index=False)
    client = Mock(side_effect=AssertionError("AKShare should not be called"))
    monkeypatch.setattr(download_prices.ak, "stock_zh_a_daily", client)
    status = download_prices.download_stock_daily(
        "000001.SZ",
        "2024-01-02",
        end_date=None,
        output_dir=tmp_path,
    )
    assert status["success"] is True
    assert status["cached"] is True
    assert status["rows"] == 2
    assert status["start_date"] == "2024-01-02"
    assert status["end_date"] == "2024-01-03"
    client.assert_not_called()


def test_retry_uses_exponential_backoff(monkeypatch, tmp_path) -> None:
    client = Mock(
        side_effect=[ConnectionError("one"), ConnectionError("two"), _sina_frame()]
    )
    sleeper = Mock()
    monkeypatch.setattr(download_prices.ak, "stock_zh_a_daily", client)
    monkeypatch.setattr(download_prices.time, "sleep", sleeper)
    status = download_prices.download_stock_daily(
        "000001.SZ",
        "2024-01-02",
        "2024-01-03",
        output_dir=tmp_path,
        max_retries=3,
        backoff_seconds=2,
    )
    assert status["success"] is True
    assert client.call_count == 3
    assert sleeper.call_args_list == [call(2), call(4)]


def test_batch_is_sequential_and_delayed(monkeypatch) -> None:
    downloader = Mock(
        side_effect=[
            {"ticker": "000001.SZ", "success": True, "error": None},
            {"ticker": "600519.SH", "success": True, "error": None},
        ]
    )
    sleeper = Mock()
    monkeypatch.setattr(download_prices, "download_stock_daily", downloader)
    monkeypatch.setattr(download_prices.time, "sleep", sleeper)
    statuses = download_prices.download_stock_daily_batch(
        ["000001.SZ", "600519.SH"],
        delay_seconds=3,
    )
    assert len(statuses) == 2
    assert downloader.call_args_list == [
        call("000001.SZ", start_date="2015-01-01", end_date=None),
        call("600519.SH", start_date="2015-01-01", end_date=None),
    ]
    sleeper.assert_called_once_with(3)
