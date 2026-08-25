from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from data.build_panel import build_clean_panel, ohlc_inconsistency_mask


def _price_frame(ticker: str) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-02", "2024-01-03"]),
            "ticker": [ticker, ticker],
            "open": [10.0, 10.5],
            "high": [11.0, 11.0],
            "low": [9.5, 10.0],
            "close": [10.5, 10.2],
            "volume": [100.0, 110.0],
            "amount": [1000.0, 1122.0],
            "outstanding_share": [10000.0, 10000.0],
            "turnover": [0.01, 0.011],
            "provider": ["sina", "sina"],
            "adjustment": ["qfq", "qfq"],
        }
    )


def _metadata() -> pd.DataFrame:
    tickers = [f"{value:06d}.SZ" for value in range(1, 64)]
    return pd.DataFrame(
        {
            "ticker": tickers,
            "name": [f"Stock {value}" for value in range(63)],
            "exchange": ["SZ"] * 63,
            "listing_date": pd.Timestamp("2000-01-01"),
            "universe_member": True,
            "sina_available": [True] * 59 + [False] * 4,
        }
    )


def test_build_clean_panel_is_long_sorted_and_metadata_enriched(
    tmp_path: Path,
) -> None:
    metadata = _metadata()
    for ticker in metadata.loc[metadata["sina_available"], "ticker"]:
        _price_frame(ticker).to_parquet(tmp_path / f"{ticker}.parquet", index=False)

    panel = build_clean_panel(tmp_path, metadata)

    assert len(panel) == 118
    assert panel["ticker"].nunique() == 59
    assert not panel.duplicated(["ticker", "date"]).any()
    assert panel.equals(panel.sort_values(["ticker", "date"]).reset_index(drop=True))
    assert panel[["name", "exchange", "listing_date"]].notna().all().all()


def test_build_clean_panel_rejects_nonuniform_provider(tmp_path: Path) -> None:
    metadata = _metadata()
    for ticker in metadata.loc[metadata["sina_available"], "ticker"]:
        frame = _price_frame(ticker)
        if ticker == "000001.SZ":
            frame["provider"] = "other"
        frame.to_parquet(tmp_path / f"{ticker}.parquet", index=False)

    with pytest.raises(ValueError, match="Provider must uniformly"):
        build_clean_panel(tmp_path, metadata)


def test_ohlc_inconsistency_detection() -> None:
    frame = pd.DataFrame(
        {
            "open": [10.0, 10.0],
            "high": [11.0, 9.0],
            "low": [9.0, 8.0],
            "close": [10.5, 10.0],
        }
    )

    assert ohlc_inconsistency_mask(frame).tolist() == [False, True]
