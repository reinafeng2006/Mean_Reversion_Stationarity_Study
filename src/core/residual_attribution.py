"""Stage V-A descriptive residual-instability attribution."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

IDENTIFIERS = ["trading_window", "ticker_y", "ticker_x"]
INSTABILITY = [
    "abs_level_drift_std",
    "abs_log_volatility_ratio",
    "abs_phi_drift",
    "abs_beta_drift",
]
PRIMARY_OUTCOMES = [
    "gross_cumulative_return",
    "gross_sharpe",
    "net_10bps_cumulative_return",
]
SECONDARY_OUTCOMES = [
    "net_10bps_sharpe",
    "n_completed_trades",
    "average_holding_observations",
    "total_turnover",
    "time_in_market",
]
ABSORPTION = [
    "mean_z_fixed",
    "std_z_fixed",
    "mean_z_roll",
    "std_z_roll",
    "frequency_abs_z_fixed_ge_2",
    "frequency_abs_z_roll_ge_2",
    "mean_rolling_mean_displacement",
    "mean_rolling_volatility_ratio",
]


def join_frozen(stage_iii: pd.DataFrame, stage_iv: pd.DataFrame) -> pd.DataFrame:
    """One-to-one exact join without recomputing frozen variables."""
    for label, frame in [("Stage III", stage_iii), ("Stage IV", stage_iv)]:
        if frame.duplicated(IDENTIFIERS).any():
            raise ValueError(f"{label} contains duplicate pair-window identifiers")
    columns_iii = (
        IDENTIFIERS
        + INSTABILITY
        + [
            "stationary_oos_baseline",
            "phi_OOS",
            "oos_half_life",
            "oos_half_life_valid",
            "complete_oos_year",
            "pseudo_live_ytd",
        ]
    )
    columns_iv = IDENTIFIERS + PRIMARY_OUTCOMES + SECONDARY_OUTCOMES + ABSORPTION
    merged = stage_iii[columns_iii].merge(
        stage_iv[columns_iv],
        on=IDENTIFIERS,
        how="outer",
        validate="one_to_one",
        indicator=True,
    )
    if not merged._merge.eq("both").all():
        raise ValueError(
            "Stage III and IV pair-window identifiers do not match exactly"
        )
    return merged.drop(columns="_merge").sort_values(IDENTIFIERS).reset_index(drop=True)


def correlation_table(frame: pd.DataFrame) -> pd.DataFrame:
    """Long-form Pearson and Spearman instability-performance correlations."""
    records = []
    for instability in INSTABILITY:
        for outcome in PRIMARY_OUTCOMES + SECONDARY_OUTCOMES:
            valid = (
                frame[[instability, outcome]]
                .replace([np.inf, -np.inf], np.nan)
                .dropna()
            )
            records.append(
                {
                    "instability_metric": instability,
                    "performance_outcome": outcome,
                    "n": len(valid),
                    "pearson": valid[instability].corr(
                        valid[outcome], method="pearson"
                    ),
                    "spearman": valid[instability].corr(
                        valid[outcome], method="spearman"
                    ),
                }
            )
    return pd.DataFrame(records)


def assign_quartiles(frame: pd.DataFrame, metric: str) -> pd.Series:
    """Assign deterministic near-equal pooled rank quartiles, retaining missing rows."""
    result = pd.Series(pd.NA, index=frame.index, dtype="Int64")
    valid = frame.loc[
        frame[metric].replace([np.inf, -np.inf], np.nan).notna(), IDENTIFIERS + [metric]
    ].copy()
    valid = valid.sort_values([metric] + IDENTIFIERS, kind="mergesort")
    valid["quartile"] = np.floor(np.arange(len(valid)) * 4 / len(valid)).astype(int) + 1
    result.loc[valid.index] = valid.quartile.astype("Int64")
    return result


def quartile_table(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize pooled complete-year deterministic instability quartiles."""
    records = []
    for metric in INSTABILITY:
        quartiles = assign_quartiles(frame, metric)
        for quartile in range(1, 5):
            group = frame.loc[quartiles.eq(quartile)]
            records.append(
                {
                    "instability_metric": metric,
                    "quartile": f"Q{quartile}",
                    "pair_windows": len(group),
                    "instability_min": group[metric].min(),
                    "instability_max": group[metric].max(),
                    "median_gross_cumulative_return": group.gross_cumulative_return.median(),
                    "median_gross_sharpe": group.gross_sharpe.median(),
                    "median_net_10bps_cumulative_return": group.net_10bps_cumulative_return.median(),
                    "median_net_10bps_sharpe": group.net_10bps_sharpe.median(),
                    "median_total_turnover": group.total_turnover.median(),
                    "median_completed_trades": group.n_completed_trades.median(),
                    "median_holding_observations": group.average_holding_observations.median(),
                    "median_time_in_market": group.time_in_market.median(),
                    "stationarity_survival_rate": group.stationary_oos_baseline.mean(),
                    "median_rolling_z_extreme_frequency": group.frequency_abs_z_roll_ge_2.median(),
                }
            )
    return pd.DataFrame(records)


