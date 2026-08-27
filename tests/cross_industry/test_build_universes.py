from __future__ import annotations

import pandas as pd

from cross_industry.build_universes import build_development_inputs
from cross_industry.sampling_protocol import assign_industries


def fixtures() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    paths = []
    for index in range(25):
        c1 = f"C{index // 2:02d}" if index < 12 else f"S{index:02d}"
        paths.append((c1, f"C2-{index}", f"C3-{index}", "ELIGIBLE_EXTERNAL"))
    paths.append(("P", "P2", "P3", "PHARMA_DEVELOPMENT_REFERENCE"))
    inventory = pd.DataFrame(
        paths,
        columns=["c1_name", "c2_name", "c3_name", "technical_classification"],
    )
    assignment = assign_industries(inventory)
    metadata = assignment[["c1_name", "c2_name", "c3_name"]].copy()
    metadata["ticker"] = [f"{index:06d}.SZ" for index in range(len(metadata))]
    metadata["sina_available"] = True
    metadata["provider"] = "sina"
    metadata["adjustment"] = "qfq"
    eligibility = metadata[["ticker", "c1_name", "c2_name", "c3_name"]].copy()
    eligibility["window"] = 2018
    return metadata, eligibility, assignment


def test_build_inputs_include_only_external_development_paths() -> None:
    metadata, eligibility, assignment = fixtures()
    universe, windows = build_development_inputs(
        metadata, eligibility, assignment, split_sha256="fixture"
    )
    development_paths = assignment.loc[
        assignment["sample_role"].eq("development_external"),
        ["c1_name", "c2_name", "c3_name"],
    ]
    assert len(universe) == 18
    assert len(windows) == 18
    assert (
        universe[["c1_name", "c2_name", "c3_name"]]
        .merge(development_paths, how="left", indicator=True)["_merge"]
        .eq("both")
        .all()
    )


def test_build_inputs_reject_provider_drift() -> None:
    metadata, eligibility, assignment = fixtures()
    development_key = assignment.loc[
        assignment["sample_role"].eq("development_external"),
        ["c1_name", "c2_name", "c3_name"],
    ].iloc[0]
    mask = metadata[["c1_name", "c2_name", "c3_name"]].eq(development_key).all(axis=1)
    metadata.loc[mask, "provider"] = "other"
    try:
        build_development_inputs(
            metadata, eligibility, assignment, split_sha256="fixture"
        )
    except ValueError as exc:
        assert "Sina" in str(exc)
    else:
        raise AssertionError("Provider drift was not rejected")
