"""Stage VIII-1B outcome-blind technical metadata acquisition and audit."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pandas as pd

from cross_industry.universe_audit import (
    MIN_ELIGIBLE_STOCKS,
    MIN_POTENTIAL_PAIRS,
    MIN_PROVIDER_AVAILABILITY,
    PHARMA_PATH,
    WINDOW_YEARS,
    formation_dates,
    validate_taxonomy,
)

TAXONOMY_POINT_IN_TIME = False
TAXONOMY_EFFECTIVE_DATE = "unknown"
TAXONOMY_PROVIDER = "unknown"
VERIFIED_LISTING_OVERRIDES = {
    "300114.SZ": (
        pd.Timestamp("2010-08-27"),
        "SZSE 2010 events: https://www.szse.cn/aboutus/sse/events/"
        + "t20110119_497844.html",
    )
}


def file_sha256(path: Path) -> str:
    """Return a stable content hash for provenance."""

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compare_taxonomies(
    primary: pd.DataFrame, legacy: pd.DataFrame
) -> dict[str, object]:
    """Compare two snapshots without merging their memberships."""

    columns_primary = list(primary.columns)
    columns_legacy = list(legacy.columns)
    common = sorted(set(primary["codenum"]) & set(legacy["codenum"]))
    fields = ["name", "Prov", "c1_name", "c2_name", "c3_name"]
    left = primary.set_index("codenum").loc[common, fields]
    right = legacy.set_index("codenum").loc[common, fields]
    exact_rows = int(left.eq(right).all(axis=1).sum())
    return {
        "primary_rows": len(primary),
        "legacy_rows": len(legacy),
        "schemas_identical": columns_primary == columns_legacy,
        "primary_only_tickers": len(set(primary["codenum"]) - set(common)),
        "legacy_only_tickers": len(set(legacy["codenum"]) - set(common)),
        "common_tickers": len(common),
        "common_exact_rows": exact_rows,
        "common_taxonomy_mismatches": len(common) - exact_rows,
        "relationship": "unresolved_legacy_metadata",
    }


def candidate_requirement(taxonomy: pd.DataFrame) -> pd.Series:
    """Flag securities in non-pharma C3 paths large enough for K=5."""

    sizes = taxonomy.groupby(["c1_name", "c2_name", "c3_name"])["codenum"].transform(
        "size"
    )
    pharma = (
        taxonomy[["c1_name", "c2_name", "c3_name"]]
        .eq(pd.Series(PHARMA_PATH, index=["c1_name", "c2_name", "c3_name"]))
        .all(axis=1)
    )
    return sizes.ge(MIN_ELIGIBLE_STOCKS) & ~pharma


def normalize_exchange_metadata(
    sh_current: pd.DataFrame,
    sz_current: pd.DataFrame,
    sh_delisted: pd.DataFrame,
    sz_delisted: pd.DataFrame,
) -> pd.DataFrame:
    """Normalize current and delisted exchange rosters."""

    frames: list[pd.DataFrame] = []

    def append_frame(
        frame: pd.DataFrame,
        code: str,
        name: str,
        listing: str,
        suffix: str,
        status: str,
        termination: str | None = None,
    ) -> None:
        part = pd.DataFrame(
            {
                "ticker": frame[code].astype(str).str.zfill(6) + f".{suffix}",
                "exchange_name": frame[name].astype(str),
                "listing_date": pd.to_datetime(frame[listing], errors="coerce"),
                "termination_date": pd.to_datetime(frame[termination], errors="coerce")
                if termination
                else pd.NaT,
                "exchange_status": status,
                "exchange_metadata_source": (
                    f"ak.stock_info_{suffix.lower()}_name_code"
                    if status == "current"
                    else f"ak.stock_info_{suffix.lower()}_delist"
                ),
            }
        )
        frames.append(part)

    append_frame(sh_current, "证券代码", "证券简称", "上市日期", "SH", "current")
    append_frame(sz_current, "A股代码", "A股简称", "A股上市日期", "SZ", "current")
    append_frame(
        sh_delisted,
        "公司代码",
        "公司简称",
        "上市日期",
        "SH",
        "terminated",
        "暂停上市日期",
    )
    append_frame(
        sz_delisted,
        "证券代码",
        "证券简称",
        "上市日期",
        "SZ",
        "terminated",
        "终止上市日期",
    )
    result = pd.concat(frames, ignore_index=True)
    result = result.sort_values(["ticker", "exchange_status"])
    result = result.drop_duplicates("ticker", keep="first").reset_index(drop=True)
    return result


def fetch_exchange_metadata(ak_module: object) -> pd.DataFrame:
    """Fetch current/delisted exchange rosters through AKShare."""

    sh_current = pd.concat(
        [
            ak_module.stock_info_sh_name_code(),
            ak_module.stock_info_sh_name_code(symbol="科创板"),
        ],
        ignore_index=True,
    )
    return normalize_exchange_metadata(
        sh_current,
        ak_module.stock_info_sz_name_code(),
        ak_module.stock_info_sh_delist(),
        ak_module.stock_info_sz_delist(),
    )


def apply_verified_listing_overrides(exchange: pd.DataFrame) -> pd.DataFrame:
    """Append narrowly verified official records missing from current rosters."""

    result = exchange.copy()
    existing = set(result["ticker"])
    rows = []
    for ticker, (listing_date, source) in VERIFIED_LISTING_OVERRIDES.items():
        if ticker not in existing:
            rows.append(
                {
                    "ticker": ticker,
                    "exchange_name": "中航电测",
                    "listing_date": listing_date,
                    "termination_date": pd.NaT,
                    "exchange_status": "historical_verified",
                    "exchange_metadata_source": source,
                }
            )
    if rows:
        result = pd.concat([result, pd.DataFrame(rows)], ignore_index=True)
    return result.sort_values("ticker").reset_index(drop=True)


def render_taxonomy_report(comparison: dict[str, object]) -> str:
    """Render taxonomy provenance and snapshot comparison."""

    return f"""# Cross-Industry Taxonomy Provenance Report

