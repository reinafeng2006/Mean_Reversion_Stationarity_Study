"""Reporting for strictly descriptive Stage VIII-B heterogeneity."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cross_industry.heterogeneity import DESCRIPTORS, OUTCOMES, PATH


def _value(distributions: pd.DataFrame, metric: str, field: str) -> float:
    row = distributions.loc[distributions["metric"].eq(metric)]
    if len(row) != 1:
        raise ValueError(f"Missing unique distribution record for {metric}")
    return float(row.iloc[0][field])


def descriptive_ranks(industry: pd.DataFrame) -> pd.DataFrame:
    """Attach transparent outcome ranks without using them for selection."""

    result = industry[[*PATH, *OUTCOMES]].copy()
    result.insert(
        0, "industry_id", [f"I{index:02d}" for index in range(1, len(result) + 1)]
    )
    for outcome in OUTCOMES:
        result[f"{outcome}_descriptive_rank"] = result[outcome].rank(
            ascending=False, method="min", na_option="bottom"
        )
    return result.sort_values(PATH).reset_index(drop=True)


def _heatmap(associations: pd.DataFrame, path: Path) -> None:
    matrix = associations.pivot(
        index="descriptor", columns="outcome", values="spearman_rho"
    )
    matrix = matrix.reindex(index=DESCRIPTORS, columns=OUTCOMES)
    fig, axis = plt.subplots(figsize=(12, 7))
    image = axis.imshow(matrix, vmin=-1, vmax=1, cmap="coolwarm", aspect="auto")
    axis.set_xticks(
        range(len(OUTCOMES)), [item.replace("_", "\n") for item in OUTCOMES]
    )
    axis.set_yticks(
        range(len(DESCRIPTORS)), [item.replace("_", " ") for item in DESCRIPTORS]
    )
    axis.tick_params(axis="x", labelrotation=35, labelsize=7)
    axis.tick_params(axis="y", labelsize=8)
    for row in range(len(DESCRIPTORS)):
        for column in range(len(OUTCOMES)):
            value = matrix.iloc[row, column]
            axis.text(column, row, f"{value:.2f}", ha="center", va="center", fontsize=7)
    axis.set_title("Stage VIII-B descriptive Spearman rho (18 equal-weight industries)")
    fig.colorbar(image, ax=axis, label="Spearman rho; no inferential test")
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _eq2_scatter(industry: pd.DataFrame, path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    pairs = [
        ("median_phi_is", "median_phi_oos", "Formation phi", "OOS phi"),
        (
            "median_valid_formation_half_life",
            "median_oos_half_life",
            "Formation half-life",
            "OOS half-life",
        ),
    ]
    for axis, (x_name, y_name, x_label, y_label) in zip(axes, pairs, strict=True):
        axis.scatter(industry[x_name], industry[y_name], alpha=0.8)
        axis.set_xlabel(x_label)
        axis.set_ylabel(y_label)
        axis.grid(alpha=0.2)
    fig.suptitle("EQ2 persistence-speed heterogeneity (industry medians)")
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _outcome_ranges(industry: pd.DataFrame, path: Path) -> None:
    standardized = industry[OUTCOMES].apply(
        lambda values: (
            (values - values.median()) / (values.quantile(0.75) - values.quantile(0.25))
            if values.quantile(0.75) != values.quantile(0.25)
            else np.nan
        )
    )
    fig, axis = plt.subplots(figsize=(12, 5))
    axis.boxplot(
        [standardized[item].dropna() for item in OUTCOMES], tick_labels=OUTCOMES
    )
    axis.tick_params(axis="x", labelrotation=35, labelsize=8)
    axis.axhline(0, color="black", linewidth=0.7)
    axis.set_ylabel("Median-centered value / interquartile range")
    axis.set_title("Equal-weight industry heterogeneity across prespecified outcomes")
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _industry_profiles(industry: pd.DataFrame, path: Path) -> None:
    labels = [f"I{index:02d}" for index in range(1, len(industry) + 1)]
    order = np.arange(len(industry))
    fig, axes = plt.subplots(1, 3, figsize=(15, 7), sharey=True)
    metrics = [
        ("stationarity_survival_rate", "EQ3 survival"),
        ("median_m0_net_return_10bps", "EQ4 median net return (10 bps)"),
        ("beta_drift_performance_spearman", "EQ5 beta-drift/performance rho"),
    ]
    for axis, (metric, title) in zip(axes, metrics, strict=True):
        axis.scatter(industry[metric], order)
        axis.axvline(0, color="black", linewidth=0.7)
        axis.set_title(title)
        axis.grid(alpha=0.2)
    axes[0].set_yticks(order, labels, fontsize=7)
    fig.suptitle(
        "Development industries (IDs map to rank table; ordering is not selection)"
    )
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def build_report(
    industry: pd.DataFrame,
    distributions: pd.DataFrame,
    associations: pd.DataFrame,
) -> tuple[str, dict[str, object]]:
    """Return the descriptive report and pre-Stage-VIII-C stopping record."""

    lookup = associations.set_index(["descriptor", "outcome"])["spearman_rho"]
    phi_phi = float(lookup[("median_phi_is", "median_phi_oos")])
    phi_half = float(lookup[("median_phi_is", "median_oos_half_life")])
    half_phi = float(lookup[("median_valid_formation_half_life", "median_phi_oos")])
    half_half = float(
        lookup[("median_valid_formation_half_life", "median_oos_half_life")]
    )
    positive_net = int(industry["median_m0_net_return_10bps"].gt(0).sum())
    positive_absorption = int(industry["median_rolling_absorption"].gt(0).sum())
    negative_eq5 = int(industry["beta_drift_performance_spearman"].lt(0).sum())
    gate = {
        "stage_viii_c_status": "YELLOW_RESEARCHER_DECISION_REQUIRED",
        "held_out_industries_inspected": 0,
        "candidate_evidence_question": "EQ2_stationarity_versus_persistence_speed",
        "candidate_relationship": "formation_phi_and_half_life_to_oos_phi_and_half_life",
        "candidate_is_formation_only": True,
        "candidate_was_prespecified": True,
        "model_implemented": False,
        "reason": (
            "The prespecified formation and OOS persistence-speed measures show a "
            "coherent same-concept descriptive ordering across all 18 development "
            "industries. Any model target, formula, and acceptance rule remain YELLOW."
        ),
        "descriptive_spearman": {
            "phi_is_to_phi_oos": phi_phi,
            "phi_is_to_oos_half_life": phi_half,
            "formation_half_life_to_phi_oos": half_phi,
            "formation_half_life_to_oos_half_life": half_half,
        },
    }
    report = f"""# Stage VIII-B Descriptive Cross-Industry Heterogeneity

