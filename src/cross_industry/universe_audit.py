"""Build the outcome-blind Stage VIII-1 taxonomy and feasibility audit."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import pandas as pd

WINDOW_YEARS = tuple(range(2018, 2026))
PHARMA_PATH = ("医药生物", "化学制药", "医药化学制剂")
MIN_ELIGIBLE_STOCKS = 6
MIN_POTENTIAL_PAIRS = 15
MIN_PROVIDER_AVAILABILITY = 0.80


def validate_taxonomy(taxonomy: pd.DataFrame) -> pd.DataFrame:
    """Validate the static taxonomy snapshot without altering membership."""

    required = {"codenum", "name", "Prov", "c1_name", "c2_name", "c3_name"}
    missing = required.difference(taxonomy.columns)
    if missing:
        raise ValueError(f"taxonomy columns missing: {sorted(missing)}")
    if taxonomy["codenum"].isna().any() or taxonomy["codenum"].duplicated().any():
        raise ValueError("taxonomy codenum must be complete and unique")
    if taxonomy[["c1_name", "c2_name", "c3_name"]].isna().any().any():
        raise ValueError("taxonomy classifications must be complete")
    suffix = taxonomy["codenum"].str.extract(r"\.(SH|SZ)$", expand=False)
    if suffix.isna().any():
        raise ValueError("taxonomy contains unsupported security-code formats")
    result = taxonomy.copy()
    result["exchange"] = suffix
    return result


def formation_dates(year: int) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Return the frozen 36-calendar-month formation boundaries."""

    return pd.Timestamp(year - 3, 1, 1), pd.Timestamp(year - 1, 12, 31)


def _potentially_eligible(
    row: pd.Series,
    observed_by_ticker: dict[str, pd.DatetimeIndex],
    start: pd.Timestamp,
    end: pd.Timestamp,
    expected: pd.DatetimeIndex,
) -> object:
    if not row["provider_assessed"] or not row["listing_date_verified"]:
        return pd.NA
    if not bool(row["sina_available"]):
        return False
    dates = observed_by_ticker.get(row["codenum"])
    if dates is None:
        return pd.NA
    observed = dates[(dates >= start) & (dates <= end)]
    full_span = dates.min() <= expected[0] and dates.max() >= expected[-1]
    coverage = len(observed.intersection(expected)) / len(expected)
    return bool(row["listing_date"] <= start and full_span and coverage >= 0.95)


def stock_feasibility(
    taxonomy: pd.DataFrame,
    metadata: pd.DataFrame,
    calendar: pd.DataFrame,
    price_dir: Path,
) -> pd.DataFrame:
    """Add verified metadata and date-only formation coverage to taxonomy rows."""

    stocks = validate_taxonomy(taxonomy)
    required_metadata = {"ticker", "listing_date", "sina_available"}
    missing = required_metadata.difference(metadata.columns)
    if missing:
        raise ValueError(f"metadata columns missing: {sorted(missing)}")
    if metadata["ticker"].duplicated().any():
        raise ValueError("metadata ticker must be unique")

    meta = metadata[["ticker", "listing_date", "sina_available"]].copy()
    meta["listing_date"] = pd.to_datetime(meta["listing_date"], errors="raise")
    meta = meta.rename(columns={"ticker": "codenum"})
    stocks = stocks.merge(meta, how="left", on="codenum", validate="one_to_one")
    stocks["provider_assessed"] = stocks["sina_available"].notna()
    stocks["listing_date_verified"] = stocks["listing_date"].notna()
    stocks["local_sina_history"] = stocks["codenum"].map(
        lambda ticker: (price_dir / f"{ticker}.parquet").is_file()
    )

    trading = calendar.loc[calendar["is_trading_day"], "date"]
    trading = pd.DatetimeIndex(pd.to_datetime(trading, errors="raise")).sort_values()
    if trading.has_duplicates:
        raise ValueError("trading calendar has duplicate trading dates")

    for year in WINDOW_YEARS:
        start, end = formation_dates(year)
        expected = trading[(trading >= start) & (trading <= end)]
        if expected.empty:
            raise ValueError(f"calendar does not cover formation window {year}")
        observed_by_ticker: dict[str, pd.DatetimeIndex] = {}
        for ticker in stocks.loc[stocks["local_sina_history"], "codenum"]:
            dates = pd.read_parquet(price_dir / f"{ticker}.parquet", columns=["date"])[
                "date"
            ]
            observed_by_ticker[ticker] = pd.DatetimeIndex(
                pd.to_datetime(dates, errors="raise").drop_duplicates()
            )

        stocks[f"potentially_eligible_{year}"] = stocks.apply(
            _potentially_eligible,
            axis=1,
            args=(observed_by_ticker, start, end, expected),
        ).astype("boolean")
    return stocks


