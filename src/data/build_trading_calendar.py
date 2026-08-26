"""Build an independent common A-share trading calendar.

The calendar is sourced from AKShare's Sina Finance trading-calendar endpoint
and validated against independent SSE Composite and SZSE Component index date
histories. It never derives expected dates from individual-stock price files.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import akshare as ak
import pandas as pd

DEFAULT_START_DATE = "2015-01-01"
DEFAULT_OUTPUT_PATH = Path("data/processed/panels/a_share_trading_calendar.parquet")
DEFAULT_REPORT_PATH = Path("outputs/diagnostics/trading_calendar_report.md")
CALENDAR_SOURCE = (
    "akshare.tool_trade_date_hist_sina; "
    "validated against sh000001 and sz399001 via akshare.stock_zh_index_daily"
)


@dataclass(frozen=True)
class CalendarComparison:
    """Exchange-date comparison used to approve a common calendar."""

    start_date: pd.Timestamp
    latest_market_date: pd.Timestamp
    sse_latest_date: pd.Timestamp
    szse_latest_date: pd.Timestamp
    sse_days: int
    szse_days: int
    primary_days: int
    sse_only: tuple[pd.Timestamp, ...]
    szse_only: tuple[pd.Timestamp, ...]
    primary_missing_vs_sse: tuple[pd.Timestamp, ...]
    primary_extra_vs_sse: tuple[pd.Timestamp, ...]

    @property
    def exchanges_identical(self) -> bool:
        return (
            self.sse_latest_date == self.szse_latest_date
            and not self.sse_only
            and not self.szse_only
        )

    @property
    def primary_matches_exchanges(self) -> bool:
        return not self.primary_missing_vs_sse and not self.primary_extra_vs_sse


def normalize_dates(values: Iterable[object]) -> pd.DatetimeIndex:
    """Return unique normalized dates in ascending order."""

    parsed = pd.to_datetime(pd.Series(values), errors="coerce").dropna()
    return pd.DatetimeIndex(parsed.dt.normalize().unique()).sort_values()


def fetch_source_dates() -> tuple[pd.DatetimeIndex, pd.DatetimeIndex, pd.DatetimeIndex]:
    """Fetch the primary calendar and two exchange-specific date proxies."""

    primary_frame = ak.tool_trade_date_hist_sina()
    sse_frame = ak.stock_zh_index_daily(symbol="sh000001")
    szse_frame = ak.stock_zh_index_daily(symbol="sz399001")
    return (
        normalize_dates(primary_frame["trade_date"]),
        normalize_dates(sse_frame["date"]),
        normalize_dates(szse_frame["date"]),
    )


def compare_source_dates(
    primary_dates: pd.DatetimeIndex,
    sse_dates: pd.DatetimeIndex,
    szse_dates: pd.DatetimeIndex,
    start_date: str | pd.Timestamp = DEFAULT_START_DATE,
) -> CalendarComparison:
    """Compare source dates over the common realized research period."""

    start = pd.Timestamp(start_date).normalize()
    sse_research = sse_dates[sse_dates >= start]
    szse_research = szse_dates[szse_dates >= start]
    if sse_research.empty or szse_research.empty:
        raise ValueError("Both exchange proxies must contain dates after start_date")

    latest = min(sse_research.max(), szse_research.max())
    sse_set = set(sse_research[sse_research <= latest])
    szse_set = set(szse_research[szse_research <= latest])
    primary_set = set(
        primary_dates[(primary_dates >= start) & (primary_dates <= latest)]
    )

    return CalendarComparison(
        start_date=start,
        latest_market_date=latest,
        sse_latest_date=sse_research.max(),
        szse_latest_date=szse_research.max(),
        sse_days=len(sse_set),
        szse_days=len(szse_set),
        primary_days=len(primary_set),
        sse_only=tuple(sorted(sse_set - szse_set)),
        szse_only=tuple(sorted(szse_set - sse_set)),
        primary_missing_vs_sse=tuple(sorted(sse_set - primary_set)),
        primary_extra_vs_sse=tuple(sorted(primary_set - sse_set)),
    )


def construct_common_calendar(
    primary_dates: pd.DatetimeIndex,
    comparison: CalendarComparison,
) -> pd.DataFrame:
    """Construct a daily common calendar after strict source agreement checks."""

    if not comparison.exchanges_identical:
        raise ValueError(
            "SSE and SZSE dates differ; refusing to construct a silently merged calendar"
        )
    if not comparison.primary_matches_exchanges:
        raise ValueError(
            "Primary calendar differs from exchange proxies; refusing to construct calendar"
        )

    date_grid = pd.date_range(
        comparison.start_date, comparison.latest_market_date, freq="D"
    )
    trading_dates = set(
        primary_dates[
            (primary_dates >= comparison.start_date)
            & (primary_dates <= comparison.latest_market_date)
        ]
    )
    calendar = pd.DataFrame({"date": date_grid})
    calendar["is_trading_day"] = calendar["date"].isin(trading_dates)
    calendar["source"] = CALENDAR_SOURCE
    validate_calendar(calendar)
    return calendar


def validate_calendar(calendar: pd.DataFrame) -> pd.DataFrame:
    """Validate uniqueness, ordering, and annual trading-date summaries."""

    expected_columns = ["date", "is_trading_day", "source"]
    if list(calendar.columns) != expected_columns:
        raise ValueError(f"Unexpected calendar columns: {list(calendar.columns)}")
    if calendar["date"].isna().any():
        raise ValueError("Calendar contains missing dates")
    if calendar["date"].duplicated().any():
        raise ValueError("Calendar contains duplicate dates")
    if not calendar["date"].is_monotonic_increasing:
        raise ValueError("Calendar dates are not ascending")
    if calendar.loc[calendar["is_trading_day"], "date"].duplicated().any():
        raise ValueError("Calendar contains duplicate trading dates")
    if calendar["source"].isna().any() or calendar["source"].nunique() != 1:
        raise ValueError("Calendar source metadata is missing or inconsistent")

    trading = calendar.loc[calendar["is_trading_day"], ["date"]].copy()
    trading["year"] = trading["date"].dt.year
    summary = trading.groupby("year")["date"].agg(
        trading_days="count", first_trading_date="min", last_trading_date="max"
    )
    if summary.empty:
        raise ValueError("Calendar contains no trading days")
    return summary.reset_index()


def _format_dates(values: tuple[pd.Timestamp, ...]) -> str:
    if not values:
        return "None"
    return ", ".join(value.strftime("%Y-%m-%d") for value in values)


def render_report(
    calendar: pd.DataFrame,
    comparison: CalendarComparison,
    primary_source_last_date: pd.Timestamp,
    akshare_version: str,
) -> str:
    """Render the calendar provenance, comparison, validation, and limitations."""

    annual = validate_calendar(calendar)
    lines = [
        "# A-share trading calendar report",
        "",
        "## Decision",
        "",
        "One common regular-equity A-share trading calendar is justified for the research period. The independently retrieved SSE Composite and SZSE Component date sets are identical from 2015-01-01 through the latest date observed by both sources.",
        "",
        "## Interfaces and provenance",
        "",
        f"- AKShare version: `{akshare_version}`.",
        "- Primary interface: `ak.tool_trade_date_hist_sina()`.",
        "- Primary upstream endpoint: Sina Finance `https://finance.sina.com.cn/realstock/company/klc_td_sh.txt`.",
        '- SSE comparison interface: `ak.stock_zh_index_daily(symbol="sh000001")` for the SSE Composite index date history.',
        '- SZSE comparison interface: `ak.stock_zh_index_daily(symbol="sz399001")` for the SZSE Component index date history.',
        "- Official institutional checks: SSE and SZSE trading rules define regular trading days as Monday through Friday except statutory holidays and exchange-announced closures. Annual exchange closure notices remain the authoritative rule documents.",
        "- No individual-stock price file is read or used to define expected market days.",
        "",
        "The installed AKShare release does not expose separate official historical SSE and SZSE calendar tables. Therefore the exchange comparison uses two independent broad-market index date histories, while official exchange rules and closure notices provide institutional validation.",
        "",
        "## SSE versus SZSE comparison",
        "",
        f"- Comparison period: `{comparison.start_date:%Y-%m-%d}` through `{comparison.latest_market_date:%Y-%m-%d}`.",
        f"- SSE latest date: `{comparison.sse_latest_date:%Y-%m-%d}`.",
        f"- SZSE latest date: `{comparison.szse_latest_date:%Y-%m-%d}`.",
        f"- SSE trading dates: {comparison.sse_days:,}.",
        f"- SZSE trading dates: {comparison.szse_days:,}.",
        f"- SSE-only dates: {_format_dates(comparison.sse_only)}.",
        f"- SZSE-only dates: {_format_dates(comparison.szse_only)}.",
        f"- Primary-calendar dates over the same period: {comparison.primary_days:,}.",
        f"- Dates missing from primary calendar versus SSE: {_format_dates(comparison.primary_missing_vs_sse)}.",
        f"- Dates extra in primary calendar versus SSE: {_format_dates(comparison.primary_extra_vs_sse)}.",
        "",
        "The SSE and SZSE date sets are identical, and the primary calendar matches both exactly. No exchange merge, union, or exchange-specific override is applied.",
        "",
        "## Coverage and representation",
        "",
        f"- Saved daily grid: `{calendar['date'].min():%Y-%m-%d}` through `{calendar['date'].max():%Y-%m-%d}`.",
        f"- Latest realized common market date: `{comparison.latest_market_date:%Y-%m-%d}`.",
        f"- Primary source currently contains scheduled dates through `{primary_source_last_date:%Y-%m-%d}`.",
        f"- Daily calendar rows: {len(calendar):,}.",
        f"- Trading-day rows: {int(calendar['is_trading_day'].sum()):,}.",
        "",
        "Every calendar date is present. `is_trading_day=True` marks a common regular-equity session; weekends and exchange holidays are retained with `False`. Future scheduled sessions after the latest realized date shared by both exchange proxies are deliberately excluded.",
        "",
        "## Annual validation",
        "",
        "| Year | Trading days | First trading date | Last trading date | Coverage status |",
        "|---:|---:|---|---|---|",
    ]
    latest_year = comparison.latest_market_date.year
    for row in annual.itertuples(index=False):
        status = (
            "YTD through latest market date"
            if row.year == latest_year
            else "Complete year"
        )
        lines.append(
            f"| {row.year} | {row.trading_days} | {row.first_trading_date:%Y-%m-%d} | "
            f"{row.last_trading_date:%Y-%m-%d} | {status} |"
        )

    lines.extend(
        [
            "",
            "Validation passed: dates are unique, strictly ascending, free of duplicate trading dates, and source metadata is uniform.",
            "",
            "## Discrepancies and limitations",
            "",
            "- No SSE/SZSE date discrepancy was found over the realized research period.",
            "- The primary AKShare interface is backed by Sina Finance rather than an official exchange calendar API.",
            "- Broad-index date histories are used only to validate exchange-day equality; index values are not used.",
            "- The comparison establishes regular exchange session dates, not stock-specific tradability, suspensions, limit states, or auction participation.",
            "- The source may publish future scheduled dates. The saved artifact is capped at the latest realized date present in both exchange proxies and must be refreshed for later market dates.",
            "- Extraordinary closures or upstream history corrections require rerunning the strict comparison. Any future SSE/SZSE difference must stop common-calendar construction rather than be silently merged.",
            "",
            "## Approved methodology",
            "",
            "Use this artifact as the independent expected-day calendar for SH and SZ stocks. Do not reconstruct expected days from observed security files. Rebuilding eligibility and constructing the clean panel are separate future tasks.",
        ]
    )
    return "\n".join(lines) + "\n"


def build_and_save(
    output_path: Path = DEFAULT_OUTPUT_PATH,
    report_path: Path = DEFAULT_REPORT_PATH,
    start_date: str = DEFAULT_START_DATE,
) -> tuple[pd.DataFrame, CalendarComparison]:
    """Fetch, compare, construct, validate, and atomically save the calendar."""

    primary_dates, sse_dates, szse_dates = fetch_source_dates()
    comparison = compare_source_dates(
        primary_dates, sse_dates, szse_dates, start_date=start_date
    )
    calendar = construct_common_calendar(primary_dates, comparison)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_output = output_path.with_suffix(".tmp.parquet")
    calendar.to_parquet(temp_output, index=False)
    temp_output.replace(output_path)

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = render_report(
        calendar,
        comparison,
        primary_source_last_date=primary_dates.max(),
        akshare_version=ak.__version__,
    )
    report_path.write_text(report, encoding="utf-8")
    return calendar, comparison


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-date", default=DEFAULT_START_DATE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT_PATH)
    args = parser.parse_args()
    calendar, comparison = build_and_save(
        output_path=args.output,
        report_path=args.report,
        start_date=args.start_date,
    )
    annual = validate_calendar(calendar)
    print(
        json.dumps(
            {
                "output": str(args.output),
                "report": str(args.report),
                "calendar_rows": len(calendar),
                "trading_days": int(calendar["is_trading_day"].sum()),
                "start_date": str(calendar["date"].min().date()),
                "latest_market_date": str(comparison.latest_market_date.date()),
                "exchange_differences": len(comparison.sse_only)
                + len(comparison.szse_only),
                "annual": [
                    {
                        "year": int(row.year),
                        "trading_days": int(row.trading_days),
                        "first": str(row.first_trading_date.date()),
                        "last": str(row.last_trading_date.date()),
                    }
                    for row in annual.itertuples(index=False)
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
