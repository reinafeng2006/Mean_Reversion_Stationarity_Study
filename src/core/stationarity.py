"""Formation-only OLS spread and stationarity screening."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller, coint

from core.pair_selection import TOP_K, PairSelectionResult, select_candidate_pairs

DEFAULT_FEATURES = Path("data/processed/panels/pharma_daily_features.parquet")
DEFAULT_ELIGIBILITY = Path("data/intermediate/universe/eligibility_by_window.parquet")
DEFAULT_OUTPUT = Path("data/intermediate/core/pair_stationarity_by_window.parquet")
DEFAULT_REPORT = Path("outputs/diagnostics/pair_stationarity_report.md")
BASELINE_PVALUE = 0.05
UNUSUAL_ABS_BETA = 10.0


@dataclass(frozen=True)
class StageIResult:
    """Complete Stage I outputs and diagnostic inputs."""

    candidates: pd.DataFrame
    window_diagnostics: list[dict[str, object]]


def orient_tickers(ticker_a: str, ticker_b: str) -> tuple[str, str]:
    """Return lexicographically ordered (ticker_y, ticker_x)."""

    if ticker_a == ticker_b:
        raise ValueError("A pair requires two distinct tickers")
    ticker_y, ticker_x = sorted([ticker_a, ticker_b])
    return ticker_y, ticker_x


def align_log_prices(
    formation_features: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
) -> pd.DataFrame:
    """Align two log-price series on pairwise observed dates."""

    subset = formation_features.loc[
        formation_features["ticker"].isin([ticker_y, ticker_x]),
        ["date", "ticker", "log_price"],
    ]
    aligned = subset.pivot(index="date", columns="ticker", values="log_price")
    return aligned.reindex(columns=[ticker_y, ticker_x]).dropna().sort_index()


def fit_residual_spread(
    aligned_prices: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
) -> tuple[float, float, np.ndarray, float]:
    """Fit intercept OLS and return alpha, beta, residuals, and SSE/(n-2)."""

    if len(aligned_prices) < 3:
        raise ValueError("At least three overlapping prices are required")
    y = aligned_prices[ticker_y].to_numpy(dtype=float)
    x = aligned_prices[ticker_x].to_numpy(dtype=float)
    if not np.isfinite(y).all() or not np.isfinite(x).all():
        raise ValueError("Aligned log prices must be finite")
    design = np.column_stack([np.ones(len(x)), x])
    coefficients, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank < 2:
        raise ValueError("OLS design matrix is rank deficient")
    alpha, beta = coefficients
    residuals = y - design @ coefficients
    residual_variance = float(np.dot(residuals, residuals) / (len(y) - 2))
    return float(alpha), float(beta), residuals, residual_variance


def analyze_candidate_pair(
    formation_features: pd.DataFrame,
    ticker_y: str,
    ticker_x: str,
) -> dict[str, object]:
    """Run fixed-orientation OLS, Engle-Granger, and residual ADF diagnostics."""

    ticker_y, ticker_x = orient_tickers(ticker_y, ticker_x)
    aligned = align_log_prices(formation_features, ticker_y, ticker_x)
    result: dict[str, object] = {
        "alpha": np.nan,
        "beta": np.nan,
        "residual_variance": np.nan,
        "engle_granger_stat": np.nan,
        "engle_granger_pvalue": np.nan,
        "adf_stat": np.nan,
        "adf_pvalue": np.nan,
        "adf_lag": pd.NA,
        "n_price_overlap": len(aligned),
        "selected_stationary_baseline": False,
        "stationarity_status": "ok",
        "failure_type": None,
        "failure_message": None,
        "non_finite_statistics": False,
        "unusual_beta": False,
    }
    try:
        alpha, beta, residuals, residual_variance = fit_residual_spread(
            aligned, ticker_y, ticker_x
        )
        result.update(
            alpha=alpha,
            beta=beta,
            residual_variance=residual_variance,
            unusual_beta=abs(beta) > UNUSUAL_ABS_BETA,
        )
        y = aligned[ticker_y].to_numpy(dtype=float)
        x = aligned[ticker_x].to_numpy(dtype=float)
        eg_stat, eg_pvalue, _ = coint(y, x, trend="c", autolag="aic")
        adf_stat, adf_pvalue, adf_lag, *_ = adfuller(
            residuals, regression="c", autolag="AIC"
        )
        result.update(
            engle_granger_stat=float(eg_stat),
            engle_granger_pvalue=float(eg_pvalue),
            adf_stat=float(adf_stat),
            adf_pvalue=float(adf_pvalue),
            adf_lag=int(adf_lag),
            selected_stationary_baseline=bool(
                np.isfinite(eg_pvalue) and eg_pvalue < BASELINE_PVALUE
            ),
        )
        statistics = [
            alpha,
            beta,
            residual_variance,
            eg_stat,
            eg_pvalue,
            adf_stat,
            adf_pvalue,
        ]
        result["non_finite_statistics"] = not np.isfinite(statistics).all()
        if result["non_finite_statistics"]:
            result["stationarity_status"] = "non_finite_statistics"
    # This is an intentional per-pair diagnostic boundary: one numerical or
    # statsmodels failure must not discard other successfully screened pairs.
    except Exception as exc:  # noqa: BLE001
        result.update(
            stationarity_status="failed",
            failure_type=type(exc).__name__,
            failure_message=str(exc),
        )
    return result


def analyze_window_candidates(
    formation_features: pd.DataFrame,
    candidates: pd.DataFrame,
) -> pd.DataFrame:
    """Analyze every candidate without aborting the window on pair failures."""

    rows = []
    for candidate in candidates.itertuples(index=False):
        analysis = analyze_candidate_pair(
            formation_features, candidate.ticker_y, candidate.ticker_x
        )
        rows.append({**candidate._asdict(), **analysis})
    return pd.DataFrame(rows)


def _window_specifications(eligibility: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "window_label",
        "formation_start",
        "formation_end",
        "trading_start",
        "trading_end",
    ]
    specs = eligibility[columns].drop_duplicates()
    if specs["window_label"].duplicated().any():
        raise ValueError("Each window label must map to exactly one date specification")
    return specs


def run_stage_i(
    features: pd.DataFrame,
    eligibility: pd.DataFrame,
    top_k: int = TOP_K,
) -> StageIResult:
    """Run deterministic Stage I independently for every eligibility window."""

    features = features.copy()
    features["date"] = pd.to_datetime(features["date"], errors="raise")
    eligibility = eligibility.copy()
    for column in ["formation_start", "formation_end", "trading_start", "trading_end"]:
        eligibility[column] = pd.to_datetime(eligibility[column], errors="raise")

    outputs = []
    diagnostics: list[dict[str, object]] = []
    for spec in _window_specifications(eligibility).itertuples(index=False):
        window_rows = eligibility[eligibility["window_label"] == spec.window_label]
        tickers = sorted(window_rows.loc[window_rows["eligible_basic"], "ticker"])
        formation = features.loc[
            features["ticker"].isin(tickers)
            & features["date"].between(
                spec.formation_start, spec.formation_end, inclusive="both"
            )
        ].copy()
        selection: PairSelectionResult = select_candidate_pairs(
            features,
            tickers,
            spec.formation_start,
            spec.formation_end,
            top_k=top_k,
        )
        analyzed = analyze_window_candidates(formation, selection.candidates)
        analyzed.insert(0, "formation_end", spec.formation_end)
        analyzed.insert(0, "formation_start", spec.formation_start)
        analyzed.insert(0, "trading_window", str(spec.window_label))
        outputs.append(analyzed)
        diagnostics.append(
            {
                "trading_window": str(spec.window_label),
                "formation_start": spec.formation_start,
                "formation_end": spec.formation_end,
                "eligible_stock_count": len(tickers),
                "theoretical_all_pair_count": len(tickers) * (len(tickers) - 1) // 2,
                "directed_selection_count": len(selection.directed_selections),
                "all_pair_correlations": selection.all_pair_correlations,
            }
        )
    result = pd.concat(outputs, ignore_index=True)
    result["adf_lag"] = result["adf_lag"].astype("Int64")
    for column in ["y_neighbor_rank", "x_neighbor_rank"]:
        result[column] = result[column].astype("Int64")
    return StageIResult(result, diagnostics)


def _distribution(values: pd.Series) -> str:
    finite = values[np.isfinite(values)].dropna()
    if finite.empty:
        return "n/a"
    quantiles = finite.quantile([0, 0.25, 0.5, 0.75, 1])
    return "/".join(f"{value:.4g}" for value in quantiles)


def render_report(stage: StageIResult) -> str:
    """Render per-window counts, distributions, and explicit failure flags."""

    lines = [
        "# Pair Formation and Stationarity Screening Report",
        "",
        "## Scope",
        "",
        "Stage I uses window-specific eligible stocks and formation-period observations only. Pairwise returns and log prices are aligned on overlapping observed dates without filling. No OOS observation, correlation threshold, FDR filter, Z-score, or backtest enters this artifact.",
        "",
        "Neighbor ranking is deterministic: correlation descending, then neighbor ticker lexicographically ascending for exact ties. Candidate pairs are the undirected union of directed Top K=5 selections. Ticker orientation is mechanical: smaller ticker is Y.",
        "",
        "`residual_variance` is the OLS error variance `SSE / (n_price_overlap - 2)`. `unusual_beta` is a diagnostic-only flag for `abs(beta) > 10`; it does not alter selection. Primary selection is raw Engle-Granger p-value below 0.05.",
        "",
        "## Window summary",
        "",
        "Distribution cells show min / P25 / median / P75 / max over finite values.",
        "",
        "| Trading window | Eligible stocks | All pairs | Directed Top-K | Candidate pairs | Correlation distribution | EG p-value distribution | Selected p<0.05 | Selected % | ADF p-value distribution | Return overlap distribution | Price overlap distribution | Beta distribution |",
        "|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|---|",
    ]
    for diagnostic in stage.window_diagnostics:
        window = diagnostic["trading_window"]
        part = stage.candidates[stage.candidates["trading_window"] == window]
        selected = int(part["selected_stationary_baseline"].sum())
        percentage = selected / len(part) if len(part) else np.nan
        lines.append(
            f"| {window} | {diagnostic['eligible_stock_count']} | "
            f"{diagnostic['theoretical_all_pair_count']} | "
            f"{diagnostic['directed_selection_count']} | {len(part)} | "
            f"{_distribution(part['return_correlation'])} | "
            f"{_distribution(part['engle_granger_pvalue'])} | {selected} | "
            f"{percentage:.2%} | {_distribution(part['adf_pvalue'])} | "
            f"{_distribution(part['n_return_overlap'])} | "
            f"{_distribution(part['n_price_overlap'])} | "
            f"{_distribution(part['beta'])} |"
        )

    lines.extend(
        [
            "",
            "## Failure and quality flags",
            "",
            "| Trading window | Undefined/failed all-pair correlations | Insufficient return overlap | Candidate regression/test failures | Non-finite candidate statistics | Unusual beta flags |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    total_failures = 0
    for diagnostic in stage.window_diagnostics:
        window = diagnostic["trading_window"]
        correlations = diagnostic["all_pair_correlations"]
        part = stage.candidates[stage.candidates["trading_window"] == window]
        undefined = int((correlations["correlation_status"] != "ok").sum())
        insufficient = int(
            (correlations["correlation_status"] == "insufficient_overlap").sum()
        )
        failures = int((part["stationarity_status"] == "failed").sum())
        non_finite = int(part["non_finite_statistics"].sum())
        unusual = int(part["unusual_beta"].sum())
        total_failures += undefined + failures + non_finite
        lines.append(
            f"| {window} | {undefined} | {insufficient} | {failures} | "
            f"{non_finite} | {unusual} |"
        )
    lines.extend(
        [
            "",
            "Flags are retained for review and do not automatically modify the frozen methodology.",
            "",
            "## Aggregate status",
            "",
            f"- Candidate rows: {len(stage.candidates):,}.",
            f"- Raw-p baseline selections: {int(stage.candidates['selected_stationary_baseline'].sum()):,}.",
            f"- Combined undefined-correlation, test-failure, and non-finite flags: {total_failures:,}.",
            "- Full daily residual series are not stored in the candidate summary; they are reconstructible from formation inputs and stored parameters.",
            "- These are screening outputs, not final research conclusions.",
        ]
    )
    return "\n".join(lines) + "\n"


def build_and_save(
    features_path: Path = DEFAULT_FEATURES,
    eligibility_path: Path = DEFAULT_ELIGIBILITY,
    output_path: Path = DEFAULT_OUTPUT,
    report_path: Path = DEFAULT_REPORT,
) -> StageIResult:
    """Run Stage I and atomically save the candidate table and report."""

    stage = run_stage_i(
        pd.read_parquet(features_path), pd.read_parquet(eligibility_path)
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = output_path.with_suffix(".tmp.parquet")
    stage.candidates.to_parquet(temporary_output, index=False)
    temporary_output.replace(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_report = report_path.with_suffix(".tmp.md")
    temporary_report.write_text(render_report(stage), encoding="utf-8")
    temporary_report.replace(report_path)
    return stage


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--features", type=Path, default=DEFAULT_FEATURES)
    parser.add_argument("--eligibility", type=Path, default=DEFAULT_ELIGIBILITY)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    stage = build_and_save(args.features, args.eligibility, args.output, args.report)
    summary = stage.candidates.groupby("trading_window", sort=False).agg(
        candidates=("ticker_y", "size"),
        selected=("selected_stationary_baseline", "sum"),
        failures=(
            "stationarity_status",
            lambda values: int((values == "failed").sum()),
        ),
    )
    print(json.dumps(summary.to_dict(orient="index"), indent=2))


if __name__ == "__main__":
    main()