def contrast_table(quartiles: pd.DataFrame) -> pd.DataFrame:
    """Return explicit Q1, Q4, and Q4-minus-Q1 primary contrasts."""
    outcomes = [
        "median_gross_cumulative_return",
        "median_gross_sharpe",
        "median_net_10bps_cumulative_return",
        "median_net_10bps_sharpe",
    ]
    records = []
    for metric in INSTABILITY:
        subset = quartiles.loc[quartiles.instability_metric.eq(metric)].set_index(
            "quartile"
        )
        for outcome in outcomes:
            q1, q4 = subset.loc["Q1", outcome], subset.loc["Q4", outcome]
            records.append(
                {
                    "instability_metric": metric,
                    "performance_outcome": outcome.removeprefix("median_"),
                    "q1_median": q1,
                    "q4_median": q4,
                    "q4_minus_q1": q4 - q1,
                }
            )
    return pd.DataFrame(records)


def yearly_correlations(frame: pd.DataFrame) -> pd.DataFrame:
    """Annual Spearman correlations isolated to each complete OOS year."""
    records = []
    for year, group in frame.groupby("trading_window", sort=True):
        for instability in INSTABILITY:
            for outcome in PRIMARY_OUTCOMES:
                valid = (
                    group[[instability, outcome]]
                    .replace([np.inf, -np.inf], np.nan)
                    .dropna()
                )
                records.append(
                    {
                        "trading_window": year,
                        "instability_metric": instability,
                        "performance_outcome": outcome,
                        "n": len(valid),
                        "spearman": valid[instability].corr(
                            valid[outcome], method="spearman"
                        ),
                    }
                )
    return pd.DataFrame(records)


def cross_correlations(frame: pd.DataFrame) -> pd.DataFrame:
    """Long-form Pearson and Spearman matrices among instability channels."""
    records = []
    for left in INSTABILITY:
        for right in INSTABILITY:
            if left == right:
                valid_count = int(
                    frame[left].replace([np.inf, -np.inf], np.nan).notna().sum()
                )
                records.append(
                    {
                        "metric_row": left,
                        "metric_column": right,
                        "n": valid_count,
                        "pearson": 1.0,
                        "spearman": 1.0,
                    }
                )
                continue
            valid = frame[[left, right]].replace([np.inf, -np.inf], np.nan).dropna()
            records.append(
                {
                    "metric_row": left,
                    "metric_column": right,
                    "n": len(valid),
                    "pearson": valid[left].corr(valid[right], method="pearson"),
                    "spearman": valid[left].corr(valid[right], method="spearman"),
                }
            )
    return pd.DataFrame(records)


