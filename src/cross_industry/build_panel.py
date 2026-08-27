"""Build development-only clean prices and daily features for Stage VIII."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from data.build_features import build_daily_features, validate_daily_features
from data.build_panel import PRICE_COLUMNS, ohlc_inconsistency_mask

PATH_COLUMNS = ["c1_name", "c2_name", "c3_name"]
METADATA_COLUMNS = [
    "ticker",
    "name",
    "exchange",
    "listing_date",
    *PATH_COLUMNS,
]


def build_development_panel(price_dir: Path, universe: pd.DataFrame) -> pd.DataFrame:
    """Build observed-only prices for Sina-available development members."""

    metadata = universe.copy()
    metadata["listing_date"] = pd.to_datetime(metadata["listing_date"], errors="raise")
    available_mask = metadata["sina_available"].astype("boolean").fillna(False)
    available = metadata.loc[available_mask, "ticker"].sort_values()
    frames: list[pd.DataFrame] = []
    missing_files: list[str] = []
    for ticker in available:
        path = price_dir / f"{ticker}.parquet"
        if not path.exists():
            missing_files.append(ticker)
            continue
        frame = pd.read_parquet(path)
        missing_columns = sorted(set(PRICE_COLUMNS) - set(frame.columns))
        if missing_columns:
            raise ValueError(f"{path.name} lacks columns {missing_columns}")
        frame = frame[PRICE_COLUMNS].copy()
        frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.normalize()
        if not frame["ticker"].astype(str).eq(ticker).all():
            raise ValueError(f"Ticker values do not match file name: {path.name}")
        frames.append(frame)
    if missing_files:
        raise FileNotFoundError(f"Missing development price files: {missing_files}")
    if not frames:
        raise ValueError("No development price files were loaded")

    prices = pd.concat(frames, ignore_index=True)
    if prices.duplicated(["ticker", "date"]).any():
        raise ValueError("Development inputs contain duplicate ticker-date rows")
    if set(prices["provider"].dropna().unique()) != {"sina"}:
        raise ValueError("Development provider must uniformly equal sina")
    if set(prices["adjustment"].dropna().unique()) != {"qfq"}:
        raise ValueError("Development adjustment must uniformly equal qfq")

    panel = prices.merge(
        metadata[METADATA_COLUMNS], on="ticker", how="left", validate="many_to_one"
    )
    if panel[METADATA_COLUMNS[1:]].isna().any().any():
        raise ValueError("Development metadata did not resolve for every price row")
    ordered = [
        "date",
        "ticker",
        "name",
        "exchange",
        "listing_date",
        *PATH_COLUMNS,
        *PRICE_COLUMNS[2:],
    ]
    return panel[ordered].sort_values(["ticker", "date"]).reset_index(drop=True)


def validate_development_panel(
    panel: pd.DataFrame, calendar: pd.DataFrame, universe: pd.DataFrame
) -> dict[str, object]:
    """Validate development panel without filtering or filling observations."""

    trading_dates = set(
        pd.to_datetime(calendar.loc[calendar["is_trading_day"], "date"]).dt.normalize()
    )
    calendar_max = pd.to_datetime(calendar["date"], errors="raise").dt.normalize().max()
    ohlc = ["open", "high", "low", "close"]
    available_mask = universe["sina_available"].astype("boolean").fillna(False)
    expected_tickers = set(universe.loc[available_mask, "ticker"])
    actual_tickers = set(panel["ticker"])
    diagnostics: dict[str, object] = {
        "rows": len(panel),
        "tickers": panel["ticker"].nunique(),
        "date_min": panel["date"].min(),
        "date_max": panel["date"].max(),
        "duplicate_ticker_date": int(panel.duplicated(["ticker", "date"]).sum()),
        "missing_ohlc": int(panel[ohlc].isna().sum().sum()),
        "non_positive_ohlc": int(panel[ohlc].le(0).sum().sum()),
        "ohlc_inconsistency": int(ohlc_inconsistency_mask(panel).sum()),
        "calendar_violations_within_coverage": int(
            ((panel["date"] <= calendar_max) & ~panel["date"].isin(trading_dates)).sum()
        ),
        "post_calendar_coverage_observations": int(
            (panel["date"] > calendar_max).sum()
        ),
        "calendar_coverage_end": calendar_max,
        "pre_listing_observations": int((panel["date"] < panel["listing_date"]).sum()),
        "missing_expected_tickers": sorted(expected_tickers - actual_tickers),
        "unexpected_tickers": sorted(actual_tickers - expected_tickers),
        "provider_values": sorted(panel["provider"].dropna().unique().tolist()),
        "adjustment_values": sorted(panel["adjustment"].dropna().unique().tolist()),
    }
    hard_failures = [
        diagnostics["duplicate_ticker_date"],
        diagnostics["missing_ohlc"],
        diagnostics["non_positive_ohlc"],
        diagnostics["ohlc_inconsistency"],
        diagnostics["calendar_violations_within_coverage"],
        diagnostics["pre_listing_observations"],
        len(diagnostics["missing_expected_tickers"]),
        len(diagnostics["unexpected_tickers"]),
    ]
    if any(hard_failures):
        raise ValueError(f"Development panel validation failed: {diagnostics}")
    return diagnostics


def atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    """Write a Parquet artifact atomically."""

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.parquet")
    frame.to_parquet(temporary, index=False)
    temporary.replace(path)


def run_repository(root: Path = Path(".")) -> dict[str, object]:
    """Build development clean-price and feature panels."""

    universe = pd.read_parquet(
        root / "data/intermediate/cross_industry/development_universe.parquet"
    )
    calendar = pd.read_parquet(
        root / "data/processed/panels/a_share_trading_calendar.parquet"
    )
    panel = build_development_panel(root / "data/raw/prices/sina", universe)
    diagnostics = validate_development_panel(panel, calendar, universe)
    features = build_daily_features(panel)
    feature_diagnostics = validate_daily_features(features)
    output_root = root / "data/processed/cross_industry"
    atomic_parquet(panel, output_root / "development_prices_clean.parquet")
    atomic_parquet(features, output_root / "development_daily_features.parquet")
    result = {
        **diagnostics,
        "missing_log_returns": feature_diagnostics["log_return_missing_count"],
        "outcomes_inspected": False,
    }
    report = root / "outputs/diagnostics/cross_industry/development_panel.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(
        json.dumps(result, default=str, indent=2) + "\n", encoding="utf-8"
    )
    return result


def main() -> None:
    """Build repository development panels."""

    print(json.dumps(run_repository(), default=str, indent=2))


if __name__ == "__main__":
    main()
