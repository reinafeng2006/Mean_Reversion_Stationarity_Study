"""Stage III decomposition of fixed-relationship OOS instability."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from core.oos_persistence import calculate_half_life, estimate_ar1
from core.stationarity import align_log_prices

DEFAULT_STAGE_II = Path(
    "data/intermediate/core/oos_stationarity_persistence.parquet"
)
DEFAULT_FEATURES = Path("data/processed/panels/pharma_daily_features.parquet")
DEFAULT_OUTPUT = Path("data/intermediate/core/instability_decomposition.parquet")
DEFAULT_REPORT = Path("outputs/diagnostics/instability_decomposition_report.md")
DEFAULT_FIGURE_DIR = Path("outputs/figures/core")
SIGMA_IS_NUMERICAL_GUARD = 1e-12
RELATIVE_BETA_DENOMINATOR_GUARD = 1e-12
PRIMARY_DRIFT_METRICS = [
    "abs_level_drift_std",
    "abs_log_volatility_ratio",
    "abs_phi_drift",
    "abs_beta_drift",
]
CONTINUOUS_PERSISTENCE_METRICS = [
    "oos_adf_pvalue",
    "oos_adf_stat",
    "phi_OOS",
]


def restrict_formation_prices(
    features: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
    formation_start: pd.Timestamp,
    formation_end: pd.Timestamp,
) -> pd.DataFrame:
    """Align observed log prices inside the inclusive formation window."""

    formation = features.loc[
        features["date"].between(
            pd.Timestamp(formation_start),
            pd.Timestamp(formation_end),
            inclusive="both",
        )
    ]
    return align_log_prices(formation, ticker_y, ticker_x)


def construct_is_spread(
    aligned_prices: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
    alpha_is: float,
    beta_is: float,
) -> pd.Series:
    """Reconstruct formation spread with fixed Stage I coefficients."""

    return (
        aligned_prices[ticker_y]
        - float(alpha_is)
        - float(beta_is) * aligned_prices[ticker_x]
    ).rename("is_spread")


def analyze_is_spread(spread: pd.Series) -> dict[str, object]:
    """Calculate IS moments and identically specified AR(1) diagnostics."""

    result: dict[str, object] = {
        "n_is_price_overlap": len(spread),
        "mu_IS": spread.mean() if len(spread) else np.nan,
        "sigma_IS": spread.std(ddof=1) if len(spread) >= 2 else np.nan,
        "variance_IS": spread.var(ddof=1) if len(spread) >= 2 else np.nan,
        "phi_IS": np.nan,
        "ar_intercept_IS": np.nan,
        "ar_resid_std_IS": np.nan,
        "half_life_IS": np.nan,
        "half_life_IS_valid": False,
        "invalid_ar_IS": False,
        "is_calculation_failure": False,
        "is_failure_message": None,
    }
    try:
        phi, intercept, residual_std = estimate_ar1(spread)
        half_life, valid = calculate_half_life(phi)
        result.update(
            phi_IS=phi,
            ar_intercept_IS=intercept,
            ar_resid_std_IS=residual_std,
            half_life_IS=half_life,
            half_life_IS_valid=valid,
            invalid_ar_IS=not np.isfinite([phi, intercept, residual_std]).all(),
        )
    except Exception as exc:  # noqa: BLE001 - preserve pair-window failure row
        result.update(
            invalid_ar_IS=True,
            is_calculation_failure=True,
            is_failure_message=f"{type(exc).__name__}: {exc}",
        )
    return result


def calculate_drift_metrics(
    *,
    mu_is: float,
    sigma_is: float,
    mu_oos: float,
    sigma_oos: float,
    phi_is: float,
    phi_oos: float,
    beta_is: float,
    beta_oos: float,
    sigma_guard: float = SIGMA_IS_NUMERICAL_GUARD,
    beta_guard: float = RELATIVE_BETA_DENOMINATOR_GUARD,
) -> dict[str, object]:
    """Calculate four instability channels with explicit numerical guards."""

    invalid_sigma = bool(
        not np.isfinite(sigma_is) or sigma_is <= sigma_guard
    )
    level_raw = mu_oos - mu_is
    level_std = level_raw / sigma_is if not invalid_sigma else np.nan
    volatility_ratio = (
        sigma_oos / sigma_is
        if not invalid_sigma and np.isfinite(sigma_oos) and sigma_oos > 0
        else np.nan
    )
    log_volatility_ratio = (
        float(np.log(volatility_ratio))
        if np.isfinite(volatility_ratio) and volatility_ratio > 0
        else np.nan
    )
    phi_drift = phi_oos - phi_is
    beta_drift = beta_oos - beta_is
    relative_beta_valid = bool(
        np.isfinite(beta_is)
        and np.isfinite(beta_oos)
        and abs(beta_is) > beta_guard
    )
    relative_beta_drift = (
        abs(beta_drift) / abs(beta_is) if relative_beta_valid else np.nan
    )
    return {
        "level_drift_raw": level_raw,
        "level_drift_std": level_std,
        "abs_level_drift_std": abs(level_std),
        "volatility_ratio": volatility_ratio,
        "log_volatility_ratio": log_volatility_ratio,
        "abs_log_volatility_ratio": abs(log_volatility_ratio),
        "phi_drift": phi_drift,
        "abs_phi_drift": abs(phi_drift),
        "beta_drift": beta_drift,
        "abs_beta_drift": abs(beta_drift),
        "relative_beta_drift": relative_beta_drift,
        "relative_beta_drift_valid": relative_beta_valid,
        "invalid_sigma_IS": invalid_sigma,
        "invalid_relative_beta_denominator": not relative_beta_valid,
    }


def run_stage_iii(features: pd.DataFrame, stage_ii: pd.DataFrame) -> pd.DataFrame:
    """Reconstruct IS dynamics and combine them with frozen Stage II diagnostics."""

    features = features.copy()
    features["date"] = pd.to_datetime(features["date"], errors="raise")
    rows = []
    for pair in stage_ii.itertuples(index=False):
        failures = []
        try:
            aligned = restrict_formation_prices(
                features,
                pair.ticker_y,
                pair.ticker_x,
                pair.formation_start,
                pair.formation_end,
            )
            spread = construct_is_spread(
                aligned,
                pair.ticker_y,
                pair.ticker_x,
                pair.alpha_IS,
                pair.beta_IS,
            )
            is_dynamics = analyze_is_spread(spread)
            if is_dynamics["is_failure_message"]:
                failures.append(str(is_dynamics["is_failure_message"]))
        except Exception as exc:  # noqa: BLE001 - preserve failed pair-window row
            failures.append(f"{type(exc).__name__}: {exc}")
            is_dynamics = analyze_is_spread(pd.Series(dtype=float))

        drift = calculate_drift_metrics(
            mu_is=float(is_dynamics["mu_IS"]),
            sigma_is=float(is_dynamics["sigma_IS"]),
            mu_oos=pair.oos_spread_mean,
            sigma_oos=pair.oos_spread_std,
            phi_is=float(is_dynamics["phi_IS"]),
            phi_oos=pair.oos_ar_phi,
            beta_is=pair.beta_IS,
            beta_oos=pair.beta_OOS,
        )
        required_drifts = [drift[column] for column in PRIMARY_DRIFT_METRICS]
        non_finite_drift = not np.isfinite(required_drifts).all()
        if non_finite_drift:
            failures.append("One or more primary drift metrics are non-finite")
        rows.append(
            {
                "trading_window": pair.trading_window,
                "formation_start": pair.formation_start,
                "formation_end": pair.formation_end,
                "trading_start": pair.trading_start,
                "trading_end": pair.trading_end,
                "ticker_y": pair.ticker_y,
                "ticker_x": pair.ticker_x,
                "complete_oos_year": pair.complete_oos_year,
                "pseudo_live_ytd": pair.pseudo_live_ytd,
                "return_correlation_IS": pair.return_correlation_IS,
                "alpha_IS": pair.alpha_IS,
                "beta_IS": pair.beta_IS,
                "engle_granger_pvalue_IS": pair.engle_granger_pvalue_IS,
                "adf_pvalue_IS": pair.adf_pvalue_IS,
                **{
                    key: value
                    for key, value in is_dynamics.items()
                    if key not in {"is_calculation_failure", "is_failure_message"}
                },
                "mu_OOS": pair.oos_spread_mean,
                "sigma_OOS": pair.oos_spread_std,
                "variance_OOS": pair.oos_spread_variance,
                "oos_adf_stat": pair.oos_adf_stat,
                "oos_adf_pvalue": pair.oos_adf_pvalue,
                "stationary_oos_baseline": pair.stationary_oos_baseline,
                "phi_OOS": pair.oos_ar_phi,
                "oos_half_life": pair.oos_half_life,
                "oos_half_life_valid": pair.oos_half_life_valid,
                "beta_OOS": pair.beta_OOS,
                **drift,
                "invalid_half_life_IS": not bool(
                    is_dynamics["half_life_IS_valid"]
                ),
                "invalid_half_life_OOS": not bool(pair.oos_half_life_valid),
                "non_finite_primary_drift": non_finite_drift,
                "stage_iii_calculation_failure": bool(failures),
                "stage_iii_failure_message": "; ".join(failures) if failures else None,
            }
        )
    return pd.DataFrame(rows).sort_values(
        ["trading_window", "ticker_y", "ticker_x"]
    ).reset_index(drop=True)


def survivor_descriptives(result: pd.DataFrame) -> pd.DataFrame:
    """Describe primary drift metrics by complete-year survival status."""

    complete = result[result["complete_oos_year"]]
    records = []
    for survivor, group in complete.groupby("stationary_oos_baseline", sort=False):
        label = "survivor" if survivor else "non_survivor"
        for metric in PRIMARY_DRIFT_METRICS:
            values = group[metric].replace([np.inf, -np.inf], np.nan).dropna()
            records.append(
                {
                    "group": label,
                    "metric": metric,
                    "count": len(values),
                    "mean": values.mean(),
                    "std": values.std(ddof=1),
                    "p25": values.quantile(0.25),
                    "median": values.median(),
                    "p75": values.quantile(0.75),
                    "p90": values.quantile(0.90),
                }
            )
    return pd.DataFrame(records)


def yearly_descriptives(result: pd.DataFrame) -> pd.DataFrame:
    """Return per-complete-year and survivor-status primary metric summaries."""

    complete = result[result["complete_oos_year"]]
    records = []
    for (window, survivor), group in complete.groupby(
        ["trading_window", "stationary_oos_baseline"], sort=False
    ):
        label = "survivor" if survivor else "non_survivor"
        for metric in PRIMARY_DRIFT_METRICS:
            values = group[metric].replace([np.inf, -np.inf], np.nan).dropna()
            records.append(
                {
                    "trading_window": window,
                    "group": label,
                    "metric": metric,
                    "count": len(values),
                    "p25": values.quantile(0.25),
                    "median": values.median(),
                    "p75": values.quantile(0.75),
                    "p90": values.quantile(0.90),
                }
            )
    return pd.DataFrame(records)


def continuous_correlations(result: pd.DataFrame) -> pd.DataFrame:
    """Calculate descriptive Pearson and Spearman complete-year correlations."""

    complete = result[result["complete_oos_year"]]
    records = []
    for drift_metric in PRIMARY_DRIFT_METRICS:
        for persistence_metric in CONTINUOUS_PERSISTENCE_METRICS:
            aligned = complete[[drift_metric, persistence_metric]].replace(
                [np.inf, -np.inf], np.nan
            ).dropna()
            records.append(
                {
                    "drift_metric": drift_metric,
                    "persistence_metric": persistence_metric,
                    "n": len(aligned),
                    "pearson": aligned[drift_metric].corr(
                        aligned[persistence_metric], method="pearson"
                    ),
                    "spearman": aligned[drift_metric].corr(
                        aligned[persistence_metric], method="spearman"
                    ),
                }
            )
    return pd.DataFrame(records)


def _format_number(value: float) -> str:
    return "n/a" if pd.isna(value) else f"{value:.4g}"


def render_report(result: pd.DataFrame) -> str:
    """Render descriptive Stage III decomposition results and limitations."""

    complete = result[result["complete_oos_year"]]
    ytd = result[result["pseudo_live_ytd"]]
    descriptions = survivor_descriptives(result)
    yearly = yearly_descriptives(result)
    correlations = continuous_correlations(result)
    lines = [
        "# Instability Decomposition Report",
        "",
        "## A. Sample definition",
        "",
        "Stage III contains the Stage I-selected pair-windows evaluated in Stage II. Formation spreads are reconstructed from observed formation log prices using the original `alpha_IS` and `beta_IS`; no relationship is reselected or refitted. Complete 2018-2025 windows form the primary sample, while 2026 YTD remains separate.",
        "",
        f"- All Stage III pair-windows: {len(result):,}.",
        f"- Complete-year pair-windows: {len(complete):,}.",
        f"- Complete-year survivors: {int(complete['stationary_oos_baseline'].sum()):,}.",
        f"- Complete-year non-survivors: {int((~complete['stationary_oos_baseline']).sum()):,}.",
        f"- Separate 2026 YTD pair-windows: {len(ytd):,}.",
        "",
        "## B. Calculation quality",
        "",
        f"- Stage III calculation failures: {int(result['stage_iii_calculation_failure'].sum()):,}.",
        f"- Invalid IS sigma: {int(result['invalid_sigma_IS'].sum()):,}.",
        f"- Invalid IS AR estimates: {int(result['invalid_ar_IS'].sum()):,}.",
        f"- Invalid IS half-lives: {int(result['invalid_half_life_IS'].sum()):,}.",
        f"- Invalid OOS half-lives: {int(result['invalid_half_life_OOS'].sum()):,}.",
        f"- Invalid relative-beta denominators: {int(result['invalid_relative_beta_denominator'].sum()):,}.",
        "",
        "## C. IS versus OOS spread dynamics",
        "",
        "| Sample | Median sigma IS | Median sigma OOS | Median phi IS | Median phi OOS | Median valid half-life IS | Median valid half-life OOS |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for label, frame in [("Complete 2018-2025", complete), ("2026 YTD", ytd)]:
        lines.append(
            f"| {label} | {_format_number(frame['sigma_IS'].median())} | "
            f"{_format_number(frame['sigma_OOS'].median())} | "
            f"{_format_number(frame['phi_IS'].median())} | "
            f"{_format_number(frame['phi_OOS'].median())} | "
            f"{_format_number(frame.loc[frame['half_life_IS_valid'], 'half_life_IS'].median())} | "
            f"{_format_number(frame.loc[frame['oos_half_life_valid'], 'oos_half_life'].median())} |"
        )
    lines.extend(
        [
            "",
            "## D. Complete-year survivor versus non-survivor comparison",
            "",
            "All comparisons below are descriptive. No inferential test, threshold search, or causal claim is applied.",
            "",
            "| Group | Metric | Count | Mean | Std | P25 | Median | P75 | P90 |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in descriptions.itertuples(index=False):
        lines.append(
            f"| {row.group} | `{row.metric}` | {row.count} | "
            f"{_format_number(row.mean)} | {_format_number(row.std)} | "
            f"{_format_number(row.p25)} | {_format_number(row.median)} | "
            f"{_format_number(row.p75)} | {_format_number(row.p90)} |"
        )
    lines.extend(
        [
            "",
            "## E. Year-by-year median instability",
            "",
            "| Window | Group | Level drift | Log-volatility drift | Phi drift | Beta drift |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    pivot = yearly.pivot_table(
        index=["trading_window", "group"], columns="metric", values="median"
    ).reset_index()
    for row in pivot.itertuples(index=False):
        lines.append(
            f"| {row.trading_window} | {row.group} | "
            f"{_format_number(row.abs_level_drift_std)} | "
            f"{_format_number(row.abs_log_volatility_ratio)} | "
            f"{_format_number(row.abs_phi_drift)} | "
            f"{_format_number(row.abs_beta_drift)} |"
        )
    lines.extend(
        [
            "",
            "## F. Descriptive continuous-persistence relationships",
            "",
            "Pearson and Spearman correlations use complete-year pair-windows only. They are descriptive, non-causal, and are not used for model or threshold selection.",
            "",
            "| Drift metric | Persistence diagnostic | N | Pearson | Spearman |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for row in correlations.itertuples(index=False):
        lines.append(
            f"| `{row.drift_metric}` | `{row.persistence_metric}` | {row.n} | "
            f"{_format_number(row.pearson)} | {_format_number(row.spearman)} |"
        )
    lines.extend(
        [
            "",
            "## G. 2026 YTD separate descriptive section",
            "",
            "| Group | Pair-windows | Median level drift | Median log-volatility drift | Median phi drift | Median beta drift |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for survivor, group in ytd.groupby("stationary_oos_baseline", sort=False):
        label = "survivor" if survivor else "non_survivor"
        lines.append(
            f"| {label} | {len(group)} | "
            f"{_format_number(group['abs_level_drift_std'].median())} | "
            f"{_format_number(group['abs_log_volatility_ratio'].median())} | "
            f"{_format_number(group['abs_phi_drift'].median())} | "
            f"{_format_number(group['abs_beta_drift'].median())} |"
        )
    lines.extend(
        [
            "",
            "## H. Methodological limitations",
            "",
            "- The decomposition inherits the static-universe, prototype Sina qfq, and point-in-time limitations of the underlying panels.",
            "- Binary survival is retained but is not the sole persistence outcome; continuous ADF and AR diagnostics remain available.",
            "- Repeated pair-windows are descriptive observations and are not assumed independent.",
            "- No hypothesis test, predictive model, optimized threshold, trading rule, or adaptive-model choice is made here.",
            "- 2026 YTD is incomplete and is not pooled with complete years.",
            "",
            "These are preliminary diagnostic results, not final research conclusions.",
        ]
    )
    return "\n".join(lines) + "\n"


def create_figures(result: pd.DataFrame, figure_dir: Path) -> list[Path]:
    """Create reproducible diagnostic-only complete-year figures."""

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure_dir.mkdir(parents=True, exist_ok=True)
    complete = result[result["complete_oos_year"]].copy()
    labels = {
        "abs_level_drift_std": "Absolute standardized level drift",
        "abs_log_volatility_ratio": "Absolute log volatility ratio",
        "abs_phi_drift": "Absolute AR(1) phi drift",
        "abs_beta_drift": "Absolute beta drift",
    }
    figure, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    for axis, metric in zip(axes.flat, PRIMARY_DRIFT_METRICS, strict=True):
        groups = [
            complete.loc[~complete["stationary_oos_baseline"], metric].dropna(),
            complete.loc[complete["stationary_oos_baseline"], metric].dropna(),
        ]
        axis.boxplot(groups, tick_labels=["Non-survivor", "Survivor"], showfliers=False)
        axis.set_title(labels[metric])
        axis.set_ylabel("Diagnostic magnitude")
        axis.grid(axis="y", alpha=0.25)
    figure.suptitle("Stage III drift distributions: complete OOS years 2018-2025")
    distribution_path = figure_dir / "instability_survivor_distributions.png"
    figure.savefig(distribution_path, dpi=180)
    plt.close(figure)

    annual = complete.groupby("trading_window", sort=False)[PRIMARY_DRIFT_METRICS].median()
    figure, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    for axis, metric in zip(axes.flat, PRIMARY_DRIFT_METRICS, strict=True):
        axis.plot(annual.index.astype(str), annual[metric], marker="o")
        axis.set_title(labels[metric])
        axis.set_xlabel("OOS year")
        axis.set_ylabel("Median diagnostic magnitude")
        axis.grid(alpha=0.25)
    figure.suptitle("Annual median instability: complete OOS years")
    annual_path = figure_dir / "instability_annual_medians.png"
    figure.savefig(annual_path, dpi=180)
    plt.close(figure)
    return [distribution_path, annual_path]


def build_and_save(
    features_path: Path = DEFAULT_FEATURES,
    stage_ii_path: Path = DEFAULT_STAGE_II,
    output_path: Path = DEFAULT_OUTPUT,
    report_path: Path = DEFAULT_REPORT,
    figure_dir: Path = DEFAULT_FIGURE_DIR,
) -> pd.DataFrame:
    """Run Stage III and atomically save data, report, and figures."""

    result = run_stage_iii(
        pd.read_parquet(features_path), pd.read_parquet(stage_ii_path)
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = output_path.with_suffix(".tmp.parquet")
    result.to_parquet(temporary_output, index=False)
    temporary_output.replace(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_report = report_path.with_suffix(".tmp.md")
    temporary_report.write_text(render_report(result), encoding="utf-8")
    temporary_report.replace(report_path)
    create_figures(result, figure_dir)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--features", type=Path, default=DEFAULT_FEATURES)
    parser.add_argument("--stage-ii", type=Path, default=DEFAULT_STAGE_II)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--figure-dir", type=Path, default=DEFAULT_FIGURE_DIR)
    args = parser.parse_args()
    result = build_and_save(
        args.features, args.stage_ii, args.output, args.report, args.figure_dir
    )
    summary = result.groupby("trading_window", sort=False).agg(
        pair_windows=("ticker_y", "size"),
        survivors=("stationary_oos_baseline", "sum"),
        failures=("stage_iii_calculation_failure", "sum"),
    )
    print(json.dumps(summary.to_dict(orient="index"), indent=2))


if __name__ == "__main__":
    main()
