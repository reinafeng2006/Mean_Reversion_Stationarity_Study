from __future__ import annotations

from pathlib import Path

import pandas as pd

from cross_industry.build_panel import (
    build_development_panel,
    validate_development_panel,
)


def test_build_development_panel_ignores_unrelated_files(tmp_path: Path) -> None:
    universe = pd.DataFrame(
        {
            "ticker": ["000001.SZ", "000002.SZ"],
            "name": ["A", "B"],
            "exchange": ["SZ", "SZ"],
            "listing_date": pd.to_datetime(["2000-01-01", "2001-01-01"]),
            "c1_name": ["C1", "C1"],
            "c2_name": ["C2", "C2"],
            "c3_name": ["C3", "C3"],
            "sina_available": [True, False],
        }
    )
    dates = pd.to_datetime(["2020-01-02", "2020-01-03"])
    frame = pd.DataFrame(
        {
            "date": dates,
            "ticker": "000001.SZ",
            "open": [1.0, 1.1],
            "high": [1.2, 1.3],
            "low": [0.9, 1.0],
            "close": [1.1, 1.2],
            "volume": [100, 100],
            "amount": [1000.0, 1100.0],
            "outstanding_share": [10000.0, 10000.0],
            "turnover": [0.01, 0.01],
            "provider": "sina",
            "adjustment": "qfq",
        }
    )
    frame.to_parquet(tmp_path / "000001.SZ.parquet", index=False)
    unrelated = frame.assign(ticker="600000.SH")
    unrelated.to_parquet(tmp_path / "600000.SH.parquet", index=False)
    panel = build_development_panel(tmp_path, universe)
    assert panel["ticker"].unique().tolist() == ["000001.SZ"]
    assert {"c1_name", "c2_name", "c3_name"}.issubset(panel.columns)

    calendar = pd.DataFrame({"date": dates, "is_trading_day": True})
    diagnostics = validate_development_panel(panel, calendar, universe)
    assert diagnostics["calendar_violations_within_coverage"] == 0
    assert diagnostics["post_calendar_coverage_observations"] == 0
    assert diagnostics["missing_expected_tickers"] == []
