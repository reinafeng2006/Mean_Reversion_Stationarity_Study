"""Sequential, resumable price acquisition for development industries only."""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd

from data.download_prices import download_stock_daily

DownloadFunction = Callable[..., dict[str, Any]]


def acquisition_universe(universe: pd.DataFrame) -> tuple[list[str], pd.DataFrame]:
    """Return sorted Sina-available tickers and provider-unavailable records."""

    required = {"ticker", "sina_available", "provider", "adjustment"}
    missing = required - set(universe.columns)
    if missing:
        raise ValueError(f"Development universe missing columns: {sorted(missing)}")
    if universe["ticker"].duplicated().any():
        raise ValueError("Development acquisition tickers must be unique")
    available_mask = universe["sina_available"].astype("boolean").fillna(False)
    available = universe[available_mask]
    if not available["provider"].eq("sina").all():
        raise ValueError("Development acquisition requires uniform Sina provider")
    if not available["adjustment"].eq("qfq").all():
        raise ValueError("Development acquisition requires uniform qfq adjustment")
    return sorted(available["ticker"].tolist()), universe[~available_mask].copy()


def atomic_csv(frame: pd.DataFrame, path: Path) -> None:
    """Write a CSV checkpoint atomically."""

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.csv")
    frame.to_csv(temporary, index=False)
    temporary.replace(path)


def acquire_sequentially(
    tickers: list[str],
    checkpoint_path: Path,
    *,
    downloader: DownloadFunction = download_stock_daily,
    delay_seconds: float = 5.0,
    sleep: Callable[[float], None] = time.sleep,
) -> pd.DataFrame:
    """Download sequentially and checkpoint every ticker status."""

    if delay_seconds < 0:
        raise ValueError("delay_seconds cannot be negative")
    records: list[dict[str, Any]] = []
    for index, ticker in enumerate(tickers):
        status = downloader(
            ticker,
            start_date="2015-01-01",
            end_date=None,
            provider="sina",
            adjustment="qfq",
            output_dir="data/raw/prices/sina",
            force=False,
            max_retries=3,
            backoff_seconds=5.0,
        )
        records.append(status)
        atomic_csv(pd.DataFrame(records), checkpoint_path)
        if index < len(tickers) - 1:
            sleep(delay_seconds)
    return pd.DataFrame(records)


def render_report(statuses: pd.DataFrame, unavailable: pd.DataFrame) -> str:
    """Render a technical acquisition report without research outcomes."""

    success = statuses["success"].fillna(False) if not statuses.empty else pd.Series()
    cached = statuses["cached"].fillna(False) if not statuses.empty else pd.Series()
    return f"""# Stage VIII Development Price Acquisition

- Requested Sina-available development securities: {len(statuses):,}.
- Successful or cached: {int(success.sum()):,}.
- Failed: {int((~success.astype(bool)).sum()):,}.
- Cache hits: {int(cached.sum()):,}.
- Provider-unavailable economic members not requested: {len(unavailable):,}.
- Provider: `sina` only.
- Adjustment: `qfq` only.
- Start date: `2015-01-01`.
- End date: open-ended endpoint maximum.
- Requests: sequential with five-second pacing and three retries.

This is technical acquisition accounting. No return, relationship, stationarity,
signal, or performance outcome was calculated or inspected.
"""


def run_repository(root: Path = Path(".")) -> pd.DataFrame:
    """Acquire every Sina-available member of the guarded development scope."""

    universe = pd.read_parquet(
        root / "data/intermediate/cross_industry/development_universe.parquet"
    )
    tickers, unavailable = acquisition_universe(universe)
    diagnostics = root / "outputs/diagnostics/cross_industry"
    checkpoint = diagnostics / "development_price_acquisition.csv"
    statuses = acquire_sequentially(tickers, checkpoint)
    report = diagnostics / "development_price_acquisition.md"
    report.write_text(render_report(statuses, unavailable), encoding="utf-8")
    return statuses


def main() -> None:
    """Run guarded development-only acquisition."""

    statuses = run_repository()
    print(statuses[["success", "cached"]].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
