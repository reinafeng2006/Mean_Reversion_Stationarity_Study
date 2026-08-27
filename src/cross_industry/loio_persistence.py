"""Frozen Stage VIII-C single-predictor LOIO persistence experiment."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cross_industry.access_control import load_frozen_assignment, select_scope

PATH = ["c1_name", "c2_name", "c3_name"]
X_COLUMN = "median_phi_is"
Y_COLUMN = "median_phi_oos"


def _finite(values: pd.Series) -> pd.Series:
    return pd.to_numeric(values, errors="coerce").replace([np.inf, -np.inf], np.nan)


def fit_intercept_ols(x: pd.Series, y: pd.Series) -> tuple[float, float]:
    """Fit the frozen untransformed intercept OLS."""

    design = np.column_stack([np.ones(len(x)), x.to_numpy(dtype=float)])
    if len(x) < 2 or np.linalg.matrix_rank(design) < 2:
        raise ValueError("Training fold does not identify intercept OLS")
    coefficients, *_ = np.linalg.lstsq(design, y.to_numpy(dtype=float), rcond=None)
    return float(coefficients[0]), float(coefficients[1])


def run_loio(annual: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Run strict leave-one-industry-out prediction on valid industry-years."""

    required = {*PATH, "trading_window", X_COLUMN, Y_COLUMN}
    missing = required - set(annual.columns)
    if missing:
        raise ValueError(f"Stage VIII-C input missing columns: {sorted(missing)}")
    data = annual[[*PATH, "trading_window", X_COLUMN, Y_COLUMN]].copy()
    data[X_COLUMN] = _finite(data[X_COLUMN])
    data[Y_COLUMN] = _finite(data[Y_COLUMN])
    data = data.dropna(subset=[X_COLUMN, Y_COLUMN]).reset_index(drop=True)
    industries = data[PATH].drop_duplicates().sort_values(PATH).reset_index(drop=True)
    if len(industries) != 18:
        raise ValueError("Stage VIII-C requires exactly 18 development industries")

    prediction_frames: list[pd.DataFrame] = []
    coefficient_records: list[dict[str, object]] = []
    for fold_number, held_out in industries.iterrows():
        test_mask = pd.Series(True, index=data.index)
        for column in PATH:
            test_mask &= data[column].eq(held_out[column])
        train = data.loc[~test_mask]
        test = data.loc[test_mask].copy()
        if test.empty:
            raise ValueError("LOIO fold has no valid test industry-years")
        alpha, beta = fit_intercept_ols(train[X_COLUMN], train[Y_COLUMN])
        baseline = float(train[Y_COLUMN].mean())
        fold_id = f"LOIO-{fold_number + 1:02d}"
        test["fold_id"] = fold_id
        test["predicted_phi_oos"] = alpha + beta * test[X_COLUMN]
        test["baseline_prediction"] = baseline
        test["identity_prediction"] = test[X_COLUMN]
        test["model_error"] = test[Y_COLUMN] - test["predicted_phi_oos"]
        test["baseline_error"] = test[Y_COLUMN] - test["baseline_prediction"]
        test["identity_error"] = test[Y_COLUMN] - test["identity_prediction"]
        test["absolute_model_error"] = test["model_error"].abs()
        test["absolute_baseline_error"] = test["baseline_error"].abs()
        test["absolute_identity_error"] = test["identity_error"].abs()
        test["training_industries"] = 17
        test["training_industry_years"] = len(train)
        prediction_frames.append(test)
        coefficient_records.append(
            {
                "fold_id": fold_id,
                **held_out.to_dict(),
                "test_valid_years": len(test),
                "training_industries": 17,
                "training_industry_years": len(train),
                "alpha": alpha,
                "beta": beta,
                "training_mean_phi_oos_baseline": baseline,
            }
        )

    predictions = pd.concat(prediction_frames, ignore_index=True).sort_values(
        [*PATH, "trading_window"]
    )
    coefficients = pd.DataFrame(coefficient_records).sort_values("fold_id")
    industry_records = []
    for key, group in predictions.groupby(PATH, sort=True):
        mae_model = float(group["absolute_model_error"].mean())
        mae_baseline = float(group["absolute_baseline_error"].mean())
        mae_identity = float(group["absolute_identity_error"].mean())
        industry_records.append(
            {
                **dict(zip(PATH, key, strict=True)),
                "fold_id": group["fold_id"].iloc[0],
                "valid_year_count": len(group),
                "mae_model": mae_model,
                "mae_baseline": mae_baseline,
                "delta_mae": mae_baseline - mae_model,
                "mae_identity_supplementary": mae_identity,
                "rmse_model": float(np.sqrt(np.mean(np.square(group["model_error"])))),
                "rmse_baseline": float(
                    np.sqrt(np.mean(np.square(group["baseline_error"])))
                ),
                "rmse_identity_supplementary": float(
                    np.sqrt(np.mean(np.square(group["identity_error"])))
                ),
            }
        )
    industry = pd.DataFrame(industry_records).sort_values(PATH).reset_index(drop=True)
    return (
        predictions.reset_index(drop=True),
        industry,
        coefficients.reset_index(drop=True),
    )