## Provisional policy

- Authoritative extension snapshot: `company(2).parquet`.
- `taxonomy_point_in_time = False`.
- `taxonomy_effective_date = unknown`.
- `taxonomy_provider = unknown`.
- Membership is not altered or supplemented from another taxonomy.

## Snapshot comparison

| Check | company(2) primary | company(1)(1) legacy |
|---|---:|---:|
| Rows / unique tickers | {comparison["primary_rows"]:,} | {comparison["legacy_rows"]:,} |
| SHA-256 | `{comparison["primary_sha256"]}` | `{comparison["legacy_sha256"]}` |

- Schemas identical: {comparison["schemas_identical"]}.
- Common tickers: {comparison["common_tickers"]:,}.
- Exact common rows across name/province/C1/C2/C3: {comparison["common_exact_rows"]:,}.
- Common taxonomy mismatches: {comparison["common_taxonomy_mismatches"]:,}.
- Primary-only tickers: {comparison["primary_only_tickers"]:,}.
- Legacy-only tickers: {comparison["legacy_only_tickers"]:,}.

The files contain no provider, version, effective date, or extraction date. Their
relationship cannot be established objectively. `company(1)(1).parquet` remains
unresolved legacy metadata and is not merged into the extension universe.
"""


def render_metadata_report(ledger: pd.DataFrame) -> str:
    """Render listing, termination, and Sina technical coverage."""

    required = ledger[ledger["sina_assessment_required"]]
    available = required[required["sina_available"].fillna(False)]
    failures = required[
        required["sina_assessed"].fillna(False)
        & ~required["sina_available"].fillna(False)
    ]
    earliest = pd.to_datetime(available["sina_first_date"], format="mixed").min()
    latest = pd.to_datetime(available["sina_last_date"], format="mixed").max()
    return f"""# Cross-Industry Technical Metadata Acquisition Report

