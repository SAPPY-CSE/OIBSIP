"""Canonical schema definitions and column header normalization."""

from __future__ import annotations

import re

import pandas as pd

COLUMN_ALIASES: dict[str, str] = {
    "region": "region",
    "date": "date",
    "frequency": "frequency",
    "estimated unemployment rate (%)": "unemployment_rate",
    "estimated employed": "estimated_employed",
    "estimated labour participation rate (%)": "labour_participation_rate",
    "estimated labor participation rate (%)": "labour_participation_rate",
    "area": "area",
    "region.1": "region_group",
    "longitude": "longitude",
    "latitude": "latitude",
}

REQUIRED_COLUMNS: tuple[str, ...] = (
    "region",
    "date",
    "unemployment_rate",
    "estimated_employed",
    "labour_participation_rate",
)


def normalise_column_name(name: str) -> str:
    """Strip whitespace and map a raw header to its canonical internal name."""
    cleaned = str(name).strip()
    lowered = cleaned.lower()
    if lowered in COLUMN_ALIASES:
        return COLUMN_ALIASES[lowered]
    return re.sub(r"\s+", "_", lowered)


def rename_to_canonical_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with canonical column names, failing on mapping collisions."""
    mapped_columns: list[str] = []
    seen_targets: dict[str, str] = {}

    for raw_col in df.columns:
        raw_str = str(raw_col)
        canonical = normalise_column_name(raw_str)
        if canonical in seen_targets:
            raise ValueError(
                f"Duplicate canonical column mapping for '{canonical}': "
                f"{seen_targets[canonical]!r} and {raw_str!r}"
            )
        seen_targets[canonical] = raw_str
        mapped_columns.append(canonical)

    renamed = df.copy()
    renamed.columns = mapped_columns
    return renamed
