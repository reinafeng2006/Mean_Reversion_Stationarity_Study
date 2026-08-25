from __future__ import annotations

import numpy as np
import pandas as pd

from core.stationarity import (
    analyze_candidate_pair,
    fit_residual_spread,
    orient_tickers,
)


def test_ticker_orientation_is_lexicographic() -> None:
    assert orient_tickers("600000.SH", "000001.SZ") == ("000001.SZ", "600000.SH")


def test_ols_spread_construction_with_intercept() -> None:
    x = np.arange(1.0, 11.0)
    y = 1.5 + 2.25 * x
    aligned = pd.DataFrame({"A": y, "B": x})

    alpha, beta, residuals, residual_variance = fit_residual_spread(
        aligned, "A", "B"
    )

    assert np.isclose(alpha, 1.5)
    assert np.isclose(beta, 2.25)
    assert np.allclose(residuals, 0.0, atol=1e-12)
    assert np.isclose(residual_variance, 0.0, atol=1e-24)


def test_engle_granger_and_residual_adf_outputs_are_preserved() -> None:
    generator = np.random.default_rng(42)
    n = 400
    x = np.cumsum(generator.normal(size=n))
    stationary_error = generator.normal(scale=0.3, size=n)
    y = 0.7 + 1.4 * x + stationary_error
    dates = pd.date_range("2020-01-01", periods=n)
    features = pd.concat(
        [
            pd.DataFrame({"date": dates, "ticker": "A", "log_price": y}),
            pd.DataFrame({"date": dates, "ticker": "B", "log_price": x}),
        ],
        ignore_index=True,
    )

    result = analyze_candidate_pair(features, "B", "A")

    assert result["stationarity_status"] == "ok"
    assert result["n_price_overlap"] == n
    assert np.isfinite(result["engle_granger_stat"])
    assert 0 <= result["engle_granger_pvalue"] <= 1
    assert np.isfinite(result["adf_stat"])
    assert 0 <= result["adf_pvalue"] <= 1
    assert isinstance(result["adf_lag"], int)
    assert result["selected_stationary_baseline"] == (
        result["engle_granger_pvalue"] < 0.05
    )


def test_stationarity_analysis_repeats_deterministically() -> None:
    generator = np.random.default_rng(7)
    dates = pd.date_range("2020-01-01", periods=200)
    x = np.cumsum(generator.normal(size=200))
    y = 2.0 + 0.5 * x + generator.normal(scale=0.2, size=200)
    features = pd.concat(
        [
            pd.DataFrame({"date": dates, "ticker": "A", "log_price": y}),
            pd.DataFrame({"date": dates, "ticker": "B", "log_price": x}),
        ],
        ignore_index=True,
    )

    first = analyze_candidate_pair(features, "A", "B")
    second = analyze_candidate_pair(features, "A", "B")

    assert first == second