## Boundary and sample

- Scope: 18 external development industries; seven held-out industries inspected: 0.
- Complete industry-years: 144 (2018–2025).
- Reducer: median across valid annual industry values, followed by equal-industry summaries.
- Analysis: descriptive only. No inferential test, p-value, regression, model selection, clustering, composite score, or data-driven subgroup was used.

## EQ2 — persistence speed

Formation phi medians range from {_value(distributions, "median_phi_is", "minimum"):.4f} to {_value(distributions, "median_phi_is", "maximum"):.4f}; OOS phi medians range from {_value(distributions, "median_phi_oos", "minimum"):.4f} to {_value(distributions, "median_phi_oos", "maximum"):.4f}. Median valid formation half-life ranges from {_value(distributions, "median_valid_formation_half_life", "minimum"):.2f} to {_value(distributions, "median_valid_formation_half_life", "maximum"):.2f} common observations, compared with {_value(distributions, "median_oos_half_life", "minimum"):.2f} to {_value(distributions, "median_oos_half_life", "maximum"):.2f} OOS.

Across the 18 equal-weight industries, descriptive Spearman rho is {phi_phi:.3f} for formation phi versus OOS phi and {half_half:.3f} for formation versus OOS half-life. The cross-metric values are {phi_half:.3f} and {half_phi:.3f}. These are exploratory ordering summaries, not significance, prediction, or causality claims.

## EQ3 — OOS stationarity survival

Industry median annual survival ranges from {_value(distributions, "stationarity_survival_rate", "minimum"):.2%} to {_value(distributions, "stationarity_survival_rate", "maximum"):.2%}, with an equal-industry median of {_value(distributions, "stationarity_survival_rate", "median"):.2%}. The variation remains entirely below 50%, consistent with the frozen Stage VIII-A directional classification, while showing material differences in degree.

## EQ4 — statistical versus economic behavior

Rolling normalization absorption is positive in {positive_absorption}/18 industries and ranges from {_value(distributions, "median_rolling_absorption", "minimum"):.3f} to {_value(distributions, "median_rolling_absorption", "maximum"):.3f}. Median M0 net cumulative return at 10 bps is positive in {positive_net}/18 industries, ranging from {_value(distributions, "median_m0_net_return_10bps", "minimum"):.2%} to {_value(distributions, "median_m0_net_return_10bps", "maximum"):.2%}. This describes heterogeneity and coexistence; it does not rank industries as investments or imply stationarity causes performance.

