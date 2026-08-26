from __future__ import annotations

import numpy as np
import pandas as pd

from core.pair_selection import (
    calculate_pair_correlations,
    deduplicate_directed_selections,
    rank_top_k,
    select_candidate_pairs,
)


def _feature_rows(
    ticker: str,
    dates: list[str],
    returns: list[float | None],
) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(dates),
            "ticker": ticker,
            "log_return": returns,
            "log_price": np.arange(len(dates), dtype=float),
        }
    )


def test_formation_isolation_prevents_oos_leakage() -> None:
    dates = ["2020-01-01", "2020-01-02", "2020-01-03", "2021-01-01"]
    features = pd.concat(
        [
            _feature_rows("A", dates, [1.0, 2.0, 3.0, 100.0]),
            _feature_rows("B", dates, [2.0, 4.0, 6.0, -100.0]),
        ],
        ignore_index=True,
    )

    result = select_candidate_pairs(
        features,
        ["A", "B"],
        pd.Timestamp("2020-01-01"),
        pd.Timestamp("2020-12-31"),
        top_k=1,
    )

    assert result.candidates.loc[0, "return_correlation"] == 1.0
    assert result.candidates.loc[0, "n_return_overlap"] == 3


def test_pairwise_alignment_counts_only_joint_observations() -> None:
    features = pd.concat(
        [
            _feature_rows(
                "A", ["2020-01-01", "2020-01-02", "2020-01-03"], [1.0, 2.0, 3.0]
            ),
            _feature_rows(
                "B", ["2020-01-02", "2020-01-03", "2020-01-04"], [4.0, 6.0, 8.0]
            ),
        ],
        ignore_index=True,
    )

    pairs = calculate_pair_correlations(features, ["A", "B"])

    assert pairs.loc[0, "n_return_overlap"] == 2
    assert np.isclose(pairs.loc[0, "return_correlation"], 1.0)


def test_top_k_uses_deterministic_ticker_tie_break() -> None:
    all_pairs = pd.DataFrame(
        {
            "ticker_y": ["A", "A", "A"],
            "ticker_x": ["B", "C", "D"],
            "return_correlation": [0.8, 0.8, 0.7],
            "n_return_overlap": [10, 10, 10],
            "correlation_status": ["ok", "ok", "ok"],
        }
    )

    ranked = rank_top_k(all_pairs, ["A", "B", "C", "D"], top_k=2)
    selected_by_a = ranked.loc[ranked["selector_ticker"] == "A"]

    assert selected_by_a["neighbor_ticker"].tolist() == ["B", "C"]
    assert selected_by_a["neighbor_rank"].tolist() == [1, 2]


def test_undirected_union_deduplicates_and_preserves_direction_flags() -> None:
    all_pairs = pd.DataFrame(
        {
            "ticker_y": ["A"],
            "ticker_x": ["B"],
            "return_correlation": [0.5],
            "n_return_overlap": [20],
        }
    )
    directed = pd.DataFrame(
        {
            "selector_ticker": ["A", "B"],
            "neighbor_ticker": ["B", "A"],
            "neighbor_rank": [1, 2],
            "return_correlation": [0.5, 0.5],
            "n_return_overlap": [20, 20],
        }
    )

    candidates = deduplicate_directed_selections(directed, all_pairs)

    assert len(candidates) == 1
    assert candidates.loc[0, "ticker_y"] == "A"
    assert candidates.loc[0, "ticker_x"] == "B"
    assert bool(candidates.loc[0, "y_selected_x"])
    assert bool(candidates.loc[0, "x_selected_y"])


def test_candidate_selection_is_deterministic() -> None:
    dates = pd.date_range("2020-01-01", periods=8).strftime("%Y-%m-%d").tolist()
    features = pd.concat(
        [
            _feature_rows("A", dates, list(range(8))),
            _feature_rows("B", dates, list(range(8))),
            _feature_rows("C", dates, list(reversed(range(8)))),
        ],
        ignore_index=True,
    )
    arguments = (
        features,
        ["A", "B", "C"],
        pd.Timestamp("2020-01-01"),
        pd.Timestamp("2020-12-31"),
    )

    first = select_candidate_pairs(*arguments, top_k=1)
    second = select_candidate_pairs(*arguments, top_k=1)

    pd.testing.assert_frame_equal(first.candidates, second.candidates)
    pd.testing.assert_frame_equal(first.directed_selections, second.directed_selections)
