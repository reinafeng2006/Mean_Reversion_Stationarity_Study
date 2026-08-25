"""Stage VI-B causal online monitoring of frozen Stage I relationships."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

EPS = 1e-12
WINDOW = 60
KEYS = ["trading_window", "ticker_y", "ticker_x"]
CHANNELS = ["D_mu_t", "D_phi_t", "beta_deviation_se_t"]


def normalized_positions(n: int) -> np.ndarray:
    if n <= 0:
        return np.array([], dtype=float)
    if n == 1:
        return np.array([0.0])
    return np.arange(n, dtype=float) / (n - 1)


def temporal_assignments(n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    k = np.arange(n)
    u = normalized_positions(n)
    bins = np.minimum(10, np.floor(10 * u).astype(int) + 1)
    halves = np.minimum(2, np.floor(2 * k / n).astype(int) + 1)
    quarters = np.minimum(4, np.floor(4 * k / n).astype(int) + 1)
    return bins, halves, quarters


def trend_slope(values: pd.Series) -> float:
    y = values.dropna().to_numpy(float)
    if len(y) < 2:
        return np.nan
    u = normalized_positions(len(y))
    return float(
        np.linalg.lstsq(np.column_stack([np.ones(len(y)), u]), y, rcond=None)[0][1]
    )


def rolling_ar(spread: np.ndarray) -> tuple[float, bool, str | None]:
    if len(spread) != WINDOW or not np.isfinite(spread).all():
        return np.nan, True, "non_finite_or_wrong_window"
    lag, lead = spread[:-1], spread[1:]
    design = np.column_stack([np.ones(WINDOW - 1), lag])
    if np.var(lag) <= EPS or np.linalg.matrix_rank(design) < 2:
        return np.nan, True, "rank_or_variance"
    phi = float(np.linalg.lstsq(design, lead, rcond=None)[0][1])
    return (phi, False, None) if np.isfinite(phi) else (np.nan, True, "non_finite_fit")


def rolling_ols(y: np.ndarray, x: np.ndarray) -> tuple[float, float, bool, str | None]:
    if len(y) != WINDOW or not np.isfinite(y).all() or not np.isfinite(x).all():
        return np.nan, np.nan, True, "non_finite_or_wrong_window"
    design = np.column_stack([np.ones(WINDOW), x])
    if np.var(x) <= EPS or np.linalg.matrix_rank(design) < 2:
        return np.nan, np.nan, True, "rank_or_variance"
    coef = np.linalg.lstsq(design, y, rcond=None)[0]
    if not np.isfinite(coef).all():
        return np.nan, np.nan, True, "non_finite_fit"
    return float(coef[0]), float(coef[1]), False, None


def build_causal_paths(stage_iv: pd.DataFrame, formation: pd.DataFrame) -> pd.DataFrame:
    """Build label-free paths; `formation` must contain formation-only diagnostics."""
    needed = KEYS + ["phi_IS", "beta_SE_IS"]
    source = stage_iv.drop(columns=["stationary_oos_baseline"], errors="ignore").merge(
        formation[needed], on=KEYS, validate="many_to_one"
    )
    rows: list[dict[str, object]] = []
    for key, group in source.groupby(KEYS, sort=True):
        group = group.sort_values("date").reset_index(drop=True)
        if not np.allclose(
            group["spread"],
            group["log_price_y"]
            - group["alpha_IS"]
            - group["beta_IS"] * group["log_price_x"],
            rtol=1e-10,
            atol=1e-12,
        ):
            raise ValueError(f"Frozen spread mismatch for {key}")
        for i in range(WINDOW, len(group)):
            current = group.iloc[i]
            prior = group.iloc[i - WINDOW : i]
            spread = prior["spread"].to_numpy(float)
            mu_roll = float(np.mean(spread)) if np.isfinite(spread).all() else np.nan
            invalid_sigma = not np.isfinite(current.sigma_IS) or current.sigma_IS <= EPS
            d_mu = (
                abs(mu_roll - current.mu_IS) / current.sigma_IS
                if not invalid_sigma and np.isfinite(mu_roll)
                else np.nan
            )
            phi, invalid_ar, ar_failure = rolling_ar(spread)
            d_phi = (
                phi - current.phi_IS
                if not invalid_ar and np.isfinite(current.phi_IS)
                else np.nan
            )
            alpha_roll, beta_roll, invalid_ols, ols_failure = rolling_ols(
                prior["log_price_y"].to_numpy(float),
                prior["log_price_x"].to_numpy(float),
            )
            invalid_beta_se = (
                not np.isfinite(current.beta_SE_IS) or current.beta_SE_IS <= EPS
            )
            beta_dev = abs(beta_roll - current.beta_IS) if not invalid_ols else np.nan
            beta_dev_se = (
                beta_dev / current.beta_SE_IS
                if not invalid_ols and not invalid_beta_se
                else np.nan
            )
            half_valid = not invalid_ar and 0 < phi < 1
            rows.append(
                {
                    "trading_window": key[0],
                    "ticker_y": key[1],
                    "ticker_x": key[2],
                    "date": current.date,
                    "complete_oos_year": current.complete_oos_year,
                    "pseudo_live_ytd": current.pseudo_live_ytd,
                    "alpha_IS": current.alpha_IS,
                    "beta_IS": current.beta_IS,
                    "mu_IS": current.mu_IS,
                    "sigma_IS": current.sigma_IS,
                    "beta_SE_IS": current.beta_SE_IS,
                    "S_t": current.spread,
                    "mu_roll_t": mu_roll,
                    "D_mu_t": d_mu,
                    "phi_IS": current.phi_IS,
                    "phi_roll_t": phi,
                    "D_phi_t": d_phi,
                    "abs_phi_change_t": abs(d_phi) if np.isfinite(d_phi) else np.nan,
                    "unit_root_or_explosive_t": bool(abs(phi) >= 1)
                    if np.isfinite(phi)
                    else pd.NA,
                    "half_life_roll_t": -np.log(2) / np.log(phi)
                    if half_valid
                    else np.nan,
                    "alpha_roll_t": alpha_roll,
                    "beta_roll_t": beta_roll,
                    "beta_deviation_t": beta_dev,
                    "beta_deviation_se_t": beta_dev_se,
                    "invalid_sigma_IS": invalid_sigma,
                    "invalid_beta_se": invalid_beta_se,
                    "invalid_rolling_ar": invalid_ar,
                    "rolling_ar_failure": ar_failure,
                    "invalid_rolling_ols": invalid_ols,
                    "rolling_ols_failure": ols_failure,
                    "invalid_half_life": not half_valid,
                    "source_observation_count": len(prior),
                    "min_source_date_used": prior.date.min(),
                    "max_source_date_used": prior.date.max(),
                    "causal_audit_pass": bool(
                        len(prior) == WINDOW and prior.date.max() < current.date
                    ),
                    "evaluation_outcome_attached_during_construction": False,
                }
            )
    panel = pd.DataFrame(rows).sort_values(KEYS + ["date"]).reset_index(drop=True)
    for idx in panel.groupby(KEYS).groups.values():
        loc = list(idx)
        bins, halves, quarters = temporal_assignments(len(loc))
        panel.loc[loc, "progress_bin"] = bins
        panel.loc[loc, "half"] = halves
        panel.loc[loc, "quarter"] = quarters
    return panel


def summarize_paths(
    panel: pd.DataFrame, outcomes: pd.DataFrame
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    complete = panel[panel["complete_oos_year"]].copy()
    pooled = {c: complete[c].median() for c in CHANNELS}
    rows = []
    for key, g in panel.groupby(KEYS, sort=True):
        row = dict(zip(KEYS, key, strict=True))
        row.update(
            complete_oos_year=bool(g.complete_oos_year.iloc[0]),
            pseudo_live_ytd=bool(g.pseudo_live_ytd.iloc[0]),
        )
        for c in CHANNELS:
            v = g[c].dropna()
            prefix = c.removesuffix("_t")
            row.update(
                {
                    f"{prefix}_valid_n": len(v),
                    f"{prefix}_median": v.median(),
                    f"{prefix}_p75": v.quantile(0.75),
                    f"{prefix}_p90": v.quantile(0.9),
                    f"{prefix}_max": v.max(),
                    f"{prefix}_trend_slope": trend_slope(v),
                    f"{prefix}_fraction_above_pooled_median": (v > pooled[c]).mean()
                    if len(v)
                    else np.nan,
                }
            )
        rows.append(row)
    summary = pd.DataFrame(rows).merge(outcomes, on=KEYS, validate="one_to_one")
    csum = summary[summary.complete_oos_year]
    survival = []
    for c in CHANNELS:
        p = c.removesuffix("_t") + "_median"
        for survived, g in csum.groupby("survive_OOS"):
            v = g[p].dropna()
            survival.append(
                {
                    "channel": c,
                    "survive_OOS": survived,
                    "count": len(v),
                    "mean": v.mean(),
                    "p25": v.quantile(0.25),
                    "median": v.median(),
                    "p75": v.quantile(0.75),
                    "p90": v.quantile(0.9),
                }
            )
    temporal = []
    for partition in ["quarter", "half"]:
        pg = (
            complete.groupby(KEYS + [partition], sort=True)[CHANNELS]
            .median()
            .reset_index()
            .merge(outcomes[KEYS + ["survive_OOS"]], on=KEYS, validate="many_to_one")
        )
        for period, g in pg.groupby(partition):
            for c in CHANNELS:
                survivor = g.loc[g.survive_OOS, c].dropna()
                non = g.loc[~g.survive_OOS, c].dropna()
                diff = survivor.median() - non.median()
                temporal.append(
                    {
                        "partition": partition,
                        "period": int(period),
                        "channel": c,
                        "survivor_pair_windows": len(survivor),
                        "non_survivor_pair_windows": len(non),
                        "survivor_p25": survivor.quantile(0.25),
                        "survivor_median": survivor.median(),
                        "survivor_p75": survivor.quantile(0.75),
                        "non_survivor_p25": non.quantile(0.25),
                        "non_survivor_median": non.median(),
                        "non_survivor_p75": non.quantile(0.75),
                        "median_difference": diff,
                        "direction": "positive"
                        if diff > 0
                        else "negative"
                        if diff < 0
                        else "zero",
                    }
                )
    trajectory = []
    tg = (
        complete.groupby(KEYS + ["progress_bin"], sort=True)[CHANNELS]
        .median()
        .reset_index()
        .merge(outcomes[KEYS + ["survive_OOS"]], on=KEYS, validate="many_to_one")
    )
    for b, g in tg.groupby("progress_bin"):
        for c in CHANNELS:
            survivor = g.loc[g.survive_OOS, c].dropna()
            non = g.loc[~g.survive_OOS, c].dropna()
            trajectory.append(
                {
                    "progress_bin": int(b),
                    "channel": c,
                    "survivor_pair_windows": len(survivor),
                    "non_survivor_pair_windows": len(non),
                    "survivor_p25": survivor.quantile(0.25),
                    "survivor_median": survivor.median(),
                    "survivor_p75": survivor.quantile(0.75),
                    "non_survivor_p25": non.quantile(0.25),
                    "non_survivor_median": non.median(),
                    "non_survivor_p75": non.quantile(0.75),
                    "median_difference": survivor.median() - non.median(),
                }
            )
    year = []
    for yr, g in csum.groupby("trading_window"):
        for c in CHANNELS:
            column = c.removesuffix("_t") + "_median"
            survivor = g.loc[g.survive_OOS, column].dropna()
            non = g.loc[~g.survive_OOS, column].dropna()
            diff = survivor.median() - non.median()
            year.append(
                {
                    "year": yr,
                    "channel": c,
                    "survivor_count": len(survivor),
                    "non_survivor_count": len(non),
                    "survivor_median": survivor.median(),
                    "non_survivor_median": non.median(),
                    "median_difference": diff,
                    "direction": "positive"
                    if diff > 0
                    else "negative"
                    if diff < 0
                    else "zero",
                }
            )
    channel = []
    medcols = [c.removesuffix("_t") + "_median" for c in CHANNELS]
    for i, a in enumerate(medcols):
        for b in medcols[i + 1 :]:
            v = csum[[a, b]].dropna()
            channel.append(
                {
                    "channel_1": a,
                    "channel_2": b,
                    "pearson": v[a].corr(v[b]),
                    "spearman": v[a].corr(v[b], method="spearman"),
                    "valid_n": len(v),
                }
            )
    outcome = []
    ocols = [
        "oos_adf_pvalue",
        "oos_adf_stat",
        "phi_OOS",
        "abs_beta_drift",
        "gross_cumulative_return",
        "gross_sharpe",
    ]
    for a in medcols:
        for b in ocols:
            v = csum[[a, b]].dropna()
            outcome.append(
                {
                    "channel_summary": a,
                    "outcome": b,
                    "pearson": v[a].corr(v[b]),
                    "spearman": v[a].corr(v[b], method="spearman"),
                    "valid_n": len(v),
                }
            )
    return summary, {
        "survival": pd.DataFrame(survival),
        "temporal": pd.DataFrame(temporal),
        "trajectory": pd.DataFrame(trajectory),
        "year": pd.DataFrame(year),
        "channel": pd.DataFrame(channel),
        "outcome": pd.DataFrame(outcome),
    }


def make_figures(tables: dict[str, pd.DataFrame], output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    traj = tables["trajectory"]
    for c in CHANNELS:
        p = traj[traj.channel == c].set_index("progress_bin")[
            ["non_survivor_median", "survivor_median"]
        ]
        ax = p.plot(marker="o", title=f"Causal trajectory: {c}")
        ax.set_xlabel("Normalized OOS progress bin")
        ax.set_ylabel(c)
        plt.tight_layout()
        plt.savefig(output / f"online_breakdown_trajectory_{c}.png", dpi=180)
        plt.close()
    temp = tables["temporal"]
    q = temp[(temp.partition == "quarter") & temp.period.isin([1, 2])]
    p = q.set_index(["channel", "period"])[["non_survivor_median", "survivor_median"]]
    ax = p.plot.bar(figsize=(10, 6), title="Early-period diagnostic medians")
    plt.tight_layout()
    plt.savefig(output / "online_breakdown_early_period.png", dpi=180)
    plt.close()
    diff = tables["year"].pivot(
        index="year", columns="channel", values="median_difference"
    )
    ax = diff.plot.bar(
        figsize=(11, 6), title="Annual survivor minus non-survivor median"
    )
    ax.axhline(0, color="black", lw=0.8)
    plt.tight_layout()
    plt.savefig(output / "online_breakdown_year_direction.png", dpi=180)
    plt.close()


def run_repository(
    root: Path = Path("."),
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, pd.DataFrame]]:
    stage_iv = pd.read_parquet(
        root / "data/intermediate/core/rolling_zscore_baseline.parquet"
    )
    stage_iii = pd.read_parquet(
        root / "data/intermediate/core/instability_decomposition.parquet"
    )
    vi_a = pd.read_parquet(
        root / "data/processed/core/exante_persistence_analysis.parquet"
    )
    formation = stage_iii[KEYS + ["phi_IS"]].merge(
        vi_a[KEYS + ["beta_IS_standard_error"]].rename(
            columns={"beta_IS_standard_error": "beta_SE_IS"}
        ),
        on=KEYS,
        validate="one_to_one",
    )
    paths = build_causal_paths(stage_iv, formation)
    if not paths.causal_audit_pass.all():
        raise ValueError("Causality audit failed")
    stage_ii = pd.read_parquet(
        root / "data/intermediate/core/oos_stationarity_persistence.parquet"
    )
    baseline = pd.read_csv(
        root / "outputs/tables/core/baseline_pair_window_summary.csv"
    )
    outcomes = (
        stage_ii[
            KEYS
            + [
                "stationary_oos_baseline",
                "oos_adf_pvalue",
                "oos_adf_stat",
                "oos_ar_phi",
            ]
        ]
        .rename(
            columns={"stationary_oos_baseline": "survive_OOS", "oos_ar_phi": "phi_OOS"}
        )
        .merge(stage_iii[KEYS + ["abs_beta_drift"]], on=KEYS, validate="one_to_one")
        .merge(
            baseline[KEYS + ["gross_cumulative_return", "gross_sharpe"]],
            on=KEYS,
            validate="one_to_one",
        )
    )
    summary, tables = summarize_paths(paths, outcomes)
    p1 = root / "data/intermediate/core/online_breakdown_diagnostics.parquet"
    p1.parent.mkdir(parents=True, exist_ok=True)
    paths.to_parquet(p1, index=False)
    p2 = root / "data/processed/core/online_breakdown_pair_window_summary.parquet"
    p2.parent.mkdir(parents=True, exist_ok=True)
    summary.to_parquet(p2, index=False)
    out = root / "outputs/tables/core"
    out.mkdir(parents=True, exist_ok=True)
    for key, name in {
        "survival": "online_breakdown_survival_summary.csv",
        "temporal": "online_breakdown_temporal_summary.csv",
        "trajectory": "online_breakdown_trajectory_summary.csv",
        "year": "online_breakdown_year_summary.csv",
        "channel": "online_breakdown_channel_correlations.csv",
        "outcome": "online_breakdown_outcome_correlations.csv",
    }.items():
        tables[key].to_csv(out / name, index=False)
    make_figures(tables, root / "outputs/figures/core")
    return paths, summary, tables


if __name__ == "__main__":
    run_repository()
