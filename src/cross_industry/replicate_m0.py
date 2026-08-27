"""Run the frozen M0 pipeline independently by development industry."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from core.baseline_strategy import run_stage_iv
from core.instability import run_stage_iii
from core.oos_persistence import run_stage_ii
from core.stationarity import run_stage_i

PATH_COLUMNS = ["c1_name", "c2_name", "c3_name"]
COMPLETE_YEARS = tuple(range(2018, 2026))


def core_eligibility(eligibility: pd.DataFrame) -> pd.DataFrame:
    """Translate technical eligibility to the unchanged core window interface."""

    required = {"ticker", "window", "potentially_eligible", *PATH_COLUMNS}
    missing = required - set(eligibility.columns)
    if missing:
        raise ValueError(f"Eligibility missing columns: {sorted(missing)}")
    frame = eligibility[eligibility["window"].isin(COMPLETE_YEARS)].copy()
    year = frame["window"].astype(int)
    frame["window_label"] = year.astype(str)
    frame["formation_start"] = pd.to_datetime((year - 3).astype(str) + "-01-01")
    frame["formation_end"] = pd.to_datetime((year - 1).astype(str) + "-12-31")
    frame["trading_start"] = pd.to_datetime(year.astype(str) + "-01-01")
    frame["trading_end"] = pd.to_datetime(year.astype(str) + "-12-31")
    frame["trading_complete"] = True
    frame["window_type"] = "complete_annual_oos"
    frame["eligible_basic"] = (
        frame["potentially_eligible"].astype("boolean").fillna(False)
    )
    if frame.groupby("ticker")["window_label"].nunique().ne(8).any():
        raise ValueError("Every development ticker must retain all eight windows")
    return frame


def checkpoint_key(path: tuple[str, str, str]) -> str:
    """Return a stable filesystem key for one exact C3 path."""

    canonical = "/".join(path)
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def add_path(frame: pd.DataFrame, path: tuple[str, str, str]) -> pd.DataFrame:
    """Attach the authoritative taxonomy path to an output frame."""

    result = frame.copy()
    for column, value in zip(PATH_COLUMNS, path, strict=True):
        result[column] = value
    return result


def atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    """Write a checkpoint atomically."""

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.parquet")
    frame.to_parquet(temporary, index=False)
    temporary.replace(path)


def run_industry(
    features: pd.DataFrame,
    eligibility: pd.DataFrame,
    path: tuple[str, str, str],
) -> dict[str, pd.DataFrame]:
    """Run frozen Stages I-IV for exactly one development C3 path."""

    mask_features = (
        features[PATH_COLUMNS].eq(pd.Series(path, index=PATH_COLUMNS)).all(axis=1)
    )
    mask_eligibility = (
        eligibility[PATH_COLUMNS].eq(pd.Series(path, index=PATH_COLUMNS)).all(axis=1)
    )
    industry_features = features[mask_features].copy()
    industry_eligibility = core_eligibility(eligibility[mask_eligibility])
    allowed = set(industry_eligibility["ticker"])
    if not set(industry_features["ticker"]).issubset(allowed):
        raise ValueError(
            "Industry features include ticker outside industry eligibility"
        )

    stage_i_result = run_stage_i(industry_features, industry_eligibility)
    stage_i = add_path(stage_i_result.candidates, path)
    selected = stage_i["selected_stationary_baseline"].astype("boolean").fillna(False)
    if not selected.any():
        return {
            "stage_i": stage_i,
            "stage_ii": pd.DataFrame(),
            "stage_iii": pd.DataFrame(),
            "paths": pd.DataFrame(),
            "trades": pd.DataFrame(),
            "performance": pd.DataFrame(),
        }

    stage_ii = add_path(
        run_stage_ii(industry_features, stage_i, industry_eligibility), path
    )
    stage_iii = add_path(run_stage_iii(industry_features, stage_ii), path)
    paths, trades, performance = run_stage_iv(industry_features, stage_iii)
    return {
        "stage_i": stage_i,
        "stage_ii": stage_ii,
        "stage_iii": stage_iii,
        "paths": add_path(paths, path),
        "trades": add_path(trades, path) if not trades.empty else trades,
        "performance": add_path(performance, path),
    }


def concatenate(outputs: list[dict[str, pd.DataFrame]], name: str) -> pd.DataFrame:
    """Concatenate non-empty industry outputs deterministically."""

    frames = [output[name] for output in outputs if not output[name].empty]
    if not frames:
        return pd.DataFrame()
    result = pd.concat(frames, ignore_index=True)
    keys = [*PATH_COLUMNS]
    for column in ["trading_window", "ticker_y", "ticker_x", "date"]:
        if column in result.columns:
            keys.append(column)
    return result.sort_values(keys).reset_index(drop=True)


def run_repository(root: Path = Path(".")) -> dict[str, object]:
    """Execute and checkpoint Stage VIII-A for development industries only."""

    features = pd.read_parquet(
        root / "data/processed/cross_industry/development_daily_features.parquet"
    )
    eligibility = pd.read_parquet(
        root
        / "data/intermediate/cross_industry/development_eligibility_by_window.parquet"
    )
    paths = sorted(
        {
            tuple(row)
            for row in eligibility[PATH_COLUMNS]
            .drop_duplicates()
            .itertuples(index=False, name=None)
        }
    )
    if len(paths) != 18:
        raise ValueError("Stage VIII-A requires exactly 18 development industries")

    checkpoint_root = root / "data/intermediate/cross_industry/stage_viii_a/checkpoints"
    names = ["stage_i", "stage_ii", "stage_iii", "paths", "trades", "performance"]
    outputs: list[dict[str, pd.DataFrame]] = []
    for path in paths:
        directory = checkpoint_root / checkpoint_key(path)
        files = {name: directory / f"{name}.parquet" for name in names}
        if all(file.exists() for file in files.values()):
            output = {name: pd.read_parquet(file) for name, file in files.items()}
        else:
            output = run_industry(features, eligibility, path)
            for name, frame in output.items():
                atomic_parquet(frame, files[name])
        outputs.append(output)

    combined = {name: concatenate(outputs, name) for name in names}
    stage_root = root / "data/intermediate/cross_industry/stage_viii_a"
    processed_root = root / "data/processed/cross_industry"
    destinations = {
        "stage_i": stage_root / "pair_stationarity.parquet",
        "stage_ii": stage_root / "oos_persistence.parquet",
        "stage_iii": stage_root / "instability.parquet",
        "paths": stage_root / "strategy_paths.parquet",
        "trades": processed_root / "stage_viii_a_trade_ledger.parquet",
        "performance": processed_root / "stage_viii_a_pair_window_performance.parquet",
    }
    for name, frame in combined.items():
        atomic_parquet(frame, destinations[name])

    sample = pd.DataFrame(
        [
            {
                "c1_name": path[0],
                "c2_name": path[1],
                "c3_name": path[2],
                "stage_i_candidates": len(output["stage_i"]),
                "stage_i_selected": int(
                    output["stage_i"]
                    .get("selected_stationary_baseline", pd.Series(dtype=bool))
                    .sum()
                ),
                "stage_ii_pair_windows": len(output["stage_ii"]),
                "stage_iv_pair_windows": len(output["performance"]),
            }
            for path, output in zip(paths, outputs, strict=True)
        ]
    )
    diagnostics = root / "outputs/diagnostics/cross_industry"
    diagnostics.mkdir(parents=True, exist_ok=True)
    sample.to_csv(diagnostics / "stage_viii_a_sample_accounting.csv", index=False)
    result: dict[str, object] = {
        "industries": len(paths),
        "stage_i_candidates": len(combined["stage_i"]),
        "stage_i_selected": int(
            combined["stage_i"]
            .get("selected_stationary_baseline", pd.Series(dtype=bool))
            .sum()
        ),
        "stage_iv_pair_windows": len(combined["performance"]),
        "held_out_industries": 0,
    }
    (diagnostics / "stage_viii_a_execution_manifest.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    return result


def main() -> None:
    """Run the frozen development-industry M0 replication."""

    print(json.dumps(run_repository(), indent=2))


if __name__ == "__main__":
    main()