def evidence_classification(
    correlations: pd.DataFrame, contrasts: pd.DataFrame, yearly: pd.DataFrame
) -> tuple[str, pd.DataFrame]:
    """Transparently summarize direction and consistency without model selection."""
    rows = []
    for metric in INSTABILITY:
        pooled = correlations.loc[
            correlations.instability_metric.eq(metric)
            & correlations.performance_outcome.isin(PRIMARY_OUTCOMES)
        ]
        contrast = contrasts.loc[
            contrasts.instability_metric.eq(metric)
            & contrasts.performance_outcome.isin(PRIMARY_OUTCOMES)
        ]
        annual = yearly.loc[yearly.instability_metric.eq(metric)]
        rows.append(
            {
                "instability_metric": metric,
                "median_primary_spearman": pooled.spearman.median(),
                "negative_primary_spearman_count": int(pooled.spearman.lt(0).sum()),
                "negative_q4_q1_count": int(contrast.q4_minus_q1.lt(0).sum()),
                "negative_annual_spearman_share": annual.spearman.lt(0).mean(),
                "median_absolute_primary_spearman": pooled.spearman.abs().median(),
            }
        )
    evidence = pd.DataFrame(rows)
    strongest = evidence.sort_values(
        [
            "negative_primary_spearman_count",
            "negative_q4_q1_count",
            "negative_annual_spearman_share",
            "median_absolute_primary_spearman",
        ],
        ascending=False,
    ).iloc[0]
    tied = (
        evidence.drop(index=strongest.name)
        .apply(
            lambda row: np.isclose(
                row.median_absolute_primary_spearman,
                strongest.median_absolute_primary_spearman,
                atol=0.03,
            ),
            axis=1,
        )
        .any()
    )
    if (
        strongest.negative_primary_spearman_count == 3
        and strongest.negative_q4_q1_count >= 3
        and strongest.negative_annual_spearman_share >= 0.625
        and not tied
    ):
        label = {
            "abs_beta_drift": "relationship-drift dominant",
            "abs_phi_drift": "persistence-drift dominant",
            "abs_level_drift_std": "level/volatility instability remains important",
            "abs_log_volatility_ratio": "level/volatility instability remains important",
        }[strongest.instability_metric]
    else:
        label = "mixed/inconclusive"
    return label, evidence


