"""Build walk-forward eligibility from an independent A-share calendar."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_UNIVERSE = Path(
    "data/intermediate/universe/pharma_chemical_preparations_availability.parquet"
)
DEFAULT_CALENDAR = Path("data/processed/panels/a_share_trading_calendar.parquet")
DEFAULT_PRICE_DIR = Path("data/raw/prices/sina")
DEFAULT_OLD_ELIGIBILITY = Path(
    "data/intermediate/universe/eligibility_by_window.parquet"
)
DEFAULT_STAGE_DIR = Path(".codex_eligibility_recompute")
MIN_COVERAGE = 0.95


@dataclass(frozen=True)
class WalkForwardWindow:
    """A three-year formation window followed by an OOS trading window."""

    label: str
    window_type: str
    trading_complete: bool
    formation_start: pd.Timestamp
    formation_end: pd.Timestamp
    trading_start: pd.Timestamp
    trading_end: pd.Timestamp


def build_windows(latest_calendar_date: pd.Timestamp) -> list[WalkForwardWindow]:
    """Return complete 2018--2025 windows plus a separate 2026 YTD window."""

    latest = pd.Timestamp(latest_calendar_date).normalize()
    if latest < pd.Timestamp("2026-01-01"):
        raise ValueError("Calendar must extend into 2026 for the YTD window")
    windows = []
    for trading_year in range(2018, 2026):
        windows.append(
            WalkForwardWindow(
                label=str(trading_year),
                window_type="complete_annual_oos",
                trading_complete=True,
                formation_start=pd.Timestamp(trading_year - 3, 1, 1),
                formation_end=pd.Timestamp(trading_year - 1, 12, 31),
                trading_start=pd.Timestamp(trading_year, 1, 1),
                trading_end=pd.Timestamp(trading_year, 12, 31),
            )
        )
    windows.append(
        WalkForwardWindow(
            label="2026_YTD",
            window_type="incomplete_pseudo_live",
            trading_complete=False,
            formation_start=pd.Timestamp("2023-01-01"),
            formation_end=pd.Timestamp("2025-12-31"),
            trading_start=pd.Timestamp("2026-01-01"),
            trading_end=latest,
        )
    )
    return windows


def trading_dates_from_calendar(calendar: pd.DataFrame) -> pd.DatetimeIndex:
    """Validate and return unique independent-calendar trading dates."""

    required = {"date", "is_trading_day", "source"}
    if not required.issubset(calendar.columns):
        raise ValueError(
            f"Calendar is missing columns: {sorted(required - set(calendar))}"
        )
    frame = calendar.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.normalize()
    if frame["date"].duplicated().any() or not frame["date"].is_monotonic_increasing:
        raise ValueError("Calendar dates must be unique and ascending")
    dates = pd.DatetimeIndex(frame.loc[frame["is_trading_day"], "date"])
    if dates.empty or dates.duplicated().any():
        raise ValueError("Calendar has no usable unique trading dates")
    return dates


def determine_eligibility(
    *,
    sina_available: bool,
    listing_date: pd.Timestamp | pd.NaT,
    formation_start: pd.Timestamp,
    full_formation_history: bool,
    coverage_ratio: float,
) -> tuple[bool, str]:
    """Apply the fixed staged basic-eligibility rules."""

    if not sina_available:
        return False, "sina_unavailable"
    if pd.isna(listing_date) or listing_date > formation_start:
        return False, "late_or_unverified_listing"
    if not full_formation_history:
        return False, "incomplete_formation_span"
    if coverage_ratio < MIN_COVERAGE:
        return False, "coverage_below_0.95"
    return True, "eligible"


def _load_price(path: Path, ticker: str) -> pd.DataFrame:
    frame = pd.read_parquet(path)
    required = {"date", "open", "high", "low", "close", "volume", "amount"}
    if not required.issubset(frame.columns):
        raise ValueError(f"{ticker} price file lacks {sorted(required - set(frame))}")
    frame = frame.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.normalize()
    if frame["date"].duplicated().any():
        raise ValueError(f"{ticker} price file contains duplicate dates")
    return frame.sort_values("date").reset_index(drop=True)


def recompute_eligibility(
    universe: pd.DataFrame,
    calendar: pd.DataFrame,
    price_dir: Path,
) -> pd.DataFrame:
    """Compute one eligibility row for every economic-universe stock/window."""

    universe = universe.copy()
    universe["ticker"] = universe["ticker"].astype(str)
    universe["listing_date"] = pd.to_datetime(universe["listing_date"])
    if len(universe) != 63 or universe["ticker"].nunique() != 63:
        raise ValueError("Expected the frozen 63-stock economic universe")
    if int(universe["sina_available"].sum()) != 59:
        raise ValueError("Expected exactly 59 Sina-available stocks")

    trading_dates = trading_dates_from_calendar(calendar)
    windows = build_windows(pd.to_datetime(calendar["date"]).max())
    rows: list[dict[str, object]] = []
    price_cache: dict[str, pd.DataFrame] = {}

    for member in universe.sort_values("ticker").itertuples(index=False):
        available = bool(member.sina_available)
        price = None
        if available:
            price_path = price_dir / f"{member.ticker}.parquet"
            if not price_path.exists():
                raise FileNotFoundError(f"Missing available-stock file: {price_path}")
            price = price_cache.setdefault(
                member.ticker, _load_price(price_path, member.ticker)
            )

        for window in windows:
            expected = trading_dates[
                (trading_dates >= window.formation_start)
                & (trading_dates <= window.formation_end)
            ]
            if expected.empty:
                raise ValueError(f"No expected dates for {window.label}")
            observed = pd.DataFrame()
            if price is not None:
                observed = price[price["date"].isin(expected)]
            observed_days = int(observed["date"].nunique()) if not observed.empty else 0
            coverage = observed_days / len(expected)
            first_price = price["date"].min() if price is not None else pd.NaT
            last_price = price["date"].max() if price is not None else pd.NaT
            full_history = bool(
                price is not None
                and first_price <= expected.min()
                and last_price >= expected.max()
            )
            eligible, reason = determine_eligibility(
                sina_available=available,
                listing_date=member.listing_date,
                formation_start=window.formation_start,
                full_formation_history=full_history,
                coverage_ratio=coverage,
            )
            rows.append(
                {
                    "window_label": window.label,
                    "window_type": window.window_type,
                    "trading_complete": window.trading_complete,
                    "ticker": member.ticker,
                    "name": member.name,
                    "exchange": member.exchange,
                    "economic_universe_member": bool(member.universe_member),
                    "listing_date": member.listing_date,
                    "formation_start": window.formation_start,
                    "formation_end": window.formation_end,
                    "trading_start": window.trading_start,
                    "trading_end": window.trading_end,
                    "expected_market_days": len(expected),
                    "observed_price_days": observed_days,
                    "coverage_ratio": coverage,
                    "missing_price_days": int(len(expected) - observed_days),
                    "zero_volume_days": int((observed["volume"] == 0).sum())
                    if not observed.empty
                    else 0,
                    "median_daily_amount": observed["amount"].median()
                    if not observed.empty
                    else np.nan,
                    "mean_daily_amount": observed["amount"].mean()
                    if not observed.empty
                    else np.nan,
                    "first_available_price_date": first_price,
                    "last_available_price_date": last_price,
                    "sina_available": available,
                    "full_formation_history": full_history,
                    "eligible_basic": eligible,
                    "exclusion_reason": reason,
                    "provider": "sina" if available else None,
                    "adjustment": "qfq" if available else None,
                }
            )

    result = pd.DataFrame(rows)
    if len(result) != 63 * len(windows):
        raise AssertionError("Eligibility output is not a full stock-window grid")
    return result


def compare_eligibility(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """Compare basic eligibility by window and explain every changed ticker."""

    records = []
    for label in new["window_label"].drop_duplicates():
        old_part = old[old["window_label"].astype(str) == str(label)].set_index(
            "ticker"
        )
        new_part = new[new["window_label"].astype(str) == str(label)].set_index(
            "ticker"
        )
        if set(old_part.index) != set(new_part.index):
            raise ValueError(f"Ticker grid differs for window {label}")
        changed = sorted(
            ticker
            for ticker in new_part.index
            if bool(old_part.at[ticker, "eligible_basic"])
            != bool(new_part.at[ticker, "eligible_basic"])
        )
        reasons = [
            f"{ticker}: {old_part.at[ticker, 'exclusion_reason']} -> "
            f"{new_part.at[ticker, 'exclusion_reason']}"
            for ticker in changed
        ]
        records.append(
            {
                "window_label": str(label),
                "previous_eligible_count": int(old_part["eligible_basic"].sum()),
                "new_eligible_count": int(new_part["eligible_basic"].sum()),
                "changed_tickers": ", ".join(changed) if changed else "None",
                "reason": "; ".join(reasons) if reasons else "No eligibility change",
            }
        )
    return pd.DataFrame(records)


def render_report(
    eligibility: pd.DataFrame,
    comparison: pd.DataFrame,
    old: pd.DataFrame,
    calendar: pd.DataFrame,
) -> str:
    """Render methodology, window summaries, comparison, and threshold diagnostics."""

    lines = [
        "# Walk-forward eligibility diagnostics",
        "",
        "## Scope and calendar change",
        "",
        "- Economic universe: fixed at 63 stocks; no stock is removed.",
        "- Sina availability: 59 stocks; four remain economic-universe members but are unavailable from the prototype provider.",
        "- Expected formation sessions now come exclusively from `data/processed/panels/a_share_trading_calendar.parquet` where `is_trading_day=True`.",
        "- The denominator is independent of all 59 stock-price files. The previous empirical union is used only as a saved comparison baseline.",
        "- The 95% coverage threshold, listing rule, 36/12-month windows, annual roll, no-fill rule, and absence of a liquidity threshold are unchanged.",
        "- 2026 YTD remains an incomplete pseudo-live window and is not comparable to complete 12-month OOS windows.",
        "",
        "Calendar source: `" + str(calendar["source"].iloc[0]) + "`.",
        "",
        "## Window summary",
        "",
        "| Window | Type | Formation | Trading | Economic universe | Sina available | Basic eligible | Late/unverified listing | Insufficient coverage/span | Median coverage (available) |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for label in eligibility["window_label"].drop_duplicates():
        part = eligibility[eligibility["window_label"] == label]
        available = part[part["sina_available"]]
        late = int(
            (available["exclusion_reason"] == "late_or_unverified_listing").sum()
        )
        insufficient = int(
            available["exclusion_reason"]
            .isin(["incomplete_formation_span", "coverage_below_0.95"])
            .sum()
        )
        first = part.iloc[0]
        lines.append(
            f"| {label} | {first.window_type} | {first.formation_start:%Y-%m-%d} to {first.formation_end:%Y-%m-%d} | "
            f"{first.trading_start:%Y-%m-%d} to {first.trading_end:%Y-%m-%d} | 63 | {int(part.sina_available.sum())} | "
            f"{int(part.eligible_basic.sum())} | {late} | {insufficient} | {available.coverage_ratio.median():.3%} |"
        )

    lines.extend(
        [
            "",
            "## Old empirical calendar versus new independent calendar",
            "",
            "| Window | Previous eligible | New eligible | Changed tickers | Reason |",
            "|---|---:|---:|---|---|",
        ]
    )
    for row in comparison.itertuples(index=False):
        lines.append(
            f"| {row.window_label} | {row.previous_eligible_count} | {row.new_eligible_count} | "
            f"{row.changed_tickers} | {row.reason} |"
        )
    if comparison["changed_tickers"].eq("None").all():
        lines.extend(
            [
                "",
                "There are no eligibility changes in any window. The independent calendar's trading-date set matches the previous empirical-union date set within every formation window, so expected-day denominators and eligibility outcomes are unchanged.",
            ]
        )

    merged = old.merge(
        eligibility,
        on=["window_label", "ticker"],
        suffixes=("_old", "_new"),
        validate="one_to_one",
    )
    expected_changes = int(
        (merged["expected_market_days_old"] != merged["expected_market_days_new"]).sum()
    )
    coverage_changes = int(
        np.count_nonzero(
            ~np.isclose(
                merged["coverage_ratio_old"],
                merged["coverage_ratio_new"],
                equal_nan=True,
            )
        )
    )
    lines.extend(
        [
            "",
            f"Metric audit: {expected_changes} stock-window rows changed expected-market-day counts; {coverage_changes} changed coverage ratios.",
            "",
            "## Median daily amount distribution by formation window",
            "",
            "Amounts are raw Sina currency-unit values and are diagnostics only.",
            "",
            "| Window | Min | P25 | Median | P75 | Max |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for label in eligibility["window_label"].drop_duplicates():
        values = eligibility.loc[
            (eligibility["window_label"] == label) & eligibility["sina_available"],
            "median_daily_amount",
        ].dropna()
        quantiles = values.quantile([0, 0.25, 0.5, 0.75, 1]).tolist()
        lines.append(
            f"| {label} | {quantiles[0]:,.0f} | {quantiles[1]:,.0f} | {quantiles[2]:,.0f} | {quantiles[3]:,.0f} | {quantiles[4]:,.0f} |"
        )

    lines.extend(
        [
            "",
            "## Coverage-threshold diagnostic",
            "",
            "Counts below include only Sina-available stocks listed by formation start.",
            "",
            "| Window | <90% | 90% to <95% | 95% to <99% | >=99% |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    borderline = 0
    for label in eligibility["window_label"].drop_duplicates():
        part = eligibility[
            (eligibility["window_label"] == label)
            & eligibility["sina_available"]
            & eligibility["listing_date"].notna()
            & (eligibility["listing_date"] <= eligibility["formation_start"])
        ]
        counts = [
            int((part.coverage_ratio < 0.90).sum()),
            int(((part.coverage_ratio >= 0.90) & (part.coverage_ratio < 0.95)).sum()),
            int(((part.coverage_ratio >= 0.95) & (part.coverage_ratio < 0.99)).sum()),
            int((part.coverage_ratio >= 0.99).sum()),
        ]
        borderline += counts[1]
        lines.append(
            f"| {label} | {counts[0]} | {counts[1]} | {counts[2]} | {counts[3]} |"
        )
    lines.extend(
        [
            "",
            f"There are {borderline} listed-and-Sina-available stock-window cases between 90% and 95%. The fixed 95% baseline remains consequential and should later be sensitivity-tested, but it is not changed here.",
            "",
            "## Basic eligibility rule",
            "",
            "A stock-window is eligible only when Sina is available, the verified listing date is on or before formation start, the file spans the first and last independent-calendar sessions in formation, and independent-calendar coverage is at least 95%. Missing prices are never forward-filled.",
        ]
    )
    return "\n".join(lines) + "\n"


def _json_value(value: object) -> object:
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, np.generic):
        return value.item()
    return value


def stage_outputs(
    universe_path: Path,
    calendar_path: Path,
    price_dir: Path,
    old_path: Path,
    stage_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build and validate staged Parquet, JSON, and Markdown outputs."""

    old = pd.read_parquet(old_path)
    universe = pd.read_parquet(universe_path)
    calendar = pd.read_parquet(calendar_path)
    new = recompute_eligibility(universe, calendar, price_dir)
    comparison = compare_eligibility(old, new)
    report = render_report(new, comparison, old, calendar)

    stage_dir.mkdir(parents=True, exist_ok=True)
    new.to_parquet(stage_dir / "eligibility_by_window.parquet", index=False)
    records = [
        {column: _json_value(value) for column, value in row.items()}
        for row in new.to_dict(orient="records")
    ]
    (stage_dir / "eligibility_rows.json").write_text(
        json.dumps(records, ensure_ascii=False), encoding="utf-8"
    )
    (stage_dir / "eligibility_report.md").write_text(report, encoding="utf-8")
    return new, comparison


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--universe", type=Path, default=DEFAULT_UNIVERSE)
    parser.add_argument("--calendar", type=Path, default=DEFAULT_CALENDAR)
    parser.add_argument("--price-dir", type=Path, default=DEFAULT_PRICE_DIR)
    parser.add_argument("--old", type=Path, default=DEFAULT_OLD_ELIGIBILITY)
    parser.add_argument("--stage-dir", type=Path, default=DEFAULT_STAGE_DIR)
    args = parser.parse_args()
    result, comparison = stage_outputs(
        args.universe, args.calendar, args.price_dir, args.old, args.stage_dir
    )
    print(
        json.dumps(
            {
                "rows": len(result),
                "windows": int(result["window_label"].nunique()),
                "eligible_by_window": result.groupby("window_label", sort=False)[
                    "eligible_basic"
                ]
                .sum()
                .astype(int)
                .to_dict(),
                "changed_tickers": comparison.set_index("window_label")[
                    "changed_tickers"
                ].to_dict(),
                "stage_dir": str(args.stage_dir),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
