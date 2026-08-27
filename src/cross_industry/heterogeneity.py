"""Strictly descriptive Stage VIII-B cross-industry heterogeneity analysis."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from cross_industry.access_control import load_frozen_assignment, select_scope

PATH = ["c1_name", "c2_name", "c3_name"]
GROUP = [*PATH, "trading_window"]
DESCRIPTORS = [
    "eligible_stock_count",
    "possible_unordered_pair_count",
    "stage_i_candidate_pair_count",
    "stage_i_selected_pair_count",
    "selected_pair_share",
    "median_formation_return_correlation",
    "median_formation_engle_granger_pvalue",
    "median_phi_is",
    "median_valid_formation_half_life",
]
OUTCOMES = [
    "stationarity_survival_rate",
    "median_phi_oos",
    "median_oos_half_life",
    "median_rolling_absorption",
    "median_m0_net_return_10bps",
    "median_abs_beta_drift",
    "beta_drift_performance_spearman",
]
HETEROGENEITY_METRICS = [
    "median_phi_is",
    "median_phi_oos",
    "median_valid_formation_half_life",
    "median_oos_half_life",
    "stationarity_survival_rate",
    "median_fixed_extreme_z_frequency",
    "median_rolling_extreme_z_frequency",
    "median_rolling_absorption",
    "median_m0_gross_return",
    "median_m0_net_return_10bps",
    "median_m0_gross_sharpe",
    "median_m0_net_sharpe_10bps",
    "median_m0_turnover",
    "median_m0_time_in_market",
    "median_abs_level_drift_std",
    "median_abs_log_volatility_ratio",
    "median_abs_phi_drift",
    "median_abs_beta_drift",
    "median_relative_beta_drift",
    "beta_drift_performance_spearman",
]
PAIR_MEDIANS = {
    "phi_IS": "median_phi_is",
    "half_life_IS": "median_valid_formation_half_life",
    "phi_OOS": "median_phi_oos",
    "oos_half_life": "median_oos_half_life",
    "abs_level_drift_std": "median_abs_level_drift_std",
    "abs_log_volatility_ratio": "median_abs_log_volatility_ratio",
    "abs_phi_drift": "median_abs_phi_drift",
    "abs_beta_drift": "median_abs_beta_drift",
    "relative_beta_drift": "median_relative_beta_drift",
    "frequency_abs_z_fixed_ge_2": "median_fixed_extreme_z_frequency",
    "frequency_abs_z_roll_ge_2": "median_rolling_extreme_z_frequency",
    "gross_cumulative_return": "median_m0_gross_return",
    "net_10bps_cumulative_return": "median_m0_net_return_10bps",
    "gross_sharpe": "median_m0_gross_sharpe",
    "net_10bps_sharpe": "median_m0_net_sharpe_10bps",
    "total_turnover": "median_m0_turnover",
    "time_in_market": "median_m0_time_in_market",
}


def _finite(values: pd.Series) -> pd.Series:
    return pd.to_numeric(values, errors="coerce").replace([np.inf, -np.inf], np.nan)


def _median(values: pd.Series) -> float:
    finite = _finite(values).dropna()
    return float(finite.median()) if len(finite) else np.nan


def build_industry_year(
    eligibility: pd.DataFrame,
    candidates: pd.DataFrame,
    performance: pd.DataFrame,
    stage_a_annual: pd.DataFrame,
) -> pd.DataFrame:
    """Build one descriptive record per development industry and complete year."""

    eligibility = eligibility.copy()
    eligibility["trading_window"] = eligibility["window"].astype(str)
    candidates = candidates.copy()
    candidates["trading_window"] = candidates["trading_window"].astype(str)
    performance = performance.copy()
    performance["trading_window"] = performance["trading_window"].astype(str)
    stage_a_annual = stage_a_annual.copy()
    stage_a_annual["trading_window"] = stage_a_annual["trading_window"].astype(str)

    records: list[dict[str, object]] = []
    for key, eligible_group in eligibility.groupby(GROUP, sort=True):
        record = dict(zip(GROUP, key, strict=True))
        eligible_count = int(eligible_group["potentially_eligible"].fillna(False).sum())
        record["eligible_stock_count"] = eligible_count
        record["possible_unordered_pair_count"] = (
            eligible_count * (eligible_count - 1) // 2
        )

        mask = pd.Series(True, index=candidates.index)
        for column, value in record.items():
            if column in GROUP:
                mask &= candidates[column].eq(value)
        candidate_group = candidates.loc[mask]
        selected = candidate_group["selected_stationary_baseline"].fillna(False)
        candidate_count = len(candidate_group)
        selected_count = int(selected.sum())
        record["stage_i_candidate_pair_count"] = candidate_count
        record["stage_i_selected_pair_count"] = selected_count
        record["selected_pair_share"] = (
            selected_count / candidate_count if candidate_count else np.nan
        )
        selected_candidates = candidate_group.loc[selected]
        record["median_formation_return_correlation"] = _median(
            selected_candidates["return_correlation"]
        )
        record["median_formation_engle_granger_pvalue"] = _median(
            selected_candidates["engle_granger_pvalue"]
        )

        perf_mask = pd.Series(True, index=performance.index)
        for column, value in record.items():
            if column in GROUP:
                perf_mask &= performance[column].eq(value)
        pair_group = performance.loc[perf_mask]
        record["pair_window_count"] = len(pair_group)
        for source, target in PAIR_MEDIANS.items():
            record[target] = _median(pair_group[source])
            record[f"{target}_valid_pairs"] = int(
                _finite(pair_group[source]).notna().sum()
            )
        absorption = _finite(pair_group["frequency_abs_z_fixed_ge_2"]) - _finite(
            pair_group["frequency_abs_z_roll_ge_2"]
        )
        record["median_rolling_absorption"] = _median(absorption)
        record["median_rolling_absorption_valid_pairs"] = int(absorption.notna().sum())

        annual_mask = pd.Series(True, index=stage_a_annual.index)
        for column, value in record.items():
            if column in GROUP:
                annual_mask &= stage_a_annual[column].eq(value)
        matched = stage_a_annual.loc[annual_mask]
        if len(matched) != 1:
            raise ValueError(f"Expected one Stage VIII-A annual row for {key}")
        source = matched.iloc[0]
        record["stationarity_survival_numerator"] = int(source["survival_numerator"])
        record["stationarity_survival_denominator"] = int(
            source["survival_denominator"]
        )
        record["stationarity_survival_rate"] = source["survival_rate"]
        record["beta_drift_performance_spearman"] = source["eq5_spearman"]
        record["beta_drift_performance_valid_pairs"] = int(source["eq5_pair_windows"])
        records.append(record)

    result = pd.DataFrame(records).sort_values(GROUP).reset_index(drop=True)
    if len(result) != 18 * 8:
        raise ValueError("Stage VIII-B must contain 18 industries x 8 complete years")
    return result


def reduce_industries(annual: pd.DataFrame) -> pd.DataFrame:
    """Reduce each annual metric by the frozen equal-year industry median."""

    metric_columns = [
        column
        for column in annual.columns
        if column not in GROUP
        and not column.endswith("_numerator")
        and not column.endswith("_denominator")
        and not column.endswith("_valid_pairs")
    ]
    records: list[dict[str, object]] = []
    for key, group in annual.groupby(PATH, sort=True):
        record = dict(zip(PATH, key, strict=True))
        for column in metric_columns:
            values = _finite(group[column])
            valid = values.notna()
            record[column] = values[valid].median() if valid.any() else np.nan
            record[f"{column}_valid_years"] = int(valid.sum())
        records.append(record)
    result = pd.DataFrame(records).sort_values(PATH).reset_index(drop=True)
    if len(result) != 18:
        raise ValueError(
            "Stage VIII-B must reduce to exactly 18 development industries"
        )
    return result


def descriptor_outcome_matrix(industry: pd.DataFrame) -> pd.DataFrame:
    """Return prespecified pairwise-complete Spearman directions without inference."""

    records = []
    for descriptor in DESCRIPTORS:
        for outcome in OUTCOMES:
            values = industry[[descriptor, outcome]].apply(_finite).dropna()
            reason = None
            if len(values) < 2:
                reason = "insufficient_pairwise_complete_industries"
            elif values[descriptor].nunique() < 2:
                reason = "constant_descriptor"
            elif values[outcome].nunique() < 2:
                reason = "constant_outcome"
            rho = (
                values[descriptor].corr(values[outcome], method="spearman")
                if reason is None
                else np.nan
            )
            if reason is None and not np.isfinite(rho):
                reason = "non_finite_spearman"
                rho = np.nan
            direction = (
                ("positive" if rho > 0 else "negative" if rho < 0 else "neutral")
                if np.isfinite(rho)
                else "undefined"
            )
            records.append(
                {
                    "descriptor": descriptor,
                    "outcome": outcome,
                    "pairwise_complete_industries": len(values),
                    "spearman_rho": rho,
                    "direction": direction,
                    "valid": reason is None,
                    "invalid_reason": reason,
                }
            )
    return pd.DataFrame(records)


def distribution_summary(industry: pd.DataFrame) -> pd.DataFrame:
    """Describe equal-weight industry distributions without inference."""

    records = []
    metrics = list(dict.fromkeys([*DESCRIPTORS, *HETEROGENEITY_METRICS]))
    for metric in metrics:
        values = _finite(industry[metric]).dropna()
        records.append(
            {
                "metric": metric,
                "valid_industries": len(values),
                "mean": values.mean(),
                "std": values.std(),
                "minimum": values.min(),
                "p25": values.quantile(0.25),
                "median": values.median(),
                "p75": values.quantile(0.75),
                "maximum": values.max(),
            }
        )
    return pd.DataFrame(records)


def validate_scope(industry: pd.DataFrame, root: Path) -> dict[str, object]:
    """Fail closed unless results contain exactly the frozen development paths."""

    assignment, manifest = load_frozen_assignment(
        root / "outputs/diagnostics/cross_industry/frozen_industry_split.csv",
        root / "outputs/diagnostics/cross_industry/frozen_industry_split_manifest.json",
    )
    development = select_scope(
        assignment,
        "external_development",
        split_sha256=str(manifest["split_sha256"]),
    )
    expected = set(map(tuple, development[PATH].itertuples(index=False, name=None)))
    observed = set(map(tuple, industry[PATH].itertuples(index=False, name=None)))
    if observed != expected:
        raise ValueError("Stage VIII-B paths do not equal the frozen development scope")
    return {
        "development_industries_expected": len(expected),
        "development_industries_observed": len(observed),
        "held_out_industries_inspected": 0,
        "industry_year_rows": 18 * 8,
        "descriptor_count": len(DESCRIPTORS),
        "outcome_count": len(OUTCOMES),
        "inferential_tests_run": 0,
        "regressions_run": 0,
        "data_driven_subgroups_created": 0,
    }


def atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.parquet")
    frame.to_parquet(temporary, index=False)
    temporary.replace(path)


def run_repository(root: Path = Path(".")) -> dict[str, object]:
    """Build deterministic Stage VIII-B descriptive artifacts."""

    eligibility = pd.read_parquet(
        root
        / "data/intermediate/cross_industry/development_eligibility_by_window.parquet"
    )
    candidates = pd.read_parquet(
        root / "data/intermediate/cross_industry/stage_viii_a/pair_stationarity.parquet"
    )
    performance = pd.read_parquet(
        root
        / "data/processed/cross_industry/stage_viii_a_pair_window_performance.parquet"
    )
    stage_a_annual = pd.read_parquet(
        root / "data/processed/cross_industry/stage_viii_a_industry_year.parquet"
    )
    annual = build_industry_year(eligibility, candidates, performance, stage_a_annual)
    industry = reduce_industries(annual)
    associations = descriptor_outcome_matrix(industry)
    distributions = distribution_summary(industry)
    audit = validate_scope(industry, root)

    processed = root / "data/processed/cross_industry"
    diagnostics = root / "outputs/diagnostics/cross_industry"
    tables = root / "outputs/tables/cross_industry/stage_viii_b"
    for directory in [processed, diagnostics, tables]:
        directory.mkdir(parents=True, exist_ok=True)
    atomic_parquet(annual, processed / "stage_viii_b_industry_year.parquet")
    atomic_parquet(industry, processed / "stage_viii_b_industry.parquet")
    atomic_parquet(associations, processed / "stage_viii_b_descriptor_outcome.parquet")
    annual.to_csv(diagnostics / "stage_viii_b_industry_year.csv", index=False)
    industry.to_csv(diagnostics / "stage_viii_b_industry.csv", index=False)
    associations.to_csv(
        diagnostics / "stage_viii_b_descriptor_outcome.csv", index=False
    )
    distributions.to_csv(diagnostics / "stage_viii_b_distributions.csv", index=False)
    annual.to_csv(tables / "industry_year_metrics.csv", index=False)
    industry.to_csv(tables / "industry_metrics.csv", index=False)
    associations.to_csv(tables / "descriptor_outcome_spearman.csv", index=False)
    distributions.to_csv(tables / "equal_industry_distributions.csv", index=False)
    (diagnostics / "stage_viii_b_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return audit


def main() -> None:
    print(json.dumps(run_repository(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
