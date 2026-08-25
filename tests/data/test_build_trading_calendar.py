from __future__ import annotations

import pandas as pd
import pytest

from data.build_trading_calendar import (
    CALENDAR_SOURCE,
    compare_source_dates,
    construct_common_calendar,
    normalize_dates,
    validate_calendar,
)


def _dates(*values: str) -> pd.DatetimeIndex:
    return normalize_dates(values)


def test_common_calendar_has_daily_grid_and_source() -> None:
    primary = _dates("2024-01-02", "2024-01-03", "2024-01-05")
    exchange = _dates("2024-01-02", "2024-01-03", "2024-01-05")
    comparison = compare_source_dates(
        primary, exchange, exchange, start_date="2024-01-01"
    )
    calendar = construct_common_calendar(primary, comparison)

    assert list(calendar.columns) == ["date", "is_trading_day", "source"]
    assert calendar["date"].tolist() == list(pd.date_range("2024-01-01", "2024-01-05"))
    assert calendar["is_trading_day"].tolist() == [False, True, True, False, True]
    assert calendar["source"].eq(CALENDAR_SOURCE).all()
    summary = validate_calendar(calendar)
    assert summary.loc[0, "trading_days"] == 3


def test_exchange_difference_blocks_common_calendar() -> None:
    primary = _dates("2024-01-02", "2024-01-03")
    sse = _dates("2024-01-02", "2024-01-03")
    szse = _dates("2024-01-02")
    comparison = compare_source_dates(primary, sse, szse, start_date="2024-01-01")

    with pytest.raises(ValueError, match="refusing to construct"):
        construct_common_calendar(primary, comparison)


def test_primary_difference_blocks_common_calendar() -> None:
    primary = _dates("2024-01-02")
    exchange = _dates("2024-01-02", "2024-01-03")
    comparison = compare_source_dates(
        primary, exchange, exchange, start_date="2024-01-01"
    )

    with pytest.raises(ValueError, match="Primary calendar differs"):
        construct_common_calendar(primary, comparison)
