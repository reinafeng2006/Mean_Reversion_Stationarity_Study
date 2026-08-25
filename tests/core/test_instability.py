from __future__ import annotations

import numpy as np
import pandas as pd

from core.instability import (
    RELATIVE_BETA_DENOMINATOR_GUARD,
    analyze_is_spread,
    calculate_drift_metrics,
    construct_is_spread,
    continuous_correlations,
    restrict_formation_prices,
    run_stage_iii,
    survivor_descriptives,
    yearly_descriptives,
)


def test_formation_isolation_and_fixed_parameter_reconstruction() -> None:
    features = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2020-01-01",
                    "2020-01-02",
                    "2021-01-01",
                    "2020-01-01",
                    "2020-01-02",
                    "2021-01-01",
                ]
            ),
            "ticker": ["A", "A", "A", "B", "B", "B"],
            "log_price": [5.0, 8.0, 1000.0, 1.0, 2.0, -1000.0],
        }
    )

    aligned = restrict_formation_prices(
        features, "A", "B", pd.Timestamp("2020-01-01"), pd.Timestamp("2020-12-31")
    )
    spread = construct_is_spread(aligned, "A", "B", alpha_is=1.0, beta_is=2.0)

    assert aligned.index.max() == pd.Timestamp("2020-01-02")
    assert spread.tolist() == [2.0, 3.0]


def test_is_ar1_estimation_and_half_life() -> None:
    values = [1.0]
    for _ in range(100):
        values.append(0.25 + 0.7 * values[-1])

    result = analyze_is_spread(pd.Series(values))

    assert np.isclose(result["phi_IS"], 0.7)
    assert np.isclose(result["ar_intercept_IS"], 0.25)
    assert result["half_life_IS_valid"] is True
    assert np.isclose(result["half_life_IS"], np.log(0.5) / np.log(0.7))


def test_drift_formulas() -> None:
    drift = calculate_drift_metrics(
        mu_is=1.0,
        sigma_is=2.0,
        mu_oos=4.0,
        sigma_oos=4.0,
        phi_is=0.6,
        phi_oos=0.8,
        beta_is=2.0,
        beta_oos=3.0,
    )

    assert drift["level_drift_raw"] == 3.0
    assert drift["level_drift_std"] == 1.5
    assert drift["abs_level_drift_std"] == 1.5
    assert drift["volatility_ratio"] == 2.0
    assert np.isclose(drift["log_volatility_ratio"], np.log(2.0))
    assert np.isclose(drift["abs_log_volatility_ratio"], np.log(2.0))
    assert np.isclose(drift["phi_drift"], 0.2)
    assert np.isclose(drift["abs_phi_drift"], 0.2)
    assert drift["beta_drift"] == 1.0
    assert drift["abs_beta_drift"] == 1.0
    assert drift["relative_beta_drift"] == 0.5
    assert drift["relative_beta_drift_valid"] is True


def test_numerical_guards_preserve_nan_and_flags() -> None:
    drift = calculate_drift_metrics(
        mu_is=1.0,
        sigma_is=0.0,
        mu_oos=2.0,
        sigma_oos=3.0,
        phi_is=0.7,
        phi_oos=0.8,
        beta_is=RELATIVE_BETA_DENOMINATOR_GUARD / 2,
        beta_oos=1.0,
    )

    assert np.isnan(drift["level_drift_std"])
    assert np.isnan(drift["volatility_ratio"])
    assert drift["invalid_sigma_IS"] is True
    assert np.isnan(drift["relative_beta_drift"])
    assert drift["relative_beta_drift_valid"] is False
    assert drift["invalid_relative_beta_denominator"] is True


def _summary_input() -> pd.DataFrame:
    rows = []
    for window, complete in [("2025", True), ("2026_YTD", False)]:
        for survivor, scale in [(True, 1.0), (False, 2.0)]:
            rows.append(
                {
                    "trading_window": window,
                    "complete_oos_year": complete,
                    "pseudo_live_ytd": not complete,
                    "stationary_oos_baseline": survivor,
                    "abs_level_drift_std": scale,
                    "abs_log_volatility_ratio": scale + 0.1,
                    "abs_phi_drift": scale + 0.2,
                    "abs_beta_drift": scale + 0.3,
                    "oos_adf_pvalue": 0.01 if survivor else 0.4,
                    "oos_adf_stat": -4.0 if survivor else -1.0,
                    "phi_OOS": 0.8 if survivor else 0.98,
                }
            )
    return pd.DataFrame(rows)


def test_survivor_grouping_and_ytd_exclusion_from_complete_summaries() -> None:
    result = _summary_input()

    survivors = survivor_descriptives(result)
    yearly = yearly_descriptives(result)
    correlations = continuous_correlations(result)

    assert set(survivors["group"]) == {"survivor", "non_survivor"}
    assert survivors["count"].eq(1).all()
    assert set(yearly["trading_window"]) == {"2025"}
    assert correlations["n"].eq(2).all()


def _stage_ii_row() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "trading_window": ["2021"],
            "formation_start": pd.to_datetime(["2020-01-01"]),
            "formation_end": pd.to_datetime(["2020-12-31"]),
            "trading_start": pd.to_datetime(["2021-01-01"]),
            "trading_end": pd.to_datetime(["2021-12-31"]),
            "ticker_y": ["A"],
            "ticker_x": ["B"],
            "complete_oos_year": [True],
            "pseudo_live_ytd": [False],
            "return_correlation_IS": [0.8],
            "alpha_IS": [1.0],
            "beta_IS": [2.0],
            "engle_granger_pvalue_IS": [0.01],
            "adf_pvalue_IS": [0.01],
            "oos_spread_mean": [0.5],
            "oos_spread_std": [0.8],
            "oos_spread_variance": [0.64],
            "oos_adf_stat": [-2.0],
            "oos_adf_pvalue": [0.2],
            "stationary_oos_baseline": [False],
            "oos_ar_phi": [0.9],
            "oos_half_life": [6.58],
            "oos_half_life_valid": [True],
            "beta_OOS": [2.5],
        }
    )


def test_stage_iii_repeats_deterministically() -> None:
    generator = np.random.default_rng(10)
    dates = pd.date_range("2020-01-01", periods=200)
    x = np.cumsum(generator.normal(size=len(dates)))
    spread = np.zeros(len(dates))
    for index in range(1, len(dates)):
        spread[index] = 0.6 * spread[index - 1] + generator.normal(scale=0.2)
    features = pd.concat(
        [
            pd.DataFrame(
                {"date": dates, "ticker": "A", "log_price": 1.0 + 2.0 * x + spread}
            ),
            pd.DataFrame({"date": dates, "ticker": "B", "log_price": x}),
        ],
        ignore_index=True,
    )

    first = run_stage_iii(features, _stage_ii_row())
    second = run_stage_iii(features, _stage_ii_row())

    pd.testing.assert_frame_equal(first, second)
    assert first.loc[0, "n_is_price_overlap"] == 200
    assert np.isclose(first.loc[0, "beta_drift"], 0.5)
