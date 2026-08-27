"""Fail-closed access controls for Stage VIII industry assignments."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import pandas as pd

from cross_industry.sampling_protocol import (
    ASSIGNMENT_NAMESPACE,
    DEVELOPMENT_COUNT,
    EXTERNAL_ELIGIBLE_COUNT,
    HELD_OUT_COUNT,
    assignment_digest,
)

Scope = Literal["external_development", "loio_development", "held_out_validation"]
EXPECTED_ROLES = {
    "development_external": DEVELOPMENT_COUNT,
    "held_out_external": HELD_OUT_COUNT,
    "pharma_discovery_reference": 1,
}


class ProtectedOutcomeAccessError(PermissionError):
    """Raised when code attempts to cross the sealed held-out boundary."""


@dataclass(frozen=True)
class HeldOutAuthorization:
    """Explicit authorization bound to one immutable split artifact."""

    authorization_id: str
    authorized_by: str
    assignment_namespace: str
    split_sha256: str
    purpose: str = "final_external_validation"


def file_sha256(path: Path) -> str:
    """Return the lowercase SHA-256 digest of a file."""

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_frozen_assignment(assignment: pd.DataFrame) -> None:
    """Validate assignment provenance, roles, hashes, and sealed counts."""

    required = {
        "c1_name",
        "c2_name",
        "c3_name",
        "canonical_key",
        "assignment_sha256",
        "sample_role",
        "assignment_namespace",
        "assignment_outcome_blind",
    }
    missing = required - set(assignment.columns)
    if missing:
        raise ValueError(f"Assignment missing required columns: {sorted(missing)}")
    if len(assignment) != EXTERNAL_ELIGIBLE_COUNT + 1:
        raise ValueError("Frozen assignment must contain 25 external paths and Pharma")
    if assignment["canonical_key"].duplicated().any():
        raise ValueError("Canonical industry paths must be unique")
    if not assignment["assignment_namespace"].eq(ASSIGNMENT_NAMESPACE).all():
        raise ValueError("Assignment namespace does not match the frozen protocol")
    outcome_blind = assignment["assignment_outcome_blind"].astype(str).str.lower()
    if not outcome_blind.eq("true").all():
        raise ValueError("Assignment is not marked outcome-blind")
    if assignment["sample_role"].value_counts().to_dict() != EXPECTED_ROLES:
        raise ValueError("Frozen assignment role counts do not reconcile")

    external = assignment[assignment["sample_role"].ne("pharma_discovery_reference")]
    expected_hashes = external["canonical_key"].map(assignment_digest)
    if not external["assignment_sha256"].eq(expected_hashes).all():
        raise ValueError("One or more external assignment hashes are invalid")


def load_frozen_assignment(
    assignment_path: Path, manifest_path: Path
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Load a frozen split only after verifying its manifest-bound digest."""

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    actual_hash = file_sha256(assignment_path)
    if manifest.get("split_sha256") != actual_hash:
        raise ValueError("Frozen split hash does not match its manifest")
    if manifest.get("assignment_namespace") != ASSIGNMENT_NAMESPACE:
        raise ValueError("Manifest namespace does not match the frozen protocol")
    assignment = pd.read_csv(assignment_path)
    validate_frozen_assignment(assignment)
    return assignment, manifest


def select_scope(
    assignment: pd.DataFrame,
    scope: Scope,
    *,
    split_sha256: str,
    authorization: HeldOutAuthorization | None = None,
) -> pd.DataFrame:
    """Return an authorized research scope and fail closed for held-out access."""

    validate_frozen_assignment(assignment)
    if scope == "external_development":
        roles = ["development_external"]
    elif scope == "loio_development":
        roles = ["development_external", "pharma_discovery_reference"]
    elif scope == "held_out_validation":
        if authorization is None:
            raise ProtectedOutcomeAccessError(
                "Held-out outcomes require explicit final-validation authorization"
            )
        if (
            authorization.assignment_namespace != ASSIGNMENT_NAMESPACE
            or authorization.split_sha256 != split_sha256
            or authorization.purpose != "final_external_validation"
            or not authorization.authorization_id.strip()
            or not authorization.authorized_by.strip()
        ):
            raise ProtectedOutcomeAccessError(
                "Held-out authorization is invalid or bound to another split"
            )
        roles = ["held_out_external"]
    else:
        raise ValueError(f"Unknown assignment scope: {scope}")
    return assignment[assignment["sample_role"].isin(roles)].copy()