def render_report(
    data: pd.DataFrame,
    tables: dict[str, pd.DataFrame],
    classification: str,
    evidence: pd.DataFrame,
) -> str:
    complete, ytd = data[data.complete_oos_year], data[data.pseudo_live_ytd]
    corr, quartiles, contrasts, _yearly, cross = (
        tables[key]
        for key in ["correlations", "quartiles", "contrasts", "yearly", "cross"]
    )
    lines = [
        "# Residual Instability Attribution Report",
        "",
        "## A. Research question",
        "",
        "Which Stage III instability channels remain associated with weaker Stage IV behavior after frozen rolling mean/volatility normalization? All results are descriptive and non-causal.",
        "",
        "## B. Sample",
        "",
        f"- Exact joined pair-windows: {len(data):,}.",
        f"- Complete 2018-2025 pair-windows: {len(complete):,}.",
        f"- Separate 2026 YTD pair-windows: {len(ytd):,}.",
        f"- Duplicate identifiers: {int(data.duplicated(IDENTIFIERS).sum()):,}.",
        "",
        "## C. Instability-variable distributions",
        "",
        "| Metric | N | P25 | Median | P75 |",
        "|---|---:|---:|---:|---:|",
    ]
    for metric in INSTABILITY:
        values = complete[metric].dropna()
        lines.append(
            f"| `{metric}` | {len(values)} | {values.quantile(0.25):.4f} | {values.median():.4f} | {values.quantile(0.75):.4f} |"
        )
    lines += [
        "",
        "## D. Instability-channel cross-correlations",
        "",
        "Complete-year Spearman correlations:",
        "",
        "| Row / column | Level | Volatility | Phi | Beta |",
        "|---|---:|---:|---:|---:|",
    ]
    pivot = cross.pivot(index="metric_row", columns="metric_column", values="spearman")
    for metric in INSTABILITY:
        lines.append(
            "| `"
            + metric
            + "` | "
            + " | ".join(f"{pivot.loc[metric, col]:.3f}" for col in INSTABILITY)
            + " |"
        )
    lines += [
        "",
        "## E. Pooled instability-performance relationships",
        "",
        "| Instability | Outcome | N | Pearson | Spearman |",
        "|---|---|---:|---:|---:|",
    ]
    for row in corr[corr.performance_outcome.isin(PRIMARY_OUTCOMES)].itertuples(
        index=False
    ):
        lines.append(
            f"| `{row.instability_metric}` | `{row.performance_outcome}` | {row.n} | {row.pearson:.3f} | {row.spearman:.3f} |"
        )
    lines += [
        "",
        "## F. Quartile results",
        "",
        "| Instability | Q1 gross return | Q4 gross return | Difference | Q1 gross Sharpe | Q4 gross Sharpe | Difference |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for metric in INSTABILITY:
        subset = contrasts[contrasts.instability_metric.eq(metric)].set_index(
            "performance_outcome"
        )
        r = subset.loc["gross_cumulative_return"]
        s = subset.loc["gross_sharpe"]
        lines.append(
            f"| `{metric}` | {r.q1_median:.4f} | {r.q4_median:.4f} | {r.q4_minus_q1:.4f} | {s.q1_median:.3f} | {s.q4_median:.3f} | {s.q4_minus_q1:.3f} |"
        )
    lines += [
        "",
        "## G. Year-by-year stability",
        "",
        "Negative annual Spearman shares across the three primary outcomes:",
        "",
        "| Metric | Negative share |",
        "|---|---:|",
    ]
    for row in evidence.itertuples(index=False):
        lines.append(
            f"| `{row.instability_metric}` | {row.negative_annual_spearman_share:.1%} |"
        )
    beta_q = quartiles[quartiles.instability_metric.eq("abs_beta_drift")]
    phi_q = quartiles[quartiles.instability_metric.eq("abs_phi_drift")]
    lines += [
        "",
        "## H. Beta-drift focused analysis",
        "",
        f"Beta-drift Q1-to-Q4 gross-return medians move from {beta_q.iloc[0].median_gross_cumulative_return:.4f} to {beta_q.iloc[-1].median_gross_cumulative_return:.4f}; survival rates move from {beta_q.iloc[0].stationarity_survival_rate:.1%} to {beta_q.iloc[-1].stationarity_survival_rate:.1%}; rolling-Z extreme-frequency medians move from {beta_q.iloc[0].median_rolling_z_extreme_frequency:.3f} to {beta_q.iloc[-1].median_rolling_z_extreme_frequency:.3f}.",
        "",
        "## I. Phi-drift focused analysis",
        "",
        f"Phi-drift Q1-to-Q4 gross-return medians move from {phi_q.iloc[0].median_gross_cumulative_return:.4f} to {phi_q.iloc[-1].median_gross_cumulative_return:.4f}. Existing `phi_OOS` and `oos_half_life` are preserved in the row-level artifact; no filter is applied.",
        "",
        "## J. Level/volatility findings after rolling normalization",
        "",
        "Pooled correlations and quartile contrasts above indicate whether level and volatility drift retain material descriptive relationships after rolling normalization. Weak relationships are only evidence consistent with partial absorption, not proof of causation.",
        "",
        "## K. 2026 YTD",
        "",
        f"The separate incomplete sample contains {len(ytd)} pair-windows and {int(ytd.stationary_oos_baseline.sum())} Stage II survivor. It is not pooled with complete years and supports no strong conclusion.",
        "",
        "## L. Limitations",
        "",
        "- Repeated pair-windows are not assumed independent.",
        "- No significance tests, causal claims, predictive models, filters, or optimized thresholds are used.",
        "- Quartiles are deterministic pooled descriptive ranks; tied values can straddle boundaries according to the documented identifier tie-break.",
        "- Provider, static-universe, adjustment, and pseudo-live limitations carry forward from earlier stages.",
        "",
        "## M. Implications for the next research stage",
        "",
        f"Transparent descriptive classification: **{classification}**.",
        "",
        "This classification does not choose or authorize an adaptive model or Stage V-B.",
        "",
    ]
    return "\n".join(lines)


def create_figures(
    data: pd.DataFrame, tables: dict[str, pd.DataFrame], output_dir: Path
) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    complete = data[data.complete_oos_year]
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    for ax, metric in zip(axes.flat, INSTABILITY, strict=True):
        ax.scatter(complete[metric], complete.gross_sharpe, s=14, alpha=0.5)
        ax.set(xlabel=metric, ylabel="Gross Sharpe", title=metric)
        ax.grid(alpha=0.2)
    fig.suptitle("Stage V-A instability versus gross Sharpe")
    p = output_dir / "stage_va_instability_vs_gross_sharpe.png"
    fig.savefig(p, dpi=180)
    plt.close(fig)
    paths.append(p)
    q = tables["quartiles"]
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    for ax, metric in zip(axes.flat, INSTABILITY, strict=True):
        s = q[q.instability_metric.eq(metric)]
        ax.plot(
            s.quartile,
            s.median_gross_cumulative_return,
            marker="o",
            label="Gross return",
        )
        ax.plot(
            s.quartile,
            s.median_net_10bps_cumulative_return,
            marker="s",
            label="Net 10 bps",
        )
        ax.set(
            title=metric,
            xlabel="Pooled instability quartile",
            ylabel="Median cumulative return",
        )
        ax.grid(alpha=0.2)
        ax.legend()
    fig.suptitle("Stage V-A quartile performance")
    p = output_dir / "stage_va_quartile_performance.png"
    fig.savefig(p, dpi=180)
    plt.close(fig)
    paths.append(p)
    y = tables["yearly"]
    heat = y[y.performance_outcome.eq("gross_sharpe")].pivot(
        index="instability_metric", columns="trading_window", values="spearman"
    )
    fig, ax = plt.subplots(figsize=(10, 4))
    im = ax.imshow(heat, cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(heat.columns)), heat.columns)
    ax.set_yticks(range(len(heat.index)), heat.index)
    ax.set_title("Annual Spearman: instability vs gross Sharpe")
    fig.colorbar(im, ax=ax, label="Spearman")
    p = output_dir / "stage_va_yearly_spearman_heatmap.png"
    fig.tight_layout()
    fig.savefig(p, dpi=180)
    plt.close(fig)
    paths.append(p)
    cross = (
        tables["cross"]
        .pivot(index="metric_row", columns="metric_column", values="spearman")
        .reindex(index=INSTABILITY, columns=INSTABILITY)
    )
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(cross, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(4), ["Level", "Volatility", "Phi", "Beta"])
    ax.set_yticks(range(4), ["Level", "Volatility", "Phi", "Beta"])
    ax.set_title("Instability-channel Spearman correlations")
    fig.colorbar(im, ax=ax, label="Spearman")
    p = output_dir / "stage_va_instability_cross_correlation.png"
    fig.tight_layout()
    fig.savefig(p, dpi=180)
    plt.close(fig)
    paths.append(p)
    return paths


