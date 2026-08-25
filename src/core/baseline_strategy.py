"""Frozen Stage IV rolling-Z baseline strategy and absorption diagnostics."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

LOOKBACK = 60
ENTRY_Z = 2.0
EXIT_Z = 0.5
COST_RATES = (0.0005, 0.0010, 0.0020)
SIGMA_GUARD = 1e-12
DEFAULT_STAGE_III = Path("data/intermediate/core/instability_decomposition.parquet")
DEFAULT_FEATURES = Path("data/processed/panels/pharma_daily_features.parquet")


def rolling_zscore(
    spread: pd.Series, lookback: int = LOOKBACK
) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Return prior-only rolling mean, sample std, and Z-score."""
    prior = spread.shift(1)
    mean = prior.rolling(lookback, min_periods=lookback).mean()
    std = prior.rolling(lookback, min_periods=lookback).std(ddof=1)
    zscore = (spread - mean) / std.where(std > SIGMA_GUARD)
    return mean, std, zscore


def next_state(state: int, zscore: float) -> tuple[int, str]:
    """Apply frozen close-signal state machine without direct reversal."""
    if not np.isfinite(zscore):
        return state, "none"
    if state == 0 and zscore <= -ENTRY_Z:
        return 1, "enter_long"
    if state == 0 and zscore >= ENTRY_Z:
        return -1, "enter_short"
    if state != 0 and abs(zscore) < EXIT_Z:
        return 0, "exit"
    return state, "hold" if state else "none"


def state_weights(state: int, beta: float) -> tuple[float, float]:
    """Return unit-gross frozen-beta leg weights for a state."""
    if state == 0:
        return 0.0, 0.0
    denominator = 1.0 + abs(beta)
    return state / denominator, -state * beta / denominator


def build_pair_path(prices: pd.DataFrame, pair: pd.Series) -> pd.DataFrame:
    """Build one auditable OOS pair path using only common observations."""
    start, end = pd.Timestamp(pair.trading_start), pd.Timestamp(pair.trading_end)
    subset = prices.loc[
        prices["date"].between(start, end), ["date", "ticker", "log_price"]
    ]
    aligned = subset.pivot(index="date", columns="ticker", values="log_price")
    aligned = (
        aligned.reindex(columns=[pair.ticker_y, pair.ticker_x]).dropna().sort_index()
    )
    frame = aligned.rename(
        columns={pair.ticker_y: "log_price_y", pair.ticker_x: "log_price_x"}
    ).reset_index()
    beta, alpha = float(pair.beta_IS), float(pair.alpha_IS)
    frame["spread"] = frame.log_price_y - alpha - beta * frame.log_price_x
    frame["rolling_mean_prior"], frame["rolling_std_prior"], frame["z_roll"] = (
        rolling_zscore(frame.spread)
    )
    sigma_is = float(pair.sigma_IS)
    frame["z_fixed"] = (
        ((frame.spread - float(pair.mu_IS)) / sigma_is)
        if sigma_is > SIGMA_GUARD
        else np.nan
    )
    frame["leg_log_return_y"] = frame.log_price_y.diff()
    frame["leg_log_return_x"] = frame.log_price_x.diff()
    frame["leg_return_y"] = np.expm1(frame.leg_log_return_y)
    frame["leg_return_x"] = np.expm1(frame.leg_log_return_x)

    effective, scheduled, actions = [], [], []
    state = 0
    for zscore in frame.z_roll:
        effective.append(state)
        state, action = next_state(state, zscore)
        scheduled.append(state)
        actions.append(action)
    frame["state"] = effective
    frame["scheduled_state_next"] = scheduled
    frame["signal_action"] = actions
    weights = [state_weights(state, beta) for state in effective]
    frame[["w_y", "w_x"]] = pd.DataFrame(weights, index=frame.index)
    frame["turnover"] = frame.w_y.diff().abs().fillna(
        frame.w_y.abs()
    ) + frame.w_x.diff().abs().fillna(frame.w_x.abs())
    frame["gross_return"] = (
        frame.w_y * frame.leg_return_y + frame.w_x * frame.leg_return_x
    )
    frame.loc[frame.leg_return_y.isna() | frame.leg_return_x.isna(), "gross_return"] = (
        np.nan
    )
    for rate, label in zip(COST_RATES, ("5bps", "10bps", "20bps"), strict=True):
        frame[f"cost_{label}"] = rate * frame.turnover
        frame[f"net_return_{label}"] = (
            frame.gross_return.fillna(0) - frame[f"cost_{label}"]
        )
        frame.loc[
            frame.gross_return.isna() & frame.turnover.eq(0), f"net_return_{label}"
        ] = np.nan
    frame["signal_date"] = frame.date.where(
        frame.signal_action.isin(["enter_long", "enter_short", "exit"])
    )
    frame["executed_signal_date"] = frame.signal_date.shift(1).where(
        frame.state.ne(frame.state.shift(1).fillna(0))
    )
    frame["execution_date"] = frame.date.where(
        frame.state.ne(frame.state.shift(1).fillna(0))
    )
    frame["trading_window"] = str(pair.trading_window)
    frame["ticker_y"], frame["ticker_x"] = pair.ticker_y, pair.ticker_x
    frame["alpha_IS"], frame["beta_IS"] = alpha, beta
    frame["mu_IS"], frame["sigma_IS"] = pair.mu_IS, pair.sigma_IS
    frame["complete_oos_year"], frame["pseudo_live_ytd"] = (
        bool(pair.complete_oos_year),
        bool(pair.pseudo_live_ytd),
    )
    frame["stationary_oos_baseline"] = bool(pair.stationary_oos_baseline)
    return frame


