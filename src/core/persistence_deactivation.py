"""Stage VI-C formation-calibrated persistence deactivation experiment."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from core.baseline_strategy import COST_RATES, _metrics, build_trade_ledger
from core.online_breakdown import KEYS, WINDOW, rolling_ar
from core.stationarity import align_log_prices

MIN_FORMATION_DIAGNOSTICS = 120
PERCENTILE = 0.95
STREAK = 3
ECONOMIC = [
    "gross_cumulative_return",
    "net_5bps_cumulative_return",
    "net_10bps_cumulative_return",
    "net_20bps_cumulative_return",
    "gross_sharpe",
    "net_10bps_sharpe",
    "total_turnover",
    "n_completed_trades",
    "gross_max_drawdown",
]


def type7_quantile(values: np.ndarray, probability: float = PERCENTILE) -> float:
    return float(np.quantile(np.asarray(values, float), probability, method="linear"))


def formation_thresholds(features: pd.DataFrame, pairs: pd.DataFrame) -> pd.DataFrame:
    features = features.copy()
    features["date"] = pd.to_datetime(features.date)
    rows = []
    for pair in pairs.itertuples(index=False):
        formation = features[
            features.date.between(pair.formation_start, pair.formation_end)
        ]
        aligned = align_log_prices(formation, pair.ticker_y, pair.ticker_x)
        spread = (
            aligned[pair.ticker_y]
            - pair.alpha_IS
            - pair.beta_IS * aligned[pair.ticker_x]
        ).to_numpy(float)
        diagnostics = []
        for i in range(WINDOW, len(spread)):
            phi, invalid, _ = rolling_ar(spread[i - WINDOW : i])
            if not invalid and np.isfinite(pair.phi_IS):
                diagnostics.append(phi - pair.phi_IS)
        valid = len(diagnostics) >= MIN_FORMATION_DIAGNOSTICS
        rows.append(
            {
                **{k: getattr(pair, k) for k in KEYS},
                "formation_start": pair.formation_start,
                "formation_end": pair.formation_end,
                "formation_diagnostic_count": len(diagnostics),
                "threshold_valid": valid,
                "T_phi": type7_quantile(np.array(diagnostics)) if valid else np.nan,
                "threshold_max_source_date": pair.formation_end,
                "threshold_formation_only": True,
            }
        )
    return pd.DataFrame(rows)


def warning_decision(path: pd.DataFrame, threshold: float) -> dict[str, object]:
    valid = path[path.D_phi_t.notna()].sort_values("date").copy()
    valid["warning"] = valid.D_phi_t > threshold
    first = valid.loc[valid.warning, "date"].min() if valid.warning.any() else pd.NaT
    streak = 0
    confirmation = pd.NaT
    for row in valid.itertuples():
        streak = streak + 1 if row.warning else 0
        if streak >= STREAK:
            confirmation = row.date
            break
    all_dates = path.sort_values("date").date
    later = (
        all_dates[all_dates > confirmation]
        if pd.notna(confirmation)
        else pd.Series(dtype="datetime64[ns]")
    )
    executable = pd.notna(confirmation) and len(later) > 0
    return {
        "first_warning_date": first,
        "warning_count": int(valid.warning.sum()),
        "warning_frequency": float(valid.warning.mean()) if len(valid) else np.nan,
        "breakdown_confirmed": pd.notna(confirmation),
        "confirmation_date": confirmation,
        "deactivation_executable": bool(executable),
        "deactivation_date": later.iloc[0] if executable else pd.NaT,
    }


def build_m2_path(m0: pd.DataFrame, decision: dict[str, object]) -> pd.DataFrame:
    m2 = m0.copy()
    m2["deactivated"] = False
    m2["forced_close_turnover"] = 0.0
    d = decision["deactivation_date"]
    if pd.isna(d):
        return m2
    mask = m2.date >= d
    idx = m2.index[m2.date == d][0]
    old_y, old_x = m2.loc[idx, "w_y"], m2.loc[idx, "w_x"]
    m2.loc[mask, ["state", "scheduled_state_next"]] = 0
    m2.loc[mask, "signal_action"] = "deactivated"
    m2.loc[mask, ["w_y", "w_x"]] = 0.0
    m2.loc[mask, "deactivated"] = True
    m2["turnover"] = m2.w_y.diff().abs().fillna(
        m2.w_y.abs()
    ) + m2.w_x.diff().abs().fillna(m2.w_x.abs())
    m2.loc[idx, "forced_close_turnover"] = abs(old_y) + abs(old_x)
    m2["gross_return"] = m2.w_y * m2.leg_return_y + m2.w_x * m2.leg_return_x
    m2.loc[m2.leg_return_y.isna() | m2.leg_return_x.isna(), "gross_return"] = np.nan
    for rate, label in zip(COST_RATES, ("5bps", "10bps", "20bps"), strict=True):
        m2[f"cost_{label}"] = rate * m2.turnover
        m2[f"net_return_{label}"] = m2.gross_return.fillna(0) - m2[f"cost_{label}"]
        m2.loc[m2.gross_return.isna() & m2.turnover.eq(0), f"net_return_{label}"] = (
            np.nan
        )
    return m2


def run_repository(
    root: Path = Path("."),
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    features = pd.read_parquet(
        root / "data/processed/panels/pharma_daily_features.parquet"
    )
    pairs = pd.read_parquet(
        root / "data/intermediate/core/instability_decomposition.parquet"
    )
    m0 = pd.read_parquet(
        root / "data/intermediate/core/rolling_zscore_baseline.parquet"
    )
    diagnostics = pd.read_parquet(
        root / "data/intermediate/core/online_breakdown_diagnostics.parquet"
    )
    thresholds = formation_thresholds(features, pairs)
    diag = diagnostics.merge(
        thresholds[
            KEYS
            + [
                "formation_diagnostic_count",
                "threshold_valid",
                "T_phi",
                "threshold_formation_only",
            ]
        ],
        on=KEYS,
        validate="many_to_one",
    )
    diag["warning_t"] = False
    diag["warning_streak"] = 0
    diag["breakdown_confirmed_on_date"] = False
    diag["deactivation_date"] = pd.NaT
    records = []
    ledgers = []
    path_rows = []
    for key, g0 in m0.groupby(KEYS, sort=True):
        th = thresholds.set_index(KEYS).loc[key]
        gd = diag.set_index(KEYS).loc[key].reset_index()
        decision = (
            warning_decision(gd, th.T_phi)
            if th.threshold_valid
            else {
                "first_warning_date": pd.NaT,
                "warning_count": 0,
                "warning_frequency": np.nan,
                "breakdown_confirmed": False,
                "confirmation_date": pd.NaT,
                "deactivation_executable": False,
                "deactivation_date": pd.NaT,
            }
        )
        mask = (
            (diag.trading_window == key[0])
            & (diag.ticker_y == key[1])
            & (diag.ticker_x == key[2])
        )
        if th.threshold_valid:
            ordered = diag.loc[mask].sort_values("date")
            streak = 0
            for row in ordered.itertuples():
                warning = bool(np.isfinite(row.D_phi_t) and row.D_phi_t > th.T_phi)
                streak = streak + 1 if warning else 0
                diag.loc[row.Index, "warning_t"] = warning
                diag.loc[row.Index, "warning_streak"] = streak
            if pd.notna(decision["confirmation_date"]):
                diag.loc[
                    mask & diag.date.eq(decision["confirmation_date"]),
                    "breakdown_confirmed_on_date",
                ] = True
            diag.loc[mask, "deactivation_date"] = decision["deactivation_date"]
        g0 = g0.sort_values("date").reset_index(drop=True)
        m2 = build_m2_path(g0, decision)
        ledger = build_trade_ledger(m2)
        if len(ledger):
            ledger["model"] = "M2"
            ledgers.append(ledger)
        m0metrics = _metrics(g0, build_trade_ledger(g0))
        m2metrics = _metrics(m2, ledger)
        d = decision["deactivation_date"]
        executed = pd.notna(d)
        post = g0[g0.date >= d] if executed else g0.iloc[0:0]
        strictly = g0[g0.date > d] if executed else g0.iloc[0:0]
        entry_at = bool(
            executed
            and (
                (g0.date == d) & g0.signal_action.isin(["enter_long", "enter_short"])
            ).any()
        )
        rec = {
            **dict(zip(KEYS, key, strict=True)),
            "trading_start": g0.date.min(),
            "trading_end": g0.date.max(),
            "complete_oos_year": bool(g0.complete_oos_year.iloc[0]),
            "pseudo_live_ytd": bool(g0.pseudo_live_ytd.iloc[0]),
            **th.to_dict(),
            **decision,
            "executed_deactivation": executed,
            "entry_suppressed_at_deactivation": entry_at,
            "forced_close_turnover": float(m2.forced_close_turnover.sum()),
            "subsequent_m0_turnover_avoided": float(strictly.turnover.sum()),
            "prevented_m0_entries_after_deactivation": int(
                (
                    (strictly.state != 0) & (strictly.state.shift(1, fill_value=0) == 0)
                ).sum()
            ),
            "post_deactivation_observation_count": len(post),
            "exposure_removed": float(post.state.abs().sum()),
            "exposure_removed_fraction": float(post.state.abs().mean())
            if len(post)
            else 0.0,
            "m0_gross_return_after_deactivation": float(
                (1 + post.gross_return.dropna()).prod() - 1
            )
            if len(post)
            else 0.0,
            "m0_net_10bps_return_after_deactivation": float(
                (1 + post.net_return_10bps.dropna()).prod() - 1
            )
            if len(post)
            else 0.0,
        }
        for metric in ECONOMIC:
            rec[f"M0_{metric}"] = m0metrics[metric]
            rec[f"M2_{metric}"] = m2metrics[metric]
            rec[f"delta_{metric}"] = m2metrics[metric] - m0metrics[metric]
        records.append(rec)
        m2[KEYS] = pd.DataFrame([key] * len(m2), columns=KEYS, index=m2.index)
        path_rows.append(m2)
    perf = pd.DataFrame(records)
    stageii = pd.read_parquet(
        root / "data/intermediate/core/oos_stationarity_persistence.parquet"
    )
    perf = perf.merge(
        stageii[KEYS + ["stationary_oos_baseline"]].rename(
            columns={"stationary_oos_baseline": "survive_OOS"}
        ),
        on=KEYS,
        validate="one_to_one",
    )
    diag.to_parquet(
        root / "data/intermediate/core/persistence_deactivation_diagnostics.parquet",
        index=False,
    )
    perf.to_parquet(
        root
        / "data/processed/core/persistence_deactivation_pair_window_performance.parquet",
        index=False,
    )
    trades = pd.concat(ledgers, ignore_index=True) if ledgers else pd.DataFrame()
    trades.to_parquet(
        root / "data/processed/core/persistence_deactivation_trade_ledger.parquet",
        index=False,
    )
    out = root / "outputs/tables/core"
    matched = perf[perf.threshold_valid & perf.complete_oos_year]
    summary = []
    for metric in ECONOMIC:
        summary.append(
            {
                "metric": metric,
                "pair_windows": len(matched),
                "M0_median": matched[f"M0_{metric}"].median(),
                "M2_median": matched[f"M2_{metric}"].median(),
                "median_delta": matched[f"delta_{metric}"].median(),
                "mean_delta": matched[f"delta_{metric}"].mean(),
                "fraction_improved": (matched[f"delta_{metric}"] > 0).mean(),
            }
        )
    pd.DataFrame(summary).to_csv(
        out / "persistence_deactivation_summary.csv", index=False
    )
    year = (
        matched.groupby("trading_window")
        .agg(
            threshold_valid_count=("threshold_valid", "size"),
            deactivation_rate=("executed_deactivation", "mean"),
            median_exposure_removed_fraction=("exposure_removed_fraction", "median"),
            median_gross_return_delta=("delta_gross_cumulative_return", "median"),
            median_net_10bps_return_delta=(
                "delta_net_10bps_cumulative_return",
                "median",
            ),
            median_gross_sharpe_delta=("delta_gross_sharpe", "median"),
            median_turnover_delta=("delta_total_turnover", "median"),
            fraction_gross_improved=(
                "delta_gross_cumulative_return",
                lambda x: (x > 0).mean(),
            ),
            fraction_net10_improved=(
                "delta_net_10bps_cumulative_return",
                lambda x: (x > 0).mean(),
            ),
        )
        .reset_index()
    )
    year.to_csv(out / "persistence_deactivation_year_summary.csv", index=False)
    survival = (
        perf[perf.complete_oos_year & perf.threshold_valid]
        .groupby("survive_OOS")
        .agg(
            pair_windows=("ticker_y", "size"),
            warning_rate=("warning_count", lambda x: (x > 0).mean()),
            confirmation_rate=("breakdown_confirmed", "mean"),
            deactivation_rate=("executed_deactivation", "mean"),
            median_exposure_removed=("exposure_removed", "median"),
            median_gross_delta=("delta_gross_cumulative_return", "median"),
        )
        .reset_index()
    )
    survival.to_csv(out / "persistence_deactivation_survival_summary.csv", index=False)
    timing = (
        perf.groupby(["complete_oos_year", "pseudo_live_ytd"])
        .agg(
            pair_windows=("ticker_y", "size"),
            threshold_valid=("threshold_valid", "sum"),
            any_warning=("warning_count", lambda x: (x > 0).sum()),
            confirmed=("breakdown_confirmed", "sum"),
            executed=("executed_deactivation", "sum"),
            exposure_removed=("exposure_removed", "sum"),
            forced_close_turnover=("forced_close_turnover", "sum"),
            subsequent_turnover_avoided=("subsequent_m0_turnover_avoided", "sum"),
            prevented_entries=("prevented_m0_entries_after_deactivation", "sum"),
        )
        .reset_index()
    )
    timing.to_csv(out / "persistence_deactivation_timing_summary.csv", index=False)
    figdir = root / "outputs/figures/core"
    figdir.mkdir(parents=True, exist_ok=True)
    executed = perf[perf.executed_deactivation & perf.complete_oos_year]
    progress = (
        pd.to_datetime(executed.deactivation_date)
        - pd.to_datetime(executed.trading_start)
    ).dt.days / (
        pd.to_datetime(executed.trading_end) - pd.to_datetime(executed.trading_start)
    ).dt.days
    ax = progress.hist(bins=20)
    ax.set(
        title="Stage VI-C deactivation timing",
        xlabel="OOS calendar progress",
        ylabel="Pair-windows",
    )
    plt.tight_layout()
    plt.savefig(figdir / "persistence_deactivation_timing.png", dpi=180)
    plt.close()
    ax = matched.delta_gross_cumulative_return.hist(bins=30)
    ax.set(
        title="M2 minus M0 gross return",
        xlabel="Pair-window return difference",
        ylabel="Count",
    )
    plt.tight_layout()
    plt.savefig(figdir / "persistence_deactivation_return_delta.png", dpi=180)
    plt.close()
    ax = year.plot.bar(
        x="trading_window",
        y=["median_gross_return_delta", "median_net_10bps_return_delta"],
        figsize=(10, 5),
    )
    ax.axhline(0, color="black", lw=0.8)
    plt.tight_layout()
    plt.savefig(figdir / "persistence_deactivation_annual_delta.png", dpi=180)
    plt.close()
    ax = survival.plot.bar(x="survive_OOS", y="deactivation_rate", legend=False)
    ax.set(title="Deactivation rate by eventual survival", ylabel="Rate")
    plt.tight_layout()
    plt.savefig(figdir / "persistence_deactivation_survival_rate.png", dpi=180)
    plt.close()
    return diag, perf, trades


if __name__ == "__main__":
    run_repository()