def _industry_groups(stocks: pd.DataFrame):
    levels = {
        "C1": ["c1_name"],
        "C2": ["c1_name", "c2_name"],
        "C3": ["c1_name", "c2_name", "c3_name"],
    }
    for level, columns in levels.items():
        for keys, group in stocks.groupby(columns, sort=True, dropna=False):
            if not isinstance(keys, tuple):
                keys = (keys,)
            labels = dict(zip(columns, keys, strict=True))
            yield level, labels, group


def build_inventory(stocks: pd.DataFrame) -> pd.DataFrame:
    """Aggregate all available taxonomy levels without using price outcomes."""

    rows: list[dict[str, object]] = []
    for level, labels, group in _industry_groups(stocks):
        c1 = str(labels.get("c1_name", ""))
        c2 = str(labels.get("c2_name", ""))
        c3 = str(labels.get("c3_name", ""))
        listing = group["listing_date"].dropna().sort_values()
        assessed = int(group["provider_assessed"].sum())
        available = int(group["sina_available"].fillna(False).sum())
        row: dict[str, object] = {
            "taxonomy_level": level,
            "industry_code": pd.NA,
            "industry_name": {"C1": c1, "C2": c2, "C3": c3}[level],
            "c1_name": c1,
            "c2_name": c2,
            "c3_name": c3,
            "economic_universe_stocks": len(group),
            "sh_stocks": int(group["exchange"].eq("SH").sum()),
            "sz_stocks": int(group["exchange"].eq("SZ").sum()),
            "provider_assessed_stocks": assessed,
            "verified_sina_available_stocks": available,
            "provider_unassessed_stocks": len(group) - assessed,
            "provider_availability_rate": available / len(group)
            if assessed == len(group)
            else pd.NA,
            "verified_listing_dates": len(listing),
            "unverified_listing_dates": len(group) - len(listing),
            "listing_date_min": listing.min() if len(listing) else pd.NaT,
            "listing_date_p25": listing.quantile(0.25) if len(listing) else pd.NaT,
            "listing_date_median": listing.median() if len(listing) else pd.NaT,
            "listing_date_p75": listing.quantile(0.75) if len(listing) else pd.NaT,
            "listing_date_max": listing.max() if len(listing) else pd.NaT,
            "audit_completeness": "complete"
            if assessed == len(group) and len(listing) == len(group)
            else "partial",
        }
        all_windows_known = True
        for year in WINDOW_YEARS:
            values = group[f"potentially_eligible_{year}"]
            known = int(values.notna().sum())
            eligible = int(values.fillna(False).sum())
            pairs = math.comb(eligible, 2)
            row[f"assessed_stocks_{year}"] = known
            row[f"potentially_eligible_stocks_{year}"] = (
                eligible if known == len(group) else pd.NA
            )
            row[f"verified_eligible_lower_bound_{year}"] = eligible
            row[f"possible_unordered_pairs_{year}"] = (
                pairs if known == len(group) else pd.NA
            )
            row[f"verified_pair_lower_bound_{year}"] = pairs
            all_windows_known &= known == len(group)

        pharma = (c1, c2, c3) == PHARMA_PATH and level == "C3"
        if level != "C3":
            classification = "not_candidate_level"
            reason = "Inventory row only; frozen comparability unit is C3."
        elif len(group) < MIN_ELIGIBLE_STOCKS:
            classification = "technically_insufficient"
            reason = "Static stock count is below the six-stock K=5 minimum."
        elif (
            not all_windows_known
            or assessed != len(group)
            or len(listing) != len(group)
        ):
            classification = "ambiguous_requires_metadata"
            reason = "Listing/provider/coverage assessment is incomplete."
        else:
            availability_rate = available / len(group)
            counts = [
                int(row[f"potentially_eligible_stocks_{y}"]) for y in WINDOW_YEARS
            ]
            pairs = [int(row[f"possible_unordered_pairs_{y}"]) for y in WINDOW_YEARS]
            passes = (
                availability_rate >= MIN_PROVIDER_AVAILABILITY
                and min(counts) >= MIN_ELIGIBLE_STOCKS
                and min(pairs) >= MIN_POTENTIAL_PAIRS
            )
            if passes and pharma:
                classification = "eligible_pharma_reference"
                reason = "Passes technical rule; development reference, not external evidence."
            elif passes:
                classification = "technically_eligible"
                reason = "Passes the frozen outcome-blind technical rule."
            else:
                classification = "technically_insufficient"
                reason = "Fails at least one frozen data/cross-section requirement."
        row["technical_classification"] = classification
        row["classification_reason"] = reason
        rows.append(row)
    result = pd.DataFrame(rows)
    return result.sort_values(
        ["taxonomy_level", "c1_name", "c2_name", "c3_name"]
    ).reset_index(drop=True)


