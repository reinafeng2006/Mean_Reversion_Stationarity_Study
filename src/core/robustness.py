"""Stage VII one-factor-at-a-time robustness analysis."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

from core.baseline_strategy import (
    COST_RATES,
    _metrics,
    build_pair_path,
    build_trade_ledger,
    rolling_zscore,
    state_weights,
)
from core.instability import run_stage_iii
from core.oos_persistence import run_stage_ii
from core.residual_attribution import run_stage_va
from core.stationarity import run_stage_i

METRICS = [
    "gross_cumulative_return",
    "net_10bps_cumulative_return",
    "gross_sharpe",
    "total_turnover",
]


def apply_bh(
    stage_i: pd.DataFrame, q: float = 0.05
) -> tuple[pd.DataFrame, pd.DataFrame]:
    out = stage_i.copy()
    out["selected_stationary_baseline"] = False
    audit = []
    for window, g in out.groupby("trading_window"):
        valid = (
            g.engle_granger_pvalue.notna()
            & np.isfinite(g.engle_granger_pvalue)
            & g.stationarity_status.eq("ok")
        )
        reject = np.zeros(len(g), dtype=bool)
        if valid.any():
            reject[np.flatnonzero(valid)] = multipletests(
                g.loc[valid, "engle_granger_pvalue"], alpha=q, method="fdr_bh"
            )[0]
        out.loc[g.index, "selected_stationary_baseline"] = reject
        audit.append(
            {
                "trading_window": window,
                "candidate_count": len(g),
                "valid_finite_tests": int(valid.sum()),
                "excluded_failed_nonfinite": int((~valid).sum()),
                "raw_p05_selected": int(
                    (valid & (g.engle_granger_pvalue < 0.05)).sum()
                ),
                "bh_selected": int(reject.sum()),
            }
        )
    return out, pd.DataFrame(audit)


def select_alpha(stage_i: pd.DataFrame, alpha: float) -> pd.DataFrame:
    out = stage_i.copy()
    valid = (
        out.stationarity_status.eq("ok")
        & out.engle_granger_pvalue.notna()
        & np.isfinite(out.engle_granger_pvalue)
    )
    out["selected_stationary_baseline"] = valid & (out.engle_granger_pvalue < alpha)
    return out


def parameterized_stage_iv(
    features: pd.DataFrame,
    stage_iii: pd.DataFrame,
    lookback: int = 60,
    entry: float = 2,
    exit_: float = 0.5,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    paths = []
    perf = []
    for _, pair in stage_iii.iterrows():
        path = build_pair_path(features, pair)
        path["rolling_mean_prior"], path["rolling_std_prior"], path["z_roll"] = (
            rolling_zscore(path.spread, lookback)
        )
        effective = []
        scheduled = []
        actions = []
        state = 0
        for z in path.z_roll:
            effective.append(state)
            action = "none"
            if np.isfinite(z):
                if state == 0 and z <= -entry:
                    state, action = 1, "enter_long"
                elif state == 0 and z >= entry:
                    state, action = -1, "enter_short"
                elif (
                    state == 1
                    and ((z >= 0) if exit_ == 0 else abs(z) < exit_)
                    or state == -1
                    and ((z <= 0) if exit_ == 0 else abs(z) < exit_)
                ):
                    state, action = 0, "exit"
                else:
                    action = "hold" if state else "none"
            scheduled.append(state)
            actions.append(action)
        path["state"] = effective
        path["scheduled_state_next"] = scheduled
        path["signal_action"] = actions
        path[["w_y", "w_x"]] = pd.DataFrame(
            [state_weights(s, float(pair.beta_IS)) for s in effective], index=path.index
        )
        path["turnover"] = path.w_y.diff().abs().fillna(
            path.w_y.abs()
        ) + path.w_x.diff().abs().fillna(path.w_x.abs())
        path["gross_return"] = (
            path.w_y * path.leg_return_y + path.w_x * path.leg_return_x
        )
        path.loc[
            path.leg_return_y.isna() | path.leg_return_x.isna(), "gross_return"
        ] = np.nan
        for rate, label in zip(COST_RATES, ("5bps", "10bps", "20bps"), strict=True):
            path[f"cost_{label}"] = rate * path.turnover
            path[f"net_return_{label}"] = (
                path.gross_return.fillna(0) - path[f"cost_{label}"]
            )
            path.loc[
                path.gross_return.isna() & path.turnover.eq(0), f"net_return_{label}"
            ] = np.nan
        ledger = build_trade_ledger(path)
        record = pair.to_dict()
        record.update(_metrics(path, ledger))
        perf.append(record)
        paths.append(path)
    return pd.concat(paths, ignore_index=True), pd.DataFrame(perf)


def downstream(
    features: pd.DataFrame, eligibility: pd.DataFrame, stage_i: pd.DataFrame
) -> dict[str, object]:
    ii = run_stage_ii(features, stage_i, eligibility)
    iii = run_stage_iii(features, ii)
    paths, iv = parameterized_stage_iv(features, iii)
    _, tables, _, _ = run_stage_va(iii, iv)
    return {"ii": ii, "iii": iii, "paths": paths, "iv": iv, "va": tables}


def summarize_pipeline(
    family: str,
    spec: str,
    result: dict[str, object],
    candidate_count: int,
    selected_count: int,
    eligible_count: int | None = None,
) -> dict[str, object]:
    ii = result["ii"]
    iv = result["iv"]
    paths = result["paths"]
    complete = iv[iv.complete_oos_year]
    iic = ii[ii.complete_oos_year]
    corr = result["va"]["correlations"]
    beta = (
        corr[corr.instability_metric.eq("abs_beta_drift")]
        .set_index("performance_outcome")
        .spearman
    )
    return {
        "family": family,
        "specification": spec,
        "eligible_stock_window_count": eligible_count,
        "candidate_pair_count": candidate_count,
        "selected_pair_windows": selected_count,
        "complete_pair_windows": len(complete),
        "survival_rate": iic.stationary_oos_baseline.mean(),
        "fixed_extreme_frequency": paths[paths.complete_oos_year]
        .z_fixed.abs()
        .ge(2)
        .mean(),
        "rolling_extreme_frequency": paths[paths.complete_oos_year]
        .z_roll.dropna()
        .abs()
        .ge(2)
        .mean(),
        "median_gross_return": complete.gross_cumulative_return.median(),
        "mean_gross_return": complete.gross_cumulative_return.mean(),
        "median_net10_return": complete.net_10bps_cumulative_return.median(),
        "median_gross_sharpe": complete.gross_sharpe.median(),
        "median_turnover": complete.total_turnover.median(),
        "beta_drift_spearman_gross": beta.get("gross_cumulative_return", np.nan),
        "beta_drift_spearman_sharpe": beta.get("gross_sharpe", np.nan),
        "beta_drift_spearman_net10": beta.get("net_10bps_cumulative_return", np.nan),
    }


def run_repository(root: Path = Path(".")) -> dict[str, pd.DataFrame]:
    features = pd.read_parquet(
        root / "data/processed/panels/pharma_daily_features.parquet"
    )
    eligibility = pd.read_parquet(
        root / "data/intermediate/universe/eligibility_by_window.parquet"
    )
    baseline_i = pd.read_parquet(
        root / "data/intermediate/core/pair_stationarity_by_window.parquet"
    )
    baseline_iii = pd.read_parquet(
        root / "data/intermediate/core/instability_decomposition.parquet"
    )
    baseline_iv = pd.read_parquet(
        root / "data/processed/core/baseline_pair_window_performance.parquet"
    )
    rows = []
    details = {}
    audits = []
    for k in [3, 5, 10]:
        si = run_stage_i(features, eligibility, top_k=k).candidates
        res = downstream(features, eligibility, si)
        rows.append(
            summarize_pipeline(
                "A_top_k",
                f"K={k}",
                res,
                len(si),
                int(si.selected_stationary_baseline.sum()),
                int(eligibility.eligible_basic.sum()),
            )
        )
    bh, audit = apply_bh(baseline_i)
    audits.append(audit)
    res = downstream(features, eligibility, bh)
    rows.append(
        summarize_pipeline(
            "B_fdr",
            "BH_q=0.05",
            res,
            len(bh),
            int(bh.selected_stationary_baseline.sum()),
        )
    )
    for alpha in [0.01, 0.05, 0.10]:
        si = select_alpha(baseline_i, alpha)
        res = downstream(features, eligibility, si)
        rows.append(
            summarize_pipeline(
                "B_alpha",
                f"alpha={alpha:.2f}",
                res,
                len(si),
                int(si.selected_stationary_baseline.sum()),
            )
        )
    for l in [20, 40, 60, 120]:
        paths, iv = parameterized_stage_iv(features, baseline_iii, lookback=l)
        c = iv[iv.complete_oos_year]
        pc = paths[paths.complete_oos_year]
        details.setdefault("rolling", []).append(
            {
                "family": "C_rolling",
                "specification": f"L={l}",
                "pair_windows": len(c),
                "valid_z_coverage": pc.z_roll.notna().mean(),
                "fixed_extreme_frequency": pc.z_fixed.abs().ge(2).mean(),
                "rolling_extreme_frequency": pc.z_roll.dropna().abs().ge(2).mean(),
                "extreme_reduction": pc.z_fixed.abs().ge(2).mean()
                - pc.z_roll.dropna().abs().ge(2).mean(),
                "entries": int(c.n_entries.sum()),
                "completed_trades": int(c.n_completed_trades.sum()),
                "median_gross_return": c.gross_cumulative_return.median(),
                "median_net10_return": c.net_10bps_cumulative_return.median(),
                "median_gross_sharpe": c.gross_sharpe.median(),
                "median_turnover": c.total_turnover.median(),
            }
        )
    for entry in [1.5, 2.0, 2.5]:
        for exit_ in [0.0, 0.5]:
            _, iv = parameterized_stage_iv(
                features, baseline_iii, entry=entry, exit_=exit_
            )
            c = iv[iv.complete_oos_year]
            details.setdefault("entry_exit", []).append(
                {
                    "family": "D_entry_exit",
                    "specification": f"entry={entry},exit={exit_}",
                    "entry": entry,
                    "exit": exit_,
                    "pair_windows": len(c),
                    "entries": int(c.n_entries.sum()),
                    "completed_trades": int(c.n_completed_trades.sum()),
                    "median_gross_return": c.gross_cumulative_return.median(),
                    "median_net10_return": c.net_10bps_cumulative_return.median(),
                    "median_gross_sharpe": c.gross_sharpe.median(),
                    "median_turnover": c.total_turnover.median(),
                }
            )
    costs = []
    c = baseline_iv[baseline_iv.complete_oos_year]
    for bps in [5, 10, 20]:
        costs.append(
            {
                "family": "E_cost",
                "specification": f"cost={bps}bps",
                "pair_windows": len(c),
                "median_net_return": c[f"net_{bps}bps_cumulative_return"].median(),
                "mean_net_return": c[f"net_{bps}bps_cumulative_return"].mean(),
                "median_net_sharpe": c[f"net_{bps}bps_sharpe"].median()
                if f"net_{bps}bps_sharpe" in c
                else np.nan,
                "positive_fraction": c[f"net_{bps}bps_cumulative_return"].gt(0).mean(),
            }
        )
    details["cost"] = costs
    for threshold in [0.90, 0.95, 0.98]:
        el = eligibility.copy()
        el["eligible_basic"] = (
            el.sina_available
            & el.full_formation_history
            & (el.listing_date <= el.formation_start)
            & (el.coverage_ratio >= threshold)
        )
        si = run_stage_i(features, el).candidates
        res = downstream(features, el, si)
        rows.append(
            summarize_pipeline(
                "F_coverage",
                f"coverage={threshold:.2f}",
                res,
                len(si),
                int(si.selected_stationary_baseline.sum()),
                int(el.eligible_basic.sum()),
            )
        )
    tables = {
        "pipeline": pd.DataFrame(rows),
        "fdr_audit": pd.concat(audits, ignore_index=True),
        "rolling": pd.DataFrame(details["rolling"]),
        "entry_exit": pd.DataFrame(details["entry_exit"]),
        "cost": pd.DataFrame(details["cost"]),
    }
    out = root / "outputs/tables/core/robustness"
    out.mkdir(parents=True, exist_ok=True)
    mapping = {
        "pipeline": "robustness_all_pipeline.csv",
        "fdr_audit": "robustness_cointegration_fdr.csv",
        "rolling": "robustness_rolling_window.csv",
        "entry_exit": "robustness_entry_exit_surface.csv",
        "cost": "robustness_transaction_cost.csv",
    }
    for key, name in mapping.items():
        tables[key].to_csv(out / name, index=False)
    for family, name in [
        ("A_top_k", "robustness_top_k.csv"),
        ("B_alpha", "robustness_cointegration_alpha.csv"),
        ("F_coverage", "robustness_coverage.csv"),
    ]:
        tables["pipeline"][tables["pipeline"].family.eq(family)].to_csv(
            out / name, index=False
        )
    proc = root / "data/processed/core/robustness"
    proc.mkdir(parents=True, exist_ok=True)
    tables["pipeline"].to_parquet(proc / "robustness_summary.parquet", index=False)
    return tables


if __name__ == "__main__":
    run_repository()
