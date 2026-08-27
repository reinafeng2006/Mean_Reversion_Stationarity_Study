"""Outcome-blind Stage VIII industry assignment protocol."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

ASSIGNMENT_NAMESPACE = "cross_industry_extension_v1_20260827"
EXTERNAL_ELIGIBLE_COUNT = 25
HELD_OUT_COUNT = 7
DEVELOPMENT_COUNT = 18
PATH_COLUMNS = ["c1_name", "c2_name", "c3_name"]
ALLOWED_CLASSIFICATIONS = {
    "ELIGIBLE_EXTERNAL",
    "PHARMA_DEVELOPMENT_REFERENCE",
}


def canonical_key(frame: pd.DataFrame) -> pd.Series:
    """Return the frozen canonical C1/C2/C3 key."""

    return frame[PATH_COLUMNS].astype(str).agg("/".join, axis=1)


def assignment_digest(key: str) -> str:
    """Hash a canonical key using the frozen namespace and concatenation rule."""

    payload = f"{ASSIGNMENT_NAMESPACE}{key}".encode()
    return hashlib.sha256(payload).hexdigest()


def assign_industries(
    inventory: pd.DataFrame,
    *,
    held_out_count: int = HELD_OUT_COUNT,
    expected_external_count: int | None = EXTERNAL_ELIGIBLE_COUNT,
) -> pd.DataFrame:
    """Assign eligible C3 paths using technical metadata and frozen hash ranking."""

    required = {*PATH_COLUMNS, "technical_classification"}
    missing = required - set(inventory.columns)
    if missing:
        raise ValueError(f"Inventory missing required columns: {sorted(missing)}")

    selected = inventory[
        inventory["technical_classification"].isin(ALLOWED_CLASSIFICATIONS)
    ].copy()
    external = selected[
        selected["technical_classification"].eq("ELIGIBLE_EXTERNAL")
    ].copy()
    pharma = selected[
        selected["technical_classification"].eq("PHARMA_DEVELOPMENT_REFERENCE")
    ].copy()

    if expected_external_count is not None and len(external) != expected_external_count:
        raise ValueError(
            f"Expected {expected_external_count} eligible external paths, got "
            f"{len(external)}"
        )
    if len(pharma) != 1:
        raise ValueError(f"Expected one pharma reference path, got {len(pharma)}")

    external["canonical_key"] = canonical_key(external)
    if external["canonical_key"].duplicated().any():
        raise ValueError("Eligible external canonical keys must be unique")
    external["assignment_sha256"] = external["canonical_key"].map(assignment_digest)

    c1_sizes = external.groupby("c1_name")["canonical_key"].transform("size")
    external["allocation_pool"] = c1_sizes.map(
        lambda size: "multi_c3_c1" if size > 1 else "singleton_c1"
    )

    multi = external[external["allocation_pool"].eq("multi_c3_c1")]
    multi_winners = (
        multi.sort_values(["c1_name", "assignment_sha256", "canonical_key"])
        .groupby("c1_name", sort=True)
        .head(1)
    )
    if len(multi_winners) > held_out_count:
        raise ValueError("Multi-C3 C1 allocation exceeds held-out target")

    remaining = held_out_count - len(multi_winners)
    singleton = external[external["allocation_pool"].eq("singleton_c1")].sort_values(
        ["assignment_sha256", "canonical_key"]
    )
    if len(singleton) < remaining:
        raise ValueError("Insufficient singleton C1 paths to fill held-out target")
    singleton_winners = singleton.head(remaining)
    held_out_keys = set(multi_winners["canonical_key"]) | set(
        singleton_winners["canonical_key"]
    )

    external["sample_role"] = external["canonical_key"].map(
        lambda key: (
            "held_out_external" if key in held_out_keys else "development_external"
        )
    )
    external["allocation_stage"] = external.apply(
        lambda row: (
            "multi_c3_c1_first_pass"
            if row["sample_role"] == "held_out_external"
            and row["allocation_pool"] == "multi_c3_c1"
            else "singleton_fill"
            if row["sample_role"] == "held_out_external"
            else "development_remainder"
        ),
        axis=1,
    )

    pharma["canonical_key"] = canonical_key(pharma)
    pharma["assignment_sha256"] = pd.NA
    pharma["allocation_pool"] = "pharma_reference"
    pharma["sample_role"] = "pharma_discovery_reference"
    pharma["allocation_stage"] = "excluded_from_external_split"

    result = pd.concat([external, pharma], ignore_index=True)
    result["assignment_namespace"] = ASSIGNMENT_NAMESPACE
    result["assignment_outcome_blind"] = True
    result = result.sort_values(
        ["sample_role", "c1_name", "c2_name", "c3_name"]
    ).reset_index(drop=True)
    validate_assignment(result, held_out_count=held_out_count)
    return result


def validate_assignment(
    assignment: pd.DataFrame, *, held_out_count: int = HELD_OUT_COUNT
) -> None:
    """Validate frozen counts and C1 allocation invariants."""

    external = assignment[
        assignment["sample_role"].isin(["development_external", "held_out_external"])
    ]
    held_out = external[external["sample_role"].eq("held_out_external")]
    development = external[external["sample_role"].eq("development_external")]
    if len(held_out) != held_out_count:
        raise ValueError("Held-out count does not match the frozen target")
    if (
        len(external) == EXTERNAL_ELIGIBLE_COUNT
        and len(development) != DEVELOPMENT_COUNT
    ):
        raise ValueError("Development count does not match the frozen target")

    c1_counts = external.groupby("c1_name").size()
    for c1_name in c1_counts[c1_counts.gt(1)].index:
        c1_held_out = held_out[held_out["c1_name"].eq(c1_name)]
        c1_development = development[development["c1_name"].eq(c1_name)]
        if len(c1_held_out) != 1 or c1_development.empty:
            raise ValueError(f"Invalid multi-C3 C1 allocation for {c1_name}")


def build_assignment(
    inventory_path: Path, parquet_path: Path, csv_path: Path
) -> pd.DataFrame:
    """Build and atomically persist the frozen technical assignment."""

    inventory = pd.read_csv(inventory_path)
    assignment = assign_industries(inventory)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    parquet_tmp = parquet_path.with_suffix(".tmp.parquet")
    csv_tmp = csv_path.with_suffix(".tmp.csv")
    assignment.to_parquet(parquet_tmp, index=False)
    assignment.to_csv(csv_tmp, index=False)
    parquet_tmp.replace(parquet_path)
    csv_tmp.replace(csv_path)
    return assignment


def main() -> None:
    """Build the frozen split from the completed technical inventory."""

    root = Path(__file__).resolve().parents[2]
    assignment = build_assignment(
        root / "outputs/diagnostics/cross_industry/completed_industry_inventory.csv",
        root / "data/intermediate/cross_industry/industry_assignment.parquet",
        root / "outputs/diagnostics/cross_industry/frozen_industry_split.csv",
    )
    print(assignment["sample_role"].value_counts().to_string())


if __name__ == "__main__":
    main()
