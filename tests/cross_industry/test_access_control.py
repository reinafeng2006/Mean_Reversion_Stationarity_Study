from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from cross_industry.access_control import (
    HeldOutAuthorization,
    ProtectedOutcomeAccessError,
    file_sha256,
    load_frozen_assignment,
    select_scope,
    validate_frozen_assignment,
)
from cross_industry.sampling_protocol import ASSIGNMENT_NAMESPACE, assign_industries


def frozen_assignment() -> pd.DataFrame:
    rows = []
    for index in range(25):
        c1 = f"C{index // 2:02d}" if index < 12 else f"S{index:02d}"
        rows.append((c1, f"C2-{index}", f"C3-{index}", "ELIGIBLE_EXTERNAL"))
    rows.append(("P", "P2", "P3", "PHARMA_DEVELOPMENT_REFERENCE"))
    inventory = pd.DataFrame(
        rows,
        columns=["c1_name", "c2_name", "c3_name", "technical_classification"],
    )
    return assign_industries(inventory)


def test_development_scopes_exclude_held_out() -> None:
    assignment = frozen_assignment()
    external = select_scope(assignment, "external_development", split_sha256="x")
    loio = select_scope(assignment, "loio_development", split_sha256="x")
    assert external["sample_role"].value_counts().to_dict() == {
        "development_external": 18
    }
    assert loio["sample_role"].value_counts().to_dict() == {
        "development_external": 18,
        "pharma_discovery_reference": 1,
    }


def test_held_out_scope_fails_closed_without_authorization() -> None:
    with pytest.raises(ProtectedOutcomeAccessError):
        select_scope(frozen_assignment(), "held_out_validation", split_sha256="split")


def test_held_out_authorization_is_bound_to_exact_split() -> None:
    authorization = HeldOutAuthorization(
        authorization_id="researcher-decision-1",
        authorized_by="researcher",
        assignment_namespace=ASSIGNMENT_NAMESPACE,
        split_sha256="different",
    )
    with pytest.raises(ProtectedOutcomeAccessError):
        select_scope(
            frozen_assignment(),
            "held_out_validation",
            split_sha256="split",
            authorization=authorization,
        )


def test_manifest_detects_split_mutation(tmp_path: Path) -> None:
    split = tmp_path / "split.csv"
    manifest = tmp_path / "manifest.json"
    frozen_assignment().to_csv(split, index=False)
    manifest.write_text(
        json.dumps(
            {
                "assignment_namespace": ASSIGNMENT_NAMESPACE,
                "split_sha256": file_sha256(split),
            }
        ),
        encoding="utf-8",
    )
    loaded, _ = load_frozen_assignment(split, manifest)
    validate_frozen_assignment(loaded)
    split.write_text(split.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="hash"):
        load_frozen_assignment(split, manifest)
