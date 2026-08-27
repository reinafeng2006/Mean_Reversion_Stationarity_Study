"""Frozen industry-year aggregation and Stage VIII-A replication classification."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

PATH_COLUMNS = ["c1_name", "c2_name", "c3_name"]
GROUP_COLUMNS = [*PATH_COLUMNS, "trading_window"]


def _finite(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)


def annual_metrics(performance: pd.DataFrame) -> pd.DataFrame:
    """Calculate frozen primary metrics within each development industry-year."""

    required = {
        *GROUP_COLUMNS,
        "oos_adf_pvalue",
        "stationary_oos_baseline",
        "net_10bps_cumulative_return",
        "abs_beta_drift",
        "phi_IS",
        "phi_OOS",
        "half_life_IS",
        "oos_half_life",
    }
    missing = required - set(performance.columns)
    if missing:
        raise ValueError(f"Performance input missing columns: {sorted(missing)}")

    records: list[dict[str, object]] = []
    for key, group in performance.groupby(GROUP_COLUMNS, sort=True, dropna=False):
        record = dict(zip(GROUP_COLUMNS, key, strict=True))
        adf_valid = _finite(group["oos_adf_pvalue"]).notna()
        denominator = int(adf_valid.sum())
        numerator = int(
            group.loc[adf_valid, "stationary_oos_baseline"]
            .astype("boolean")
            .fillna(False)
            .sum()
        )
        record.update(
            survival_numerator=numerator,
            survival_denominator=denominator,
            survival_rate=numerator / denominator if denominator else np.nan,
            survival_valid=denominator > 0,
            survival_invalid_reason=None if denominator else "zero_usable_adf_pairs",
        )

        net = _finite(group["net_10bps_cumulative_return"]).dropna()
        record.update(
            net_10bps_pair_windows=len(net),
            median_m0_net_return_10bps=net.median() if len(net) else np.nan,
            net_return_valid=bool(len(net)),
            net_return_invalid_reason=None
            if len(net)
            else "no_finite_m0_net_return_10bps",
        )

        association = group[["abs_beta_drift", "net_10bps_cumulative_return"]].copy()
        association["abs_beta_drift"] = _finite(association["abs_beta_drift"])
        association["net_10bps_cumulative_return"] = _finite(
            association["net_10bps_cumulative_return"]
        )
        association = association.dropna()
        reason = None
        if len(association) < 2:
            reason = "insufficient_finite_pair_windows"
        elif association["abs_beta_drift"].nunique() < 2:
            reason = "constant_absolute_beta_drift"
        elif association["net_10bps_cumulative_return"].nunique() < 2:
            reason = "constant_m0_net_return_10bps"
        spearman = (
            association["abs_beta_drift"].corr(
                association["net_10bps_cumulative_return"], method="spearman"
            )
            if reason is None
            else np.nan
        )
        if reason is None and not np.isfinite(spearman):
            reason = "non_finite_spearman"
            spearman = np.nan
        record.update(
            eq5_pair_windows=len(association),
            eq5_spearman=spearman,
            eq5_valid=reason is None,
            eq5_invalid_reason=reason,
        )

        for column in ["phi_IS", "phi_OOS", "half_life_IS", "oos_half_life"]:
            values = _finite(group[column]).dropna()
            record[f"median_{column}"] = values.median() if len(values) else np.nan
            record[f"{column}_valid"] = bool(len(values))
        records.append(record)
    return pd.DataFrame(records).sort_values(GROUP_COLUMNS).reset_index(drop=True)


def _years(values: pd.DataFrame, valid: pd.Series) -> tuple[int, str, str]:
    included = sorted(values.loc[valid, "trading_window"].astype(str).tolist())
    unavailable = sorted(values.loc[~valid, "trading_window"].astype(str).tolist())
    return len(included), ",".join(included), ",".join(unavailable)


def industry_metrics(annual: pd.DataFrame) -> pd.DataFrame:
    """Reduce annual values by equal-year median and preserve missingness audits."""

    metrics = {
        "survival_rate": "industry_survival_rate",
        "median_m0_net_return_10bps": "industry_median_m0_net_return_10bps",
        "eq5_spearman": "industry_eq5_spearman",
        "median_phi_IS": "industry_phi_IS",
        "median_phi_OOS": "industry_phi_OOS",
        "median_half_life_IS": "industry_half_life_IS",
        "median_oos_half_life": "industry_half_life_OOS",
    }
    records: list[dict[str, object]] = []
    for key, group in annual.groupby(PATH_COLUMNS, sort=True, dropna=False):
        record = dict(zip(PATH_COLUMNS, key, strict=True))
        for source, target in metrics.items():
            values = _finite(group[source])
            valid = values.notna()
            count, included, unavailable = _years(group, valid)
            record[target] = values[valid].median() if count else np.nan
            record[f"{target}_valid_years"] = count
            record[f"{target}_invalid_years"] = int((~valid).sum())
            record[f"{target}_years_included"] = included
            record[f"{target}_years_unavailable"] = unavailable
            reason_column = (
                "survival_invalid_reason"
                if source == "survival_rate"
                else "net_return_invalid_reason"
                if source == "median_m0_net_return_10bps"
                else "eq5_invalid_reason"
                if source == "eq5_spearman"
                else None
            )
            invalid_records = []
            for index in group.index[~valid]:
                reason = (
                    group.at[index, reason_column]
                    if reason_column is not None
                    else "metric_undefined"
                )
                invalid_records.append(f"{group.at[index, 'trading_window']}:{reason}")
            record[f"{target}_invalid_reasons"] = ";".join(invalid_records)
        record["eq4_coexistence"] = bool(
            np.isfinite(record["industry_survival_rate"])
            and np.isfinite(record["industry_median_m0_net_return_10bps"])
            and record["industry_survival_rate"] < 0.5
            and record["industry_median_m0_net_return_10bps"] > 0
        )
        records.append(record)
    return pd.DataFrame(records).sort_values(PATH_COLUMNS).reset_index(drop=True)


def directional_classification(
    values: pd.Series, *, threshold: float, favorable: str
) -> tuple[str, dict[str, object]]:
    """Apply a frozen median-plus-direction-count classification."""

    finite = _finite(values).dropna()
    if finite.empty:
        return "NOT COMPARABLE", {"comparable_industries": 0}
    below = int(finite.lt(threshold).sum())
    above = int(finite.gt(threshold).sum())
    median = float(finite.median())
    if favorable == "below":
        median_condition = median < threshold
        count_condition = below > above
    else:
        median_condition = median > threshold
        count_condition = above > below
    label = (
        "REPLICATED"
        if median_condition and count_condition
        else "PARTIALLY REPLICATED"
        if median_condition != count_condition
        else "NOT REPLICATED"
    )
    return label, {
        "comparable_industries": len(finite),
        "median": median,
        "below": below,
        "above": above,
        "neutral": int(finite.eq(threshold).sum()),
    }


def classify(industry: pd.DataFrame) -> tuple[dict[str, str], dict[str, object]]:
    """Classify EQ3/EQ4/EQ5 and derive the frozen overall label."""

    eq3, eq3_audit = directional_classification(
        industry["industry_survival_rate"], threshold=0.5, favorable="below"
    )
    eq5, eq5_audit = directional_classification(
        industry["industry_eq5_spearman"], threshold=0.0, favorable="below"
    )
    comparable_eq4 = industry[
        _finite(industry["industry_survival_rate"]).notna()
        & _finite(industry["industry_median_m0_net_return_10bps"]).notna()
    ]
    coexist = int(comparable_eq4["eq4_coexistence"].sum())
    if comparable_eq4.empty:
        eq4 = "NOT COMPARABLE"
    elif coexist > len(comparable_eq4) / 2:
        eq4 = "REPLICATED"
    elif coexist:
        eq4 = "PARTIALLY REPLICATED"
    else:
        eq4 = "NOT REPLICATED"
    labels = {"EQ3": eq3, "EQ4": eq4, "EQ5": eq5}
    if "NOT COMPARABLE" in labels.values():
        overall = "OVERALL CLASSIFICATION NOT ASSIGNED DUE TO PRIMARY-TARGET NON-COMPARABILITY"
    else:
        replicated = sum(value == "REPLICATED" for value in labels.values())
        partial = sum(value == "PARTIALLY REPLICATED" for value in labels.values())
        if replicated == 3:
            overall = "BROADLY REPLICATED"
        elif replicated == 2 and partial == 1:
            overall = "BROADLY REPLICATED WITH QUALIFICATION"
        elif replicated == 2:
            overall = "PARTIALLY REPLICATED"
        elif replicated == 1:
            overall = "LIMITED REPLICATION"
        else:
            overall = "NOT REPLICATED"
    labels["overall"] = overall
    audit = {
        "EQ3": eq3_audit,
        "EQ4": {
            "comparable_industries": len(comparable_eq4),
            "coexistence_industries": coexist,
        },
        "EQ5": eq5_audit,
    }
    return labels, audit


def atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.parquet")
    frame.to_parquet(temporary, index=False)
    temporary.replace(path)


def run_repository(root: Path = Path(".")) -> dict[str, str]:
    """Build frozen Stage VIII-A aggregations and classifications."""

    performance = pd.read_parquet(
        root
        / "data/processed/cross_industry/stage_viii_a_pair_window_performance.parquet"
    )
    annual = annual_metrics(performance)
    industry = industry_metrics(annual)
    labels, audit = classify(industry)
    processed = root / "data/processed/cross_industry"
    atomic_parquet(annual, processed / "stage_viii_a_industry_year.parquet")
    atomic_parquet(industry, processed / "stage_viii_a_industry.parquet")
    diagnostics = root / "outputs/diagnostics/cross_industry"
    annual.to_csv(diagnostics / "stage_viii_a_industry_year.csv", index=False)
    industry.to_csv(diagnostics / "stage_viii_a_industry.csv", index=False)
    payload = {"classification": labels, "audit": audit}
    (diagnostics / "stage_viii_a_classification.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return labels


def main() -> None:
    print(json.dumps(run_repository(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
