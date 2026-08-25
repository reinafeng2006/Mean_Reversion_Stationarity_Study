"""Stage VI-A ex-ante relationship quality and OOS persistence diagnostics."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

from core.stationarity import align_log_prices

PAIR_KEYS = [
    "trading_window",
    "formation_start",
    "formation_end",
    "ticker_y",
    "ticker_x",
]
PREDICTORS = [
    "engle_granger_pvalue_IS",
    "engle_granger_stat_IS",
    "residual_adf_pvalue_IS",
    "residual_adf_stat_IS",
    "phi_IS",
    "half_life_IS",
    "abs_beta_IS",
    "beta_IS_standard_error",
    "beta_relative_se",
    "return_correlation_IS",
    "mutual_top_k",
    "formation_residual_std",
    "formation_ols_r_squared",
]
MULTIVARIATE = [
    "engle_granger_stat_IS",
    "phi_IS",
    "beta_relative_se",
    "return_correlation_IS",
    "mutual_top_k",
    "formation_residual_std",
    "formation_ols_r_squared",
]
CONTINUOUS = [p for p in PREDICTORS if p != "mutual_top_k"]


def _ols_diagnostics(
    aligned: pd.DataFrame, ticker_y: str, ticker_x: str
) -> dict[str, float]:
    y = aligned[ticker_y].to_numpy(float)
    x = aligned[ticker_x].to_numpy(float)
    design = np.column_stack([np.ones(len(x)), x])
    coef = np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - design @ coef
    sse = float(residual @ residual)
    variance = sse / (len(y) - 2)
    covariance = variance * np.linalg.inv(design.T @ design)
    sst = float(((y - y.mean()) ** 2).sum())
    return {
        "alpha_reconstructed": float(coef[0]),
        "beta_reconstructed": float(coef[1]),
        "residual_variance_reconstructed": variance,
        "beta_IS_standard_error": float(np.sqrt(covariance[1, 1])),
        "formation_residual_std": float(np.sqrt(variance)),
        "formation_ols_r_squared": 1.0 - sse / sst if sst > 0 else np.nan,
    }


def build_analysis(
    features: pd.DataFrame,
    stage_i: pd.DataFrame,
    stage_ii: pd.DataFrame,
    stage_iii: pd.DataFrame,
) -> pd.DataFrame:
    """Reconstruct exactly 13 formation-only predictors, then attach frozen outcomes."""
    selected = stage_i.loc[stage_i["selected_stationary_baseline"]].copy()
    if len(selected) != len(stage_ii):
        raise ValueError("Stage I-selected and Stage II row counts differ")
    features = features.copy()
    features["date"] = pd.to_datetime(features["date"])
    iii = stage_iii[PAIR_KEYS + ["phi_IS", "half_life_IS", "half_life_IS_valid"]]
    selected = selected.merge(iii, on=PAIR_KEYS, validate="one_to_one")
    rows = []
    for row in selected.itertuples(index=False):
        formation = features.loc[
            features["date"].between(row.formation_start, row.formation_end)
        ]
        aligned = align_log_prices(formation, row.ticker_y, row.ticker_x)
        diag = _ols_diagnostics(aligned, row.ticker_y, row.ticker_x)
        agree = all(
            np.isclose(
                diag[k],
                getattr(row, k.replace("_reconstructed", "")),
                rtol=1e-8,
                atol=1e-10,
            )
            for k in [
                "alpha_reconstructed",
                "beta_reconstructed",
                "residual_variance_reconstructed",
            ]
        )
        if not agree:
            raise ValueError(
                f"Stage I coefficient reconstruction failed: {row.trading_window} {row.ticker_y}-{row.ticker_x}"
            )
        beta = float(row.beta)
        rows.append(
            {
                **{k: getattr(row, k) for k in PAIR_KEYS},
                "engle_granger_pvalue_IS": row.engle_granger_pvalue,
                "engle_granger_stat_IS": row.engle_granger_stat,
                "residual_adf_pvalue_IS": row.adf_pvalue,
                "residual_adf_stat_IS": row.adf_stat,
                "phi_IS": row.phi_IS,
                "half_life_IS": row.half_life_IS,
                "abs_beta_IS": abs(beta),
                "beta_IS_standard_error": diag["beta_IS_standard_error"],
                "beta_relative_se": diag["beta_IS_standard_error"]
                / max(abs(beta), 1e-12),
                "return_correlation_IS": row.return_correlation,
                "mutual_top_k": bool(row.y_selected_x and row.x_selected_y),
                "formation_residual_std": diag["formation_residual_std"],
                "formation_ols_r_squared": diag["formation_ols_r_squared"],
                "alpha_IS": row.alpha,
                "beta_IS": beta,
                "n_price_overlap_IS": len(aligned),
                "coefficient_reconstruction_agrees": agree,
                "predictors_formation_only": True,
                "predictor_oos_information_used": False,
                "predictor_source": "Stage I artifact + Stage III formation dynamics + formation log-price OLS",
            }
        )
    predictors = pd.DataFrame(rows)
    outcome_cols = PAIR_KEYS + [
        "trading_start",
        "trading_end",
        "complete_oos_year",
        "pseudo_live_ytd",
        "stationary_oos_baseline",
        "oos_adf_pvalue",
        "oos_adf_stat",
        "oos_ar_phi",
    ]
    result = predictors.merge(
        stage_ii[outcome_cols], on=PAIR_KEYS, validate="one_to_one"
    )
    result = result.rename(
        columns={"stationary_oos_baseline": "survive_OOS", "oos_ar_phi": "phi_OOS"}
    )
    if (
        len(result) != 369
        or result["complete_oos_year"].sum() != 331
        or result["pseudo_live_ytd"].sum() != 38
    ):
        raise ValueError("Frozen Stage VI-A sample counts do not reconcile")
    return result.sort_values(["trading_window", "ticker_y", "ticker_x"]).reset_index(
        drop=True
    )


def standardized(series: pd.Series) -> pd.Series:
    return (series - series.mean()) / series.std(ddof=0)


def quartile_labels(frame: pd.DataFrame, predictor: str) -> pd.Series:
    valid = (
        frame[[predictor, "trading_window", "ticker_y", "ticker_x"]]
        .dropna()
        .sort_values(
            [predictor, "trading_window", "ticker_y", "ticker_x"], kind="mergesort"
        )
    )
    labels = pd.Series(pd.NA, index=frame.index, dtype="object")
    labels.loc[valid.index] = [
        f"Q{min(4, 1 + 4 * i // len(valid))}" for i in range(len(valid))
    ]
    return labels


def bh_adjust(pvalues: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    reject, qvalue, _, _ = multipletests(
        pvalues.to_numpy(), alpha=0.05, method="fdr_bh"
    )
    return reject, qvalue


def auc_score(y: pd.Series, score: pd.Series) -> float:
    mask = y.notna() & score.notna()
    yv, sv = y[mask].astype(int), score[mask]
    if yv.nunique() < 2:
        return np.nan
    ranks = stats.rankdata(sv)
    n1, n0 = int(yv.sum()), int((1 - yv).sum())
    return float((ranks[yv.to_numpy() == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def _logit(
    frame: pd.DataFrame, predictors: list[str]
) -> tuple[pd.DataFrame, pd.Series]:
    valid = (
        frame[["survive_OOS", *predictors]].replace([np.inf, -np.inf], np.nan).dropna()
    )
    x = valid[predictors].copy()
    for p in predictors:
        if p != "mutual_top_k":
            x[p] = standardized(x[p])
    x = sm.add_constant(x.astype(float))
    fit = sm.Logit(valid["survive_OOS"].astype(int), x).fit(disp=False, cov_type="HC1")
    ci = fit.conf_int()
    table = pd.DataFrame(
        {
            "predictor": fit.params.index,
            "coefficient": fit.params,
            "robust_se": fit.bse,
            "odds_ratio": np.exp(fit.params),
            "ci_lower": np.exp(ci[0]),
            "ci_upper": np.exp(ci[1]),
            "raw_pvalue": fit.pvalues,
            "valid_n": len(valid),
        }
    ).reset_index(drop=True)
    return table, pd.Series(fit.predict(x), index=valid.index)


def collinearity_audit(complete: pd.DataFrame) -> dict[str, object]:
    x = complete[MULTIVARIATE].replace([np.inf, -np.inf], np.nan).dropna().copy()
    for p in MULTIVARIATE:
        if p != "mutual_top_k":
            x[p] = standardized(x[p])
    design = np.column_stack([np.ones(len(x)), x.to_numpy(float)])
    corr = x.corr()
    upper = corr.abs().where(np.triu(np.ones(corr.shape), 1).astype(bool)).stack()
    maximum = float(upper.max())
    rank, condition = int(np.linalg.matrix_rank(design)), float(np.linalg.cond(design))
    return {
        "n": len(x),
        "max_abs_pairwise_correlation": maximum,
        "rank": rank,
        "condition_number": condition,
        "blocked": maximum > 0.95 or rank < 8 or condition > 1e12,
    }


def analyze(result: pd.DataFrame) -> dict[str, pd.DataFrame | dict[str, object]]:
    complete = result.loc[result["complete_oos_year"]].copy()
    summary = complete[PREDICTORS].describe().T.reset_index(names="predictor")
    comparison = (
        complete.groupby("survive_OOS")[PREDICTORS]
        .describe(percentiles=[0.25, 0.5, 0.75])
        .stack(0, future_stack=True)
        .reset_index()
    )
    comparison = comparison.rename(
        columns={
            "level_1": "predictor",
            "25%": "p25",
            "50%": "median",
            "75%": "p75",
            "std": "standard_deviation",
        }
    )
    uni, auc_rows = [], []
    for p in PREDICTORS:
        t, _score = _logit(complete, [p])
        row = t.loc[t["predictor"] == p].iloc[0].to_dict()
        valid = complete[[p, "survive_OOS"]].dropna()
        row["point_biserial_correlation"] = stats.pointbiserialr(
            valid["survive_OOS"].astype(int), valid[p].astype(float)
        ).statistic
        uni.append(row)
        auc_rows.append(
            {
                "model": "univariate",
                "predictor": p,
                "auc": auc_score(complete["survive_OOS"], complete[p]),
                "in_sample_descriptive": True,
            }
        )
    uni = pd.DataFrame(uni)
    uni["fdr_reject_5pct"], uni["bh_qvalue"] = bh_adjust(uni["raw_pvalue"])
    quartiles = []
    for p in PREDICTORS:
        groups = (
            complete[p].astype("Int64").astype(str)
            if p == "mutual_top_k"
            else quartile_labels(complete, p)
        )
        temp = complete.assign(group=groups)
        q = (
            temp.dropna(subset=["group"])
            .groupby("group")
            .agg(
                count=("survive_OOS", "size"),
                survival_rate=("survive_OOS", "mean"),
                median_oos_adf_pvalue=("oos_adf_pvalue", "median"),
                median_phi_OOS=("phi_OOS", "median"),
            )
            .reset_index()
        )
        q.insert(0, "predictor", p)
        quartiles.append(q)
    yearly = []
    for year, p, g in (
        (y, p, complete.loc[complete.trading_window.astype(str) == str(y)])
        for y in range(2018, 2026)
        for p in PREDICTORS
    ):
        s = g.loc[g.survive_OOS, p].dropna()
        n = g.loc[~g.survive_OOS, p].dropna()
        diff = s.median() - n.median()
        yearly.append(
            {
                "year": year,
                "predictor": p,
                "survivor_median": s.median(),
                "non_survivor_median": n.median(),
                "median_difference": diff,
                "direction": "positive"
                if diff > 0
                else "negative"
                if diff < 0
                else "zero",
                "survivor_n": len(s),
                "non_survivor_n": len(n),
            }
        )
    correlations = []
    for p in PREDICTORS:
        for outcome in ["oos_adf_pvalue", "oos_adf_stat", "phi_OOS"]:
            v = complete[[p, outcome]].dropna()
            correlations.append(
                {
                    "predictor": p,
                    "outcome": outcome,
                    "pearson": v[p].corr(v[outcome]),
                    "spearman": v[p].corr(v[outcome], method="spearman"),
                    "valid_n": len(v),
                }
            )
    audit = collinearity_audit(complete)
    multi = pd.DataFrame()
    pred = pd.Series(dtype=float)
    if not audit["blocked"]:
        multi, pred = _logit(complete, MULTIVARIATE)
        auc_rows.append(
            {
                "model": "multivariate",
                "predictor": "frozen_seven_variable_formula",
                "auc": auc_score(complete.loc[pred.index, "survive_OOS"], pred),
                "in_sample_descriptive": True,
            }
        )
    corr_matrix = complete[PREDICTORS].corr().stack().reset_index()
    corr_matrix.columns = ["predictor_1", "predictor_2", "pearson"]
    secondary = pd.DataFrame(correlations)
    return {
        "summary": summary,
        "comparison": comparison,
        "univariate": uni,
        "quartiles": pd.concat(quartiles, ignore_index=True),
        "yearly": pd.DataFrame(yearly),
        "correlations": pd.concat(
            [
                corr_matrix.assign(
                    outcome="predictor_cross_correlation",
                    spearman=np.nan,
                    valid_n=len(complete),
                ),
                secondary,
            ],
            ignore_index=True,
            sort=False,
        ),
        "multivariate": multi,
        "auc": pd.DataFrame(auc_rows),
        "audit": audit,
    }


def make_figures(tables: dict[str, object], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    q = tables["quartiles"]
    q = q[q["group"].isin(["Q1", "Q2", "Q3", "Q4"])]
    pivot = q.pivot(index="predictor", columns="group", values="survival_rate")
    ax = pivot.plot(kind="bar", figsize=(13, 6))
    ax.set_ylabel("Survival rate")
    ax.set_title("OOS survival by formation-predictor quartile")
    plt.tight_layout()
    plt.savefig(output_dir / "exante_survival_by_quartile.png", dpi=180)
    plt.close()
    u = tables["univariate"].sort_values("odds_ratio")
    ax = u.plot.barh(x="predictor", y="odds_ratio", legend=False, figsize=(10, 7))
    ax.axvline(1, color="black", lw=0.8)
    ax.set_title("Univariate odds ratios (per SD; mutual Top-K binary)")
    plt.tight_layout()
    plt.savefig(output_dir / "exante_odds_ratios.png", dpi=180)
    plt.close()


def run_repository_stage_vi_a(
    root: Path = Path("."),
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Execute the frozen repository Stage VI-A analysis deterministically."""
    read = pd.read_parquet
    result = build_analysis(
        read(root / "data/processed/panels/pharma_daily_features.parquet"),
        read(root / "data/intermediate/core/pair_stationarity_by_window.parquet"),
        read(root / "data/intermediate/core/oos_stationarity_persistence.parquet"),
        read(root / "data/intermediate/core/instability_decomposition.parquet"),
    )
    tables = analyze(result)
    output = root / "data/processed/core/exante_persistence_analysis.parquet"
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_parquet(output, index=False)
    table_dir = root / "outputs/tables/core"
    table_dir.mkdir(parents=True, exist_ok=True)
    mapping = {
        "summary": "exante_predictor_summary.csv",
        "comparison": "exante_survivor_comparison.csv",
        "univariate": "exante_univariate_logit.csv",
        "quartiles": "exante_predictor_quartiles.csv",
        "yearly": "exante_yearly_consistency.csv",
        "correlations": "exante_predictor_correlations.csv",
        "multivariate": "exante_multivariate_logit.csv",
        "auc": "exante_auc_summary.csv",
    }
    for key, name in mapping.items():
        tables[key].to_csv(table_dir / name, index=False)
    make_figures(tables, root / "outputs/figures/core")
    return result, tables


if __name__ == "__main__":
    run_repository_stage_vi_a()
