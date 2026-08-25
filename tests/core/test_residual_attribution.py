import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from core.residual_attribution import (
    assign_quartiles,
    contrast_table,
    correlation_table,
    join_frozen,
    quartile_table,
    run_stage_va,
    yearly_correlations,
)


def fixtures():
    rows = []
    for i in range(8):
        rows.append(
            {
                "trading_window": "2020" if i < 4 else "2026_YTD",
                "ticker_y": f"Y{i}",
                "ticker_x": f"X{i}",
                "abs_level_drift_std": float(i),
                "abs_log_volatility_ratio": float(i + 1),
                "abs_phi_drift": float(7 - i),
                "abs_beta_drift": float(i % 4),
                "stationary_oos_baseline": i % 2 == 0,
                "phi_OOS": 0.8,
                "oos_half_life": 3.0,
                "oos_half_life_valid": True,
                "complete_oos_year": i < 4,
                "pseudo_live_ytd": i >= 4,
            }
        )
    stage_iii = pd.DataFrame(rows)
    stage_iv = stage_iii[["trading_window", "ticker_y", "ticker_x"]].copy()
    for col in [
        "gross_cumulative_return",
        "gross_sharpe",
        "net_10bps_cumulative_return",
        "net_10bps_sharpe",
        "average_holding_observations",
        "total_turnover",
        "time_in_market",
        "mean_z_fixed",
        "std_z_fixed",
        "mean_z_roll",
        "std_z_roll",
        "frequency_abs_z_fixed_ge_2",
        "frequency_abs_z_roll_ge_2",
        "mean_rolling_mean_displacement",
        "mean_rolling_volatility_ratio",
    ]:
        stage_iv[col] = range(8)
    stage_iv["n_completed_trades"] = range(8)
    return stage_iii, stage_iv


def test_exact_join_classification_and_frozen_values():
    iii, iv = fixtures()
    result = join_frozen(iii, iv)
    assert len(result) == 8
    assert not result.duplicated(["trading_window", "ticker_y", "ticker_x"]).any()
    assert result.complete_oos_year.sum() == 4
    assert result.pseudo_live_ytd.sum() == 4
    assert (
        result.abs_beta_drift.tolist()
        == iii.sort_values(
            ["trading_window", "ticker_y", "ticker_x"]
        ).abs_beta_drift.tolist()
    )
    assert (
        result.gross_sharpe.tolist()
        == iv.sort_values(
            ["trading_window", "ticker_y", "ticker_x"]
        ).gross_sharpe.tolist()
    )


def test_join_rejects_duplicates_and_mismatch():
    iii, iv = fixtures()
    with pytest.raises(ValueError):
        join_frozen(pd.concat([iii, iii.iloc[[0]]]), iv)
    with pytest.raises(ValueError):
        join_frozen(iii, iv.iloc[:-1])


def test_correlations_and_year_isolation():
    iii, iv = fixtures()
    complete = join_frozen(iii, iv).query("complete_oos_year")
    corr = correlation_table(complete)
    row = corr.query(
        "instability_metric=='abs_level_drift_std' and performance_outcome=='gross_sharpe'"
    ).iloc[0]
    assert row.pearson == pytest.approx(1)
    assert row.spearman == pytest.approx(1)
    yearly = yearly_correlations(complete)
    assert set(yearly.trading_window) == {"2020"}
    assert yearly.n.eq(4).all()


def test_deterministic_quartiles_and_contrast():
    iii, iv = fixtures()
    complete = join_frozen(iii, iv).query("complete_oos_year").reset_index(drop=True)
    q1 = assign_quartiles(complete, "abs_level_drift_std")
    q2 = assign_quartiles(
        complete.sample(frac=1, random_state=3), "abs_level_drift_std"
    ).sort_index()
    assert q1.tolist() == q2.tolist()
    summary = quartile_table(complete)
    contrast = contrast_table(summary)
    row = contrast.query(
        "instability_metric=='abs_level_drift_std' and performance_outcome=='gross_sharpe'"
    ).iloc[0]
    assert row.q4_minus_q1 == 3


def test_ytd_excluded_survival_does_not_construct_performance_and_repeatable():
    iii, iv = fixtures()
    first = run_stage_va(iii, iv)
    changed = iii.copy()
    changed.stationary_oos_baseline = ~changed.stationary_oos_baseline
    second = run_stage_va(changed, iv)
    assert len(first[1]["correlations"])
    assert first[1]["yearly"].trading_window.eq("2020").all()
    assert_frame_equal(first[0][["gross_sharpe"]], second[0][["gross_sharpe"]])
    again = run_stage_va(iii, iv)
    assert_frame_equal(first[1]["correlations"], again[1]["correlations"])


def test_frozen_inputs_produce_expected_transparent_classification():
    stage_iii_path = "data/intermediate/core/instability_decomposition.parquet"
    stage_iv_path = "data/processed/core/baseline_pair_window_performance.parquet"
    if not pd.io.common.file_exists(stage_iii_path):
        pytest.skip("Frozen research artifacts are unavailable")
    stage_iii = pd.read_parquet(stage_iii_path)
    stage_iv = pd.read_parquet(stage_iv_path)
    assert run_stage_va(stage_iii, stage_iv)[2] == "relationship-drift dominant"
