from __future__ import annotations

import numpy as np
import pandas as pd

from core.oos_persistence import (
    analyze_oos_pair,
    calculate_half_life,
    construct_fixed_oos_spread,
    estimate_ar1,
    fit_oos_relationship,
    restrict_trading_window,
    run_stage_ii,
)


def test_oos_window_isolation_and_pairwise_alignment() -> None:
    features = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2025-12-31",
                    "2026-01-02",
                    "2026-01-03",
                    "2026-01-02",
                    "2026-01-04",
                    "2026-08-21",
                ]
            ),
            "ticker": ["A", "A", "A", "B", "B", "B"],
            "log_price": [100.0, 1.0, 2.0, 3.0, 4.0, -100.0],
        }
    )

    aligned = restrict_trading_window(
        features, "A", "B", pd.Timestamp("2026-01-01"), pd.Timestamp("2026-08-20")
    )

    assert aligned.index.tolist() == [pd.Timestamp("2026-01-02")]
    assert aligned.loc[pd.Timestamp("2026-01-02"), "A"] == 1.0
    assert aligned.loc[pd.Timestamp("2026-01-02"), "B"] == 3.0


def test_primary_spread_uses_fixed_is_coefficients() -> None:
    aligned = pd.DataFrame(
        {"A": [5.0, 7.0, 9.0], "B": [1.0, 2.0, 3.0]},
        index=pd.date_range("2024-01-01", periods=3),
    )

    spread = construct_fixed_oos_spread(aligned, "A", "B", alpha_is=1.0, beta_is=2.0)

    assert spread.tolist() == [2.0, 2.0, 2.0]


def test_oos_refit_does_not_leak_into_primary_spread() -> None:
    generator = np.random.default_rng(12)
    x = np.linspace(1.0, 5.0, 120)
    y = 5.0 + 2.0 * x + generator.normal(scale=0.1, size=len(x))
    aligned = pd.DataFrame({"A": y, "B": x})

    result = analyze_oos_pair(aligned, "A", "B", alpha_is=0.0, beta_is=0.0)

    assert result["oos_spread_mean"] > 5.0
    assert np.isclose(result["alpha_OOS"], 5.0, atol=0.1)
    assert np.isclose(result["beta_OOS"], 2.0, atol=0.1)
    assert np.isnan(result["relative_beta_change"])


def test_ar1_phi_and_half_life_logic() -> None:
    values = [2.0]
    for _ in range(100):
        values.append(1.0 + 0.8 * values[-1])
    spread = pd.Series(values)

    phi, intercept, residual_std = estimate_ar1(spread)
    half_life, valid = calculate_half_life(phi)

    assert np.isclose(phi, 0.8)
    assert np.isclose(intercept, 1.0)
    assert np.isclose(residual_std, 0.0, atol=1e-12)
    assert valid
    assert np.isclose(half_life, np.log(0.5) / np.log(0.8))
    assert calculate_half_life(1.0)[1] is False
    assert calculate_half_life(-1.2)[1] is False
    assert calculate_half_life(0.0)[1] is False


def test_diagnostic_oos_relationship_estimation() -> None:
    x = np.arange(1.0, 21.0)
    aligned = pd.DataFrame({"A": 1.25 + 0.75 * x, "B": x})

    alpha, beta = fit_oos_relationship(aligned, "A", "B")

    assert np.isclose(alpha, 1.25)
    assert np.isclose(beta, 0.75)


def test_adf_outputs_and_deterministic_repeated_execution() -> None:
    generator = np.random.default_rng(99)
    n = 300
    x = np.cumsum(generator.normal(size=n))
    spread = np.zeros(n)
    for index in range(1, n):
        spread[index] = 0.6 * spread[index - 1] + generator.normal(scale=0.2)
    aligned = pd.DataFrame({"A": 0.4 + 1.1 * x + spread, "B": x})

    first = analyze_oos_pair(aligned, "A", "B", alpha_is=0.4, beta_is=1.1)
    second = analyze_oos_pair(aligned, "A", "B", alpha_is=0.4, beta_is=1.1)

    assert first == second
    assert first["oos_adf_status"] == "ok"
    assert np.isfinite(first["oos_adf_stat"])
    assert 0 <= first["oos_adf_pvalue"] <= 1
    assert isinstance(first["oos_adf_lag"], int)
    assert first["stationary_oos_baseline"] == (first["oos_adf_pvalue"] < 0.05)


def test_run_stage_ii_classifies_2026_ytd_and_uses_only_selected_pairs() -> None:
    generator = np.random.default_rng(5)
    dates = pd.date_range("2026-01-01", periods=100)
    x = np.cumsum(generator.normal(size=len(dates)))
    spread = generator.normal(scale=0.2, size=len(dates))
    features = pd.concat(
        [
            pd.DataFrame(
                {"date": dates, "ticker": "A", "log_price": 1.0 + x + spread}
            ),
            pd.DataFrame({"date": dates, "ticker": "B", "log_price": x}),
        ],
        ignore_index=True,
    )
    stage_i = pd.DataFrame(
        {
            "trading_window": ["2026_YTD", "2026_YTD"],
            "formation_start": pd.to_datetime(["2023-01-01", "2023-01-01"]),
            "formation_end": pd.to_datetime(["2025-12-31", "2025-12-31"]),
            "ticker_y": ["A", "A"],
            "ticker_x": ["B", "C"],
            "return_correlation": [0.8, 0.7],
            "alpha": [1.0, 2.0],
            "beta": [1.0, 1.0],
            "engle_granger_pvalue": [0.01, 0.20],
            "adf_pvalue": [0.01, 0.20],
            "selected_stationary_baseline": [True, False],
        }
    )
    eligibility = pd.DataFrame(
        {
            "window_label": ["2026_YTD"],
            "formation_start": pd.to_datetime(["2023-01-01"]),
            "formation_end": pd.to_datetime(["2025-12-31"]),
            "trading_start": pd.to_datetime(["2026-01-01"]),
            "trading_end": pd.to_datetime(["2026-08-20"]),
            "trading_complete": [False],
            "window_type": ["incomplete_pseudo_live"],
        }
    )

    first = run_stage_ii(features, stage_i, eligibility)
    second = run_stage_ii(features, stage_i, eligibility)

    assert len(first) == 1
    assert bool(first.loc[0, "pseudo_live_ytd"])
    assert not bool(first.loc[0, "complete_oos_year"])
    assert first.loc[0, "n_oos_price_overlap"] == 100
    pd.testing.assert_frame_equal(first, second)
