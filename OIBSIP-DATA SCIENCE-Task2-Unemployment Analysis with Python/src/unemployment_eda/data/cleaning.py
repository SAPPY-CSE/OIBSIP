"""Data cleaning and national-vs-state series separation."""

from __future__ import annotations

from typing import Any

import pandas as pd

from unemployment_eda.config import NATIONAL_REGION_NAME
from unemployment_eda.data.schema import rename_to_canonical_schema

NUMERIC_COLUMNS = (
    "unemployment_rate",
    "estimated_employed",
    "labour_participation_rate",
    "longitude",
    "latitude",
)

TEXT_COLUMNS = ("region", "frequency", "area", "region_group")


def _standardise_area_series(series: pd.Series) -> pd.Series:
    """Standardise Rural/Urban text labels while preserving missing values."""
    trimmed = series.astype("string").str.strip()
    lowered = trimmed.str.lower()
    mapped = trimmed.copy()
    mapped = mapped.where(~lowered.eq("rural"), "Rural")
    mapped = mapped.where(~lowered.eq("urban"), "Urban")
    mapped = mapped.where(~lowered.eq("total"), "Total")
    return mapped


def clean_unemployment_data(
    raw_df: pd.DataFrame,
    source_dataset: str,
    source_file: str,
    area_label: str | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Return a cleaned copy and cleaning diagnostics without mutating raw_df."""
    work = raw_df.copy()
    initial_rows = int(len(work))

    empty_mask = work.isna().all(axis=1)
    empty_rows_removed = int(empty_mask.sum())
    work = work.loc[~empty_mask].copy()

    work = rename_to_canonical_schema(work)

    trimmed_cells = 0
    for col in TEXT_COLUMNS:
        if col in work.columns:
            raw_text = work[col].astype("string")
            stripped = raw_text.str.strip()
            changed = (raw_text != stripped) & raw_text.notna()
            trimmed_cells += int(changed.sum())
            stripped = stripped.replace("", pd.NA)
            work[col] = stripped

    if "area" in work.columns:
        work["area"] = _standardise_area_series(work["area"])
    elif area_label is not None:
        work["area"] = pd.Series([area_label] * len(work), index=work.index, dtype="string")

    invalid_dates_count = 0
    if "date" in work.columns:
        raw_dates = work["date"].astype("string").str.strip()
        trimmed_cells += int(((work["date"].astype("string") != raw_dates) & work["date"].notna()).sum())
        parsed_dates = pd.to_datetime(raw_dates, dayfirst=True, errors="coerce")
        invalid_dates_count = int(parsed_dates.isna().sum())
        work["date"] = parsed_dates
        work["month"] = parsed_dates.dt.to_period("M").dt.to_timestamp()

    numeric_coercions: dict[str, int] = {}
    for col in NUMERIC_COLUMNS:
        if col in work.columns:
            before_na = int(work[col].isna().sum())
            coerced = pd.to_numeric(work[col], errors="coerce")
            after_na = int(coerced.isna().sum())
            numeric_coercions[col] = max(0, after_na - before_na)
            work[col] = coerced

    exact_dup_mask = work.duplicated()
    exact_duplicates_removed = int(exact_dup_mask.sum())
    if exact_duplicates_removed > 0:
        work = work.loc[~exact_dup_mask].copy()

    sort_cols = [c for c in ("month", "date", "region", "area") if c in work.columns]
    if sort_cols:
        work = work.sort_values(sort_cols, kind="mergesort", na_position="last")

    work["source_dataset"] = source_dataset
    work["source_file"] = source_file
    work = work.reset_index(drop=True)

    missing_region_count = int(work["region"].isna().sum()) if "region" in work.columns else 0

    report: dict[str, Any] = {
        "source_dataset": source_dataset,
        "source_file": source_file,
        "initial_rows": initial_rows,
        "empty_rows_removed": empty_rows_removed,
        "whitespace_trimmed_cells": trimmed_cells,
        "invalid_dates_count": invalid_dates_count,
        "missing_region_count": missing_region_count,
        "numeric_coercions": numeric_coercions,
        "exact_duplicates_removed": exact_duplicates_removed,
        "final_rows": int(len(work)),
        "columns": list(work.columns),
    }
    return work, report


def split_national_and_state_rows(
    df: pd.DataFrame,
    national_region: str = NATIONAL_REGION_NAME,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separate national aggregate rows ('India') from individual state/UT rows."""
    if "region" not in df.columns:
        raise ValueError("Cannot separate national and state rows: missing 'region' column.")

    region_clean = df["region"].astype("string").str.strip()
    is_national = region_clean.eq(national_region).fillna(False)
    national_df = df.loc[is_national].copy().reset_index(drop=True)
    state_df = df.loc[~is_national].copy().reset_index(drop=True)
    return national_df, state_df
