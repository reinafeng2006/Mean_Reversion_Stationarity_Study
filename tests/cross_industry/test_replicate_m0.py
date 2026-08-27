from __future__ import annotations

import pandas as pd

from cross_industry.replicate_m0 import COMPLETE_YEARS, checkpoint_key, core_eligibility


def test_core_eligibility_preserves_complete_years_and_flags() -> None:
    rows = []
    for year in COMPLETE_YEARS:
        rows.append(
            {
                "ticker": "000001.SZ",
                "c1_name": "C1",
                "c2_name": "C2",
                "c3_name": "C3",
                "window": year,
                "potentially_eligible": year != 2018,
            }
        )
    result = core_eligibility(pd.DataFrame(rows))
    assert result["window_label"].tolist() == [str(year) for year in COMPLETE_YEARS]
    assert result["eligible_basic"].sum() == 7
    assert result["trading_complete"].all()
    assert result.iloc[0]["formation_start"] == pd.Timestamp("2015-01-01")
    assert result.iloc[-1]["trading_end"] == pd.Timestamp("2025-12-31")


def test_checkpoint_key_is_stable_and_path_specific() -> None:
    first = checkpoint_key(("A", "B", "C"))
    assert first == checkpoint_key(("A", "B", "C"))
    assert first != checkpoint_key(("A", "B", "D"))
    assert len(first) == 16