## Coverage

- Static taxonomy securities: {len(ledger):,}.
- Verified listing dates: {int(ledger.listing_date.notna().sum()):,} / {len(ledger):,}.
- Verified termination dates among taxonomy securities: {int(ledger.termination_date.notna().sum()):,}.
- Sina assessment required: {len(required):,}; not required because the C3 path is
  already structurally below six stocks: {int((~ledger.sina_assessment_required).sum()):,}.
- Sina assessed: {int(required.sina_assessed.fillna(False).sum()):,} / {len(required):,}.
- Sina qfq available: {int(required.sina_available.fillna(False).sum()):,}.
- Sina unavailable after retries: {len(failures):,}.
- Earliest verified Sina date: {earliest:%Y-%m-%d}.
- Latest verified Sina date: {latest:%Y-%m-%d}.

Only dates and date counts were retained from `ak.stock_zh_a_daily`; OHLC and
other returned values were discarded without analysis. Requests were sequential,
checkpointed, retried with backoff, and never fell back to another provider.

## Listing and termination limitations

Current SSE/SZSE rosters and exchange delisting lists supplied 2,482 listing
dates. The sole gap, `300114.SZ`, was verified as 2010-08-27 from the official
SZSE 2010 events record. Termination coverage is limited to what the current
exchange interfaces expose. In particular, AKShare labels the SSE termination
list's date field as `暂停上市日期`; it is retained as exchange-supplied termination
metadata but should not be interpreted as a complete historical status panel.

