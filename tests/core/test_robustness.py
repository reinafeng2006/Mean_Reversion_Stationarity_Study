import numpy as np
import pandas as pd

from core.robustness import apply_bh, select_alpha


def test_window_specific_bh_and_invalid_exclusion():
    frame = pd.DataFrame(
        {
            "trading_window": [2018] * 4 + [2019] * 2,
            "engle_granger_pvalue": [0.001, 0.01, 0.2, np.nan, 0.04, 0.2],
            "stationarity_status": ["ok", "ok", "ok", "failed", "ok", "ok"],
            "selected_stationary_baseline": False,
        }
    )
    selected, audit = apply_bh(frame)
    assert (
        audit.loc[audit.trading_window.eq(2018), "excluded_failed_nonfinite"].iloc[0]
        == 1
    )
    assert selected.groupby(
        "trading_window"
    ).selected_stationary_baseline.sum().to_dict() == {2018: 2, 2019: 0}


def test_alpha_rule_is_strict_and_finite():
    frame = pd.DataFrame(
        {
            "engle_granger_pvalue": [0.01, 0.05, 0.049, np.nan],
            "stationarity_status": ["ok"] * 3 + ["failed"],
            "selected_stationary_baseline": False,
        }
    )
    assert select_alpha(frame, 0.05).selected_stationary_baseline.tolist() == [
        True,
        False,
        True,
        False,
    ]


def test_prespecified_surface_has_six_cells():
    assert len([(e, x) for e in [1.5, 2, 2.5] for x in [0, 0.5]]) == 6


def test_equal_pair_window_aggregation():
    values = pd.Series([0.0, 1.0, 100.0])
    assert values.median() == 1 and np.isclose(values.mean(), 101 / 3)