Fixed extreme-Z frequency ranges from {_value(distributions, "median_fixed_extreme_z_frequency", "minimum"):.3f} to {_value(distributions, "median_fixed_extreme_z_frequency", "maximum"):.3f}; rolling frequency ranges from {_value(distributions, "median_rolling_extreme_z_frequency", "minimum"):.3f} to {_value(distributions, "median_rolling_extreme_z_frequency", "maximum"):.3f}. Gross cumulative return ranges from {_value(distributions, "median_m0_gross_return", "minimum"):.2%} to {_value(distributions, "median_m0_gross_return", "maximum"):.2%}; 10-bps net Sharpe ranges from {_value(distributions, "median_m0_net_sharpe_10bps", "minimum"):.3f} to {_value(distributions, "median_m0_net_sharpe_10bps", "maximum"):.3f}. Median turnover ranges from {_value(distributions, "median_m0_turnover", "minimum"):.2f} to {_value(distributions, "median_m0_turnover", "maximum"):.2f}, and median time in market from {_value(distributions, "median_m0_time_in_market", "minimum"):.2%} to {_value(distributions, "median_m0_time_in_market", "maximum"):.2%}.

## EQ5 — relationship drift

Median absolute beta drift ranges from {_value(distributions, "median_abs_beta_drift", "minimum"):.3f} to {_value(distributions, "median_abs_beta_drift", "maximum"):.3f}. The frozen within-industry-year beta-drift/net-return association is negative in {negative_eq5}/18 industries, with an equal-industry median of {_value(distributions, "beta_drift_performance_spearman", "median"):.3f}. Magnitudes vary materially, but the direction is uniform in this development sample.

Other median drift ranges are {_value(distributions, "median_abs_level_drift_std", "minimum"):.3f}–{_value(distributions, "median_abs_level_drift_std", "maximum"):.3f} for standardized level drift, {_value(distributions, "median_abs_log_volatility_ratio", "minimum"):.3f}–{_value(distributions, "median_abs_log_volatility_ratio", "maximum"):.3f} for absolute log-volatility drift, {_value(distributions, "median_abs_phi_drift", "minimum"):.3f}–{_value(distributions, "median_abs_phi_drift", "maximum"):.3f} for absolute phi drift, and {_value(distributions, "median_relative_beta_drift", "minimum"):.3f}–{_value(distributions, "median_relative_beta_drift", "maximum"):.3f} for relative beta drift.

## Formation-only descriptors versus EQ3–EQ5

The complete 9-by-7 matrix is reported without selecting a best descriptor. Cross-industry sample-size and selected-pair descriptors generally order positively with survival and median net return, while formation phi and half-life order positively with OOS persistence measures and negatively with median net return. Formation Engle-Granger p-value, return correlation, and selection-share relationships are mixed across outcomes. These patterns may reflect scale, mechanical selection, or common measurement structure; Stage VIII-B does not resolve those alternatives.

## Stage VIII-C stopping gate

Stage VIII-C is not authorized automatically. A clear descriptive structure exists only for the prespecified same-concept EQ2 relationship: formation phi/half-life versus OOS phi/half-life. This is sufficiently interpretable to justify a YELLOW design decision, but not a model claim. The candidate closes the EQ2 missing link only partially: it asks whether formation persistence speed generalizes to later persistence speed across omitted industries. It does not establish OOS stationarity survival, economic benefit, or a deployable filter.

No predictor set, target transformation, model class, acceptance rule, or held-out evaluation has been chosen. The seven held-out industries remain sealed.
"""
    return report, gate


def run_repository(root: Path = Path(".")) -> dict[str, object]:
    """Create Stage VIII-B reports, tables, figures, and stopping record."""

    diagnostics = root / "outputs/diagnostics/cross_industry"
    industry = pd.read_csv(diagnostics / "stage_viii_b_industry.csv")
    distributions = pd.read_csv(diagnostics / "stage_viii_b_distributions.csv")
    associations = pd.read_csv(diagnostics / "stage_viii_b_descriptor_outcome.csv")
    report, gate = build_report(industry, distributions, associations)
    ranks = descriptive_ranks(industry)
    tables = root / "outputs/tables/cross_industry/stage_viii_b"
    figures = root / "outputs/figures/cross_industry/stage_viii_b"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    ranks.to_csv(tables / "descriptive_outcome_ranks.csv", index=False)
    _heatmap(associations, figures / "descriptor_outcome_spearman.png")
    _eq2_scatter(industry, figures / "eq2_persistence_speed.png")
    _outcome_ranges(industry, figures / "equal_industry_outcome_distributions.png")
    _industry_profiles(industry, figures / "development_industry_profiles.png")
    (diagnostics / "stage_viii_b_report.md").write_text(report, encoding="utf-8")
    (diagnostics / "stage_viii_b_stage_viii_c_gate.json").write_text(
        json.dumps(gate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return gate


def main() -> None:
    print(json.dumps(run_repository(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