def validation_summary(
    predictions: pd.DataFrame,
    industry: pd.DataFrame,
    coefficients: pd.DataFrame,
) -> dict[str, object]:
    """Apply the frozen acceptance rule and secondary diagnostics."""

    delta = _finite(industry["delta_mae"])
    positive = int(delta.gt(0).sum())
    negative = int(delta.lt(0).sum())
    zero = int(delta.eq(0).sum())
    median_delta = float(delta.median())
    passes = median_delta > 0 and positive > negative
    predicted = _finite(predictions["predicted_phi_oos"])
    observed = _finite(predictions[Y_COLUMN])
    return {
        "classification": (
            "GENERALIZABLE PREDICTIVE INFORMATION"
            if passes
            else "NO GENERALIZABLE PREDICTIVE INFORMATION UNDER FROZEN RULE"
        ),
        "acceptance_rule_passed": passes,
        "industry_count": len(industry),
        "industry_year_count": len(predictions),
        "median_delta_mae": median_delta,
        "mean_delta_mae": float(delta.mean()),
        "positive_delta_industries": positive,
        "negative_delta_industries": negative,
        "zero_delta_industries": zero,
        "oof_spearman": float(predicted.corr(observed, method="spearman")),
        "oof_pearson": float(predicted.corr(observed, method="pearson")),
        "oof_rmse_model": float(
            np.sqrt(np.mean(np.square(predictions["model_error"])))
        ),
        "oof_rmse_baseline": float(
            np.sqrt(np.mean(np.square(predictions["baseline_error"])))
        ),
        "oof_rmse_identity_supplementary": float(
            np.sqrt(np.mean(np.square(predictions["identity_error"])))
        ),
        "median_fold_beta": float(_finite(coefficients["beta"]).median()),
        "positive_fold_betas": int(_finite(coefficients["beta"]).gt(0).sum()),
        "negative_fold_betas": int(_finite(coefficients["beta"]).lt(0).sum()),
        "zero_fold_betas": int(_finite(coefficients["beta"]).eq(0).sum()),
        "supporting_positive_spearman": bool(
            predicted.corr(observed, method="spearman") > 0
        ),
        "held_out_industries_inspected": 0,
    }


def validate_scope(annual: pd.DataFrame, root: Path) -> dict[str, object]:
    """Fail closed unless input paths equal the frozen development assignment."""

    assignment, manifest = load_frozen_assignment(
        root / "outputs/diagnostics/cross_industry/frozen_industry_split.csv",
        root / "outputs/diagnostics/cross_industry/frozen_industry_split_manifest.json",
    )
    development = select_scope(
        assignment,
        "external_development",
        split_sha256=str(manifest["split_sha256"]),
    )
    expected = set(map(tuple, development[PATH].itertuples(index=False, name=None)))
    observed = set(
        map(tuple, annual[PATH].drop_duplicates().itertuples(index=False, name=None))
    )
    if observed != expected:
        raise ValueError("Stage VIII-C input does not equal frozen development scope")
    return {
        "development_industries_expected": len(expected),
        "development_industries_observed": len(observed),
        "held_out_industries_inspected": 0,
    }


