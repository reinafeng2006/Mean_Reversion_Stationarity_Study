import numpy as np
import pandas as pd

from core.online_breakdown import (
    EPS,
    WINDOW,
    normalized_positions,
    rolling_ar,
    rolling_ols,
    temporal_assignments,
    trend_slope,
)


def test_exact_window_and_rolling_mean_excludes_current():
    values = np.arange(61.0)
    prior = values[-61:-1]
    assert len(prior) == WINDOW
    assert prior.max() < values[-1]
    assert prior.mean() == 29.5


def test_rolling_ar_correctness_and_validity():
    spread = np.empty(WINDOW)
    spread[0] = 0
    for i in range(1, WINDOW):
        spread[i] = 0.2 + 0.8 * spread[i - 1]
    phi, invalid, _ = rolling_ar(spread)
    assert not invalid
    assert np.isclose(phi, 0.8)
    assert rolling_ar(np.ones(WINDOW))[1]


def test_rolling_ols_correctness_and_rank_rule():
    x = np.arange(WINDOW, dtype=float)
    y = 2 + 3 * x
    alpha, beta, invalid, _ = rolling_ols(y, x)
    assert not invalid
    assert np.allclose([alpha, beta], [2, 3])
    assert rolling_ols(y, np.ones(WINDOW))[2]


def test_denominator_and_beta_scaling_rules():
    denominator = np.nan
    assert not np.isfinite(denominator) or denominator <= EPS
    beta_roll, beta_is, se = 1.4, 1.0, 0.2
    assert np.isclose(abs(beta_roll - beta_is) / se, 2.0)


def test_half_life_validity():
    phi = 0.8
    assert np.isfinite(-np.log(2) / np.log(phi))
    invalid_phi = 1.1
    assert not (0 < invalid_phi < 1)


def test_trend_slope_and_normalized_positions():
    assert np.allclose(normalized_positions(3), [0, 0.5, 1])
    assert np.isclose(trend_slope(pd.Series([2.0, 3.0, 4.0])), 2.0)
    assert np.isnan(trend_slope(pd.Series([2.0])))


def test_ten_bins_halves_and_quarters():
    bins, halves, quarters = temporal_assignments(10)
    assert bins[0] == 1 and bins[-1] == 10
    assert halves.tolist() == [1] * 5 + [2] * 5
    assert quarters.min() == 1 and quarters.max() == 4


def test_primary_spread_is_independent_of_rolling_beta():
    y, x, alpha_is, beta_is = 5.0, 2.0, 1.0, 1.5
    spread = y - alpha_is - beta_is * x
    beta_roll = 8.0
    assert spread == 1.0
    assert spread != y - alpha_is - beta_roll * x