def build_trade_ledger(path: pd.DataFrame) -> pd.DataFrame:
    """Construct completed and boundary-open trades from an auditable pair path."""
    rows, active = [], None
    for i, row in path.iterrows():
        previous = int(path.iloc[i - 1].state) if i else 0
        state = int(row.state)
        if previous == 0 and state != 0:
            active = {
                "start": i,
                "direction": "long" if state == 1 else "short",
                "signal_entry_date": row.executed_signal_date,
                "execution_entry_date": row.date,
                "entry_zscore": path.iloc[i - 1].z_roll,
            }
        elif previous != 0 and state == 0 and active is not None:
            active["end"], active["signal_exit_date"], active["execution_exit_date"] = (
                i,
                row.executed_signal_date,
                row.date,
            )
            rows.append(_trade_record(path, active, completed=True))
            active = None
    if active is not None:
        active["end"] = len(path) - 1
        active["signal_exit_date"] = pd.NaT
        active["execution_exit_date"] = pd.NaT
        rows.append(_trade_record(path, active, completed=False))
    return pd.DataFrame(rows)


def _compound(series: pd.Series) -> float:
    values = series.dropna()
    return float((1.0 + values).prod() - 1.0) if len(values) else np.nan


def _trade_record(path: pd.DataFrame, trade: dict, completed: bool) -> dict:
    segment = path.iloc[trade["start"] : trade["end"] + 1]
    exit_z = (
        path.loc[trade["end"] - 1, "z_roll"] if completed and trade["end"] else np.nan
    )
    base = {
        key: path.iloc[0][key]
        for key in [
            "trading_window",
            "ticker_y",
            "ticker_x",
            "stationary_oos_baseline",
            "complete_oos_year",
            "pseudo_live_ytd",
        ]
    }
    return {
        **base,
        "direction": trade["direction"],
        "signal_entry_date": trade["signal_entry_date"],
        "execution_entry_date": trade["execution_entry_date"],
        "signal_exit_date": trade["signal_exit_date"],
        "execution_exit_date": trade["execution_exit_date"],
        "holding_observations": int(segment.state.ne(0).sum()),
        "entry_zscore": trade["entry_zscore"],
        "exit_zscore": exit_z,
        "gross_trade_return": _compound(segment.gross_return),
        **{
            f"net_trade_return_{label}": _compound(segment[f"net_return_{label}"])
            for label in ("5bps", "10bps", "20bps")
        },
        "total_trade_turnover": float(segment.turnover.sum()),
        "completed_trade": completed,
        "open_at_window_end": not completed,
    }