def audit_loio(
    annual: pd.DataFrame,
    predictions: pd.DataFrame,
    industry: pd.DataFrame,
    coefficients: pd.DataFrame,
) -> dict[str, object]:
    """Reconcile fold separation, training-only estimates, and sample accounting."""

    valid = annual[[*PATH, "trading_window", X_COLUMN, Y_COLUMN]].copy()
    valid[X_COLUMN] = _finite(valid[X_COLUMN])
    valid[Y_COLUMN] = _finite(valid[Y_COLUMN])
    valid = valid.dropna(subset=[X_COLUMN, Y_COLUMN])
    if valid.duplicated([*PATH, "trading_window"]).any():
        raise ValueError("Stage VIII-C input contains duplicate industry-years")
    if predictions.duplicated([*PATH, "trading_window"]).any():
        raise ValueError("Stage VIII-C predictions contain duplicate industry-years")
    if len(predictions) != len(valid) or len(industry) != 18 or len(coefficients) != 18:
        raise ValueError("Stage VIII-C sample counts do not reconcile")

    baseline_matches = True
    coefficient_matches = True
    prediction_matches = True
    for _, coefficient in coefficients.iterrows():
        test_mask = pd.Series(True, index=valid.index)
        for column in PATH:
            test_mask &= valid[column].eq(coefficient[column])
        train = valid.loc[~test_mask]
        expected_alpha, expected_beta = fit_intercept_ols(
            train[X_COLUMN], train[Y_COLUMN]
        )
        baseline_matches &= bool(
            np.isclose(
                coefficient["training_mean_phi_oos_baseline"], train[Y_COLUMN].mean()
            )
        )
        coefficient_matches &= bool(
            np.isclose(coefficient["alpha"], expected_alpha)
            and np.isclose(coefficient["beta"], expected_beta)
        )
        fold = predictions[predictions["fold_id"].eq(coefficient["fold_id"])]
        expected_prediction = expected_alpha + expected_beta * fold[X_COLUMN]
        prediction_matches &= bool(
            np.allclose(fold["predicted_phi_oos"], expected_prediction)
            and np.allclose(fold["baseline_prediction"], train[Y_COLUMN].mean())
        )
    audit = {
        "development_industries": 18,
        "held_out_industries_inspected": 0,
        "loio_folds": predictions["fold_id"].nunique(),
        "valid_industry_years": len(predictions),
        "unique_industry_years": not predictions.duplicated(
            [*PATH, "trading_window"]
        ).any(),
        "one_test_industry_per_fold": bool(
            predictions.groupby("fold_id")
            .apply(
                lambda frame: len(frame[PATH].drop_duplicates()) == 1,
                include_groups=False,
            )
            .all()
        ),
        "training_only_baselines_reconcile": baseline_matches,
        "training_only_coefficients_reconcile": coefficient_matches,
        "predictions_reconcile": prediction_matches,
        "equal_industry_primary_rows": len(industry),
    }
    if not all(
        [
            audit["unique_industry_years"],
            audit["one_test_industry_per_fold"],
            baseline_matches,
            coefficient_matches,
            prediction_matches,
        ]
    ):
        raise ValueError("Stage VIII-C leakage or reconciliation audit failed")
    return audit