def render_report(inventory: pd.DataFrame, source_file: str) -> str:
    """Render the outcome-blind human-readable audit report."""

    c3 = inventory[inventory["taxonomy_level"].eq("C3")]
    counts = c3["technical_classification"].value_counts()
    sentence = "".join
    lines = [
        "# Stage VIII-1 Cross-Industry Universe Audit",
        "",
        "## Scope and outcome blindness",
        "",
        sentence(
            (
                "This audit uses taxonomy membership, verified listing/provider metadata, ",
                "date-only local history coverage, and the frozen independent A-share calendar. ",
                "It does not calculate or inspect returns, correlations, pair selection, ",
                "cointegration, spreads, stationarity, signals, or performance.",
            )
        ),
        "",
        "## Taxonomy source",
        "",
        f"- Primary inventory source: `{source_file}`.",
        sentence(
            (
                "- Available hierarchy: `c1_name` (30 values), `c2_name` (133), and ",
                "`c3_name` (319). No industry-code columns are present.",
            )
        ),
        sentence(
            (
                "- The file contains 2,483 unique `.SH`/`.SZ` security codes with complete ",
                "C1/C2/C3 labels.",
            )
        ),
        sentence(
            (
                "- Provider, taxonomy version, and effective date are not encoded. Membership ",
                "is a current/static snapshot, not point-in-time.",
            )
        ),
        sentence(
            (
                "- Embedded metadata identifies PyArrow 24.0.0 / pandas 3.0.2 ",
                "serialization, not the taxonomy provider or observation date.",
            )
        ),
        sentence(
            (
                "- `company(1)(1).parquet` is a second unexplained snapshot with 1,172 codes; ",
                "it is not merged because the relationship between snapshots is unknown.",
            )
        ),
        "",
        "## Frozen technical eligibility rule",
        "",
        sentence(
            (
                "The common comparison unit is an exact C3 path. A candidate must have ",
                "complete listing-date and Sina-provider assessment, at least 80% verified ",
                "Sina availability, at least six potentially eligible stocks in every complete ",
                "2018–2025 formation window under the frozen 95% coverage rule, and therefore ",
                "at least 15 possible unordered pairs in every window. Six is the mechanical ",
                "minimum for ranking five other stocks; 15 is C(6,2). These thresholds use no ",
                "mean-reversion outcome.",
            )
        ),
        "",
        "## Classification result",
        "",
        f"- C3 industries inventoried: {len(c3)}.",
        f"- Technically eligible external industries confirmed: {int(counts.get('technically_eligible', 0))}.",
        f"- Eligible pharma development reference: {int(counts.get('eligible_pharma_reference', 0))}.",
        f"- Technically insufficient from static size/complete assessment: {int(counts.get('technically_insufficient', 0))}.",
        f"- Ambiguous pending metadata/provider assessment: {int(counts.get('ambiguous_requires_metadata', 0))}.",
        "",
        sentence(
            (
                "The absence of a local Sina file is not treated as provider failure. Outside ",
                "the 63-stock pharma reference, the repository has no verified all-industry ",
                "listing/provider ledger, so sufficiently large C3 industries remain ambiguous.",
            )
        ),
        "",
        "## Full C3 inventory",
        "",
        sentence(
            (
                "The machine-readable CSV contains exchange composition, listing-date ",
                "distribution, and per-window assessed/eligible/pair fields for all hierarchy ",
                "levels. The compact C3 table below reports the requested classification.",
            )
        ),
        "",
        "| C1 | C2 | C3 | Stocks | SH | SZ | Sina verified | Metadata status | Classification |",
        "|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for row in c3.itertuples(index=False):
        lines.append(
            f"| {row.c1_name} | {row.c2_name} | {row.c3_name} | "
            f"{row.economic_universe_stocks} | {row.sh_stocks} | {row.sz_stocks} | "
            f"{row.verified_sina_available_stocks} | {row.audit_completeness} | "
            f"{row.technical_classification} |"
        )
    lines.extend(
        [
            "",
            "## Development / held-out split",
            "",
            sentence(
                (
                    "No split is finalized. A deterministic candidate rule is: sort technically ",
                    "eligible non-pharma C3 paths by `(c1_name, c2_name, c3_name)` using Unicode ",
                    "code-point order; within each C1 stratum, assign every third industry to ",
                    "held-out and the others to development, with a global deterministic ",
                    "rebalancing step if this leaves fewer than three held-out industries. ",
                    "However, the desired held-out fraction, minimum held-out count, and whether ",
                    "C1-stratified allocation adequately preserves structural diversity are ",
                    "substantive researcher decisions and must be frozen before outcomes.",
                )
            ),
            "",
            sentence(
                (
                    "Pharma remains the discovery/development reference and can never count as ",
                    "external replication evidence. The frozen pharma study is not rerun.",
                )
            ),
            "",
            "## Decisions required before Stage VIII-A",
            "",
            "1. Resolve taxonomy provider/version/effective date and snapshot policy.",
            sentence(
                (
                    "2. Authorize outcome-blind collection of listing and Sina availability data ",
                    "for non-pharma candidates.",
                )
            ),
            sentence(
                (
                    "3. Freeze held-out fraction, minimum held-out count, and deterministic ",
                    "stratification rule before any Stage VIII outcome is inspected.",
                )
            ),
            "",
            sentence(
                (
                    "Stage VIII-A is blocked by missing non-pharma technical metadata, not by an ",
                    "observed empirical result.",
                )
            ),
        ]
    )
    return "\n".join(lines) + "\n"


def build_audit(
    taxonomy_path: Path,
    metadata_path: Path,
    calendar_path: Path,
    price_dir: Path,
    intermediate_dir: Path,
    diagnostics_dir: Path,
) -> pd.DataFrame:
    """Build validated Parquet/CSV/report audit artifacts."""

    taxonomy = pd.read_parquet(taxonomy_path)
    metadata = pd.read_parquet(metadata_path)
    calendar = pd.read_parquet(calendar_path)
    stocks = stock_feasibility(taxonomy, metadata, calendar, price_dir)
    inventory = build_inventory(stocks)

    intermediate_dir.mkdir(parents=True, exist_ok=True)
    diagnostics_dir.mkdir(parents=True, exist_ok=True)
    stocks.to_parquet(
        intermediate_dir / "taxonomy_candidate_ledger.parquet", index=False
    )
    inventory.to_parquet(intermediate_dir / "industry_inventory.parquet", index=False)
    inventory.to_csv(diagnostics_dir / "industry_inventory.csv", index=False)
    (diagnostics_dir / "universe_audit_report.md").write_text(
        render_report(inventory, taxonomy_path.as_posix()), encoding="utf-8"
    )
    return inventory


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--taxonomy",
        type=Path,
        default=Path("data/raw/metadata/taxonomy/company(2).parquet"),
    )
    parser.add_argument(
        "--metadata",
        type=Path,
        default=Path(
            "data/intermediate/universe/"
            "pharma_chemical_preparations_availability.parquet"
        ),
    )
    parser.add_argument(
        "--calendar",
        type=Path,
        default=Path("data/processed/panels/a_share_trading_calendar.parquet"),
    )
    parser.add_argument("--price-dir", type=Path, default=Path("data/raw/prices/sina"))
    parser.add_argument(
        "--intermediate-dir",
        type=Path,
        default=Path("data/intermediate/cross_industry"),
    )
    parser.add_argument(
        "--diagnostics-dir",
        type=Path,
        default=Path("outputs/diagnostics/cross_industry"),
    )
    args = parser.parse_args()
    inventory = build_audit(
        args.taxonomy,
        args.metadata,
        args.calendar,
        args.price_dir,
        args.intermediate_dir,
        args.diagnostics_dir,
    )
    c3 = inventory[inventory["taxonomy_level"].eq("C3")]
    print(c3["technical_classification"].value_counts().to_string())


if __name__ == "__main__":
    main()
