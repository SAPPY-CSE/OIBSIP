"""Schema and data-quality diagnostics without silently altering invalid values."""

from __future__ import annotations

from typing import Any

import pandas as pd

from unemployment_eda.config import MIN_SENSITIVITY_MONTHS, NATIONAL_REGION_NAME
from unemployment_eda.data.schema import REQUIRED_COLUMNS


def validate_schema(
    df: pd.DataFrame,
    required_columns: tuple[str, ...] = REQUIRED_COLUMNS,
) -> list[str]:
    """Return schema errors; an empty list means all required columns are present."""
    errors: list[str] = []
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")
    if len(df) == 0:
        errors.append("Dataset contains zero rows.")
    return errors


def _analytical_columns(df: pd.DataFrame) -> list[str]:
    """Exclude lineage metadata when counting analytical exact duplicates."""
    lineage = {"source_dataset", "source_file"}
    return [col for col in df.columns if col not in lineage]


def build_quality_report(
    df: pd.DataFrame,
    national_region: str = NATIONAL_REGION_NAME,
    min_sensitivity_months: int = MIN_SENSITIVITY_MONTHS,
) -> dict[str, Any]:
    """Return null, range, duplicate, date-coverage, and region-coverage diagnostics."""
    schema_errors = validate_schema(df)
    row_count = int(len(df))

    null_counts = {str(col): int(df[col].isna().sum()) for col in df.columns}
    null_percentages = {
        str(col): round((count / row_count * 100.0) if row_count else 0.0, 2)
        for col, count in null_counts.items()
    }

    blank_region_count = 0
    if "region" in df.columns:
        reg_str = df["region"].astype("string").str.strip()
        blank_region_count = int((reg_str.isna() | reg_str.eq("")).sum())

    invalid_date_count = int(df["date"].isna().sum()) if "date" in df.columns else row_count

    range_violations: dict[str, int] = {}
    if "unemployment_rate" in df.columns:
        ur = df["unemployment_rate"]
        range_violations["unemployment_rate_lt_0"] = int((ur < 0).sum())
        range_violations["unemployment_rate_gt_100"] = int((ur > 100).sum())
    if "labour_participation_rate" in df.columns:
        lpr = df["labour_participation_rate"]
        range_violations["labour_participation_rate_lt_0"] = int((lpr < 0).sum())
        range_violations["labour_participation_rate_gt_100"] = int((lpr > 100).sum())
    if "estimated_employed" in df.columns:
        emp = df["estimated_employed"]
        range_violations["estimated_employed_lt_0"] = int((emp < 0).sum())

    unusual_valid_values: dict[str, int] = {}
    if "unemployment_rate" in df.columns:
        ur = df["unemployment_rate"]
        unusual_valid_values["unemployment_rate_eq_0"] = int((ur == 0).sum())
        unusual_valid_values["unemployment_rate_eq_100"] = int((ur == 100).sum())
        unusual_valid_values["unemployment_rate_ge_50"] = int((ur >= 50).sum())

    exact_cols = _analytical_columns(df)
    exact_duplicate_count = int(df.duplicated(subset=exact_cols).sum()) if exact_cols else 0

    month_col = "month" if "month" in df.columns else ("date" if "date" in df.columns else None)
    logical_key: list[str] = []
    logical_key_duplicate_count = 0
    if "region" in df.columns and month_col is not None:
        logical_key = ["region", month_col] + (["area"] if "area" in df.columns else [])
        logical_key_duplicate_count = int(df.duplicated(subset=logical_key).sum())

    date_coverage: dict[str, Any] = {
        "min_date": None,
        "max_date": None,
        "min_month": None,
        "max_month": None,
        "unique_months": 0,
    }
    if "date" in df.columns and df["date"].notna().any():
        valid_dates = pd.to_datetime(df["date"], errors="coerce").dropna()
        months = valid_dates.dt.to_period("M")
        date_coverage = {
            "min_date": str(valid_dates.min().date()),
            "max_date": str(valid_dates.max().date()),
            "min_month": str(months.min()),
            "max_month": str(months.max()),
            "unique_months": int(months.nunique()),
        }

    region_coverage: dict[str, Any] = {
        "includes_national_india": False,
        "national_row_count": 0,
        "state_count": 0,
        "state_names": [],
        "incomplete_states": {},
        "states_below_min_sensitivity_months": {},
    }
    if "region" in df.columns:
        reg_clean = df["region"].astype("string").str.strip()
        is_nat = reg_clean.eq(national_region).fillna(False)
        state_only = df.loc[~is_nat & reg_clean.notna()].copy()
        state_names = sorted(state_only["region"].astype("string").str.strip().unique().tolist())

        incomplete_states: dict[str, int] = {}
        below_min_months: dict[str, int] = {}
        if month_col is not None and len(state_only) > 0:
            total_months = date_coverage["unique_months"]
            counts = (
                state_only.groupby(state_only["region"].astype("string").str.strip())[month_col]
                .nunique()
                .to_dict()
            )
            incomplete_states = {
                str(state): int(cnt)
                for state, cnt in sorted(counts.items())
                if total_months and int(cnt) < total_months
            }
            if total_months >= min_sensitivity_months:
                below_min_months = {
                    str(state): int(cnt)
                    for state, cnt in sorted(counts.items())
                    if int(cnt) < min_sensitivity_months
                }

        region_coverage = {
            "includes_national_india": bool(is_nat.any()),
            "national_row_count": int(is_nat.sum()),
            "state_count": len(state_names),
            "state_names": state_names,
            "incomplete_states": incomplete_states,
            "states_below_min_sensitivity_months": below_min_months,
        }

    passed_critical_checks = (
        len(schema_errors) == 0
        and blank_region_count == 0
        and invalid_date_count == 0
        and sum(range_violations.values()) == 0
        and exact_duplicate_count == 0
        and logical_key_duplicate_count == 0
    )

    return {
        "row_count": row_count,
        "schema_errors": schema_errors,
        "null_counts": null_counts,
        "null_percentages": null_percentages,
        "blank_region_count": blank_region_count,
        "invalid_date_count": invalid_date_count,
        "range_violations": range_violations,
        "unusual_valid_values": unusual_valid_values,
        "exact_duplicate_count": exact_duplicate_count,
        "logical_key": logical_key,
        "logical_key_duplicate_count": logical_key_duplicate_count,
        "date_coverage": date_coverage,
        "region_coverage": region_coverage,
        "passed_critical_checks": passed_critical_checks,
    }
