"""Reconcile Stage VIII-A samples, parameters, provenance, and leakage boundaries."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from cross_industry.access_control import load_frozen_assignment, select_scope

PATH_COLUMNS = ["c1_name", "c2_name", "c3_name"]
PAIR_KEYS = [*PATH_COLUMNS, "trading_window", "ticker_y", "ticker_x"]


def _identifiers(frame: pd.DataFrame) -> set[tuple[object, ...]]:
    return set(frame[PAIR_KEYS].itertuples(index=False, name=None))


def audit_artifacts(
    assignment: pd.DataFrame,
    split_sha256: str,
    stage_i: pd.DataFrame,
    stage_ii: pd.DataFrame,
    stage_iii: pd.DataFrame,
    performance: pd.DataFrame,
) -> dict[str, object]:
    """Return a strict non-mutating Stage VIII-A reconciliation audit."""

    development = select_scope(
        assignment, "external_development", split_sha256=split_sha256
    )
    development_paths = set(
        development[PATH_COLUMNS].itertuples(index=False, name=None)
    )
    results: dict[str, object] = {
        "development_industries_expected": 18,
        "held_out_industries_inspected": 0,
        "complete_years_only": True,
        "stage_i_selected_reconciles_stage_ii": False,
        "stage_ii_reconciles_stage_iii": False,
        "stage_iii_reconciles_stage_iv": False,
        "formation_parameters_reconcile": False,
    }
    for label, frame in [
        ("stage_i", stage_i),
        ("stage_ii", stage_ii),
        ("stage_iii", stage_iii),
        ("performance", performance),
    ]:
        if frame.duplicated(PAIR_KEYS).any():
            raise ValueError(f"{label} contains duplicate pair-window identifiers")
        paths = set(frame[PATH_COLUMNS].itertuples(index=False, name=None))
        if not paths.issubset(development_paths):
            raise ValueError(f"{label} includes non-development industry")
        years = set(frame["trading_window"].astype(str))
        if not years.issubset({str(year) for year in range(2018, 2026)}):
            raise ValueError(f"{label} contains non-complete-year window")

    selected = stage_i[
        stage_i["selected_stationary_baseline"].astype("boolean").fillna(False)
    ]
    if _identifiers(selected) != _identifiers(stage_ii):
        raise ValueError("Stage-I selected identifiers do not reconcile to Stage II")
    if _identifiers(stage_ii) != _identifiers(stage_iii):
        raise ValueError("Stage II identifiers do not reconcile to Stage III")
    if _identifiers(stage_iii) != _identifiers(performance):
        raise ValueError("Stage III identifiers do not reconcile to Stage IV")

    coefficients = selected[PAIR_KEYS + ["alpha", "beta"]].merge(
        performance[PAIR_KEYS + ["alpha_IS", "beta_IS"]],
        on=PAIR_KEYS,
        validate="one_to_one",
    )
    if not np.allclose(coefficients["alpha"], coefficients["alpha_IS"], equal_nan=True):
        raise ValueError("Formation alpha changed downstream")
    if not np.allclose(coefficients["beta"], coefficients["beta_IS"], equal_nan=True):
        raise ValueError("Formation beta changed downstream")

    results.update(
        development_industries_observed=int(
            stage_i[PATH_COLUMNS].drop_duplicates().shape[0]
        ),
        stage_i_candidates=len(stage_i),
        stage_i_selected=len(selected),
        stage_ii_pair_windows=len(stage_ii),
        stage_iii_pair_windows=len(stage_iii),
        stage_iv_pair_windows=len(performance),
        stage_i_selected_reconciles_stage_ii=True,
        stage_ii_reconciles_stage_iii=True,
        stage_iii_reconciles_stage_iv=True,
        formation_parameters_reconcile=True,
    )
    return results


def render_report(audit: dict[str, object]) -> str:
    return f"""# Stage VIII-A Leakage and Reconciliation Audit

- Expected development industries: {audit["development_industries_expected"]}.
- Observed development industries: {audit["development_industries_observed"]}.
- Held-out industries inspected: {audit["held_out_industries_inspected"]}.
- Stage-I candidates: {audit["stage_i_candidates"]:,}.
- Stage-I selected / Stage-II rows: {audit["stage_i_selected"]:,} / {audit["stage_ii_pair_windows"]:,}.
- Stage-III / Stage-IV rows: {audit["stage_iii_pair_windows"]:,} / {audit["stage_iv_pair_windows"]:,}.
- Complete 2018–2025 windows only: {audit["complete_years_only"]}.
- Pair identifiers reconcile across stages: {audit["stage_i_selected_reconciles_stage_ii"] and audit["stage_ii_reconciles_stage_iii"] and audit["stage_iii_reconciles_stage_iv"]}.
- Formation alpha/beta reconcile exactly downstream: {audit["formation_parameters_reconcile"]}.

No held-out outcome entered execution, aggregation, classification, or reporting.
"""


def run_repository(root: Path = Path(".")) -> dict[str, object]:
    assignment, manifest = load_frozen_assignment(
        root / "outputs/diagnostics/cross_industry/frozen_industry_split.csv",
        root / "outputs/diagnostics/cross_industry/frozen_industry_split_manifest.json",
    )
    intermediate = root / "data/intermediate/cross_industry/stage_viii_a"
    audit = audit_artifacts(
        assignment,
        str(manifest["split_sha256"]),
        pd.read_parquet(intermediate / "pair_stationarity.parquet"),
        pd.read_parquet(intermediate / "oos_persistence.parquet"),
        pd.read_parquet(intermediate / "instability.parquet"),
        pd.read_parquet(
            root
            / "data/processed/cross_industry/stage_viii_a_pair_window_performance.parquet"
        ),
    )
    diagnostics = root / "outputs/diagnostics/cross_industry"
    (diagnostics / "stage_viii_a_audit.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf-8"
    )
    (diagnostics / "stage_viii_a_leakage_audit.md").write_text(
        render_report(audit), encoding="utf-8"
    )
    return audit


def main() -> None:
    print(json.dumps(run_repository(), indent=2))


if __name__ == "__main__":
    main()
