"""Out-of-sample persistence diagnostics for fixed Stage I relationships."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

DEFAULT_STAGE_I = Path(
    "data/intermediate/core/pair_stationarity_by_window.parquet"
)
DEFAULT_FEATURES = Path("data/processed/panels/pharma_daily_features.parquet")
DEFAULT_ELIGIBILITY = Path(
    "data/intermediate/universe/eligibility_by_window.parquet"
)
DEFAULT_OUTPUT = Path(
    "data/intermediate/core/oos_stationarity_persistence.parquet"
)
DEFAULT_REPORT = Path(
    "outputs/diagnostics/oos_stationarity_persistence_report.md"
)
BASELINE_PVALUE = 0.05
BETA_DENOMINATOR_TOLERANCE = 1e-12


def restrict_trading_window(
    features: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
    trading_start: pd.Timestamp,
    trading_end: pd.Timestamp,
) -> pd.DataFrame:
    """Align observed pair log prices within the inclusive OOS window."""

    subset = features.loc[
        features["ticker"].isin([ticker_y, ticker_x])
        & features["date"].between(
            pd.Timestamp(trading_start), pd.Timestamp(trading_end), inclusive="both"
        ),
        ["date", "ticker", "log_price"],
    ]
    aligned = subset.pivot(index="date", columns="ticker", values="log_price")
    return aligned.reindex(columns=[ticker_y, ticker_x]).dropna().sort_index()


def construct_fixed_oos_spread(
    aligned_prices: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
    alpha_is: float,
    beta_is: float,
) -> pd.Series:
    """Construct OOS spread using fixed formation-period coefficients only."""

    return (
        aligned_prices[ticker_y]
        - float(alpha_is)
        - float(beta_is) * aligned_prices[ticker_x]
    ).rename("oos_spread")


def estimate_ar1(spread: pd.Series) -> tuple[float, float, float]:
    """Estimate intercept AR(1) and return phi, intercept, and residual std."""

    values = spread.dropna().to_numpy(dtype=float)
    if len(values) < 4:
        raise ValueError("At least four OOS spread observations are required for AR(1)")
    dependent = values[1:]
    lagged = values[:-1]
    design = np.column_stack([np.ones(len(lagged)), lagged])
    coefficients, _, rank, _ = np.linalg.lstsq(design, dependent, rcond=None)
    if rank < 2:
        raise ValueError("AR(1) design matrix is rank deficient")
    intercept, phi = coefficients
    residuals = dependent - design @ coefficients
    degrees_freedom = len(dependent) - 2
    if degrees_freedom <= 0:
        raise ValueError("Insufficient AR(1) residual degrees of freedom")
    residual_std = np.sqrt(np.dot(residuals, residuals) / degrees_freedom)
    return float(phi), float(intercept), float(residual_std)


def calculate_half_life(phi: float) -> tuple[float, bool]:
    """Return half-life only for finite 0 < abs(phi) < 1 estimates."""

    absolute_phi = abs(float(phi))
    if not np.isfinite(absolute_phi) or absolute_phi <= 0 or absolute_phi >= 1:
        return np.nan, False
    half_life = float(np.log(0.5) / np.log(absolute_phi))
    if not np.isfinite(half_life) or half_life <= 0:
        return np.nan, False
    return half_life, True


def fit_oos_relationship(
    aligned_prices: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
) -> tuple[float, float]:
    """Estimate diagnostic-only OOS intercept and beta."""

    if len(aligned_prices) < 3:
        raise ValueError("At least three overlapping OOS prices are required")
    y = aligned_prices[ticker_y].to_numpy(dtype=float)
    x = aligned_prices[ticker_x].to_numpy(dtype=float)
    design = np.column_stack([np.ones(len(x)), x])
    coefficients, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank < 2:
        raise ValueError("OOS OLS design matrix is rank deficient")
    return float(coefficients[0]), float(coefficients[1])


def _failure_message(exc: Exception) -> str:
    return f"{type(exc).__name__}: {exc}"


def analyze_oos_pair(
    aligned_prices: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
    alpha_is: float,
    beta_is: float,
) -> dict[str, object]:
    """Calculate primary fixed-spread persistence and separate drift diagnostics."""

    spread = construct_fixed_oos_spread(
        aligned_prices, ticker_y, ticker_x, alpha_is, beta_is
    )
    n_overlap = len(spread)
    result: dict[str, object] = {
        "n_oos_price_overlap": n_overlap,
        "oos_adf_stat": np.nan,
        "oos_adf_pvalue": np.nan,
        "oos_adf_lag": pd.NA,
        "stationary_oos_baseline": False,
        "oos_spread_mean": spread.mean() if n_overlap else np.nan,
        "oos_spread_std": spread.std(ddof=1) if n_overlap >= 2 else np.nan,
        "oos_spread_variance": spread.var(ddof=1) if n_overlap >= 2 else np.nan,
        "oos_ar_phi": np.nan,
        "oos_ar_intercept": np.nan,
        "oos_ar_resid_std": np.nan,
        "oos_half_life": np.nan,
        "oos_half_life_valid": False,
        "alpha_OOS": np.nan,
        "beta_OOS": np.nan,
        "delta_alpha": np.nan,
        "delta_beta": np.nan,
        "relative_beta_change": np.nan,
        "oos_adf_status": "not_run",
        "oos_ar_status": "not_run",
        "oos_ols_status": "not_run",
        "oos_failure_messages": None,
        "non_finite_oos_statistics": False,
    }
    failures = []
    try:
        adf_stat, adf_pvalue, adf_lag, *_ = adfuller(
            spread.to_numpy(dtype=float), regression="c", autolag="AIC"
        )
        result.update(
            oos_adf_stat=float(adf_stat),
            oos_adf_pvalue=float(adf_pvalue),
            oos_adf_lag=int(adf_lag),
            stationary_oos_baseline=bool(
                np.isfinite(adf_pvalue) and adf_pvalue < BASELINE_PVALUE
            ),
            oos_adf_status="ok",
        )
    except Exception as exc:  # noqa: BLE001 - retain pair-level diagnostic failure
        result["oos_adf_status"] = "failed"
        failures.append(f"ADF {_failure_message(exc)}")

    try:
        phi, intercept, residual_std = estimate_ar1(spread)
        half_life, half_life_valid = calculate_half_life(phi)
        result.update(
            oos_ar_phi=phi,
            oos_ar_intercept=intercept,
            oos_ar_resid_std=residual_std,
            oos_half_life=half_life,
            oos_half_life_valid=half_life_valid,
            oos_ar_status="ok",
        )
    except Exception as exc:  # noqa: BLE001 - retain pair-level diagnostic failure
        result["oos_ar_status"] = "failed"
        failures.append(f"AR1 {_failure_message(exc)}")

    try:
        alpha_oos, beta_oos = fit_oos_relationship(
            aligned_prices, ticker_y, ticker_x
        )
        delta_alpha = alpha_oos - alpha_is
        delta_beta = beta_oos - beta_is
        relative_beta_change = (
            delta_beta / beta_is
            if abs(beta_is) > BETA_DENOMINATOR_TOLERANCE
            else np.nan
        )
        result.update(
            alpha_OOS=alpha_oos,
            beta_OOS=beta_oos,
            delta_alpha=delta_alpha,
            delta_beta=delta_beta,
            relative_beta_change=relative_beta_change,
            oos_ols_status="ok",
        )
    except Exception as exc:  # noqa: BLE001 - retain pair-level diagnostic failure
        result["oos_ols_status"] = "failed"
        failures.append(f"OLS {_failure_message(exc)}")

    finite_fields = [
        "oos_spread_mean",
        "oos_spread_std",
        "oos_spread_variance",
        "oos_adf_stat",
        "oos_adf_pvalue",
        "oos_ar_phi",
        "oos_ar_intercept",
        "oos_ar_resid_std",
        "alpha_OOS",
        "beta_OOS",
        "delta_alpha",
        "delta_beta",
    ]
    result["non_finite_oos_statistics"] = any(
        not np.isfinite(result[field]) for field in finite_fields
    )
    result["oos_failure_messages"] = "; ".join(failures) if failures else None
    return result


def _window_specifications(eligibility: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "window_label",
        "formation_start",
        "formation_end",
        "trading_start",
        "trading_end",
        "trading_complete",
        "window_type",
    ]
    specifications = eligibility[columns].drop_duplicates()
    if specifications["window_label"].duplicated().any():
        raise ValueError("Each window must have one authoritative date specification")
    return specifications


def run_stage_ii(
    features: pd.DataFrame,
    stage_i: pd.DataFrame,
    eligibility: pd.DataFrame,
) -> pd.DataFrame:
    """Evaluate fixed Stage I relationships over their following OOS windows."""

    features = features.copy()
    features["date"] = pd.to_datetime(features["date"], errors="raise")
    selected = stage_i.loc[stage_i["selected_stationary_baseline"]].copy()
    specs = _window_specifications(eligibility).copy()
    specs["window_label"] = specs["window_label"].astype(str)
    selected["trading_window"] = selected["trading_window"].astype(str)
    selected = selected.merge(
        specs,
        left_on="trading_window",
        right_on="window_label",
        how="left",
        validate="many_to_one",
        suffixes=("_stage_i", "_spec"),
    )
    if selected["trading_start"].isna().any():
        raise ValueError("Trading-window metadata did not resolve for every pair")

    rows = []
    for pair in selected.itertuples(index=False):
        aligned = restrict_trading_window(
            features,
            pair.ticker_y,
            pair.ticker_x,
            pair.trading_start,
            pair.trading_end,
        )
        diagnostics = analyze_oos_pair(
            aligned, pair.ticker_y, pair.ticker_x, pair.alpha, pair.beta
        )
        rows.append(
            {
                "trading_window": pair.trading_window,
                "formation_start": pair.formation_start_stage_i,
                "formation_end": pair.formation_end_stage_i,
                "trading_start": pair.trading_start,
                "trading_end": pair.trading_end,
                "ticker_y": pair.ticker_y,
                "ticker_x": pair.ticker_x,
                "return_correlation_IS": pair.return_correlation,
                "alpha_IS": pair.alpha,
                "beta_IS": pair.beta,
                "engle_granger_pvalue_IS": pair.engle_granger_pvalue,
                "adf_pvalue_IS": pair.adf_pvalue,
                "complete_oos_year": bool(pair.trading_complete),
                "pseudo_live_ytd": pair.window_type == "incomplete_pseudo_live",
                **diagnostics,
            }
        )
    result = pd.DataFrame(rows).sort_values(
        ["trading_window", "ticker_y", "ticker_x"]
    ).reset_index(drop=True)
    result["oos_adf_lag"] = result["oos_adf_lag"].astype("Int64")
    return result


def _distribution(values: pd.Series) -> str:
    numeric = pd.to_numeric(values, errors="coerce")
    finite = numeric[np.isfinite(numeric)].dropna()
    if finite.empty:
        return "n/a"
    quantiles = finite.quantile([0, 0.25, 0.5, 0.75, 1])
    return "/".join(f"{value:.4g}" for value in quantiles)


def _summary_row(label: str, frame: pd.DataFrame) -> str:
    usable = frame["oos_adf_status"].eq("ok")
    stationary = int(frame["stationary_oos_baseline"].sum())
    usable_count = int(usable.sum())
    survival = stationary / usable_count if usable_count else np.nan
    valid_half_life = frame.loc[frame["oos_half_life_valid"], "oos_half_life"]
    failures = int(
        (
            frame[["oos_adf_status", "oos_ar_status", "oos_ols_status"]]
            .ne("ok")
            .any(axis=1)
        ).sum()
    )
    return (
        f"| {label} | {len(frame)} | {usable_count} | {stationary} | "
        f"{survival:.2%} | {frame['oos_adf_pvalue'].median():.4g} | "
        f"{frame['oos_ar_phi'].median():.4g} | {valid_half_life.median():.4g} | "
        f"{frame['delta_beta'].abs().median():.4g} | "
        f"{_distribution(frame['delta_beta'])} | {failures} |"
    )


def render_report(result: pd.DataFrame) -> str:
    """Render window and pooled-complete-year OOS persistence diagnostics."""

    lines = [
        "# Out-of-Sample Stationarity Persistence Report",
        "",
        "## Scope and construction",
        "",
        "Only Stage I pairs with `selected_stationary_baseline=True` are evaluated. The primary OOS spread uses the stored formation coefficients exactly: `Y - alpha_IS - beta_IS * X`. OOS coefficients are separately re-estimated for drift diagnostics and never enter the primary spread.",
        "",
        "Prices are pairwise aligned on observed OOS dates without filling or synthetic rows. OOS ADF uses `regression=\"c\"` and `autolag=\"AIC\"`; raw p-value below 0.05 defines baseline survival. AR(1), half-life, and coefficient drift are diagnostic only.",
        "",
        "Spread standard deviation and variance use sample denominators (`ddof=1`). AR residual standard deviation uses `SSE/(n-2)`. Half-life is reported only for finite `0 < abs(phi) < 1`. Relative beta change is omitted when `abs(beta_IS) <= 1e-12`.",
        "",
        "## Window summary",
        "",
        "Beta-drift distribution shows min / P25 / median / P75 / max of `delta_beta`.",
        "",
        "| Trading window | IS-selected pairs | Usable OOS ADF | OOS stationary | Survival rate | Median OOS ADF p | Median AR phi | Median valid half-life | Median abs beta change | Beta-drift distribution | Pairs with diagnostic failures |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    for window in result["trading_window"].drop_duplicates():
        lines.append(_summary_row(window, result[result["trading_window"] == window]))
    complete = result[result["complete_oos_year"]]
    lines.extend(
        [
            "",
            "## Overall complete-year sample",
            "",
            "The following pooled row includes complete 2018-2025 OOS windows only. It excludes 2026 YTD.",
            "",
            "| Sample | IS-selected pairs | Usable OOS ADF | OOS stationary | Survival rate | Median OOS ADF p | Median AR phi | Median valid half-life | Median abs beta change | Beta-drift distribution | Pairs with diagnostic failures |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|",
            _summary_row("Complete years 2018-2025", complete),
            "",
            "## Data and statistical flags",
            "",
            f"- Total evaluated selected pair-windows: {len(result):,}.",
            f"- Complete-year pair-windows: {len(complete):,}.",
            f"- Separate 2026 YTD pair-windows: {int(result['pseudo_live_ytd'].sum()):,}.",
            f"- ADF failures: {int(result['oos_adf_status'].ne('ok').sum()):,}.",
            f"- AR(1) failures: {int(result['oos_ar_status'].ne('ok').sum()):,}.",
            f"- Diagnostic OOS OLS failures: {int(result['oos_ols_status'].ne('ok').sum()):,}.",
            f"- Non-finite required OOS statistics: {int(result['non_finite_oos_statistics'].sum()):,}.",
            f"- Invalid/unreported half-lives: {int((~result['oos_half_life_valid']).sum()):,}.",
            "",
            "Failures remain explicit rows and do not trigger pair replacement, re-selection, coefficient refitting for the primary spread, or methodological changes. These diagnostics are descriptive screening results rather than final research conclusions.",
        ]
    )
    return "\n".join(lines) + "\n"


def build_and_save(
    features_path: Path = DEFAULT_FEATURES,
    stage_i_path: Path = DEFAULT_STAGE_I,
    eligibility_path: Path = DEFAULT_ELIGIBILITY,
    output_path: Path = DEFAULT_OUTPUT,
    report_path: Path = DEFAULT_REPORT,
) -> pd.DataFrame:
    """Run Stage II and atomically save its pair table and report."""

    result = run_stage_ii(
        pd.read_parquet(features_path),
        pd.read_parquet(stage_i_path),
        pd.read_parquet(eligibility_path),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = output_path.with_suffix(".tmp.parquet")
    result.to_parquet(temporary_output, index=False)
    temporary_output.replace(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_report = report_path.with_suffix(".tmp.md")
    temporary_report.write_text(render_report(result), encoding="utf-8")
    temporary_report.replace(report_path)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--features", type=Path, default=DEFAULT_FEATURES)
    parser.add_argument("--stage-i", type=Path, default=DEFAULT_STAGE_I)
    parser.add_argument("--eligibility", type=Path, default=DEFAULT_ELIGIBILITY)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = build_and_save(
        args.features, args.stage_i, args.eligibility, args.output, args.report
    )
    summary = result.groupby("trading_window", sort=False).agg(
        selected_is=("ticker_y", "size"),
        stationary_oos=("stationary_oos_baseline", "sum"),
        adf_failures=("oos_adf_status", lambda values: int((values != "ok").sum())),
    )
    print(json.dumps(summary.to_dict(orient="index"), indent=2))


if __name__ == "__main__":
    main()