def run_stage_va(
    stage_iii: pd.DataFrame, stage_iv: pd.DataFrame
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame], str, pd.DataFrame]:
    data = join_frozen(stage_iii, stage_iv)
    complete = data[data.complete_oos_year]
    tables = {
        "correlations": correlation_table(complete),
        "quartiles": quartile_table(complete),
        "yearly": yearly_correlations(complete),
        "cross": cross_correlations(complete),
    }
    tables["contrasts"] = contrast_table(tables["quartiles"])
    classification, evidence = evidence_classification(
        tables["correlations"], tables["contrasts"], tables["yearly"]
    )
    return data, tables, classification, evidence


def build_and_save(
    root: Path = Path("."),
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame], str]:
    stage_iii = pd.read_parquet(
        root / "data/intermediate/core/instability_decomposition.parquet"
    )
    stage_iv = pd.read_parquet(
        root / "data/processed/core/baseline_pair_window_performance.parquet"
    )
    data, tables, classification, evidence = run_stage_va(stage_iii, stage_iv)
    output = root / "data/processed/core/residual_instability_attribution.parquet"
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(".tmp.parquet")
    data.to_parquet(tmp, index=False)
    tmp.replace(output)
    report = root / "outputs/diagnostics/residual_instability_attribution_report.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    tmp = report.with_suffix(".tmp.md")
    tmp.write_text(
        render_report(data, tables, classification, evidence), encoding="utf-8"
    )
    tmp.replace(report)
    create_figures(data, tables, root / "outputs/figures/core")
    interim = root / ".codex_stage_va_tables"
    interim.mkdir(exist_ok=True)
    names = {
        "correlations": "instability_performance_correlations",
        "quartiles": "instability_quartile_summary",
        "contrasts": "instability_q1_q4_contrasts",
        "yearly": "instability_yearly_correlations",
        "cross": "instability_cross_correlations",
    }
    for key, name in names.items():
        (interim / f"{name}.json").write_text(
            tables[key].to_json(orient="records"), encoding="utf-8"
        )
    return data, tables, classification


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    data, _, classification = build_and_save(args.root)
    print(
        json.dumps(
            {
                "pair_windows": len(data),
                "complete": int(data.complete_oos_year.sum()),
                "ytd": int(data.pseudo_live_ytd.sum()),
                "classification": classification,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