def _plot_predictions(predictions: pd.DataFrame, path: Path) -> None:
    fig, axis = plt.subplots(figsize=(7, 6))
    axis.scatter(predictions[Y_COLUMN], predictions["predicted_phi_oos"], alpha=0.65)
    limits = [
        min(predictions[Y_COLUMN].min(), predictions["predicted_phi_oos"].min()),
        max(predictions[Y_COLUMN].max(), predictions["predicted_phi_oos"].max()),
    ]
    axis.plot(limits, limits, linestyle="--", color="black", linewidth=0.8)
    axis.set_xlabel("Observed phi_OOS")
    axis.set_ylabel("LOIO predicted phi_OOS")
    axis.set_title("Stage VIII-C out-of-industry predictions")
    axis.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _plot_delta(industry: pd.DataFrame, path: Path) -> None:
    ordered = industry.sort_values(PATH).reset_index(drop=True)
    labels = [f"I{index:02d}" for index in range(1, len(ordered) + 1)]
    fig, axis = plt.subplots(figsize=(10, 5))
    colors = np.where(ordered["delta_mae"].gt(0), "#2a9d8f", "#e76f51")
    axis.bar(labels, ordered["delta_mae"], color=colors)
    axis.axhline(0, color="black", linewidth=0.8)
    axis.set_ylabel("Delta MAE = baseline - model")
    axis.set_title("Equal-weight industry LOIO improvement (IDs map to table)")
    axis.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _report(summary: dict[str, object]) -> str:
    return f"""# Stage VIII-C EQ2 LOIO Development Validation

## Boundary

- Development industries: {summary["industry_count"]}.
- Valid complete industry-years: {summary["industry_year_count"]}.
- Held-out industries inspected: {summary["held_out_industries_inspected"]}.
- Model: `phi_OOS = alpha + beta * phi_IS + epsilon`, intercept OLS.
- Validation: strict leave-one-industry-out; benchmark is the training-fold mean.

## Frozen primary result

- Classification: **{summary["classification"]}**.
- Median industry Delta MAE: {summary["median_delta_mae"]:.6f}.
- Mean industry Delta MAE: {summary["mean_delta_mae"]:.6f}.
- Positive / negative / zero industries: {summary["positive_delta_industries"]} / {summary["negative_delta_industries"]} / {summary["zero_delta_industries"]}.

The classification passes only when median Delta MAE is positive and positive
industries outnumber negative industries. No secondary diagnostic can override
this rule.

## Secondary diagnostics

- OOF Spearman prediction/actual: {summary["oof_spearman"]:.6f}.
- OOF Pearson prediction/actual: {summary["oof_pearson"]:.6f}.
- OOF RMSE model / baseline / identity: {summary["oof_rmse_model"]:.6f} / {summary["oof_rmse_baseline"]:.6f} / {summary["oof_rmse_identity_supplementary"]:.6f}.
- Median fold beta: {summary["median_fold_beta"]:.6f}.
- Positive / negative / zero fold betas: {summary["positive_fold_betas"]} / {summary["negative_fold_betas"]} / {summary["zero_fold_betas"]}.
- Supporting positive-Spearman check: {summary["supporting_positive_spearman"]}.

These diagnostics are descriptive and were not used for model selection.

## Interpretation boundary

This experiment tests one EQ2 persistence-speed relationship. It does not show
that OOS stationarity, economic performance, or trading improvement is
predictable. The seven held-out industries remain sealed. Any next action must
follow the frozen pass/fail boundary and cannot adapt this model to the observed
development result.
"""


def atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.parquet")
    frame.to_parquet(temporary, index=False)
    temporary.replace(path)


def run_repository(root: Path = Path(".")) -> dict[str, object]:
    """Execute and report the frozen development-only Stage VIII-C experiment."""

    annual = pd.read_parquet(
        root / "data/processed/cross_industry/stage_viii_b_industry_year.parquet"
    )
    scope_audit = validate_scope(annual, root)
    predictions, industry, coefficients = run_loio(annual)
    summary = validation_summary(predictions, industry, coefficients)
    summary["scope_audit"] = scope_audit
    audit = audit_loio(annual, predictions, industry, coefficients)

    processed = root / "data/processed/cross_industry"
    diagnostics = root / "outputs/diagnostics/cross_industry"
    tables = root / "outputs/tables/cross_industry/stage_viii_c"
    figures = root / "outputs/figures/cross_industry/stage_viii_c"
    for directory in [processed, diagnostics, tables, figures]:
        directory.mkdir(parents=True, exist_ok=True)
    atomic_parquet(predictions, processed / "stage_viii_c_loio_predictions.parquet")
    atomic_parquet(industry, processed / "stage_viii_c_industry_validation.parquet")
    atomic_parquet(coefficients, processed / "stage_viii_c_fold_coefficients.parquet")
    predictions.to_csv(diagnostics / "stage_viii_c_loio_predictions.csv", index=False)
    industry.to_csv(diagnostics / "stage_viii_c_industry_validation.csv", index=False)
    coefficients.to_csv(diagnostics / "stage_viii_c_fold_coefficients.csv", index=False)
    for frame, name in [
        (predictions, "industry_year_predictions.csv"),
        (industry, "industry_mae_comparison.csv"),
        (coefficients, "fold_coefficients.csv"),
    ]:
        frame.to_csv(tables / name, index=False)
    (diagnostics / "stage_viii_c_validation_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (diagnostics / "stage_viii_c_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (diagnostics / "stage_viii_c_report.md").write_text(
        _report(summary), encoding="utf-8"
    )
    _plot_predictions(predictions, figures / "observed_vs_loio_predicted_phi.png")
    _plot_delta(industry, figures / "industry_delta_mae.png")
    return summary


def main() -> None:
    print(json.dumps(run_repository(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
