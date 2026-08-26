"""Build the observed-only clean master price panel."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

DEFAULT_PRICE_DIR = Path("data/raw/prices/sina")
DEFAULT_METADATA = Path(
    "data/intermediate/universe/pharma_chemical_preparations_availability.parquet"
)
DEFAULT_CALENDAR = Path("data/processed/panels/a_share_trading_calendar.parquet")
DEFAULT_OUTPUT = Path("data/processed/panels/pharma_prices_clean.parquet")

PRICE_COLUMNS = [
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "amount",
    "outstanding_share",
    "turnover",
    "provider",
    "adjustment",
]
PANEL_COLUMNS = [
    "date",
    "ticker",
    "name",
    "exchange",
    "listing_date",
    *PRICE_COLUMNS[2:],
]


def ohlc_inconsistency_mask(frame: pd.DataFrame) -> pd.Series:
    """Flag rows that violate standard OHLC range relationships."""

    high_floor = frame[["open", "low", "close"]].max(axis=1)
    low_ceiling = frame[["open", "high", "close"]].min(axis=1)
    return (frame["high"] < high_floor) | (frame["low"] > low_ceiling)


def build_clean_panel(
    price_dir: Path,
    metadata: pd.DataFrame,
) -> pd.DataFrame:
    """Concatenate validated provider files and attach verified metadata."""

    metadata = metadata.copy()
    metadata["ticker"] = metadata["ticker"].astype(str)
    metadata["listing_date"] = pd.to_datetime(metadata["listing_date"], errors="raise")
    if len(metadata) != 63 or metadata["ticker"].nunique() != 63:
        raise ValueError("Expected the frozen 63-stock economic universe")
    available = metadata.loc[metadata["sina_available"], "ticker"].sort_values()
    if len(available) != 59:
        raise ValueError("Expected exactly 59 Sina-available stocks")

    paths = sorted(price_dir.glob("*.parquet"))
    path_tickers = {path.stem for path in paths}
    if path_tickers != set(available):
        missing = sorted(set(available) - path_tickers)
        extra = sorted(path_tickers - set(available))
        raise ValueError(
            f"Price-file coverage mismatch; missing={missing}, extra={extra}"
        )

    frames = []
    for path in paths:
        frame = pd.read_parquet(path)
        missing_columns = sorted(set(PRICE_COLUMNS) - set(frame.columns))
        if missing_columns:
            raise ValueError(f"{path.name} lacks columns {missing_columns}")
        frame = frame[PRICE_COLUMNS].copy()
        frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.normalize()
        frame["ticker"] = frame["ticker"].astype(str)
        if not frame["ticker"].eq(path.stem).all():
            raise ValueError(f"Ticker values do not match file name: {path.name}")
        frames.append(frame)

    prices = pd.concat(frames, ignore_index=True)
    if prices.duplicated(["ticker", "date"]).any():
        raise ValueError("Raw inputs contain duplicate (ticker, date) observations")
    if set(prices["provider"].dropna().unique()) != {"sina"}:
        raise ValueError("Provider must uniformly equal 'sina'")
    if set(prices["adjustment"].dropna().unique()) != {"qfq"}:
        raise ValueError("Adjustment must uniformly equal 'qfq'")
    if prices[["provider", "adjustment"]].isna().any().any():
        raise ValueError("Provider or adjustment metadata is missing")

    lookup = metadata[["ticker", "name", "exchange", "listing_date"]]
    panel = prices.merge(lookup, on="ticker", how="left", validate="many_to_one")
    if panel[["name", "exchange", "listing_date"]].isna().any().any():
        raise ValueError("Verified metadata did not resolve for every price row")
    return panel[PANEL_COLUMNS].sort_values(["ticker", "date"]).reset_index(drop=True)


def validate_clean_panel(
    panel: pd.DataFrame,
    calendar: pd.DataFrame,
    metadata: pd.DataFrame,
) -> dict[str, object]:
    """Return non-mutating panel quality diagnostics."""

    calendar_dates = set(
        pd.to_datetime(calendar.loc[calendar["is_trading_day"], "date"]).dt.normalize()
    )
    ohlc = ["open", "high", "low", "close"]
    missing_ohlc = panel[ohlc].isna().sum()
    non_positive = panel[ohlc].le(0).sum()
    inconsistent = ohlc_inconsistency_mask(panel)
    calendar_violations = ~panel["date"].isin(calendar_dates)
    pre_listing = panel["date"] < panel["listing_date"]
    observations = panel.groupby("ticker").size()
    economic = set(metadata["ticker"].astype(str))
    price_tickers = set(panel["ticker"])
    return {
        "total_observations": len(panel),
        "unique_tickers": panel["ticker"].nunique(),
        "date_min": panel["date"].min(),
        "date_max": panel["date"].max(),
        "duplicate_ticker_date": int(panel.duplicated(["ticker", "date"]).sum()),
        "missing_ohlc_by_column": missing_ohlc.astype(int).to_dict(),
        "missing_ohlc_total": int(missing_ohlc.sum()),
        "non_positive_ohlc_by_column": non_positive.astype(int).to_dict(),
        "non_positive_ohlc_total": int(non_positive.sum()),
        "ohlc_inconsistency_count": int(inconsistent.sum()),
        "trading_calendar_violations": int(calendar_violations.sum()),
        "pre_listing_observations": int(pre_listing.sum()),
        "provider_values": sorted(panel["provider"].dropna().unique().tolist()),
        "adjustment_values": sorted(panel["adjustment"].dropna().unique().tolist()),
        "observations_per_ticker": observations,
        "price_tickers": sorted(price_tickers),
        "economic_without_prices": sorted(economic - price_tickers),
    }


def build_and_save(
    price_dir: Path = DEFAULT_PRICE_DIR,
    metadata_path: Path = DEFAULT_METADATA,
    calendar_path: Path = DEFAULT_CALENDAR,
    output_path: Path = DEFAULT_OUTPUT,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Build, validate, and atomically save the clean panel."""

    metadata = pd.read_parquet(metadata_path)
    calendar = pd.read_parquet(calendar_path)
    panel = build_clean_panel(price_dir, metadata)
    diagnostics = validate_clean_panel(panel, calendar, metadata)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(".tmp.parquet")
    panel.to_parquet(temporary, index=False)
    temporary.replace(output_path)
    return panel, diagnostics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--price-dir", type=Path, default=DEFAULT_PRICE_DIR)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--calendar", type=Path, default=DEFAULT_CALENDAR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    panel, diagnostics = build_and_save(
        args.price_dir, args.metadata, args.calendar, args.output
    )
    printable = {
        key: value
        for key, value in diagnostics.items()
        if key not in {"observations_per_ticker", "price_tickers"}
    }
    printable.update(rows=len(panel), output=str(args.output))
    print(json.dumps(printable, default=str, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
