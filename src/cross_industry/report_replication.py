"""Publication-oriented diagnostics for frozen Stage VIII-A replication."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cross_industry.summarize_replication import PATH_COLUMNS, _finite

DESCRIPTIVE_MEASURES = [
    "frequency_abs_z_fixed_ge_2",
    "frequency_abs_z_roll_ge_2",
    "gross_cumulative_return",
    "net_5bps_cumulative_return",
    "net_10bps_cumulative_return",
    "net_20bps_cumulative_return",
    "gross_sharpe",
    "net_10bps_sharpe",
    "total_turnover",
    "n_entries",
    "n_completed_trades",
]


def descriptive_summaries(
    performance: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Summarize pair-windows by industry-year, then equal-weight years."""

    required = {
        *PATH_COLUMNS,
        "trading_window",
        "abs_beta_drift",
        *DESCRIPTIVE_MEASURES,
    }
    missing = required - set(performance.columns)
    if missing:
        raise ValueError(f"Performance input missing columns: {sorted(missing)}")
    rows = []
    for key, group in performance.groupby(
        [*PATH_COLUMNS, "trading_window"], sort=True, dropna=False
    ):
        record = dict(zip([*PATH_COLUMNS, "trading_window"], key, strict=True))
        record["pair_windows"] = len(group)
        for measure in DESCRIPTIVE_MEASURES:
            values = _finite(group[measure]).dropna()
            record[f"median_{measure}"] = values.median() if len(values) else np.nan
            record[f"valid_{measure}"] = len(values)
        for outcome in [
            "gross_cumulative_return",
            "gross_sharpe",
            "net_10bps_cumulative_return",
        ]:
            values = group[["abs_beta_drift", outcome]].apply(_finite).dropna()
            for method in ["spearman", "pearson"]:
                valid = (
                    len(values) >= 2
                    and values["abs_beta_drift"].nunique() >= 2
                    and values[outcome].nunique() >= 2
                )
                record[f"{method}_abs_beta_drift_{outcome}"] = (
                    values["abs_beta_drift"].corr(values[outcome], method=method)
                    if valid
                    else np.nan
                )
        rows.append(record)
    annual = (
        pd.DataFrame(rows)
        .sort_values([*PATH_COLUMNS, "trading_window"])
        .reset_index(drop=True)
    )

    metric_columns = [
        column
        for column in annual.columns
        if column.startswith(("median_", "spearman_", "pearson_"))
    ]
    industry_rows = []
    for key, group in annual.groupby(PATH_COLUMNS, sort=True, dropna=False):
        record = dict(zip(PATH_COLUMNS, key, strict=True))
        record["valid_industry_years"] = group["trading_window"].nunique()
        for column in metric_columns:
            values = _finite(group[column]).dropna()
            record[column] = values.median() if len(values) else np.nan
            record[f"{column}_valid_years"] = len(values)
        industry_rows.append(record)
    industry = (
        pd.DataFrame(industry_rows).sort_values(PATH_COLUMNS).reset_index(drop=True)
    )
    return annual, industry


def render_report(
    primary_industry: pd.DataFrame,
    descriptive_industry: pd.DataFrame,
    labels: dict[str, str],
    sample: pd.DataFrame,
) -> str:
    """Render the Stage VIII-A development-only report."""

    return f"""# Stage VIII-A Cross-Industry M0 Replication

## Boundary

- External development industries: {len(primary_industry)}.
- Held-out industries inspected: 0.
- Complete OOS years: 2018–2025.
- Pair-window pooled statistics are supplementary; primary reducers are
  industry-year then equal-year industry medians and equal-industry summaries.

## Frozen classification

- EQ3: `{labels["EQ3"]}`.
- EQ4: `{labels["EQ4"]}`.
- EQ5: `{labels["EQ5"]}`.
- Overall: `{labels["overall"]}`.

## Sample accounting

- Stage-I candidates: {int(sample.stage_i_candidates.sum()):,}.
- Stage-I selected pair-windows: {int(sample.stage_i_selected.sum()):,}.
- Stage-IV pair-windows: {int(sample.stage_iv_pair_windows.sum()):,}.

## Interpretation boundary

These results describe external-development replication only. They are not
held-out validation, a pooled portfolio, an inferential significance claim, or
authorization to revise the frozen methodology. Descriptive tables retain all
industry and annual sample counts. Supplementary correlations do not enter the
classification.
"""


