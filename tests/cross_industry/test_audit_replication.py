from __future__ import annotations

import pandas as pd

from cross_industry.audit_replication import audit_artifacts
from cross_industry.sampling_protocol import assign_industries


def test_audit_reconciles_identifiers_and_coefficients() -> None:
    paths = []
    for index in range(25):
        c1 = f"C{index // 2:02d}" if index < 12 else f"S{index:02d}"
        paths.append((c1, f"C2-{index}", f"C3-{index}", "ELIGIBLE_EXTERNAL"))
    paths.append(("P", "P2", "P3", "PHARMA_DEVELOPMENT_REFERENCE"))
    assignment = assign_industries(
        pd.DataFrame(
            paths,
            columns=["c1_name", "c2_name", "c3_name", "technical_classification"],
        )
    )
    path = assignment.loc[
        assignment["sample_role"].eq("development_external"),
        ["c1_name", "c2_name", "c3_name"],
    ].iloc[0]
    base = {
        **path.to_dict(),
        "trading_window": "2018",
        "ticker_y": "000001.SZ",
        "ticker_x": "000002.SZ",
    }
    stage_i = pd.DataFrame(
        [{**base, "selected_stationary_baseline": True, "alpha": 1.0, "beta": 2.0}]
    )
    stage_ii = pd.DataFrame([base])
    stage_iii = pd.DataFrame([base])
    performance = pd.DataFrame([{**base, "alpha_IS": 1.0, "beta_IS": 2.0}])
    result = audit_artifacts(
        assignment, "fixture", stage_i, stage_ii, stage_iii, performance
    )
    assert result["held_out_industries_inspected"] == 0
    assert result["formation_parameters_reconcile"] is True