def _metrics(path: pd.DataFrame, trades: pd.DataFrame) -> dict:
    gross = path.gross_return.dropna()
    result = {
        "n_oos_price_overlap": len(path),
        "n_valid_rolling_z": int(path.z_roll.notna().sum()),
        "n_entries": int(
            ((path.state != 0) & (path.state.shift(1).fillna(0) == 0)).sum()
        ),
        "n_completed_trades": int(trades.completed_trade.sum()) if len(trades) else 0,
        "open_position_at_end": bool(len(path) and path.iloc[-1].state != 0),
        "gross_cumulative_return": _compound(gross),
        "total_turnover": float(path.turnover.sum()),
        "time_in_market": float(path.state.ne(0).mean()) if len(path) else np.nan,
        "mean_z_fixed": path.z_fixed.mean(),
        "std_z_fixed": path.z_fixed.std(ddof=1),
        "mean_z_roll": path.z_roll.mean(),
        "std_z_roll": path.z_roll.std(ddof=1),
        "frequency_abs_z_fixed_ge_2": float(path.z_fixed.abs().ge(2).mean()),
        "frequency_abs_z_roll_ge_2": float(path.z_roll.dropna().abs().ge(2).mean())
        if path.z_roll.notna().any()
        else np.nan,
        "mean_rolling_mean_displacement": (path.rolling_mean_prior - path.mu_IS)
        .abs()
        .mean(),
        "mean_rolling_volatility_ratio": (
            path.rolling_std_prior / path.sigma_IS
        ).mean(),
    }
    for column in [
        "gross_return",
        "net_return_5bps",
        "net_return_10bps",
        "net_return_20bps",
    ]:
        values = path[column].dropna()
        prefix = column.replace("_return", "")
        result[f"{prefix}_annualized_return"] = (
            (1 + _compound(values)) ** (252 / len(values)) - 1
            if len(values) and _compound(values) > -1
            else np.nan
        )
        result[f"{prefix}_annualized_volatility"] = (
            values.std(ddof=1) * np.sqrt(252) if len(values) > 1 else np.nan
        )
        result[f"{prefix}_sharpe"] = (
            values.mean() / values.std(ddof=1) * np.sqrt(252)
            if len(values) > 1 and values.std(ddof=1) > 0
            else np.nan
        )
        wealth = (1 + values).cumprod()
        result[f"{prefix}_max_drawdown"] = (
            float((wealth / wealth.cummax() - 1).min()) if len(wealth) else np.nan
        )
        result[f"{prefix}_cumulative_return"] = _compound(values)
    completed = trades.loc[trades.completed_trade] if len(trades) else trades
    result["completed_trade_win_rate"] = (
        float(completed.gross_trade_return.gt(0).mean()) if len(completed) else np.nan
    )
    result["average_holding_observations"] = (
        float(completed.holding_observations.mean()) if len(completed) else np.nan
    )
    return result


