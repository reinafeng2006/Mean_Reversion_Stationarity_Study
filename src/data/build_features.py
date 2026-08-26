"""Build traceable daily log-price and log-return features."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from data.build_panel import (
    DEFAULT_CALENDAR,
    DEFAULT_METADATA,
    validate_clean_panel,
)

DEFAULT_INPUT = Path("data/processed/panels/pharma_prices_clean.parquet")
DEFAULT_OUTPUT = Path("data/processed/panels/pharma_daily_features.parquet")
DEFAULT_REPORT = Path("outputs/diagnostics/clean_panel_report.md")


def build_daily_features(clean_panel: pd.DataFrame) -> pd.DataFrame:
    """Add log price and within-ticker first differences without filling."""

    required = {"date", "ticker", "close"}
    if not required.issubset(clean_panel.columns):
        raise ValueError(f"Clean panel lacks {sorted(required - set(clean_panel))}")
    if clean_panel.duplicated(["ticker", "date"]).any():
        raise ValueError("Clean panel contains duplicate (ticker, date) rows")
    if clean_panel["close"].isna().any() or clean_panel["close"].le(0).any():
        raise ValueError("Log price requires non-missing positive close prices")

    features = clean_panel.sort_values(["ticker", "date"]).reset_index(drop=True).copy()
    features["log_price"] = np.log(features["close"])
    features["log_return"] = features.groupby("ticker", sort=False)["log_price"].diff()
    return features


def validate_daily_features(features: pd.DataFrame) -> dict[str, object]:
    """Validate return boundaries and summarize non-missing returns."""

    first_rows = features.groupby("ticker", sort=False).head(1)
    if not first_rows["log_return"].isna().all():
        raise ValueError("First observation for every ticker must have missing return")
    expected_missing = features["ticker"].nunique()
    actual_missing = int(features["log_return"].isna().sum())
    if actual_missing != expected_missing:
        raise ValueError(
            "Unexpected missing-return count; returns may cross tickers or input closes "
            "may be missing"
        )
    returns = features["log_return"].dropna()
    return {
        "log_return_missing_count": actual_missing,
        "log_return_count": len(returns),
        "log_return_describe": returns.describe(
            percentiles=[0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]
        ),
        "extreme_returns": features.loc[
            returns.abs().nlargest(10).index,
            ["date", "ticker", "name", "close", "log_return"],
        ].sort_values("log_return", key=lambda values: values.abs(), ascending=False),
    }


def render_clean_panel_report(
    panel_diagnostics: dict[str, object],
    feature_diagnostics: dict[str, object],
) -> str:
    """Render clean-price and daily-feature validation diagnostics."""

    observations = panel_diagnostics["observations_per_ticker"]
    distribution = observations.describe(percentiles=[0.25, 0.5, 0.75])
    returns = feature_diagnostics["log_return_describe"]
    extremes = feature_diagnostics["extreme_returns"]
    missing = panel_diagnostics["missing_ohlc_by_column"]
    non_positive = panel_diagnostics["non_positive_ohlc_by_column"]
    unavailable = panel_diagnostics["economic_without_prices"]
    lines = [
        "# Clean master price and daily feature panel report",
        "",
        "## Scope and universe separation",
        "",
        "- Economic universe: 63 stocks.",
        "- Price-data universe: 59 stocks with validated Sina/qfq files.",
        "- The four provider-unavailable economic-universe members remain in universe metadata and have no synthetic price rows.",
        "- Window-specific eligibility remains exclusively in `data/intermediate/universe/eligibility_by_window.parquet`; neither panel is filtered by eligibility.",
        "- Observed rows only are retained. No calendar rows or missing prices are synthesized or forward-filled.",
        "",
        "## Clean master price panel",
        "",
        f"- Total observations: {panel_diagnostics['total_observations']:,}.",
        f"- Unique tickers: {panel_diagnostics['unique_tickers']}.",
        f"- Date range: `{panel_diagnostics['date_min']:%Y-%m-%d}` to `{panel_diagnostics['date_max']:%Y-%m-%d}`.",
        f"- Duplicate `(ticker, date)` rows: {panel_diagnostics['duplicate_ticker_date']}.",
        f"- Missing OHLC values: {panel_diagnostics['missing_ohlc_total']} ({missing}).",
        f"- Non-positive OHLC values: {panel_diagnostics['non_positive_ohlc_total']} ({non_positive}).",
        f"- OHLC consistency violations: {panel_diagnostics['ohlc_inconsistency_count']}.",
        f"- Independent trading-calendar violations: {panel_diagnostics['trading_calendar_violations']}.",
        f"- Observations before verified listing date: {panel_diagnostics['pre_listing_observations']}.",
        f"- Provider values: `{panel_diagnostics['provider_values']}`.",
        f"- Adjustment values: `{panel_diagnostics['adjustment_values']}`.",
        f"- Economic-universe tickers without price rows: `{', '.join(unavailable)}`.",
        "",
        "### Observations per ticker",
        "",
        "| Statistic | Observations |",
        "|---|---:|",
        f"| Minimum | {distribution['min']:,.0f} |",
        f"| 25th percentile | {distribution['25%']:,.0f} |",
        f"| Median | {distribution['50%']:,.0f} |",
        f"| Mean | {distribution['mean']:,.1f} |",
        f"| 75th percentile | {distribution['75%']:,.0f} |",
        f"| Maximum | {distribution['max']:,.0f} |",
        "",
        "## Daily feature panel",
        "",
        "`log_price = ln(close)` and `log_return = log_price_t - log_price_(t-1)` are computed after sorting by ticker and date. Differencing is strictly within ticker.",
        "",
        f"- Missing log returns: {feature_diagnostics['log_return_missing_count']} (one first observation per ticker).",
        f"- Non-missing log returns: {feature_diagnostics['log_return_count']:,}.",
        "",
        "### Log-return descriptive statistics",
        "",
        "| Statistic | Value |",
        "|---|---:|",
    ]
    labels = [
        "count",
        "mean",
        "std",
        "min",
        "1%",
        "5%",
        "25%",
        "50%",
        "75%",
        "95%",
        "99%",
        "max",
    ]
    for label in labels:
        value = returns[label]
        rendered = f"{value:,.0f}" if label == "count" else f"{value:.8f}"
        lines.append(f"| {label} | {rendered} |")
    lines.extend(
        [
            "",
            "### Largest absolute log returns",
            "",
            "These observations are retained unchanged and listed only for diagnostic review.",
            "",
            "| Date | Ticker | Name | Close | Log return |",
            "|---|---|---|---:|---:|",
        ]
    )
    for row in extremes.itertuples(index=False):
        lines.append(
            f"| {row.date:%Y-%m-%d} | {row.ticker} | {row.name} | "
            f"{row.close:.6f} | {row.log_return:.8f} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation limits",
            "",
            "The panels use a static economic universe and prototype Sina qfq prices. Current adjustment factors are not asserted to be point-in-time. Extreme returns are not automatically treated as errors, winsorized, standardized, demeaned, neutralized, or removed.",
        ]
    )
    return "\n".join(lines) + "\n"


def build_and_save(
    input_path: Path = DEFAULT_INPUT,
    output_path: Path = DEFAULT_OUTPUT,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Build, validate, and atomically save the feature panel."""

    clean = pd.read_parquet(input_path)
    features = build_daily_features(clean)
    diagnostics = validate_daily_features(features)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(".tmp.parquet")
    features.to_parquet(temporary, index=False)
    temporary.replace(output_path)
    return features, diagnostics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--calendar", type=Path, default=DEFAULT_CALENDAR)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    features, diagnostics = build_and_save(args.input, args.output)
    clean = pd.read_parquet(args.input)
    panel_diagnostics = validate_clean_panel(
        clean, pd.read_parquet(args.calendar), pd.read_parquet(args.metadata)
    )
    report = render_clean_panel_report(panel_diagnostics, diagnostics)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    temporary_report = args.report.with_suffix(".tmp.md")
    temporary_report.write_text(report, encoding="utf-8")
    temporary_report.replace(args.report)
    print(
        json.dumps(
            {
                "rows": len(features),
                "tickers": features["ticker"].nunique(),
                "missing_returns": diagnostics["log_return_missing_count"],
                "output": str(args.output),
                "report": str(args.report),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
