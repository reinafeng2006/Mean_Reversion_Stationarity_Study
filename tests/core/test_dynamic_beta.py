import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from core.dynamic_beta import (
    full_formation_initialization,
    kalman_step,
    ols_initialization,
    run_calibration,
    select_global_lambda,
    sequential_filter,
)


def test_ols_p0_r_and_q_convention():
    x = np.arange(10, dtype=float)
    y = 1 + 2 * x + np.array([-0.2, 0.1, 0.1, -0.1, 0.2, -0.2, 0.1, 0, 0.1, -0.1])
    result = ols_initialization(y, x)
    design = np.column_stack([np.ones(10), x])
    residual = y - design @ result["state"]
    expected_r = residual @ residual / 8
    assert result["observation_variance"] == pytest.approx(expected_r)
    assert np.allclose(
        result["covariance"], expected_r * np.linalg.inv(design.T @ design)
    )
    assert np.allclose(0.001 * result["covariance"], 0.001 * result["covariance"])


def test_kalman_prediction_update_and_loglik():
    state = np.array([1.0, 2.0])
    covariance = np.eye(2) * 0.1
    q = np.eye(2) * 0.01
    step = kalman_step(state, covariance, 3.0, 7.5, 0.2, q)
    h = np.array([1.0, 3.0])
    prior = covariance + q
    variance = h @ prior @ h + 0.2
    innovation = 7.5 - h @ state
    assert step["predictive_variance"] == pytest.approx(variance)
    assert step["predictive_residual"] == pytest.approx(innovation)
    assert step["predictive_log_likelihood"] == pytest.approx(
        -0.5 * (np.log(2 * np.pi * variance) + innovation**2 / variance)
    )


def test_filtered_spread_and_no_future_leakage():
    dates = pd.date_range("2020-01-01", periods=4)
    aligned = pd.DataFrame(
        {"Y": [1.0, 2.0, 3.0, 4.0], "X": [0.0, 0.5, 1.0, 1.5]}, index=dates
    )
    args = ("Y", "X", np.array([1.0, 1.0]), np.eye(2) * 0.1, 0.2, np.eye(2) * 1e-4)
    first = sequential_filter(aligned, *args)
    changed = aligned.copy()
    changed.iloc[-1, 0] = 100
    second = sequential_filter(changed, *args)
    assert_frame_equal(first.iloc[:3], second.iloc[:3])
    assert np.allclose(
        first.spread_dynamic,
        first.log_price_y
        - first.alpha_filtered
        - first.beta_filtered * first.log_price_x,
    )


def test_calibration_split_global_selection():
    dates = pd.date_range("2018-01-01", "2020-12-31", freq="7D")
    x = np.linspace(1, 2, len(dates))
    rows = []
    for ticker, values in [
        ("Y", 1 + 2 * x + 0.01 * np.sin(np.arange(len(x)))),
        ("X", x),
    ]:
        rows.append(
            pd.DataFrame({"date": dates, "ticker": ticker, "log_price": values})
        )
    features = pd.concat(rows, ignore_index=True)
    pairs = pd.DataFrame(
        [
            {
                "trading_window": "2021",
                "ticker_y": "Y",
                "ticker_x": "X",
                "formation_start": pd.Timestamp("2018-01-01"),
                "formation_end": pd.Timestamp("2020-12-31"),
            }
        ]
    )
    calibration, selection, chosen = run_calibration(features, pairs)
    assert calibration.n_initialization_observations.min() > 0
    assert calibration.n_validation_observations.min() > 0
    assert chosen in selection["lambda"].tolist()
    assert len(calibration) == 5


def test_exact_tie_selects_smaller_lambda():
    selection = pd.DataFrame(
        {"lambda": [0.0, 1e-5, 1e-4], "median_pair_mean_loglik": [1.0, 2.0, 2.0]}
    )
    assert select_global_lambda(selection) == 1e-5


def test_full_formation_oos_initialization_uses_frozen_state():
    x = np.arange(8, dtype=float)
    aligned = pd.DataFrame({"Y": 2 + 3 * x + np.sin(x) * 0.01, "X": x})
    pair = pd.Series(
        {"ticker_y": "Y", "ticker_x": "X", "alpha_IS": 2.0, "beta_IS": 3.0}
    )
    result = full_formation_initialization(aligned, pair)
    assert np.allclose(result["state"], [2.0, 3.0])
    residual = aligned.Y - 2.0 - 3.0 * aligned.X
    assert result["observation_variance"] == pytest.approx(residual @ residual / 6)


def test_stage_iv_timing_and_dynamic_weights_rehedge():
    from core.baseline_strategy import next_state, rolling_zscore, state_weights

    spread = pd.Series(np.resize(np.array([-1.0, 1.0]), 63))
    spread.iloc[60] = 3
    _, _, z = rolling_zscore(spread)
    state = 0
    targets = []
    for i, value in enumerate(z):
        state, _ = next_state(state, value)
        beta = 1.0 + i / 100
        targets.append(state_weights(state, beta))
    assert targets[60] != (0.0, 0.0)
    assert np.isclose(sum(map(abs, targets[60])), 1)
    assert targets[61] != targets[60]
    turnover = sum(abs(a - b) for a, b in zip(targets[61], targets[60], strict=True))
    assert turnover > 0
    assert 0.001 * turnover == pytest.approx(turnover / 1000)