def run_stage_iv(
    features: pd.DataFrame, stage_iii: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Run deterministic Stage IV for every Stage I-selected pair-window."""
    features = features.copy()
    features["date"] = pd.to_datetime(features.date)
    paths, ledgers, metrics = [], [], []
    for _, pair in stage_iii.iterrows():
        path = build_pair_path(features, pair)
        ledger = build_trade_ledger(path)
        paths.append(path)
        if len(ledger):
            ledgers.append(ledger)
        base = pair.to_dict()
        base.update(_metrics(path, ledger))
        metrics.append(base)
    return (
        pd.concat(paths, ignore_index=True),
        pd.concat(ledgers, ignore_index=True) if ledgers else pd.DataFrame(),
        pd.DataFrame(metrics),
    )


def summary_tables(
    performance: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return pair-window, annual, and ex-post survival descriptive tables."""
    columns = [
        "trading_window",
        "ticker_y",
        "ticker_x",
        "complete_oos_year",
        "pseudo_live_ytd",
        "stationary_oos_baseline",
        "n_entries",
        "n_completed_trades",
        "open_position_at_end",
        "gross_cumulative_return",
        "net_5bps_cumulative_return",
        "net_10bps_cumulative_return",
        "net_20bps_cumulative_return",
        "gross_sharpe",
        "net_10bps_sharpe",
        "total_turnover",
        "time_in_market",
    ]
    pair_summary = performance[columns].copy()
    measures = [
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

    def grouped(keys: list[str], frame: pd.DataFrame) -> pd.DataFrame:
        rows = []
        for group_key, group in frame.groupby(keys, dropna=False, sort=True):
            key_values = group_key if isinstance(group_key, tuple) else (group_key,)
            record = dict(zip(keys, key_values, strict=True))
            record["pair_windows"] = len(group)
            for measure in measures:
                record[f"{measure}_mean"] = group[measure].mean()
                record[f"{measure}_median"] = group[measure].median()
                record[f"{measure}_p25"] = group[measure].quantile(0.25)
                record[f"{measure}_p75"] = group[measure].quantile(0.75)
            rows.append(record)
        return pd.DataFrame(rows)

    year = grouped(
        ["trading_window", "complete_oos_year", "pseudo_live_ytd"], performance
    )
    complete = performance.loc[performance.complete_oos_year].copy()
    complete["survival_group"] = np.where(
        complete.stationary_oos_baseline, "survivor", "non_survivor"
    )
    survival = grouped(["survival_group"], complete)
    return pair_summary, year, survival


def render_reports(
    paths: pd.DataFrame, performance: pd.DataFrame, trades: pd.DataFrame
) -> tuple[str, str]:
    complete = performance.loc[performance.complete_oos_year]
    ytd = performance.loc[performance.pseudo_live_ytd]
    invalid_sigma = int(
        (
            ~np.isfinite(performance.sigma_IS) | (performance.sigma_IS <= SIGMA_GUARD)
        ).sum()
    )
    nonfinite_z = int((paths.z_roll.isna() & paths.rolling_std_prior.notna()).sum())
    absorption = f"""# Rolling Z-score Absorption Report\n\nStage IV uses all {len(performance):,} Stage I-selected pair-windows without an ex-ante OOS-survival filter. The fixed spread uses only `alpha_IS` and `beta_IS`. Rolling statistics use exactly 60 prior common observations and sample standard deviation (`ddof=1`).\n\n## Complete 2018-2025 sample\n\n- Pair-windows: {len(complete):,}.\n- Mean fixed-Z extreme frequency: {complete.frequency_abs_z_fixed_ge_2.mean():.4f}.\n- Mean rolling-Z extreme frequency: {complete.frequency_abs_z_roll_ge_2.mean():.4f}.\n- Median fixed-Z mean: {complete.mean_z_fixed.median():.4f}.\n- Median rolling-Z mean: {complete.mean_z_roll.median():.4f}.\n- Median rolling volatility / IS sigma: {complete.mean_rolling_volatility_ratio.median():.4f}.\n\n## 2026 YTD (separate)\n\n- Pair-windows: {len(ytd):,}.\n- Mean fixed-Z extreme frequency: {ytd.frequency_abs_z_fixed_ge_2.mean():.4f}.\n- Mean rolling-Z extreme frequency: {ytd.frequency_abs_z_roll_ge_2.mean():.4f}.\n\n## Quality\n\n- Pair-windows with valid rolling Z-scores: {int(performance.n_valid_rolling_z.gt(0).sum()):,}.\n- Invalid IS sigma cases: {invalid_sigma:,}.\n- Non-finite rolling-Z cases after a rolling window exists: {nonfinite_z:,}.\n\nThese are descriptive absorption diagnostics, not causal claims or an adaptive-model selection rule.\n"""
    strategy = f"""# Baseline Strategy Report\n\nReturns are simple leg returns obtained as `expm1` of consecutive common-date log-price differences. Weights effective before each realized interval determine PnL. A close signal changes weights only on the next common observation. Open boundary trades are flagged and are not classified as completed wins or losses.\n\n## Sample and trades\n\n- Total pair-windows: {len(performance):,}.\n- Complete-year pair-windows: {len(complete):,}.\n- 2026 YTD pair-windows: {len(ytd):,}.\n- Pair-windows with zero entries: {int(performance.n_entries.eq(0).sum()):,}.\n- Entries: {int(performance.n_entries.sum()):,}.\n- Completed trades: {int(trades.completed_trade.sum()) if len(trades) else 0:,}.\n- Open positions at OOS boundary: {int(performance.open_position_at_end.sum()):,}.\n\n## Complete-year pair-window distributions\n\n| Metric | P25 | Median | P75 |\n|---|---:|---:|---:|\n| Gross cumulative return | {complete.gross_cumulative_return.quantile(0.25):.4f} | {complete.gross_cumulative_return.median():.4f} | {complete.gross_cumulative_return.quantile(0.75):.4f} |\n| Net cumulative return, 5 bps | {complete.net_5bps_cumulative_return.quantile(0.25):.4f} | {complete.net_5bps_cumulative_return.median():.4f} | {complete.net_5bps_cumulative_return.quantile(0.75):.4f} |\n| Net cumulative return, 10 bps | {complete.net_10bps_cumulative_return.quantile(0.25):.4f} | {complete.net_10bps_cumulative_return.median():.4f} | {complete.net_10bps_cumulative_return.quantile(0.75):.4f} |\n| Net cumulative return, 20 bps | {complete.net_20bps_cumulative_return.quantile(0.25):.4f} | {complete.net_20bps_cumulative_return.median():.4f} | {complete.net_20bps_cumulative_return.quantile(0.75):.4f} |\n| Gross Sharpe | {complete.gross_sharpe.quantile(0.25):.3f} | {complete.gross_sharpe.median():.3f} | {complete.gross_sharpe.quantile(0.75):.3f} |\n\nNo aggregate capital-allocation portfolio or equity curve is constructed.\n"""
    return absorption, strategy


def create_figures(
    paths: pd.DataFrame, performance: pd.DataFrame, output_dir: Path
) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_dir.mkdir(parents=True, exist_ok=True)
    complete_paths = paths.loc[paths.complete_oos_year]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(
        complete_paths.z_fixed.dropna().clip(-8, 8),
        bins=80,
        alpha=0.55,
        density=True,
        label="Fixed Z",
    )
    ax.hist(
        complete_paths.z_roll.dropna().clip(-8, 8),
        bins=80,
        alpha=0.55,
        density=True,
        label="Rolling Z",
    )
    ax.set(
        title="Fixed versus rolling normalization (2018-2025)",
        xlabel="Z-score (clipped to [-8, 8] for display)",
        ylabel="Density",
    )
    ax.legend()
    ax.grid(alpha=0.2)
    p1 = output_dir / "stage_iv_zscore_distributions.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=180)
    plt.close(fig)
    annual = (
        performance.loc[performance.complete_oos_year]
        .groupby("trading_window")[
            ["frequency_abs_z_fixed_ge_2", "frequency_abs_z_roll_ge_2"]
        ]
        .mean()
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    annual.plot(marker="o", ax=ax)
    ax.set(
        title="Annual extreme-Z frequency",
        xlabel="OOS year",
        ylabel="Mean pair-window frequency",
    )
    ax.grid(alpha=0.2)
    p2 = output_dir / "stage_iv_annual_extreme_z.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    complete = performance.loc[performance.complete_oos_year]
    axes[0].hist(complete.gross_sharpe.dropna().clip(-5, 5), bins=40)
    axes[0].set(title="Gross Sharpe distribution", xlabel="Sharpe (clipped)")
    axes[1].hist(complete.total_turnover.dropna(), bins=40)
    axes[1].set(title="Pair-window turnover distribution", xlabel="Unit-gross turnover")
    [a.grid(alpha=0.2) for a in axes]
    p3 = output_dir / "stage_iv_performance_distributions.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=180)
    plt.close(fig)
    return [p1, p2, p3]


def build_and_save(
    stage_iii_path: Path = DEFAULT_STAGE_III,
    features_path: Path = DEFAULT_FEATURES,
    root: Path = Path("."),
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    paths, trades, performance = run_stage_iv(
        pd.read_parquet(features_path), pd.read_parquet(stage_iii_path)
    )
    pair, year, survival = summary_tables(performance)
    destinations = {
        root / "data/intermediate/core/rolling_zscore_baseline.parquet": paths,
        root
        / "data/processed/core/baseline_pair_window_performance.parquet": performance,
        root / "data/processed/core/baseline_trade_ledger.parquet": trades,
    }
    for path, frame in destinations.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp.parquet")
        frame.to_parquet(tmp, index=False)
        tmp.replace(path)
    absorption, strategy = render_reports(paths, performance, trades)
    for path, text in [
        (root / "outputs/diagnostics/rolling_zscore_absorption_report.md", absorption),
        (root / "outputs/diagnostics/baseline_strategy_report.md", strategy),
    ]:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp.md")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    create_figures(paths, performance, root / "outputs/figures/core")
    table_dir = root / ".codex_stage_iv_tables"
    table_dir.mkdir(exist_ok=True)
    for name, frame in [("pair", pair), ("year", year), ("survival", survival)]:
        (table_dir / f"{name}.json").write_text(
            frame.to_json(orient="records", date_format="iso"), encoding="utf-8"
        )
    return paths, trades, performance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    paths, trades, performance = build_and_save(root=args.root)
    print(
        json.dumps(
            {
                "pair_windows": len(performance),
                "rows": len(paths),
                "trades": len(trades),
                "completed_trades": int(trades.completed_trade.sum()),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
