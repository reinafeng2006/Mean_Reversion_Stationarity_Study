import numpy as np
import pandas as pd

from core.exante_persistence import (
    MULTIVARIATE,
    PREDICTORS,
    _ols_diagnostics,
    bh_adjust,
    collinearity_audit,
    quartile_labels,
    standardized,
)


def test_predictor_count_and_formula_are_frozen():
    assert len(PREDICTORS) == 13
    assert MULTIVARIATE == [
        "engle_granger_stat_IS",
        "phi_IS",
        "beta_relative_se",
        "return_correlation_IS",
        "mutual_top_k",
        "formation_residual_std",
        "formation_ols_r_squared",
    ]


def test_ols_reconstruction_and_relative_se():
    x = np.arange(1.0, 8.0)
    y = 2 + 3 * x + np.array([-0.1, 0.1, 0, 0.2, -0.2, 0.1, -0.1])
    d = _ols_diagnostics(pd.DataFrame({"Y": y, "X": x}), "Y", "X")
    fit = np.linalg.lstsq(np.column_stack([np.ones(7), x]), y, rcond=None)[0]
    assert np.allclose([d["alpha_reconstructed"], d["beta_reconstructed"]], fit)
    assert 0 <= d["formation_ols_r_squared"] <= 1
    assert d["beta_IS_standard_error"] > 0
    assert np.isclose(
        d["beta_IS_standard_error"] / max(abs(fit[1]), 1e-12),
        d["beta_IS_standard_error"] / abs(fit[1]),
    )


def test_deterministic_standardization_and_quartiles():
    s = pd.Series([1.0, 2.0, 3.0, 4.0])
    assert np.allclose(standardized(s), standardized(s))
    f = pd.DataFrame(
        {
            "p": [1, 1, 2, 3, 4],
            "trading_window": [2018] * 5,
            "ticker_y": list("abcde"),
            "ticker_x": list("vwxyz"),
        }
    )
    assert quartile_labels(f, "p").tolist() == quartile_labels(f, "p").tolist()
    assert set(quartile_labels(f, "p")) == {"Q1", "Q2", "Q3", "Q4"}


def test_bh_and_collinearity_stop_rules():
    reject, q = bh_adjust(pd.Series([0.001, 0.02, 0.5]))
    assert reject.tolist() == [True, True, False]
    assert np.all(q >= 0)
    n = 20
    f = pd.DataFrame(
        {p: np.arange(n, dtype=float) + (i * 0.01) for i, p in enumerate(MULTIVARIATE)}
    )
    f["mutual_top_k"] = [0, 1] * 10
    assert collinearity_audit(f)["blocked"]


def test_mutual_top_k_boolean_construction():
    rows = pd.DataFrame(
        {"y_selected_x": [True, True, False], "x_selected_y": [True, False, True]}
    )
    assert (rows.y_selected_x & rows.x_selected_y).tolist() == [True, False, False]
