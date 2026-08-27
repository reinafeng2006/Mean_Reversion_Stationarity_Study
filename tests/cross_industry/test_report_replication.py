from __future__ import annotations

import pandas as pd

from cross_industry.report_replication import (
    DESCRIPTIVE_MEASURES,
    descriptive_summaries,
)


def test_descriptive_summaries_equal_weight_years() -> None:
    rows = []
    for year, values in [(2018, [0.0, 2.0]), (2019, [10.0, 20.0, 30.0, 40.0])]:
        for index, value in enumerate(values):
            row = {
                "c1_name": "C1",
                "c2_name": "C2",
                "c3_name": "C3",
                "trading_window": str(year),
                "abs_beta_drift": float(index + 1),
            }
            for measure in DESCRIPTIVE_MEASURES:
                row[measure] = value
            rows.append(row)
    annual, industry = descriptive_summaries(pd.DataFrame(rows))
    assert annual["median_gross_cumulative_return"].tolist() == [1.0, 25.0]
    assert industry.iloc[0]["median_gross_cumulative_return"] == 13.0
    assert industry.iloc[0]["valid_industry_years"] == 2
