"""Build held-out-safe technical inputs for Stage VIII development work."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from cross_industry.access_control import load_frozen_assignment, select_scope

PATH_COLUMNS = ["c1_name", "c2_name", "c3_name"]


def build_development_inputs(
    security_metadata: pd.DataFrame,
    eligibility: pd.DataFrame,
    assignment: pd.DataFrame,
    *,
    split_sha256: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filter technical inputs to the frozen 18-industry development scope."""

    development = select_scope(
        assignment, "external_development", split_sha256=split_sha256
    )
    paths = development[PATH_COLUMNS].drop_duplicates()
    universe = security_metadata.merge(paths, on=PATH_COLUMNS, how="inner")
    eligible = eligibility.merge(paths, on=PATH_COLUMNS, how="inner")

    if universe["ticker"].duplicated().any():
        raise ValueError("Development-universe tickers must be unique")
    if universe[PATH_COLUMNS].drop_duplicates().shape[0] != 18:
        raise ValueError("Development universe must contain exactly 18 C3 paths")
    if eligible[PATH_COLUMNS].drop_duplicates().shape[0] != 18:
        raise ValueError("Development eligibility must contain exactly 18 C3 paths")
    available_mask = universe["sina_available"].astype("boolean").fillna(False)
    if not universe.loc[available_mask, "provider"].eq("sina").all():
        raise ValueError("Available development members must use Sina")
    if not universe.loc[available_mask, "adjustment"].eq("qfq").all():
        raise ValueError("Available development members must use qfq")

    universe = universe.sort_values(PATH_COLUMNS + ["ticker"]).reset_index(drop=True)
    eligible = eligible.sort_values(PATH_COLUMNS + ["window", "ticker"]).reset_index(
        drop=True
    )
    return universe, eligible


def atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    """Write Parquet atomically."""

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.parquet")
    frame.to_parquet(temporary, index=False)
    temporary.replace(path)


def build_repository_inputs(root: Path = Path(".")) -> dict[str, object]:
    """Build development-only technical artifacts from frozen inputs."""

    split_path = root / "outputs/diagnostics/cross_industry/frozen_industry_split.csv"
    manifest_path = (
        root / "outputs/diagnostics/cross_industry/frozen_industry_split_manifest.json"
    )
    assignment, manifest = load_frozen_assignment(split_path, manifest_path)
    technical_root = root / "data/intermediate/cross_industry"
    universe, eligibility = build_development_inputs(
        pd.read_parquet(technical_root / "security_technical_metadata.parquet"),
        pd.read_parquet(technical_root / "eligibility_by_window.parquet"),
        assignment,
        split_sha256=str(manifest["split_sha256"]),
    )
    universe_path = technical_root / "development_universe.parquet"
    eligibility_path = technical_root / "development_eligibility_by_window.parquet"
    atomic_parquet(universe, universe_path)
    atomic_parquet(eligibility, eligibility_path)

    available_mask = universe["sina_available"].astype("boolean").fillna(False)
    available = universe[available_mask]
    result: dict[str, object] = {
        "development_industries": 18,
        "economic_members": int(universe["ticker"].nunique()),
        "sina_available_members": int(available["ticker"].nunique()),
        "sina_unavailable_members": int(
            universe.loc[~available_mask, "ticker"].nunique()
        ),
        "held_out_members_included": 0,
        "provider": "sina",
        "adjustment": "qfq",
        "split_sha256": manifest["split_sha256"],
        "outcomes_inspected": False,
    }
    diagnostics = root / "outputs/diagnostics/cross_industry"
    diagnostics.mkdir(parents=True, exist_ok=True)
    output = diagnostics / "development_input_manifest.json"
    temporary = output.with_suffix(".tmp.json")
    temporary.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    temporary.replace(output)
    return result


def main() -> None:
    """Build repository development inputs without reading research outcomes."""

    print(json.dumps(build_repository_inputs(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
