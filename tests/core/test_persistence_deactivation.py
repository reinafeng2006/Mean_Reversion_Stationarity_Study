import numpy as np
import pandas as pd

from core.persistence_deactivation import (
    build_m2_path,
    type7_quantile,
    warning_decision,
)


def test_type7_quantile():
    values = np.arange(120.0)
    assert np.isclose(
        type7_quantile(values), np.quantile(values, 0.95, method="linear")
    )


def test_strict_warning_three_streak_and_next_execution():
    dates = pd.date_range("2020-01-01", periods=5)
    p = pd.DataFrame({"date": dates, "D_phi_t": [0, 0.6, 0.7, 0.8, 0.9]})
    d = warning_decision(p, 0.5)
    assert d["confirmation_date"] == dates[3]
    assert d["deactivation_date"] == dates[4]


def test_final_confirmation_not_executable():
    dates = pd.date_range("2020-01-01", periods=3)
    d = warning_decision(pd.DataFrame({"date": dates, "D_phi_t": [1.0, 1.0, 1.0]}), 0.5)
    assert d["breakdown_confirmed"] and not d["deactivation_executable"]
    assert pd.isna(d["deactivation_date"])


def test_invalid_diagnostic_cannot_warn():
    p = pd.DataFrame(
        {"date": pd.date_range("2020-01-01", periods=3), "D_phi_t": [1.0, np.nan, 1.0]}
    )
    assert warning_decision(p, 0.5)["warning_count"] == 2


def test_forced_close_and_permanent_inactivity():
    dates = pd.date_range("2020-01-01", periods=4)
    p = pd.DataFrame(
        {
            "date": dates,
            "state": [0, 1, 1, 1],
            "scheduled_state_next": [1, 1, 1, 1],
            "signal_action": ["enter_long", "hold", "hold", "hold"],
            "w_y": [0, 0.6, 0.6, 0.6],
            "w_x": [0, -0.4, -0.4, -0.4],
            "leg_return_y": [np.nan, 0.01, 0.01, 0.01],
            "leg_return_x": [np.nan, 0.01, 0.01, 0.01],
            "gross_return": [np.nan, 0.002, 0.002, 0.002],
            "turnover": [0, 1, 0, 0],
            "net_return_5bps": [np.nan, 0.0015, 0.002, 0.002],
            "net_return_10bps": [np.nan, 0.001, 0.002, 0.002],
            "net_return_20bps": [np.nan, 0, 0.002, 0.002],
        }
    )
    m2 = build_m2_path(p, {"deactivation_date": dates[2]})
    assert (m2.loc[2:, "state"] == 0).all()
    assert np.isclose(m2.loc[2, "forced_close_turnover"], 1)
    assert (m2.loc[2:, "w_y"] == 0).all()
