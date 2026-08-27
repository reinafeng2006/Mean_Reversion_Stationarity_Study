from __future__ import annotations

import pandas as pd

from cross_industry.sampling_protocol import (
    ASSIGNMENT_NAMESPACE,
    assign_industries,
    assignment_digest,
)


def sample_inventory() -> pd.DataFrame:
    paths = [
        ("A", "A1", "A1a", "ELIGIBLE_EXTERNAL"),
        ("A", "A2", "A2a", "ELIGIBLE_EXTERNAL"),
        ("B", "B1", "B1a", "ELIGIBLE_EXTERNAL"),
        ("B", "B2", "B2a", "ELIGIBLE_EXTERNAL"),
        ("C", "C1", "C1a", "ELIGIBLE_EXTERNAL"),
        ("D", "D1", "D1a", "ELIGIBLE_EXTERNAL"),
        ("P", "P1", "P1a", "PHARMA_DEVELOPMENT_REFERENCE"),
    ]
    return pd.DataFrame(
        paths,
        columns=["c1_name", "c2_name", "c3_name", "technical_classification"],
    )


def test_frozen_digest_concatenates_namespace_and_key() -> None:
    expected = (
        __import__("hashlib")
        .sha256(f"{ASSIGNMENT_NAMESPACE}A/A1/A1a".encode())
        .hexdigest()
    )
    assert assignment_digest("A/A1/A1a") == expected


def test_assignment_is_deterministic_and_c1_aware() -> None:
    inventory = sample_inventory()
    first = assign_industries(inventory, held_out_count=3, expected_external_count=6)
    second = assign_industries(
        inventory.sample(frac=1, random_state=7),
        held_out_count=3,
        expected_external_count=6,
    )
    columns = ["canonical_key", "sample_role", "allocation_stage"]
    pd.testing.assert_frame_equal(
        first[columns].sort_values("canonical_key").reset_index(drop=True),
        second[columns].sort_values("canonical_key").reset_index(drop=True),
    )
    external = first[first["sample_role"].ne("pharma_discovery_reference")]
    held_out = external[external["sample_role"].eq("held_out_external")]
    assert len(held_out) == 3
    assert set(held_out["c1_name"]) >= {"A", "B"}
    assert len(held_out[held_out["c1_name"].eq("A")]) == 1
    assert len(held_out[held_out["c1_name"].eq("B")]) == 1
    assert len(held_out[held_out["c1_name"].isin(["C", "D"])]) == 1


def test_assignment_contains_no_empirical_outcome_fields() -> None:
    assignment = assign_industries(
        sample_inventory(), held_out_count=3, expected_external_count=6
    )
    prohibited = {
        "return",
        "correlation",
        "engle_granger",
        "adf",
        "spread",
        "survival",
        "z_score",
        "pnl",
        "sharpe",
        "turnover",
        "beta_drift",
    }
    assert prohibited.isdisjoint(assignment.columns)
