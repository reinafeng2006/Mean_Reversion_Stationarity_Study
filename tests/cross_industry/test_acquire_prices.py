from __future__ import annotations

from pathlib import Path

import pandas as pd

from cross_industry.acquire_prices import acquire_sequentially, acquisition_universe


def test_acquisition_universe_excludes_provider_unavailable() -> None:
    universe = pd.DataFrame(
        {
            "ticker": ["000001.SZ", "000002.SZ"],
            "sina_available": [True, False],
            "provider": ["sina", "sina"],
            "adjustment": ["qfq", "qfq"],
        }
    )
    tickers, unavailable = acquisition_universe(universe)
    assert tickers == ["000001.SZ"]
    assert unavailable["ticker"].tolist() == ["000002.SZ"]


def test_acquisition_is_sequential_and_uses_frozen_arguments(tmp_path: Path) -> None:
    calls: list[tuple[str, dict[str, object]]] = []
    sleeps: list[float] = []

    def downloader(ticker: str, **kwargs: object) -> dict[str, object]:
        calls.append((ticker, kwargs))
        return {"ticker": ticker, "success": True, "cached": False, "rows": 1}

    result = acquire_sequentially(
        ["000001.SZ", "600000.SH"],
        tmp_path / "checkpoint.csv",
        downloader=downloader,
        delay_seconds=5.0,
        sleep=sleeps.append,
    )
    assert [item[0] for item in calls] == ["000001.SZ", "600000.SH"]
    assert sleeps == [5.0]
    assert all(item[1]["provider"] == "sina" for item in calls)
    assert all(item[1]["adjustment"] == "qfq" for item in calls)
    assert all(item[1]["end_date"] is None for item in calls)
    assert len(pd.read_csv(tmp_path / "checkpoint.csv")) == 2
    assert result["success"].all()