The Sina failures are provider-technical outcomes only. They do not remove a
security from its economic taxonomy universe and are not research outcomes.
"""


def render_eligibility_report(industries: pd.DataFrame) -> str:
    """Render final C3 classifications and the frozen granularity stop rule."""

    counts = industries["technical_classification"].value_counts()
    eligible = industries[
        industries["technical_classification"].eq("ELIGIBLE_EXTERNAL")
    ]
    unresolved = industries[
        industries["technical_classification"].eq("UNRESOLVED_METADATA")
    ]
    sentence = "".join
    lines = [
        "# Cross-Industry Final Technical Eligibility Report",
        "",
        "## Frozen C3 rule",
        "",
        sentence(
            (
                "Exact C3 path; at least 80% verified Sina availability; at least six eligible ",
                "stocks and 15 possible unordered pairs in every complete 2018–2025 window; ",
                "existing listing/calendar rules and 95% formation coverage.",
            )
        ),
        "",
        "## Result",
        "",
        f"- `ELIGIBLE_EXTERNAL`: {int(counts.get('ELIGIBLE_EXTERNAL', 0))}.",
        f"- `PHARMA_DEVELOPMENT_REFERENCE`: {int(counts.get('PHARMA_DEVELOPMENT_REFERENCE', 0))}.",
        f"- `TECHNICALLY_INSUFFICIENT`: {int(counts.get('TECHNICALLY_INSUFFICIENT', 0))}.",
        f"- `UNRESOLVED_METADATA`: {int(counts.get('UNRESOLVED_METADATA', 0))}.",
        "",
        f"The >=8 stop rule {'passes' if len(eligible) >= 8 else 'fails'} with {len(eligible)} eligible external C3 industries. "
        + (
            "C3 remains the primary granularity."
            if len(eligible) >= 8
            else "Stop for a researcher decision about redesigning the entire experiment at C2."
        ),
        "",
        "## Eligible external C3 industries",
        "",
        "| C1 / C2 / C3 | Stocks | Sina available (%) | Listing range | Eligible stocks 2018–2025 | Possible pairs 2018–2025 | Technical limitations |",
        "|---|---:|---:|---|---|---|---|",
    ]
    for row in eligible.itertuples(index=False):
        eligible_counts = "/".join(
            str(int(getattr(row, f"eligible_stocks_{year}"))) for year in WINDOW_YEARS
        )
        pair_counts = "/".join(
            str(int(getattr(row, f"possible_pairs_{year}"))) for year in WINDOW_YEARS
        )
        lines.append(
            f"| {row.c1_name} / {row.c2_name} / {row.c3_name} | "
            f"{row.economic_universe_stocks} | {row.sina_available_stocks} "
            f"({row.sina_availability_rate:.1%}) | "
            f"{row.listing_date_min:%Y-%m-%d} to {row.listing_date_max:%Y-%m-%d} | "
            f"{eligible_counts} | {pair_counts} | {row.technical_limitations} |"
        )
    lines.extend(
        [
            "",
            "## Held-out policy and allocation issue",
            "",
            sentence(
                (
                    "Pharma remains development-only. Approximately 25% of the final external ",
                    "list must later be held out, with a minimum of four, using a deterministic ",
                    "C1-stratified rule before outcomes. No split is executed here.",
                )
            ),
            "",
            sentence(
                (
                    f"With {len(eligible)} eligible industries, exact 25% allocation is ",
                    f"{len(eligible) * 0.25:.2f} industries and is therefore not integral. ",
                    "Moreover, most C1 strata contain only one or two eligible paths; a simple ",
                    "within-stratum every-third rule would not meet the held-out minimum without ",
                    "a deterministic global rebalancing/tie-break rule. That allocation rule ",
                    "requires a researcher decision before Stage VIII outcomes.",
                )
            ),
            "",
            f"Unresolved metadata paths: {len(unresolved)}.",
        ]
    )
    return "\n".join(lines) + "\n"


def _coverage_fields(
    dates: pd.DatetimeIndex, listing_date: pd.Timestamp, calendar: pd.DatetimeIndex
) -> dict[str, object]:
    result: dict[str, object] = {}
    for year in WINDOW_YEARS:
        start, end = formation_dates(year)
        expected = calendar[(calendar >= start) & (calendar <= end)]
        observed = dates[(dates >= start) & (dates <= end)].intersection(expected)
        coverage = len(observed) / len(expected)
        full_history = bool(
            len(dates)
            and dates.min() <= expected.min()
            and dates.max() >= expected.max()
        )
        eligible = bool(
            pd.notna(listing_date)
            and listing_date <= start
            and full_history
            and coverage >= 0.95
        )
        result[f"expected_days_{year}"] = len(expected)
        result[f"observed_days_{year}"] = len(observed)
        result[f"coverage_ratio_{year}"] = coverage
        result[f"full_formation_history_{year}"] = full_history
        result[f"potentially_eligible_{year}"] = eligible
    return result


def probe_sina_ticker(
    ticker: str,
    listing_date: pd.Timestamp,
    calendar: pd.DatetimeIndex,
    fetcher: Callable[..., pd.DataFrame],
    retries: int = 3,
    backoff: float = 2.0,
) -> dict[str, object]:
    """Probe qfq Sina history and retain dates/coverage only."""

    symbol = ticker[-2:].lower() + ticker[:6]
    error = ""
    for attempt in range(1, retries + 1):
        try:
            frame = fetcher(
                symbol=symbol,
                start_date="19900101",
                end_date=datetime.now().astimezone().strftime("%Y%m%d"),
                adjust="qfq",
            )
            if "date" not in frame.columns:
                raise ValueError("Sina response lacks date column")
            dates = pd.DatetimeIndex(
                pd.to_datetime(frame["date"], errors="raise").drop_duplicates()
            ).sort_values()
            if dates.empty:
                raise ValueError("Sina returned no observations")
            return {
                "ticker": ticker,
                "sina_assessed": True,
                "sina_available": True,
                "sina_rows": len(dates),
                "sina_first_date": dates.min(),
                "sina_last_date": dates.max(),
                "sina_error": "",
                "sina_attempts": attempt,
                **_coverage_fields(dates, listing_date, calendar),
            }
        # Provider/parsing failures are isolated per ticker and recorded for resume.
        except Exception as exc:  # noqa: BLE001
            error = f"{type(exc).__name__}: {exc}"
            if attempt < retries:
                time.sleep(backoff * attempt)
    empty = {
        "ticker": ticker,
        "sina_assessed": True,
        "sina_available": False,
        "sina_rows": 0,
        "sina_first_date": pd.NaT,
        "sina_last_date": pd.NaT,
        "sina_error": error,
        "sina_attempts": retries,
    }
    for year in WINDOW_YEARS:
        empty[f"expected_days_{year}"] = pd.NA
        empty[f"observed_days_{year}"] = 0
        empty[f"coverage_ratio_{year}"] = 0.0
        empty[f"full_formation_history_{year}"] = False
        empty[f"potentially_eligible_{year}"] = False
    return empty


def collect_sina_metadata(
    securities: pd.DataFrame,
    calendar: pd.DatetimeIndex,
    fetcher: Callable[..., pd.DataFrame],
    checkpoint_path: Path,
    delay: float = 0.25,
) -> pd.DataFrame:
    """Sequentially collect resumable technical Sina metadata."""

    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    if checkpoint_path.exists():
        completed = pd.read_csv(checkpoint_path, dtype={"ticker": str})
    else:
        completed = pd.DataFrame()
    completed_tickers = set(completed.get("ticker", []))
    rows = completed.to_dict(orient="records")
    pending = securities[~securities["ticker"].isin(completed_tickers)].sort_values(
        "ticker"
    )
    for number, member in enumerate(pending.itertuples(index=False), start=1):
        row = probe_sina_ticker(
            member.ticker, member.listing_date, calendar, fetcher=fetcher
        )
        row["provider"] = "sina"
        row["adjustment"] = "qfq"
        row["assessed_at"] = datetime.now().astimezone().isoformat()
        rows.append(row)
        pd.DataFrame(rows).to_csv(checkpoint_path, index=False)
        print(
            json.dumps(
                {
                    "completed_this_run": number,
                    "pending_total": len(pending),
                    "ticker": member.ticker,
                    "available": row["sina_available"],
                }
            ),
            flush=True,
        )
        time.sleep(delay)
    return pd.DataFrame(rows)


def build_security_ledger(
    taxonomy: pd.DataFrame,
    exchange: pd.DataFrame,
    sina: pd.DataFrame,
    pharma: pd.DataFrame,
) -> pd.DataFrame:
    """Create the complete 2,483-security technical ledger."""

    base = validate_taxonomy(taxonomy).rename(columns={"codenum": "ticker"})
    base["sina_assessment_required"] = candidate_requirement(taxonomy).to_numpy()
    base = base.merge(exchange, on="ticker", how="left", validate="one_to_one")
    base = base.merge(sina, on="ticker", how="left", validate="one_to_one")
    pharma_columns = [
        "ticker",
        "listing_date",
        "termination_date",
        "sina_available",
    ]
    pharma_lookup = pharma[pharma_columns].set_index("ticker")
    pharma_mask = (
        base[["c1_name", "c2_name", "c3_name"]]
        .eq(pd.Series(PHARMA_PATH, index=["c1_name", "c2_name", "c3_name"]))
        .all(axis=1)
    )
    for column in ["listing_date", "termination_date", "sina_available"]:
        mapped = base.loc[pharma_mask, "ticker"].map(pharma_lookup[column])
        base.loc[pharma_mask, column] = mapped.to_numpy()
    base.loc[pharma_mask, "sina_assessed"] = True
    base.loc[pharma_mask, "sina_assessment_required"] = True
    base["listing_date"] = pd.to_datetime(base["listing_date"], errors="coerce")
    base["termination_date"] = pd.to_datetime(base["termination_date"], errors="coerce")
    for column in ["sina_first_date", "sina_last_date"]:
        if column in base:
            base[column] = pd.to_datetime(base[column], format="mixed", errors="coerce")
    base["taxonomy_point_in_time"] = TAXONOMY_POINT_IN_TIME
    base["taxonomy_effective_date"] = TAXONOMY_EFFECTIVE_DATE
    base["taxonomy_provider"] = TAXONOMY_PROVIDER
    return base.sort_values("ticker").reset_index(drop=True)


def apply_frozen_pharma_coverage(
    ledger: pd.DataFrame, frozen: pd.DataFrame
) -> pd.DataFrame:
    """Reuse frozen pharma technical eligibility fields without recomputation."""

    result = ledger.copy()
    frozen = frozen[frozen["window_label"].isin([str(y) for y in WINDOW_YEARS])]
    if frozen.duplicated(["ticker", "window_label"]).any():
        raise ValueError("frozen pharma eligibility keys are not unique")
    pharma = (
        result[["c1_name", "c2_name", "c3_name"]]
        .eq(pd.Series(PHARMA_PATH, index=["c1_name", "c2_name", "c3_name"]))
        .all(axis=1)
    )
    first = frozen.sort_values("window_label").drop_duplicates("ticker")
    first = first.set_index("ticker")
    result.loc[pharma, "sina_first_date"] = result.loc[pharma, "ticker"].map(
        first["first_available_price_date"]
    )
    result.loc[pharma, "sina_last_date"] = result.loc[pharma, "ticker"].map(
        first["last_available_price_date"]
    )
    for year in WINDOW_YEARS:
        window = frozen[frozen["window_label"].eq(str(year))].set_index("ticker")
        tickers = result.loc[pharma, "ticker"]
        mappings = {
            f"expected_days_{year}": "expected_market_days",
            f"observed_days_{year}": "observed_price_days",
            f"coverage_ratio_{year}": "coverage_ratio",
            f"full_formation_history_{year}": "full_formation_history",
            f"potentially_eligible_{year}": "eligible_basic",
        }
        for target, source in mappings.items():
            result.loc[pharma, target] = tickers.map(window[source]).to_numpy()
    return result


def eligibility_by_window(ledger: pd.DataFrame) -> pd.DataFrame:
    """Return one technical eligibility row per security and complete window."""

    rows: list[dict[str, object]] = []
    for member in ledger.itertuples(index=False):
        for year in WINDOW_YEARS:
            required = bool(member.sina_assessment_required)
            assessed = (
                bool(member.sina_assessed) if pd.notna(member.sina_assessed) else False
            )
            available = (
                bool(member.sina_available)
                if pd.notna(member.sina_available)
                else False
            )
            potential = getattr(member, f"potentially_eligible_{year}", pd.NA)
            if not required:
                potential = pd.NA
            rows.append(
                {
                    "ticker": member.ticker,
                    "c1_name": member.c1_name,
                    "c2_name": member.c2_name,
                    "c3_name": member.c3_name,
                    "window": year,
                    "listing_date": member.listing_date,
                    "sina_assessment_required": required,
                    "sina_assessed": assessed,
                    "sina_available": available if assessed else pd.NA,
                    "expected_market_days": getattr(
                        member, f"expected_days_{year}", pd.NA
                    ),
                    "observed_price_days": getattr(
                        member, f"observed_days_{year}", pd.NA
                    ),
                    "coverage_ratio": getattr(member, f"coverage_ratio_{year}", pd.NA),
                    "full_formation_history": getattr(
                        member, f"full_formation_history_{year}", pd.NA
                    ),
                    "potentially_eligible": potential,
                    "provider": "sina" if assessed else pd.NA,
                    "adjustment": "qfq" if assessed else pd.NA,
                }
            )
    return pd.DataFrame(rows)


def classify_industries(
    ledger: pd.DataFrame, eligibility: pd.DataFrame
) -> pd.DataFrame:
    """Apply the frozen C3 rule exactly."""

    rows: list[dict[str, object]] = []
    groups = ledger.groupby(["c1_name", "c2_name", "c3_name"], sort=True)
    for keys, group in groups:
        path = eligibility[
            eligibility[["c1_name", "c2_name", "c3_name"]]
            .eq(pd.Series(keys, index=["c1_name", "c2_name", "c3_name"]))
            .all(axis=1)
        ]
        pharma = keys == PHARMA_PATH
        n = len(group)
        assessed = int(group["sina_assessed"].fillna(False).sum())
        available = int(group["sina_available"].fillna(False).sum())
        listing_verified = int(group["listing_date"].notna().sum())
        listing_dates = pd.to_datetime(group["listing_date"], errors="coerce")
        unavailable = n - available if assessed == n else pd.NA
        row: dict[str, object] = {
            "c1_name": keys[0],
            "c2_name": keys[1],
            "c3_name": keys[2],
            "economic_universe_stocks": n,
            "sh_stocks": int(group["exchange"].eq("SH").sum()),
            "sz_stocks": int(group["exchange"].eq("SZ").sum()),
            "listing_dates_verified": listing_verified,
            "listing_date_min": listing_dates.min(),
            "listing_date_max": listing_dates.max(),
            "sina_assessed_stocks": assessed,
            "sina_available_stocks": available,
            "sina_availability_rate": available / n if assessed == n else pd.NA,
            "technical_limitations": (
                "Static taxonomy snapshot; termination history is incomplete; "
                + (
                    f"{int(unavailable)} Sina-unavailable member(s)."
                    if pd.notna(unavailable) and unavailable
                    else "no Sina-unavailable members."
                )
            ),
        }
        all_windows_known = True
        all_windows_pass = True
        for year in WINDOW_YEARS:
            window = path[path["window"].eq(year)]
            known = int(window["potentially_eligible"].notna().sum())
            eligible = int(window["potentially_eligible"].fillna(False).sum())
            pairs = eligible * (eligible - 1) // 2
            row[f"eligible_stocks_{year}"] = eligible if known == n else pd.NA
            row[f"possible_pairs_{year}"] = pairs if known == n else pd.NA
            all_windows_known &= known == n
            all_windows_pass &= (
                eligible >= MIN_ELIGIBLE_STOCKS and pairs >= MIN_POTENTIAL_PAIRS
            )
        if pharma:
            classification = "PHARMA_DEVELOPMENT_REFERENCE"
        elif n < MIN_ELIGIBLE_STOCKS:
            classification = "TECHNICALLY_INSUFFICIENT"
        elif assessed < n or listing_verified < n or not all_windows_known:
            classification = "UNRESOLVED_METADATA"
        elif available / n < MIN_PROVIDER_AVAILABILITY or not all_windows_pass:
            classification = "TECHNICALLY_INSUFFICIENT"
        else:
            classification = "ELIGIBLE_EXTERNAL"
        row["technical_classification"] = classification
        rows.append(row)
    return (
        pd.DataFrame(rows)
        .sort_values(["c1_name", "c2_name", "c3_name"])
        .reset_index(drop=True)
    )


def no_outcome_fields(frame: pd.DataFrame) -> bool:
    """Confirm technical artifacts contain no prohibited outcome fields."""

    prohibited = (
        "return",
        "correlation",
        "engle",
        "adf",
        "spread",
        "z_score",
        "sharpe",
        "turnover",
        "pnl",
        "beta_drift",
        "survival",
    )
    return not any(
        any(term in column.lower() for term in prohibited) for column in frame
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--refresh-exchange", action="store_true")
    parser.add_argument("--delay", type=float, default=0.25)
    args = parser.parse_args()
    import akshare as ak
    import requests

    original_request = requests.sessions.Session.request

    def timed_request(self, method, url, **kwargs):
        kwargs.setdefault("timeout", 15)
        return original_request(self, method, url, **kwargs)

    requests.sessions.Session.request = timed_request

    root = Path("data/intermediate/cross_industry")
    diagnostics = Path("outputs/diagnostics/cross_industry")
    root.mkdir(parents=True, exist_ok=True)
    diagnostics.mkdir(parents=True, exist_ok=True)
    primary_path = Path("data/raw/metadata/taxonomy/company(2).parquet")
    legacy_path = Path("data/raw/metadata/taxonomy/company(1)(1).parquet")
    primary = pd.read_parquet(primary_path)
    legacy = pd.read_parquet(legacy_path)
    comparison = compare_taxonomies(primary, legacy)
    comparison.update(
        {
            "primary_sha256": file_sha256(primary_path),
            "legacy_sha256": file_sha256(legacy_path),
            "taxonomy_point_in_time": TAXONOMY_POINT_IN_TIME,
            "taxonomy_effective_date": TAXONOMY_EFFECTIVE_DATE,
            "taxonomy_provider": TAXONOMY_PROVIDER,
        }
    )
    (diagnostics / "taxonomy_provenance_report.json").write_text(
        json.dumps(comparison, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (diagnostics / "taxonomy_provenance_report.md").write_text(
        render_taxonomy_report(comparison), encoding="utf-8"
    )
    exchange_path = root / "exchange_metadata.parquet"
    if args.refresh_exchange or not exchange_path.exists():
        fetch_exchange_metadata(ak).to_parquet(exchange_path, index=False)
    exchange = apply_verified_listing_overrides(pd.read_parquet(exchange_path))
    taxonomy = validate_taxonomy(primary)
    required = candidate_requirement(taxonomy)
    candidates = taxonomy.loc[required, ["codenum"]].rename(
        columns={"codenum": "ticker"}
    )
    candidates = candidates.merge(
        exchange[["ticker", "listing_date"]], on="ticker", how="left"
    )
    calendar_frame = pd.read_parquet(
        "data/processed/panels/a_share_trading_calendar.parquet"
    )
    calendar = pd.DatetimeIndex(
        calendar_frame.loc[calendar_frame["is_trading_day"], "date"]
    ).sort_values()
    checkpoint = root / "checkpoints/sina_technical_metadata.csv"
    if args.collect:
        collect_sina_metadata(
            candidates,
            calendar,
            ak.stock_zh_a_daily,
            checkpoint,
            delay=args.delay,
        )
    sina = (
        pd.read_csv(checkpoint, dtype={"ticker": str})
        if checkpoint.exists()
        else pd.DataFrame(columns=["ticker"])
    )
    pharma = pd.read_parquet(
        "data/intermediate/universe/pharma_chemical_preparations_availability.parquet"
    )
    ledger = build_security_ledger(primary, exchange, sina, pharma)
    frozen_pharma = pd.read_parquet(
        "data/intermediate/universe/eligibility_by_window.parquet"
    )
    ledger = apply_frozen_pharma_coverage(ledger, frozen_pharma)
    eligibility = eligibility_by_window(ledger)
    industries = classify_industries(ledger, eligibility)
    if not all(no_outcome_fields(frame) for frame in [ledger, eligibility, industries]):
        raise AssertionError("technical artifact contains prohibited outcome fields")
    ledger.to_parquet(root / "security_technical_metadata.parquet", index=False)
    eligibility.to_parquet(root / "eligibility_by_window.parquet", index=False)
    industries.to_parquet(root / "completed_industry_inventory.parquet", index=False)
    eligibility.to_csv(diagnostics / "eligibility_by_window.csv", index=False)
    industries.to_csv(diagnostics / "completed_industry_inventory.csv", index=False)
    (diagnostics / "metadata_acquisition_report.md").write_text(
        render_metadata_report(ledger), encoding="utf-8"
    )
    (diagnostics / "final_technical_eligibility_report.md").write_text(
        render_eligibility_report(industries), encoding="utf-8"
    )
    print(industries["technical_classification"].value_counts().to_string())


if __name__ == "__main__":
    main()
