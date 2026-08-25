"""Formation-only return-correlation candidate selection."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np
import pandas as pd

TOP_K = 5


@dataclass(frozen=True)
class PairSelectionResult:
    """Candidate output plus directed and all-pair diagnostics."""

    candidates: pd.DataFrame
    directed_selections: pd.DataFrame
    all_pair_correlations: pd.DataFrame


def restrict_formation_data(
    features: pd.DataFrame,
    tickers: list[str],
    formation_start: pd.Timestamp,
    formation_end: pd.Timestamp,
) -> pd.DataFrame:
    """Return only requested tickers and inclusive formation dates."""

    start = pd.Timestamp(formation_start)
    end = pd.Timestamp(formation_end)
    return features.loc[
        features["ticker"].isin(tickers)
        & features["date"].between(start, end, inclusive="both")
    ].copy()


def calculate_pair_correlations(
    formation_features: pd.DataFrame,
    eligible_tickers: list[str],
) -> pd.DataFrame:
    """Calculate pairwise-complete Pearson correlations for all unordered pairs."""

    returns = formation_features.pivot(
        index="date", columns="ticker", values="log_return"
    )
    records: list[dict[str, object]] = []
    for ticker_y, ticker_x in combinations(sorted(eligible_tickers), 2):
        aligned = returns.reindex(columns=[ticker_y, ticker_x]).dropna()
        n_overlap = len(aligned)
        correlation = np.nan
        status = "ok"
        if n_overlap < 2:
            status = "insufficient_overlap"
        elif aligned[ticker_y].nunique() < 2 or aligned[ticker_x].nunique() < 2:
            status = "undefined_constant_return"
        else:
            correlation = float(aligned[ticker_y].corr(aligned[ticker_x]))
            if not np.isfinite(correlation):
                status = "non_finite_correlation"
        records.append(
            {
                "ticker_y": ticker_y,
                "ticker_x": ticker_x,
                "return_correlation": correlation,
                "n_return_overlap": n_overlap,
                "correlation_status": status,
            }
        )
    return pd.DataFrame(records)


def rank_top_k(
    all_pairs: pd.DataFrame,
    eligible_tickers: list[str],
    top_k: int = TOP_K,
) -> pd.DataFrame:
    """Rank finite neighbors by (-correlation, neighbor ticker)."""

    directed: list[dict[str, object]] = []
    valid = all_pairs[np.isfinite(all_pairs["return_correlation"])].copy()
    for ticker in sorted(eligible_tickers):
        left = valid.loc[valid["ticker_y"] == ticker].rename(
            columns={"ticker_x": "neighbor_ticker"}
        )
        right = valid.loc[valid["ticker_x"] == ticker].rename(
            columns={"ticker_y": "neighbor_ticker"}
        )
        neighbors = pd.concat(
            [
                left[["neighbor_ticker", "return_correlation", "n_return_overlap"]],
                right[["neighbor_ticker", "return_correlation", "n_return_overlap"]],
            ],
            ignore_index=True,
        ).sort_values(
            ["return_correlation", "neighbor_ticker"],
            ascending=[False, True],
            kind="mergesort",
        )
        for rank, row in enumerate(neighbors.head(top_k).itertuples(index=False), 1):
            directed.append(
                {
                    "selector_ticker": ticker,
                    "neighbor_ticker": row.neighbor_ticker,
                    "neighbor_rank": rank,
                    "return_correlation": row.return_correlation,
                    "n_return_overlap": row.n_return_overlap,
                }
            )
    return pd.DataFrame(directed)


def deduplicate_directed_selections(
    directed: pd.DataFrame,
    all_pairs: pd.DataFrame,
) -> pd.DataFrame:
    """Create the undirected union and preserve both directed selection flags."""

    if directed.empty:
        return pd.DataFrame(
            columns=[
                "ticker_y",
                "ticker_x",
                "return_correlation",
                "n_return_overlap",
                "y_selected_x",
                "x_selected_y",
                "y_neighbor_rank",
                "x_neighbor_rank",
            ]
        )
    flags: dict[tuple[str, str], dict[str, object]] = {}
    for row in directed.itertuples(index=False):
        ticker_y, ticker_x = sorted([row.selector_ticker, row.neighbor_ticker])
        entry = flags.setdefault(
            (ticker_y, ticker_x),
            {
                "ticker_y": ticker_y,
                "ticker_x": ticker_x,
                "y_selected_x": False,
                "x_selected_y": False,
                "y_neighbor_rank": pd.NA,
                "x_neighbor_rank": pd.NA,
            },
        )
        if row.selector_ticker == ticker_y:
            entry["y_selected_x"] = True
            entry["y_neighbor_rank"] = row.neighbor_rank
        else:
            entry["x_selected_y"] = True
            entry["x_neighbor_rank"] = row.neighbor_rank
    candidates = pd.DataFrame(flags.values())
    candidates = candidates.merge(
        all_pairs[
            ["ticker_y", "ticker_x", "return_correlation", "n_return_overlap"]
        ],
        on=["ticker_y", "ticker_x"],
        how="left",
        validate="one_to_one",
    )
    columns = [
        "ticker_y",
        "ticker_x",
        "return_correlation",
        "n_return_overlap",
        "y_selected_x",
        "x_selected_y",
        "y_neighbor_rank",
        "x_neighbor_rank",
    ]
    return candidates[columns].sort_values(["ticker_y", "ticker_x"]).reset_index(
        drop=True
    )


def select_candidate_pairs(
    features: pd.DataFrame,
    eligible_tickers: list[str],
    formation_start: pd.Timestamp,
    formation_end: pd.Timestamp,
    top_k: int = TOP_K,
) -> PairSelectionResult:
    """Run deterministic formation-only candidate selection for one window."""

    tickers = sorted(set(eligible_tickers))
    formation = restrict_formation_data(
        features, tickers, formation_start, formation_end
    )
    all_pairs = calculate_pair_correlations(formation, tickers)
    directed = rank_top_k(all_pairs, tickers, top_k=top_k)
    candidates = deduplicate_directed_selections(directed, all_pairs)
    return PairSelectionResult(candidates, directed, all_pairs)
