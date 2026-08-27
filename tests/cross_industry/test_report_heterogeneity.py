import numpy as np
import pandas as pd

from cross_industry.heterogeneity import DESCRIPTORS, HETEROGENEITY_METRICS, OUTCOMES
from cross_industry.report_heterogeneity import build_report, descriptive_ranks


def test_descriptive_ranks_preserve_all_industries() -> None:
    frame = pd.DataFrame(
        {
            "c1_name": [f"c1-{index}" for index in range(18)],
            "c2_name": "c2",
            "c3_name": "c3",
            **{outcome: np.arange(18, dtype=float) for outcome in OUTCOMES},
        }
    )
    result = descriptive_ranks(frame)
    assert len(result) == 18
    assert result["c1_name"].nunique() == 18
    assert all(f"{outcome}_descriptive_rank" in result for outcome in OUTCOMES)


def test_report_gate_does_not_authorize_model() -> None:
    industry = pd.DataFrame(
        {
            **{descriptor: np.arange(18, dtype=float) for descriptor in DESCRIPTORS},
            **{outcome: np.arange(18, dtype=float) for outcome in OUTCOMES},
        }
    )
    metrics = list(dict.fromkeys([*DESCRIPTORS, *HETEROGENEITY_METRICS]))
    distributions = pd.DataFrame(
        {
            "metric": metrics,
            "minimum": 0.0,
            "median": 0.5,
            "maximum": 1.0,
        }
    )
    associations = pd.DataFrame(
        [
            {"descriptor": descriptor, "outcome": outcome, "spearman_rho": 0.5}
            for descriptor in DESCRIPTORS
            for outcome in OUTCOMES
        ]
    )
    _, gate = build_report(industry, distributions, associations)
    assert gate["stage_viii_c_status"] == "YELLOW_RESEARCHER_DECISION_REQUIRED"
    assert gate["held_out_industries_inspected"] == 0
    assert gate["model_implemented"] is False
