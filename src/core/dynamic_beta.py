"""Frozen Stage V-B dynamic hedge-ratio calibration and OOS experiment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

from core.baseline_strategy import (
    COST_RATES,
    _metrics,
    build_trade_ledger,
    next_state,
    rolling_zscore,
    state_weights,
)
from core.oos_persistence import calculate_half_life, estimate_ar1
from core.residual_attribution import assign_quartiles

IDENTIFIERS = ["trading_window", "ticker_y", "ticker_x"]
LAMBDA_GRID = (0.0, 1e-5, 1e-4, 1e-3, 1e-2)
VARIANCE_GUARD = 1e-12


def align_prices(
    features: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
    start: pd.Timestamp,
    end: pd.Timestamp,
) -> pd.DataFrame:
    subset = features.loc[
        features.date.between(pd.Timestamp(start), pd.Timestamp(end))
        & features.ticker.isin([ticker_y, ticker_x]),
        ["date", "ticker", "log_price"],
    ]
    return (
        subset.pivot(index="date", columns="ticker", values="log_price")
        .reindex(columns=[ticker_y, ticker_x])
        .dropna()
        .sort_index()
    )


def ols_initialization(y: np.ndarray, x: np.ndarray) -> dict[str, object]:
    """Return OLS state, covariance, and SSE/(n-2) observation variance."""
    if len(y) < 3:
        raise ValueError("At least three observations are required")
    design = np.column_stack([np.ones(len(x)), x])
    gram = design.T @ design
    if np.linalg.matrix_rank(gram) < 2:
        raise ValueError("OLS design is rank deficient")
    coefficients = np.linalg.solve(gram, design.T @ y)
    residuals = y - design @ coefficients
    variance = float(residuals @ residuals / (len(y) - 2))
    if not np.isfinite(variance) or variance <= VARIANCE_GUARD:
        raise ValueError("OLS residual variance is numerically unusable")
    covariance = variance * np.linalg.inv(gram)
    return {
        "state": coefficients.astype(float),
        "covariance": covariance.astype(float),
        "observation_variance": variance,
        "residuals": residuals,
    }


def kalman_step(
    state: np.ndarray,
    covariance: np.ndarray,
    x_value: float,
    y_value: float,
    observation_variance: float,
    process_noise: np.ndarray,
) -> dict[str, object]:
    """Perform one random-walk prediction/update and predictive score."""
    prior_state = state.copy()
    prior_covariance = covariance + process_noise
    observation = np.array([1.0, float(x_value)])
    prediction = float(observation @ prior_state)
    innovation = float(y_value - prediction)
    predictive_variance = float(
        observation @ prior_covariance @ observation + observation_variance
    )
    if not np.isfinite(predictive_variance) or predictive_variance <= VARIANCE_GUARD:
        raise ValueError("Predictive variance is numerically unusable")
    gain = prior_covariance @ observation / predictive_variance
    filtered_state = prior_state + gain * innovation
    identity = np.eye(2)
    residual_matrix = identity - np.outer(gain, observation)
    filtered_covariance = (
        residual_matrix @ prior_covariance @ residual_matrix.T
        + np.outer(gain, gain) * observation_variance
    )
    filtered_covariance = (filtered_covariance + filtered_covariance.T) / 2
    log_likelihood = -0.5 * (
        np.log(2 * np.pi * predictive_variance) + innovation**2 / predictive_variance
    )
    return {
        "prior_state": prior_state,
        "prior_covariance": prior_covariance,
        "filtered_state": filtered_state,
        "filtered_covariance": filtered_covariance,
        "predictive_residual": innovation,
        "predictive_variance": predictive_variance,
        "predictive_log_likelihood": float(log_likelihood),
    }


def sequential_filter(
    aligned: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
    state: np.ndarray,
    covariance: np.ndarray,
    observation_variance: float,
    process_noise: np.ndarray,
) -> pd.DataFrame:
    """Filter observations sequentially without smoothing or future access."""
    rows = []
    current_state, current_covariance = state.copy(), covariance.copy()
    for date, values in aligned.iterrows():
        step = kalman_step(
            current_state,
            current_covariance,
            values[ticker_x],
            values[ticker_y],
            observation_variance,
            process_noise,
        )
        filtered = step["filtered_state"]
        rows.append(
            {
                "date": date,
                "log_price_y": values[ticker_y],
                "log_price_x": values[ticker_x],
                "alpha_prior": step["prior_state"][0],
                "beta_prior": step["prior_state"][1],
                "alpha_filtered": filtered[0],
                "beta_filtered": filtered[1],
                "predictive_residual": step["predictive_residual"],
                "predictive_variance": step["predictive_variance"],
                "predictive_log_likelihood": step["predictive_log_likelihood"],
                "spread_dynamic": values[ticker_y]
                - filtered[0]
                - filtered[1] * values[ticker_x],
                "state_covariance_trace": np.trace(step["filtered_covariance"]),
                "state_covariance_min_eigenvalue": np.linalg.eigvalsh(
                    step["filtered_covariance"]
                ).min(),
            }
        )
        current_state = filtered
        current_covariance = step["filtered_covariance"]
    return pd.DataFrame(rows)


def calibrate_pair(
    features: pd.DataFrame, pair: pd.Series, lambda_value: float
) -> dict[str, object]:
    """Score one lambda with an early-24m/late-12m formation-only split."""
    split = pd.Timestamp(pair.formation_start) + pd.DateOffset(months=24)
    aligned = align_prices(
        features,
        pair.ticker_y,
        pair.ticker_x,
        pair.formation_start,
        pair.formation_end,
    )
    early, validation = aligned[aligned.index < split], aligned[aligned.index >= split]
    base = {
        **{key: pair[key] for key in IDENTIFIERS},
        "lambda": lambda_value,
        "formation_start": pair.formation_start,
        "formation_end": pair.formation_end,
        "calibration_split": split,
        "n_initialization_observations": len(early),
        "n_validation_observations": len(validation),
        "calibration_failure": False,
        "calibration_error": None,
    }
    try:
        initial = ols_initialization(
            early[pair.ticker_y].to_numpy(), early[pair.ticker_x].to_numpy()
        )
        process_noise = lambda_value * initial["covariance"]
        filtered = sequential_filter(
            validation,
            pair.ticker_y,
            pair.ticker_x,
            initial["state"],
            initial["covariance"],
            initial["observation_variance"],
            process_noise,
        )
        scores = filtered.predictive_log_likelihood
        base.update(
            alpha_24m=initial["state"][0],
            beta_24m=initial["state"][1],
            observation_variance_R=initial["observation_variance"],
            p0_alpha_variance=initial["covariance"][0, 0],
            p0_beta_variance=initial["covariance"][1, 1],
            p0_covariance=initial["covariance"][0, 1],
            p0_trace=np.trace(initial["covariance"]),
            p0_condition_number=np.linalg.cond(initial["covariance"]),
            q_trace=np.trace(process_noise),
            valid_loglik_observations=scores.notna().sum(),
            total_predictive_log_likelihood=scores.sum(),
            mean_predictive_log_likelihood=scores.mean(),
        )
    except Exception as exc:  # noqa: BLE001 - preserve failed calibration case
        base.update(
            alpha_24m=np.nan,
            beta_24m=np.nan,
            observation_variance_R=np.nan,
            p0_alpha_variance=np.nan,
            p0_beta_variance=np.nan,
            p0_covariance=np.nan,
            p0_trace=np.nan,
            p0_condition_number=np.nan,
            q_trace=np.nan,
            valid_loglik_observations=0,
            total_predictive_log_likelihood=np.nan,
            mean_predictive_log_likelihood=np.nan,
            calibration_failure=True,
            calibration_error=f"{type(exc).__name__}: {exc}",
        )
    return base


def run_calibration(
    features: pd.DataFrame, pairs: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    rows = [
        calibrate_pair(features, pair, lambda_value)
        for _, pair in pairs.iterrows()
        for lambda_value in LAMBDA_GRID
    ]
    calibration = pd.DataFrame(rows).sort_values(IDENTIFIERS + ["lambda"])
    selection = (
        calibration.groupby("lambda", as_index=False)
        .agg(
            valid_pair_windows=("mean_predictive_log_likelihood", "count"),
            failed_pair_windows=("calibration_failure", "sum"),
            median_pair_mean_loglik=("mean_predictive_log_likelihood", "median"),
            mean_pair_mean_loglik=("mean_predictive_log_likelihood", "mean"),
            min_validation_observations=("valid_loglik_observations", "min"),
            median_validation_observations=("valid_loglik_observations", "median"),
        )
        .sort_values("lambda")
    )
    lambda_star = select_global_lambda(selection)
    selection["selected_lambda_star"] = selection["lambda"].eq(lambda_star)
    return (
        calibration.reset_index(drop=True),
        selection.reset_index(drop=True),
        lambda_star,
    )


def select_global_lambda(selection: pd.DataFrame) -> float:
    """Select maximum median score, resolving exact ties toward smaller lambda."""
    valid = selection.dropna(subset=["median_pair_mean_loglik"])
    if valid.empty:
        raise ValueError("No valid lambda calibration score")
    best_score = valid.median_pair_mean_loglik.max()
    return float(
        valid.loc[valid.median_pair_mean_loglik.eq(best_score), "lambda"].min()
    )


def full_formation_initialization(
    aligned: pd.DataFrame, pair: pd.Series
) -> dict[str, object]:
    initial = ols_initialization(
        aligned[pair.ticker_y].to_numpy(), aligned[pair.ticker_x].to_numpy()
    )
    initial["state"] = np.array([pair.alpha_IS, pair.beta_IS], dtype=float)
    residuals = (
        aligned[pair.ticker_y].to_numpy()
        - pair.alpha_IS
        - pair.beta_IS * aligned[pair.ticker_x].to_numpy()
    )
    variance = float(residuals @ residuals / (len(residuals) - 2))
    design = np.column_stack([np.ones(len(aligned)), aligned[pair.ticker_x].to_numpy()])
    initial["observation_variance"] = variance
    initial["covariance"] = variance * np.linalg.inv(design.T @ design)
    return initial


def build_dynamic_path(
    features: pd.DataFrame, pair: pd.Series, lambda_star: float
) -> pd.DataFrame:
    formation = align_prices(
        features,
        pair.ticker_y,
        pair.ticker_x,
        pair.formation_start,
        pair.formation_end,
    )
    initial = full_formation_initialization(formation, pair)
    oos = align_prices(
        features,
        pair.ticker_y,
        pair.ticker_x,
        pair.trading_start,
        pair.trading_end,
    )
    path = sequential_filter(
        oos,
        pair.ticker_y,
        pair.ticker_x,
        initial["state"],
        initial["covariance"],
        initial["observation_variance"],
        lambda_star * initial["covariance"],
    )
    path["rolling_mean_prior"], path["rolling_std_prior"], path["z_roll"] = (
        rolling_zscore(path.spread_dynamic)
    )
    path["z_fixed"] = np.nan
    path["leg_log_return_y"] = path.log_price_y.diff()
    path["leg_log_return_x"] = path.log_price_x.diff()
    path["leg_return_y"] = np.expm1(path.leg_log_return_y)
    path["leg_return_x"] = np.expm1(path.leg_log_return_x)
    effective_states, scheduled_states, actions = [], [], []
    executed_weights, target_weights = [], []
    current_state, current_weights = 0, (0.0, 0.0)
    for row in path.itertuples(index=False):
        effective_states.append(current_state)
        executed_weights.append(current_weights)
        next_position, action = next_state(current_state, row.z_roll)
        target = state_weights(next_position, row.beta_filtered)
        scheduled_states.append(next_position)
        target_weights.append(target)
        actions.append(action)
        current_state, current_weights = next_position, target
    path["state"] = effective_states
    path["scheduled_state_next"] = scheduled_states
    path["signal_action"] = actions
    path[["w_y", "w_x"]] = pd.DataFrame(executed_weights, index=path.index)
    path[["w_y_target", "w_x_target"]] = pd.DataFrame(target_weights, index=path.index)
    path["turnover"] = path.w_y.diff().abs().fillna(
        path.w_y.abs()
    ) + path.w_x.diff().abs().fillna(path.w_x.abs())
    path["gross_return"] = path.w_y * path.leg_return_y + path.w_x * path.leg_return_x
    path.loc[path.leg_return_y.isna() | path.leg_return_x.isna(), "gross_return"] = (
        np.nan
    )
    for rate, label in zip(COST_RATES, ("5bps", "10bps", "20bps"), strict=True):
        path[f"cost_{label}"] = rate * path.turnover
        path[f"net_return_{label}"] = (
            path.gross_return.fillna(0) - path[f"cost_{label}"]
        )
        path.loc[
            path.gross_return.isna() & path.turnover.eq(0), f"net_return_{label}"
        ] = np.nan
    path["signal_date"] = path.date.where(
        path.signal_action.isin(["enter_long", "enter_short", "exit"])
    )
    transition = path.state.ne(path.state.shift(1).fillna(0))
    path["executed_signal_date"] = path.signal_date.shift(1).where(transition)
    path["execution_date"] = path.date.where(transition)
    for key in IDENTIFIERS + [
        "complete_oos_year",
        "pseudo_live_ytd",
        "stationary_oos_baseline",
    ]:
        path[key] = pair[key]
    path["alpha_IS"], path["beta_IS"] = pair.alpha_IS, pair.beta_IS
    path["mu_IS"], path["sigma_IS"] = pair.mu_IS, pair.sigma_IS
    path["lambda_star"] = lambda_star
    path["observation_variance_R"] = initial["observation_variance"]
    path["p0_trace"] = np.trace(initial["covariance"])
    return path


def mechanism_metrics(path: pd.DataFrame, pair: pd.Series) -> dict[str, object]:
    spread = path.spread_dynamic.dropna()
    result = {
        "dynamic_spread_mean": spread.mean(),
        "dynamic_spread_std": spread.std(ddof=1),
        "dynamic_adf_stat": np.nan,
        "dynamic_adf_pvalue": np.nan,
        "dynamic_adf_lag": pd.NA,
        "dynamic_ar_phi": np.nan,
        "dynamic_half_life": np.nan,
        "dynamic_half_life_valid": False,
        "mechanism_failure": False,
        "mechanism_error": None,
        "beta_dynamic_mean": path.beta_filtered.mean(),
        "beta_dynamic_std": path.beta_filtered.std(ddof=1),
        "median_abs_beta_change": path.beta_filtered.diff().abs().median(),
        "max_abs_beta_change": path.beta_filtered.diff().abs().max(),
        "median_abs_beta_distance_from_IS": (path.beta_filtered - pair.beta_IS)
        .abs()
        .median(),
        "max_abs_beta_distance_from_IS": (path.beta_filtered - pair.beta_IS)
        .abs()
        .max(),
        "min_state_covariance_eigenvalue": path.state_covariance_min_eigenvalue.min(),
        "max_state_covariance_trace": path.state_covariance_trace.max(),
    }
    errors = []
    try:
        stat, pvalue, lag, *_ = adfuller(
            spread.to_numpy(), regression="c", autolag="AIC"
        )
        result.update(
            dynamic_adf_stat=stat, dynamic_adf_pvalue=pvalue, dynamic_adf_lag=int(lag)
        )
    except Exception as exc:  # noqa: BLE001
        errors.append(f"ADF {type(exc).__name__}: {exc}")
    try:
        phi, _, _ = estimate_ar1(spread)
        half_life, valid = calculate_half_life(phi)
        result.update(
            dynamic_ar_phi=phi,
            dynamic_half_life=half_life,
            dynamic_half_life_valid=valid,
        )
    except Exception as exc:  # noqa: BLE001
        errors.append(f"AR {type(exc).__name__}: {exc}")
    result["mechanism_failure"] = bool(errors)
    result["mechanism_error"] = "; ".join(errors) if errors else None
    return result


def run_oos(
    features: pd.DataFrame, pairs: pd.DataFrame, lambda_star: float
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    paths, trades, performances = [], [], []
    for _, pair in pairs.iterrows():
        path = build_dynamic_path(features, pair, lambda_star)
        ledger = build_trade_ledger(path)
        metrics = _metrics(path, ledger)
        metrics.update(mechanism_metrics(path, pair))
        metrics.update(pair.to_dict())
        paths.append(path)
        if len(ledger):
            trades.append(ledger)
        performances.append(metrics)
    return (
        pd.concat(paths, ignore_index=True),
        pd.concat(trades, ignore_index=True) if trades else pd.DataFrame(),
        pd.DataFrame(performances).sort_values(IDENTIFIERS).reset_index(drop=True),
    )


def compare_models(dynamic: pd.DataFrame, baseline: pd.DataFrame) -> pd.DataFrame:
    metrics = [
        "gross_cumulative_return",
        "net_5bps_cumulative_return",
        "net_10bps_cumulative_return",
        "net_20bps_cumulative_return",
        "gross_sharpe",
        "net_5bps_sharpe",
        "net_10bps_sharpe",
        "net_20bps_sharpe",
        "gross_max_drawdown",
        "n_entries",
        "n_completed_trades",
        "total_turnover",
        "average_holding_observations",
        "time_in_market",
    ]
    left = dynamic[
        IDENTIFIERS
        + [
            "complete_oos_year",
            "pseudo_live_ytd",
            "stationary_oos_baseline",
            "abs_beta_drift",
        ]
        + metrics
    ].copy()
    right = baseline[IDENTIFIERS + metrics].copy()
    comparison = left.merge(
        right, on=IDENTIFIERS, validate="one_to_one", suffixes=("_M1", "_M0")
    )
    for metric in metrics:
        comparison[f"delta_{metric}"] = (
            comparison[f"{metric}_M1"] - comparison[f"{metric}_M0"]
        )
    complete = comparison.complete_oos_year
    comparison["beta_drift_quartile"] = pd.NA
    comparison.loc[complete, "beta_drift_quartile"] = assign_quartiles(
        comparison.loc[complete], "abs_beta_drift"
    ).map(lambda value: f"Q{value}" if pd.notna(value) else pd.NA)
    return comparison


def summary_tables(
    comparison: pd.DataFrame, performance: pd.DataFrame, selection: pd.DataFrame
) -> dict[str, pd.DataFrame]:
    outcomes = [
        "gross_cumulative_return",
        "gross_sharpe",
        "net_10bps_cumulative_return",
        "net_10bps_sharpe",
        "total_turnover",
        "gross_max_drawdown",
    ]

    def summarize(group_columns: list[str], frame: pd.DataFrame) -> pd.DataFrame:
        rows = []
        for keys, group in frame.groupby(group_columns, sort=True, dropna=False):
            values = keys if isinstance(keys, tuple) else (keys,)
            row = dict(zip(group_columns, values, strict=True))
            row["pair_windows"] = len(group)
            for metric in outcomes:
                row[f"median_{metric}_M0"] = group[f"{metric}_M0"].median()
                row[f"median_{metric}_M1"] = group[f"{metric}_M1"].median()
                row[f"median_delta_{metric}"] = group[f"delta_{metric}"].median()
                row[f"proportion_improved_{metric}"] = (
                    group[f"delta_{metric}"].gt(0).mean()
                )
            rows.append(row)
        return pd.DataFrame(rows)

    model = pd.concat(
        [
            summarize(["complete_oos_year", "pseudo_live_ytd"], comparison),
            summarize(
                ["stationary_oos_baseline"], comparison[comparison.complete_oos_year]
            ),
        ],
        ignore_index=True,
    )
    year = summarize(["trading_window"], comparison[comparison.complete_oos_year])
    quartile = summarize(
        ["beta_drift_quartile"], comparison[comparison.complete_oos_year]
    )
    mechanism_columns = [
        "dynamic_adf_stat",
        "dynamic_adf_pvalue",
        "dynamic_ar_phi",
        "dynamic_half_life",
        "dynamic_spread_mean",
        "dynamic_spread_std",
        "frequency_abs_z_roll_ge_2",
        "beta_dynamic_mean",
        "beta_dynamic_std",
        "median_abs_beta_change",
        "max_abs_beta_change",
        "median_abs_beta_distance_from_IS",
        "max_abs_beta_distance_from_IS",
    ]
    mechanism = (
        performance.groupby(["complete_oos_year", "pseudo_live_ytd"])[mechanism_columns]
        .median()
        .reset_index()
    )
    return {
        "lambda": selection,
        "model": model,
        "year": year,
        "quartile": quartile,
        "mechanism": mechanism,
    }


def render_calibration_report(
    calibration: pd.DataFrame, selection: pd.DataFrame, lambda_star: float
) -> str:
    lines = [
        "# Dynamic Beta Lambda Calibration Report",
        "",
        "Calibration used formation data only: the first 24 formation months estimated the initial OLS state, covariance, and R; the final 12 months supplied sequential one-step-ahead Gaussian predictive scores. No OOS return, Sharpe, survival, beta drift, Stage IV result, or Stage V-A result entered selection.",
        "",
        f"- Pair-window calibration cases: {calibration[IDENTIFIERS].drop_duplicates().shape[0]:,}.",
        f"- Pair-window × lambda rows: {len(calibration):,}.",
        f"- Selected global `lambda_star`: `{lambda_star:g}`.",
        "",
        "| Lambda | Valid pairs | Failures | Median pair mean log-likelihood | Mean pair mean log-likelihood |",
        "|---:|---:|---:|---:|---:|",
    ]
    for _, row in selection.iterrows():
        lines.append(
            f"| {row['lambda']:g} | {int(row.valid_pair_windows)} | {int(row.failed_pair_windows)} | {row.median_pair_mean_loglik:.6f} | {row.mean_pair_mean_loglik:.6f} |"
        )
    lines += [
        "",
        "Selection maximized the median of pair-window mean validation log-likelihoods; exact ties favor the smaller lambda. The persisted calibration artifact and selection table were written before OOS M1 evaluation. Lambda zero remains a calibration candidate and is not the frozen M0 Stage IV baseline.",
        "",
    ]
    return "\n".join(lines)


def render_stage_report(
    comparison: pd.DataFrame, performance: pd.DataFrame, lambda_star: float
) -> str:
    complete = comparison[comparison.complete_oos_year]
    ytd = comparison[comparison.pseudo_live_ytd]
    economic_deterioration = bool(
        complete.delta_gross_cumulative_return.median() < 0
        and complete.delta_net_10bps_cumulative_return.median() < 0
        and complete.delta_gross_sharpe.median() < 0
    )
    evidence_category = (
        "deterioration" if economic_deterioration else "mixed incremental value"
    )
    lines = [
        "# Dynamic Beta Stage V-B Report",
        "",
        "## A. Objective",
        "",
        "Controlled comparison of frozen M0 against one sequential dynamic-linear M1 relationship.",
        "",
        "## B. Frozen specification",
        "",
        f"Global formation-only `lambda_star={lambda_star:g}`; filtered states only; filtered residual; L=60; unchanged Stage IV state machine and next-observation execution; active positions rehedge dynamically with all turnover costed.",
        "",
        "## C-D. Formation-only calibration and selected lambda",
        "",
        "See `dynamic_beta_lambda_calibration_report.md`. The selection artifact was persisted before OOS evaluation.",
        "",
        "## E. Filtering and data quality",
        "",
        f"- Pair-windows: {len(performance):,}.",
        f"- Mechanism failures: {int(performance.mechanism_failure.sum()):,}.",
        f"- Negative filtered covariance eigenvalue cases: {int(performance.min_state_covariance_eigenvalue.lt(-1e-10).sum()):,}.",
        "",
        "## F. Statistical mechanism improvement",
        "",
        f"- Median M1 dynamic ADF p-value, complete years: {performance.loc[performance.complete_oos_year, 'dynamic_adf_pvalue'].median():.4f}.",
        f"- Median M1 dynamic AR phi: {performance.loc[performance.complete_oos_year, 'dynamic_ar_phi'].median():.4f}.",
        "",
        "## G-H. Strategy and transaction-cost comparison",
        "",
        "| Metric | Median M0 | Median M1 | Median M1-M0 |",
        "|---|---:|---:|---:|",
    ]
    for metric in [
        "gross_cumulative_return",
        "net_5bps_cumulative_return",
        "net_10bps_cumulative_return",
        "net_20bps_cumulative_return",
        "gross_sharpe",
        "net_10bps_sharpe",
        "total_turnover",
        "gross_max_drawdown",
    ]:
        lines.append(
            f"| `{metric}` | {complete[f'{metric}_M0'].median():.4f} | {complete[f'{metric}_M1'].median():.4f} | {complete[f'delta_{metric}'].median():.4f} |"
        )
    lines += [
        "",
        "## I. Beta-drift quartile heterogeneity",
        "",
        "| Quartile | N | Median gross-return delta | Median gross-Sharpe delta | Median 10-bps return delta | Median turnover delta |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for q, g in complete.groupby("beta_drift_quartile", sort=True):
        lines.append(
            f"| {q} | {len(g)} | {g.delta_gross_cumulative_return.median():.4f} | {g.delta_gross_sharpe.median():.4f} | {g.delta_net_10bps_cumulative_return.median():.4f} | {g.delta_total_turnover.median():.4f} |"
        )
    lines += [
        "",
        "## J. Year-by-year robustness",
        "",
        "| Year | Median gross-return delta | Median 10-bps return delta | Median turnover delta |",
        "|---|---:|---:|---:|",
    ]
    for year, g in complete.groupby("trading_window", sort=True):
        lines.append(
            f"| {year} | {g.delta_gross_cumulative_return.median():.4f} | {g.delta_net_10bps_cumulative_return.median():.4f} | {g.delta_total_turnover.median():.4f} |"
        )
    lines += [
        "",
        "## K. Separate 2026 YTD",
        "",
        f"The incomplete sample has {len(ytd)} pair-windows. Median gross-return delta is {ytd.delta_gross_cumulative_return.median():.4f}; median 10-bps return delta is {ytd.delta_net_10bps_cumulative_return.median():.4f}. It is not pooled with complete years.",
        "",
        "## L. Limitations",
        "",
        "No smoothing, OOS tuning, pair-specific lambda, aggregate portfolio, alternative adaptive model, or robustness grid is used. Repeated pair-windows are descriptive observations and the prototype data limitations remain.",
        "",
        "## M. Interpretation",
        "",
        f"Evidence category under the frozen comparison: **{evidence_category}**. Statistical mechanism changes and economic strategy changes are distinct. Results here are preliminary controlled-experiment evidence, not final conclusions or authorization for another model.",
        "",
    ]
    return "\n".join(lines)


def create_figures(
    calibration: pd.DataFrame,
    comparison: pd.DataFrame,
    paths: pd.DataFrame,
    output_dir: Path,
) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_dir.mkdir(parents=True, exist_ok=True)
    created = []
    scores = calibration.groupby("lambda").mean_predictive_log_likelihood.median()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(range(len(scores)), scores, marker="o")
    ax.set_xticks(range(len(scores)), [f"{x:g}" for x in scores.index])
    ax.set(
        title="Formation-only lambda calibration",
        xlabel="Lambda",
        ylabel="Median pair mean predictive log-likelihood",
    )
    ax.grid(alpha=0.2)
    p = output_dir / "stage_vb_lambda_calibration.png"
    fig.tight_layout()
    fig.savefig(p, dpi=180)
    plt.close(fig)
    created.append(p)
    complete = comparison[comparison.complete_oos_year]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].hist(complete.delta_gross_cumulative_return, bins=40)
    axes[0].set(title="M1-M0 gross return", xlabel="Pair-window difference")
    axes[1].hist(complete.delta_total_turnover, bins=40)
    axes[1].set(title="M1-M0 turnover", xlabel="Pair-window difference")
    [a.grid(alpha=0.2) for a in axes]
    p = output_dir / "stage_vb_performance_turnover_deltas.png"
    fig.tight_layout()
    fig.savefig(p, dpi=180)
    plt.close(fig)
    created.append(p)
    quartile = complete.groupby("beta_drift_quartile")[
        "delta_gross_cumulative_return"
    ].median()
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(quartile.index.astype(str), quartile)
    ax.set(
        title="Dynamic-beta benefit by ex-post beta-drift quartile",
        xlabel="Beta-drift quartile",
        ylabel="Median M1-M0 gross return",
    )
    ax.grid(axis="y", alpha=0.2)
    p = output_dir / "stage_vb_beta_drift_quartile.png"
    fig.tight_layout()
    fig.savefig(p, dpi=180)
    plt.close(fig)
    created.append(p)
    examples = (
        paths[paths.complete_oos_year]
        .drop_duplicates(IDENTIFIERS)
        .sort_values(IDENTIFIERS)
        .iloc[[0, -1]][IDENTIFIERS]
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    for row in examples.itertuples(index=False):
        subset = paths[
            (paths.trading_window == row.trading_window)
            & (paths.ticker_y == row.ticker_y)
            & (paths.ticker_x == row.ticker_x)
        ]
        ax.plot(
            subset.date,
            subset.beta_filtered,
            label=f"{row.trading_window} {row.ticker_y}/{row.ticker_x}",
        )
    ax.set(
        title="Deterministically selected filtered beta examples",
        xlabel="Date",
        ylabel="Filtered beta",
    )
    ax.legend()
    ax.grid(alpha=0.2)
    p = output_dir / "stage_vb_example_beta_paths.png"
    fig.tight_layout()
    fig.savefig(p, dpi=180)
    plt.close(fig)
    created.append(p)
    return created


def atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.parquet")
    frame.to_parquet(temporary, index=False)
    temporary.replace(path)


def build_and_save(
    root: Path = Path("."),
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, float]:
    features = pd.read_parquet(
        root / "data/processed/panels/pharma_daily_features.parquet"
    )
    features["date"] = pd.to_datetime(features.date)
    pairs = pd.read_parquet(
        root / "data/intermediate/core/instability_decomposition.parquet"
    )
    baseline = pd.read_parquet(
        root / "data/processed/core/baseline_pair_window_performance.parquet"
    )
    calibration, selection, lambda_star = run_calibration(features, pairs)
    calibration_path = (
        root / "data/intermediate/core/dynamic_beta_lambda_calibration.parquet"
    )
    atomic_parquet(calibration, calibration_path)
    interim = root / ".codex_stage_vb_tables"
    interim.mkdir(exist_ok=True)
    (interim / "dynamic_beta_lambda_selection.json").write_text(
        selection.to_json(orient="records"), encoding="utf-8"
    )
    calibration_report = (
        root / "outputs/diagnostics/dynamic_beta_lambda_calibration_report.md"
    )
    calibration_report.parent.mkdir(parents=True, exist_ok=True)
    calibration_report.write_text(
        render_calibration_report(calibration, selection, lambda_star), encoding="utf-8"
    )
    persisted = pd.read_parquet(calibration_path)
    assert len(persisted) == len(calibration)
    paths, trades, performance = run_oos(features, pairs, lambda_star)
    comparison = compare_models(performance, baseline)
    atomic_parquet(
        paths, root / "data/intermediate/core/dynamic_beta_state_panel.parquet"
    )
    atomic_parquet(
        performance,
        root / "data/processed/core/dynamic_beta_pair_window_performance.parquet",
    )
    atomic_parquet(
        trades, root / "data/processed/core/dynamic_beta_trade_ledger.parquet"
    )
    atomic_parquet(
        comparison, root / "data/processed/core/dynamic_beta_model_comparison.parquet"
    )
    tables = summary_tables(comparison, performance, selection)
    names = {
        "model": "dynamic_beta_model_summary",
        "year": "dynamic_beta_year_summary",
        "quartile": "dynamic_beta_drift_quartile_summary",
        "mechanism": "dynamic_beta_mechanism_summary",
    }
    for key, name in names.items():
        (interim / f"{name}.json").write_text(
            tables[key].to_json(orient="records"), encoding="utf-8"
        )
    report = root / "outputs/diagnostics/dynamic_beta_stage_vb_report.md"
    report.write_text(
        render_stage_report(comparison, performance, lambda_star), encoding="utf-8"
    )
    create_figures(calibration, comparison, paths, root / "outputs/figures/core")
    return calibration, performance, comparison, lambda_star


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    calibration, performance, comparison, lambda_star = build_and_save(args.root)
    print(
        json.dumps(
            {
                "lambda_star": lambda_star,
                "calibration_rows": len(calibration),
                "pair_windows": len(performance),
                "complete": int(comparison.complete_oos_year.sum()),
                "ytd": int(comparison.pseudo_live_ytd.sum()),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
