from __future__ import annotations

import numpy as np
import pandas as pd

from cross_industry.summarize_replication import (
    annual_metrics,
    classify,
    directional_classification,
    industry_metrics,
)


def pair_rows() -> pd.DataFrame:
    rows = []
    for year in [2018, 2019]:
        for index in range(3):
            rows.append(
                {
                    "c1_name": "C1",
                    "c2_name": "C2",
                    "c3_name": "C3",
                    "trading_window": str(year),
                    "oos_adf_pvalue": 0.01 + index * 0.1,
                    "stationary_oos_baseline": index == 0,
                    "net_10bps_cumulative_return": 0.1 - index * 0.1,
                    "abs_beta_drift": float(index + 1),
                    "phi_IS": 0.5,
                    "phi_OOS": 0.7,
                    "half_life_IS": 2.0,
                    "oos_half_life": 3.0,
                }
            )
    return pd.DataFrame(rows)


def test_annual_and_industry_metrics_use_equal_year_medians() -> None:
    annual = annual_metrics(pair_rows())
    assert annual["survival_rate"].tolist() == [1 / 3, 1 / 3]
    assert annual["eq5_spearman"].tolist() == [-1.0, -1.0]
    industry = industry_metrics(annual)
    assert industry.iloc[0]["industry_survival_rate"] == 1 / 3
    assert industry.iloc[0]["industry_eq5_spearman"] == -1.0
    assert industry.iloc[0]["industry_survival_rate_valid_years"] == 2


def test_undefined_eq5_is_not_replaced_with_zero() -> None:
    frame = pair_rows()
    frame["abs_beta_drift"] = 1.0
    annual = annual_metrics(frame)
    assert annual["eq5_spearman"].isna().all()
    assert annual["eq5_invalid_reason"].eq("constant_absolute_beta_drift").all()
    industry = industry_metrics(annual)
    assert np.isnan(industry.iloc[0]["industry_eq5_spearman"])
    assert industry.iloc[0]["industry_eq5_spearman_invalid_years"] == 2
    assert (
        "2018:constant_absolute_beta_drift"
        in industry.iloc[0]["industry_eq5_spearman_invalid_reasons"]
    )


def test_directional_rule_and_noncomparability() -> None:
    label, audit = directional_classification(
        pd.Series([0.2, 0.4, 0.5, 0.6]), threshold=0.5, favorable="below"
    )
    assert label == "REPLICATED"
    assert audit["neutral"] == 1
    label, _ = directional_classification(
        pd.Series([np.nan]), threshold=0.5, favorable="below"
    )
    assert label == "NOT COMPARABLE"


def test_overall_rule_does_not_rescale_noncomparable_target() -> None:
    industry = pd.DataFrame(
        {
            "industry_survival_rate": [0.2, 0.3],
            "industry_median_m0_net_return_10bps": [0.1, 0.2],
            "eq4_coexistence": [True, True],
            "industry_eq5_spearman": [np.nan, np.nan],
        }
    )
    labels, _ = classify(industry)
    assert labels["EQ5"] == "NOT COMPARABLE"
    assert labels["overall"].startswith("OVERALL CLASSIFICATION NOT ASSIGNED")
