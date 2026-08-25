from __future__ import annotations

import pandas as pd

from data.build_eligibility import (
    compare_eligibility,
    determine_eligibility,
    trading_dates_from_calendar,
)


def test_trading_dates_use_only_independent_calendar_flags() -> None:
    calendar = pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=4),
            "is_trading_day": [False, True, True, False],
            "source": ["independent"] * 4,
        }
    )

    dates = trading_dates_from_calendar(calendar)

    assert dates.tolist() == [pd.Timestamp("2024-01-02"), pd.Timestamp("2024-01-03")]


def test_fixed_eligibility_rules_and_staging() -> None:
    eligible, reason = determine_eligibility(
        sina_available=True,
        listing_date=pd.Timestamp("2010-01-01"),
        formation_start=pd.Timestamp("2020-01-01"),
        full_formation_history=True,
        coverage_ratio=0.95,
    )
    assert eligible is True
    assert reason == "eligible"

    eligible, reason = determine_eligibility(
        sina_available=True,
        listing_date=pd.Timestamp("2010-01-01"),
        formation_start=pd.Timestamp("2020-01-01"),
        full_formation_history=False,
        coverage_ratio=1.0,
    )
    assert eligible is False
    assert reason == "incomplete_formation_span"


def test_comparison_reports_changed_ticker_and_reason() -> None:
    old = pd.DataFrame(
        {
            "window_label": ["2025", "2025"],
            "ticker": ["000001.SZ", "600000.SH"],
            "eligible_basic": [True, False],
            "exclusion_reason": ["eligible", "coverage_below_0.95"],
        }
    )
    new = old.copy()
    new.loc[new["ticker"] == "600000.SH", "eligible_basic"] = True
    new.loc[new["ticker"] == "600000.SH", "exclusion_reason"] = "eligible"

    result = compare_eligibility(old, new).iloc[0]

    assert result["previous_eligible_count"] == 1
    assert result["new_eligible_count"] == 2
    assert result["changed_tickers"] == "600000.SH"
    assert "coverage_below_0.95 -> eligible" in result["reason"]
