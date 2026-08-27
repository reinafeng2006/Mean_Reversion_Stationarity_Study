from __future__ import annotations

import pandas as pd
import pytest

from cross_industry.universe_audit import build_inventory, validate_taxonomy


def sample_stocks() -> pd.DataFrame:
    rows = []
    for index in range(6):
        row = {
            "codenum": f"00000{index}.SZ",
            "name": f"Stock {index}",
            "Prov": "P",
            "c1_name": "C1",
            "c2_name": "C2",
            "c3_name": "C3",
            "exchange": "SZ",
            "listing_date": pd.Timestamp("2000-01-01"),
            "sina_available": True,
            "provider_assessed": True,
            "listing_date_verified": True,
            "local_sina_history": True,
        }
        for year in range(2018, 2026):
            row[f"potentially_eligible_{year}"] = True
        rows.append(row)
    return pd.DataFrame(rows)


def test_taxonomy_rejects_duplicate_codes() -> None:
    taxonomy = (
        sample_stocks()
        .iloc[:2][["codenum", "name", "Prov", "c1_name", "c2_name", "c3_name"]]
        .copy()
    )
    taxonomy.loc[1, "codenum"] = taxonomy.loc[0, "codenum"]
    with pytest.raises(ValueError, match="complete and unique"):
        validate_taxonomy(taxonomy)


def test_six_stocks_produce_fifteen_pairs_and_pass_rule() -> None:
    inventory = build_inventory(sample_stocks())
    c3 = inventory[inventory["taxonomy_level"].eq("C3")].iloc[0]
    assert c3["potentially_eligible_stocks_2018"] == 6
    assert c3["possible_unordered_pairs_2018"] == 15
    assert c3["technical_classification"] == "technically_eligible"


def test_incomplete_provider_assessment_is_ambiguous_not_failed() -> None:
    stocks = sample_stocks()
    stocks["sina_available"] = stocks["sina_available"].astype("boolean")
    stocks.loc[0, "sina_available"] = pd.NA
    stocks.loc[0, "provider_assessed"] = False
    for year in range(2018, 2026):
        column = f"potentially_eligible_{year}"
        stocks[column] = stocks[column].astype("boolean")
        stocks.loc[0, column] = pd.NA
    inventory = build_inventory(stocks)
    c3 = inventory[inventory["taxonomy_level"].eq("C3")].iloc[0]
    assert c3["technical_classification"] == "ambiguous_requires_metadata"
    assert pd.isna(c3["potentially_eligible_stocks_2018"])


def test_fewer_than_six_static_stocks_is_technically_insufficient() -> None:
    inventory = build_inventory(sample_stocks().iloc[:5])
    c3 = inventory[inventory["taxonomy_level"].eq("C3")].iloc[0]
    assert c3["technical_classification"] == "technically_insufficient"
