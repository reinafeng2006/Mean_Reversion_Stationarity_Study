from __future__ import annotations

import numpy as np
import pandas as pd

from data.build_features import build_daily_features, validate_daily_features


def test_log_returns_are_calculated_within_ticker_only() -> None:
    clean = pd.DataFrame(
        {
            "date": pd.to_datetime(
                ["2024-01-02", "2024-01-03", "2024-01-02", "2024-01-03"]
            ),
            "ticker": ["000001.SZ", "000001.SZ", "600000.SH", "600000.SH"],
            "name": ["A", "A", "B", "B"],
            "close": [10.0, 11.0, 20.0, 18.0],
        }
    )

    result = build_daily_features(clean)

    first = result.groupby("ticker").head(1)
    assert first["log_return"].isna().all()
    assert np.isclose(result.loc[1, "log_return"], np.log(11.0) - np.log(10.0))
    assert np.isclose(result.loc[3, "log_return"], np.log(18.0) - np.log(20.0))
    diagnostics = validate_daily_features(result)
    assert diagnostics["log_return_missing_count"] == 2


def test_feature_panel_preserves_clean_columns() -> None:
    clean = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-02"]),
            "ticker": ["000001.SZ"],
            "close": [10.0],
            "provider": ["sina"],
            "adjustment": ["qfq"],
        }
    )

    result = build_daily_features(clean)

    assert list(result.columns) == [*clean.columns, "log_price", "log_return"]
    assert result.loc[0, "provider"] == "sina"
