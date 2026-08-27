import numpy as np
import pandas as pd

from cross_industry.loio_persistence import (
    PATH,
    audit_loio,
    run_loio,
    validation_summary,
)


def _annual() -> pd.DataFrame:
    rows = []
    for industry in range(18):
        for year in range(2018, 2026):
            phi_is = 0.90 + industry * 0.002 + (year - 2018) * 0.0001
            rows.append(
                {
                    "c1_name": f"c1-{industry:02d}",
                    "c2_name": "c2",
                    "c3_name": "c3",
                    "trading_window": str(year),
                    "median_phi_is": phi_is,
                    "median_phi_oos": 0.05 + 0.95 * phi_is,
                }
            )
    return pd.DataFrame(rows)


def test_loio_holds_out_complete_industries_and_uses_training_mean() -> None:
    annual = _annual()
    predictions, industry, coefficients = run_loio(annual)
    assert len(predictions) == 144
    assert len(industry) == 18
    assert len(coefficients) == 18
    assert predictions.groupby(PATH)["fold_id"].nunique().eq(1).all()
    first = predictions[predictions["fold_id"].eq("LOIO-01")]
    train = annual[~annual["c1_name"].eq("c1-00")]
    assert np.isclose(
        first["baseline_prediction"].iloc[0], train["median_phi_oos"].mean()
    )
    assert first["training_industries"].eq(17).all()


def test_frozen_acceptance_rule_requires_both_conditions() -> None:
    predictions, industry, coefficients = run_loio(_annual())
    summary = validation_summary(predictions, industry, coefficients)
    assert summary["acceptance_rule_passed"] is True
    changed = industry.copy()
    changed["delta_mae"] = [-1.0] * 10 + [2.0] * 8
    failed = validation_summary(predictions, changed, coefficients)
    assert failed["acceptance_rule_passed"] is False


def test_predictions_use_only_frozen_single_predictor_columns() -> None:
    predictions, _, coefficients = run_loio(_annual())
    assert "predicted_phi_oos" in predictions
    assert {"alpha", "beta"}.issubset(coefficients)
    assert not any("half_life" in column for column in predictions)


def test_loio_audit_reconciles_training_only_estimates() -> None:
    annual = _annual()
    predictions, industry, coefficients = run_loio(annual)
    audit = audit_loio(annual, predictions, industry, coefficients)
    assert audit["loio_folds"] == 18
    assert audit["training_only_baselines_reconcile"] is True
    assert audit["training_only_coefficients_reconcile"] is True
    assert audit["held_out_industries_inspected"] == 0
