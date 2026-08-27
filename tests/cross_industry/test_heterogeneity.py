import numpy as np
import pandas as pd

from cross_industry.heterogeneity import (
    DESCRIPTORS,
    OUTCOMES,
    descriptor_outcome_matrix,
    reduce_industries,
)


def test_reducer_uses_equal_year_median_and_valid_counts() -> None:
    rows = []
    for industry in range(18):
        for year, value in [(2018, 1.0), (2019, 100.0), (2020, np.nan)]:
            row = {
                "c1_name": f"c1-{industry}",
                "c2_name": "c2",
                "c3_name": "c3",
                "trading_window": str(year),
                "eligible_stock_count": value,
            }
            rows.append(row)
    result = reduce_industries(pd.DataFrame(rows))
    assert len(result) == 18
    assert result.loc[0, "eligible_stock_count"] == 50.5
    assert result.loc[0, "eligible_stock_count_valid_years"] == 2


def test_descriptor_matrix_has_fixed_cartesian_boundary_and_no_pvalues() -> None:
    frame = pd.DataFrame(
        {
            **{name: np.arange(18, dtype=float) for name in DESCRIPTORS},
            **{name: np.arange(18, dtype=float)[::-1] for name in OUTCOMES},
        }
    )
    result = descriptor_outcome_matrix(frame)
    assert len(result) == len(DESCRIPTORS) * len(OUTCOMES)
    assert set(result["descriptor"]) == set(DESCRIPTORS)
    assert set(result["outcome"]) == set(OUTCOMES)
    assert not any("pvalue" in column or "p_value" in column for column in result)
    assert result["spearman_rho"].eq(-1.0).all()


def test_descriptor_matrix_preserves_undefined_relationship() -> None:
    frame = pd.DataFrame(
        {
            **{name: np.arange(3, dtype=float) for name in DESCRIPTORS},
            **{name: np.arange(3, dtype=float) for name in OUTCOMES},
        }
    )
    frame[DESCRIPTORS[0]] = 1.0
    result = descriptor_outcome_matrix(frame)
    affected = result[result["descriptor"].eq(DESCRIPTORS[0])]
    assert affected["spearman_rho"].isna().all()
    assert affected["invalid_reason"].eq("constant_descriptor").all()
