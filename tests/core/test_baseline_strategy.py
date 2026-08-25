import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal

from core.baseline_strategy import (
    build_pair_path,
    build_trade_ledger,
    next_state,
    rolling_zscore,
    state_weights,
)


def test_rolling_requires_60_prior_and_excludes_current():
    spread = pd.Series(np.arange(61, dtype=float))
    mean, std, z = rolling_zscore(spread)
    assert z.iloc[:60].isna().all()
    assert mean.iloc[60] == np.mean(np.arange(60))
    assert std.iloc[60] == np.std(np.arange(60), ddof=1)
    changed = spread.copy()
    changed.iloc[60] = 999
    mean2, std2, _ = rolling_zscore(changed)
    assert mean2.iloc[60] == mean.iloc[60]
    assert std2.iloc[60] == std.iloc[60]


def test_state_machine_thresholds_exit_and_no_reversal():
    assert next_state(0, -2) == (1, "enter_long")
    assert next_state(0, 2) == (-1, "enter_short")
    assert next_state(1, 5) == (1, "hold")
    assert next_state(-1, -5) == (-1, "hold")
    assert next_state(1, 0.49) == (0, "exit")
    assert next_state(-1, -0.49) == (0, "exit")


def test_weights_unit_gross_and_turnover_costs():
    long = state_weights(1, 2)
    short = state_weights(-1, 2)
    assert long == (1 / 3, -2 / 3)
    assert short == (-1 / 3, 2 / 3)
    assert np.isclose(sum(map(abs, long)), 1)
    assert np.isclose(abs(short[0] - long[0]) + abs(short[1] - long[1]), 2)


def _fixture():
    dates = pd.date_range("2020-01-01", periods=65)
    x = np.zeros(65)
    spread = np.resize(np.array([-1.0, 1.0]), 65)
    spread[60] = 3
    spread[61] = 3
    spread[62:] = 0
    prices = pd.concat(
        [
            pd.DataFrame({"date": dates, "ticker": "A", "log_price": spread}),
            pd.DataFrame({"date": dates, "ticker": "B", "log_price": x}),
        ],
        ignore_index=True,
    )
    pair = pd.Series(
        {
            "trading_start": dates.min(),
            "trading_end": dates.max(),
            "ticker_y": "A",
            "ticker_x": "B",
            "alpha_IS": 0.0,
            "beta_IS": 1.0,
            "mu_IS": 0.0,
            "sigma_IS": 1.0,
            "trading_window": "2020",
            "complete_oos_year": True,
            "pseudo_live_ytd": False,
            "stationary_oos_baseline": False,
        }
    )
    return prices, pair


def test_fixed_formula_next_observation_execution_and_no_early_return():
    prices, pair = _fixture()
    path = build_pair_path(prices, pair)
    assert path.loc[60, "z_fixed"] == 3
    assert path.loc[60, "state"] == 0
    assert path.loc[61, "state"] == -1
    assert path.loc[60, "gross_return"] == 0
    assert path.loc[61, "execution_date"] == path.loc[61, "date"]
    assert np.isclose(path.loc[61, "turnover"], 1)
    assert np.isclose(path.loc[61, "cost_5bps"], 0.0005)
    assert np.isclose(path.loc[61, "cost_10bps"], 0.001)
    assert np.isclose(path.loc[61, "cost_20bps"], 0.002)


def test_trade_ledger_open_boundary_and_completed_trade():
    prices, pair = _fixture()
    path = build_pair_path(prices, pair)
    ledger = build_trade_ledger(path)
    assert len(ledger) == 1
    assert ledger.iloc[0].completed_trade
    assert not ledger.iloc[0].open_at_window_end
    open_ledger = build_trade_ledger(path.iloc[:62].reset_index(drop=True))
    assert open_ledger.iloc[0].open_at_window_end
    assert pd.isna(open_ledger.iloc[0].execution_exit_date)


def test_survival_status_does_not_change_path_and_execution_is_deterministic():
    prices, pair = _fixture()
    first = build_pair_path(prices, pair)
    pair.stationary_oos_baseline = True
    second = build_pair_path(prices, pair)
    columns = ["date", "spread", "z_roll", "state", "w_y", "w_x", "gross_return"]
    assert_frame_equal(first[columns], second[columns])
    assert_frame_equal(second[columns], build_pair_path(prices, pair)[columns])


def test_ytd_flag_is_preserved_not_complete():
    prices, pair = _fixture()
    pair.complete_oos_year = False
    pair.pseudo_live_ytd = True
    path = build_pair_path(prices, pair)
    assert not path.complete_oos_year.any()
    assert path.pseudo_live_ytd.all()
