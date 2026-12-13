"""Explicit file discovery and delimited loading helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from unemployment_eda.config import (
    DATASET_B_RURAL_PATH,
    DATASET_B_SKIPROWS,
    DATASET_B_TOTAL_PATH,
    DATASET_B_URBAN_PATH,
)


def load_csv(path: Path, skiprows: int = 0) -> pd.DataFrame:
    """Load a CSV or delimited text file and raise a clear error if missing."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Data file not found: {file_path}")
    return pd.read_csv(file_path, skiprows=skiprows)


def read_banner_line(path: Path) -> str:
    """Read and return the stripped first banner line of a raw CMIE text file."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Data file not found: {file_path}")
    with file_path.open("r", encoding="utf-8-sig", errors="replace") as handle:
        first_line = handle.readline()
    return first_line.strip()


def load_cmie_table(
    path: Path,
    skiprows: int = DATASET_B_SKIPROWS,
) -> tuple[pd.DataFrame, str | None]:
    """Load a raw CMIE file, optionally capturing its leading title banner."""
    banner = read_banner_line(path) if skiprows > 0 else None
    df = load_csv(path, skiprows=skiprows)
    return df, banner


def discover_csv_files(directory: Path, pattern: str = "*.csv") -> list[Path]:
    """Return matching files in deterministic sorted order without merging."""
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise FileNotFoundError(f"Data directory not found: {dir_path}")
    return sorted(p for p in dir_path.glob(pattern) if p.is_file())


def load_dataset_b_monthly(
    total_path: Path = DATASET_B_TOTAL_PATH,
    rural_path: Path = DATASET_B_RURAL_PATH,
    urban_path: Path = DATASET_B_URBAN_PATH,
    skiprows: int = DATASET_B_SKIPROWS,
) -> dict[str, dict[str, Any]]:
    """Explicitly load Dataset B's three monthly files (excluding weekly/daily files)."""
    tracks = {
        "total": (total_path, None),
        "rural": (rural_path, "Rural"),
        "urban": (urban_path, "Urban"),
    }
    loaded: dict[str, dict[str, Any]] = {}
    for track_name, (file_path, area_label) in tracks.items():
        df, banner = load_cmie_table(file_path, skiprows=skiprows)
        loaded[track_name] = {
            "df": df,
            "banner": banner,
            "area_label": area_label,
            "source_dataset": "dataset_b",
            "source_file": Path(file_path).name,
            "path": Path(file_path),
        }
    return loaded
