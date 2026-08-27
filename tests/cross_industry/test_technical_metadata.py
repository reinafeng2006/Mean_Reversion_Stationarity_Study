from __future__ import annotations

import pandas as pd

from cross_industry.technical_metadata import (
    apply_frozen_pharma_coverage,
    apply_verified_listing_overrides,
    candidate_requirement,
    classify_industries,
    compare_taxonomies,
    no_outcome_fields,
    probe_sina_ticker,
)


def taxonomy_rows(count: int = 6) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "codenum": [f"0000{i:02d}.SZ" for i in range(count)],
            "name": [f"S{i}" for i in range(count)],
            "Prov": ["P"] * count,
            "c1_name": ["C1"] * count,
            "c2_name": ["C2"] * count,
            "c3_name": ["C3"] * count,
        }
    )


def test_snapshot_comparison_is_deterministic() -> None:
    primary = taxonomy_rows(6)
    legacy = primary.iloc[:4].copy()
    first = compare_taxonomies(primary, legacy)
    second = compare_taxonomies(primary, legacy)
    assert first == second
    assert first["common_tickers"] == 4
    assert first["common_exact_rows"] == 4
    assert first["primary_only_tickers"] == 2


def test_candidate_requirement_uses_static_six_stock_minimum() -> None:
    assert candidate_requirement(taxonomy_rows(6)).all()
    assert not candidate_requirement(taxonomy_rows(5)).any()


def test_probe_uses_dates_only_and_frozen_calendar_coverage() -> None:
    calendar = pd.bdate_range("2015-01-01", "2024-12-31")

    def fetcher(**_: object) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "date": calendar,
                "close": range(len(calendar)),
            }
        )

    result = probe_sina_ticker(
        "000001.SZ", pd.Timestamp("2000-01-01"), calendar, fetcher
    )
    assert result["sina_available"] is True
    assert result["coverage_ratio_2018"] == 1.0
    assert result["potentially_eligible_2018"] is True
    assert "close" not in result


def test_pair_arithmetic_and_exact_rule() -> None:
    ledger = taxonomy_rows(6).rename(columns={"codenum": "ticker"})
    ledger["exchange"] = "SZ"
    ledger["listing_date"] = pd.Timestamp("2000-01-01")
    ledger["sina_assessed"] = True
    ledger["sina_available"] = True
    rows = []
    for ticker in ledger["ticker"]:
        for year in range(2018, 2026):
            rows.append(
                {
                    "ticker": ticker,
                    "c1_name": "C1",
                    "c2_name": "C2",
                    "c3_name": "C3",
                    "window": year,
                    "potentially_eligible": True,
                }
            )
    result = classify_industries(ledger, pd.DataFrame(rows)).iloc[0]
    assert result["eligible_stocks_2018"] == 6
    assert result["possible_pairs_2018"] == 6 * 5 // 2
    assert result["technical_classification"] == "ELIGIBLE_EXTERNAL"
    assert result["listing_date_min"] == pd.Timestamp("2000-01-01")
    assert result["listing_date_max"] == pd.Timestamp("2000-01-01")
    assert result["sina_availability_rate"] == 1.0
    assert "Static taxonomy snapshot" in result["technical_limitations"]
    rerun = classify_industries(ledger, pd.DataFrame(rows)).iloc[0]
    pd.testing.assert_series_equal(result, rerun)


def test_verified_listing_override_is_narrow_and_source_backed() -> None:
    exchange = pd.DataFrame(
        {
            "ticker": ["000001.SZ"],
            "exchange_name": ["Existing"],
            "listing_date": [pd.Timestamp("1991-04-03")],
            "termination_date": [pd.NaT],
            "exchange_status": ["current"],
            "exchange_metadata_source": ["exchange"],
        }
    )
    result = apply_verified_listing_overrides(exchange)
    assert result["ticker"].is_unique
    override = result[result["ticker"].eq("300114.SZ")].iloc[0]
    assert override["listing_date"] == pd.Timestamp("2010-08-27")
    assert "szse.cn" in override["exchange_metadata_source"].lower()


def test_frozen_pharma_coverage_is_reused_not_recomputed() -> None:
    ledger = pd.DataFrame(
        {
            "ticker": ["000001.SZ"],
            "c1_name": ["医药生物"],
            "c2_name": ["化学制药"],
            "c3_name": ["医药化学制剂"],
        }
    )
    frozen_rows = []
    for year in range(2018, 2026):
        frozen_rows.append(
            {
                "ticker": "000001.SZ",
                "window_label": str(year),
                "first_available_price_date": pd.Timestamp("2010-01-01"),
                "last_available_price_date": pd.Timestamp("2026-01-01"),
                "expected_market_days": 700,
                "observed_price_days": 699,
                "coverage_ratio": 699 / 700,
                "full_formation_history": True,
                "eligible_basic": True,
            }
        )
    result = apply_frozen_pharma_coverage(ledger, pd.DataFrame(frozen_rows))
    assert result.loc[0, "observed_days_2018"] == 699
    assert bool(result.loc[0, "potentially_eligible_2025"])


def test_technical_artifact_rejects_outcome_fields() -> None:
    assert no_outcome_fields(pd.DataFrame({"ticker": ["x"], "listing_date": [None]}))
    assert not no_outcome_fields(pd.DataFrame({"ticker": ["x"], "return": [0.1]}))