def create_figures(
    annual: pd.DataFrame,
    industry: pd.DataFrame,
    primary_industry: pd.DataFrame,
    output: Path,
) -> list[Path]:
    """Create prespecified Stage VIII-A descriptive figures."""

    output.mkdir(parents=True, exist_ok=True)
    labels = primary_industry[PATH_COLUMNS].agg("/".join, axis=1)
    paths = []

    fig, ax = plt.subplots(figsize=(10, 6))
    pivot = annual.pivot_table(
        index=PATH_COLUMNS,
        columns="trading_window",
        values="median_gross_cumulative_return",
    )
    ax.imshow(pivot.to_numpy(), aspect="auto", cmap="RdBu_r")
    ax.set_title("Industry-year median M0 gross return")
    ax.set_xlabel("Trading year")
    ax.set_ylabel("Industry")
    ax.set_xticks(range(len(pivot.columns)), pivot.columns, rotation=45)
    fig.tight_layout()
    path = output / "stage_viii_a_industry_year_economics.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(industry))
    ax.scatter(x, industry["median_frequency_abs_z_fixed_ge_2"], label="Fixed Z")
    ax.scatter(x, industry["median_frequency_abs_z_roll_ge_2"], label="Rolling Z")
    ax.set_xticks(x, labels, rotation=90, fontsize=6)
    ax.set_ylabel("Median annual extreme-Z frequency")
    ax.legend()
    fig.tight_layout()
    path = output / "stage_viii_a_normalization_absorption.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(
        x,
        primary_industry["industry_survival_rate"],
        label="Stationarity survival",
    )
    ax.axhline(0.5, color="black", linestyle="--", linewidth=1)
    ax.set_xticks(x, labels, rotation=90, fontsize=6)
    ax.set_ylabel("Median annual survival rate")
    fig.tight_layout()
    path = output / "stage_viii_a_stationarity_survival.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(
        primary_industry["industry_eq5_spearman"],
        primary_industry["industry_median_m0_net_return_10bps"],
    )
    ax.axvline(0, color="black", linestyle="--", linewidth=1)
    ax.axhline(0, color="black", linestyle="--", linewidth=1)
    ax.set_xlabel("Median annual beta-drift / 10-bps return Spearman")
    ax.set_ylabel("Median annual M0 net return, 10 bps")
    fig.tight_layout()
    path = output / "stage_viii_a_beta_drift_economics.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)
    return paths


def run_repository(root: Path = Path(".")) -> dict[str, object]:
    performance = pd.read_parquet(
        root
        / "data/processed/cross_industry/stage_viii_a_pair_window_performance.parquet"
    )
    primary_industry = pd.read_parquet(
        root / "data/processed/cross_industry/stage_viii_a_industry.parquet"
    )
    labels = json.loads(
        (
            root / "outputs/diagnostics/cross_industry/stage_viii_a_classification.json"
        ).read_text(encoding="utf-8")
    )["classification"]
    sample = pd.read_csv(
        root / "outputs/diagnostics/cross_industry/stage_viii_a_sample_accounting.csv"
    )
    annual, industry = descriptive_summaries(performance)
    tables = root / "outputs/tables/cross_industry/stage_viii_a"
    tables.mkdir(parents=True, exist_ok=True)
    annual.to_csv(tables / "descriptive_industry_year.csv", index=False)
    industry.to_csv(tables / "descriptive_industry.csv", index=False)
    primary_industry.to_csv(tables / "primary_industry_metrics.csv", index=False)
    sample.to_csv(tables / "sample_accounting.csv", index=False)
    figures = create_figures(
        annual,
        industry,
        primary_industry,
        root / "outputs/figures/cross_industry/stage_viii_a",
    )
    report = render_report(primary_industry, industry, labels, sample)
    report_path = root / "outputs/diagnostics/cross_industry/stage_viii_a_report.md"
    report_path.write_text(report, encoding="utf-8")
    return {"tables": 4, "figures": len(figures), "report": str(report_path)}


def main() -> None:
    print(json.dumps(run_repository(), indent=2))


if __name__ == "__main__":
    main()
