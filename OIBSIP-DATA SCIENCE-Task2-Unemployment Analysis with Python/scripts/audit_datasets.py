"""Audit candidate Kaggle unemployment datasets without modifying raw files.

Generates:
- outputs/tables/dataset_schema_summary.csv
- outputs/reports/dataset_audit.json
- outputs/reports/dataset_audit.md
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATASET_A_DIR = PROJECT_ROOT / "data" / "raw" / "dataset_a"
RAW_DATASET_B_DIR = PROJECT_ROOT / "data" / "raw" / "dataset_b"
OUTPUT_TABLES_DIR = PROJECT_ROOT / "outputs" / "tables"
OUTPUT_REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"

DATASET_METADATA: dict[str, dict[str, Any]] = {
    "dataset_a": {
        "name": "Dataset A — Unemployment in India",
        "kaggle_ref": "gokulrajkmv/unemployment-in-india",
        "kaggle_url": "https://www.kaggle.com/datasets/gokulrajkmv/unemployment-in-india",
        "creator": "Gokul Raj Kuppan",
        "version": 5,
        "last_updated": "2020-11-05T12:41:41.57Z",
        "total_bytes": 65317,
        "license_kaggle_api": "Other (specified in description)",
        "upstream_source": "https://unemploymentinindia.cmie.com/",
        "description_note": (
            "Kaggle description erroneously labels 'Estimated Employed' as "
            "'percentage of people employed', whereas the file values are headcounts."
        ),
    },
    "dataset_b": {
        "name": "Dataset B — Impact of COVID19 on unemployment rate in India",
        "kaggle_ref": "ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india",
        "kaggle_url": (
            "https://www.kaggle.com/datasets/ysthehurricane/"
            "impact-of-covid19-on-unemployment-rate-in-india"
        ),
        "creator": "Yash Patel",
        "version": 1,
        "last_updated": "2021-09-17T03:07:23.853Z",
        "total_bytes": 500855,
        "license_kaggle_api": "Database: Open Database, Contents: Database Contents",
        "upstream_source": "https://unemploymentinindia.cmie.com/",
        "description_note": (
            "Distributed as 9 comma-separated .txt files with a 1-line title banner "
            "above the CSV header."
        ),
    },
}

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
    "value": "value",
}

NUMERIC_CANDIDATE_COLS = {
    "unemployment_rate",
    "estimated_employed",
    "labour_participation_rate",
    "value",
    "longitude",
    "latitude",
}


@dataclass(frozen=True)
class AuditTarget:
    """Descriptor for one raw file to audit."""

    source_dataset: str
    path: Path
    skiprows: int
    recommendation: str
    recommendation_reason: str


def _sha256_prefix(path: Path, length: int = 12) -> str:
    """Return a short SHA-256 hex digest for file integrity tracking."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:length]


def _normalise_header(col_name: str) -> str:
    """Strip whitespace and map known column names to canonical labels."""
    cleaned = col_name.strip()
    return COLUMN_ALIASES.get(cleaned.lower(), cleaned.lower().replace(" ", "_"))


def _read_raw_table(target: AuditTarget) -> tuple[pd.DataFrame, str | None]:
    """Read a raw CSV or banner-prefixed CSV-in-TXT without altering source files."""
    banner = None
    if target.skiprows > 0:
        first_line = target.path.read_text(encoding="utf-8-sig", errors="replace").splitlines()[0]
        banner = first_line.strip()
    df = pd.read_csv(target.path, skiprows=target.skiprows)
    return df, banner


def _infer_logical_key(norm_cols: list[str], freq_values: list[str]) -> list[str]:
    """Choose the expected logical key columns from file grain and frequency."""
    if "region" not in norm_cols or "date" not in norm_cols:
        return []
    is_submonthly = any(f in {"D", "W"} for f in freq_values)
    key = ["region", "date" if is_submonthly else "month"]
    if "area" in norm_cols:
        key.append("area")
    return key


def profile_file(target: AuditTarget) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Compute file-level and column-level audit metrics for one raw data file."""
    df_raw, banner = _read_raw_table(target)
    raw_columns = [str(c) for c in df_raw.columns]
    stripped_columns = [c.strip() for c in raw_columns]
    norm_columns = [_normalise_header(c) for c in raw_columns]

    row_count = int(len(df_raw))
    col_count = int(len(df_raw.columns))
    empty_row_count = int(df_raw.isna().all(axis=1).sum())
    exact_dup_all = int(df_raw.duplicated().sum())

    df_non_empty = df_raw.dropna(how="all").copy()
    exact_dup_non_empty = int(df_non_empty.duplicated().sum())
    non_empty_rows = int(len(df_non_empty))

    df_norm = df_non_empty.copy()
    df_norm.columns = norm_columns

    # Parse dates cleanly for profiling without modifying raw data.
    date_min = None
    date_max = None
    valid_date_count = 0
    invalid_date_count = 0
    unique_months = 0
    if "date" in df_norm.columns:
        parsed_dates = pd.to_datetime(
            df_norm["date"].astype("string").str.strip(),
            dayfirst=True,
            errors="coerce",
        )
        valid_date_count = int(parsed_dates.notna().sum())
        invalid_date_count = int(parsed_dates.isna().sum())
        if valid_date_count > 0:
            date_min = str(parsed_dates.min().date())
            date_max = str(parsed_dates.max().date())
            df_norm["month"] = parsed_dates.dt.to_period("M").astype("string")
            unique_months = int(parsed_dates.dt.to_period("M").nunique())

    freq_counts: dict[str, int] = {}
    if "frequency" in df_norm.columns:
        freq_series = df_norm["frequency"].astype("string").str.strip()
        freq_counts = {str(k): int(v) for k, v in freq_series.value_counts(dropna=False).items()}

    regions: list[str] = []
    if "region" in df_norm.columns:
        regions = sorted(
            df_norm["region"].astype("string").str.strip().dropna().unique().tolist()
        )

    area_counts: dict[str, int] = {}
    if "area" in df_norm.columns:
        area_series = df_norm["area"].astype("string").str.strip()
        area_counts = {str(k): int(v) for k, v in area_series.value_counts(dropna=False).items()}

    region_group_counts: dict[str, int] = {}
    if "region_group" in df_norm.columns:
        rg_series = df_norm["region_group"].astype("string").str.strip()
        region_group_counts = {str(k): int(v) for k, v in rg_series.value_counts(dropna=False).items()}

    logical_key = _infer_logical_key(norm_columns, list(freq_counts.keys()))
    logical_dup_count = None
    if logical_key:
        key_frame = df_norm[logical_key].copy()
        for col in key_frame.columns:
            key_frame[col] = key_frame[col].astype("string").str.strip()
        logical_dup_count = int(key_frame.duplicated().sum())

    file_size_bytes = int(target.path.stat().st_size)
    sha256 = _sha256_prefix(target.path)

    schema_rows: list[dict[str, Any]] = []
    column_profiles: list[dict[str, Any]] = []

    for raw_col, stripped_col, norm_col in zip(raw_columns, stripped_columns, norm_columns):
        series = df_raw[raw_col]
        non_null_count = int(series.notna().sum())
        null_count = int(series.isna().sum())
        null_pct = round((null_count / row_count * 100.0) if row_count else 0.0, 2)

        non_empty_series = df_non_empty[raw_col]
        num_stats: dict[str, float | int | None] = {
            "min": None,
            "max": None,
            "mean": None,
            "median": None,
            "std": None,
            "coercion_losses": None,
        }
        if norm_col in NUMERIC_CANDIDATE_COLS:
            num = pd.to_numeric(non_empty_series, errors="coerce")
            coerced_losses = int(num.isna().sum() - non_empty_series.isna().sum())
            if num.notna().any():
                num_stats = {
                    "min": round(float(num.min()), 4),
                    "max": round(float(num.max()), 4),
                    "mean": round(float(num.mean()), 4),
                    "median": round(float(num.median()), 4),
                    "std": round(float(num.std()), 4) if num.notna().sum() > 1 else 0.0,
                    "coercion_losses": coerced_losses,
                }
            else:
                num_stats["coercion_losses"] = coerced_losses

        col_record = {
            "raw_column": raw_col,
            "stripped_column": stripped_col,
            "normalised_column": norm_col,
            "dtype": str(series.dtype),
            "non_null_count": non_null_count,
            "null_count": null_count,
            "null_pct": null_pct,
            "numeric_stats": num_stats,
        }
        column_profiles.append(col_record)

        schema_rows.append(
            {
                "source_dataset": target.source_dataset,
                "file_name": target.path.name,
                "file_size_bytes": file_size_bytes,
                "banner_line_skipped": banner or "",
                "total_rows": row_count,
                "non_empty_rows": non_empty_rows,
                "empty_rows": empty_row_count,
                "exact_dup_non_empty": exact_dup_non_empty,
                "logical_key": "+".join(logical_key),
                "logical_dup_count": logical_dup_count if logical_dup_count is not None else "",
                "column_count": col_count,
                "raw_column": raw_col,
                "normalised_column": norm_col,
                "dtype": str(series.dtype),
                "non_null_count": non_null_count,
                "null_count": null_count,
                "null_pct": null_pct,
                "numeric_min": num_stats["min"] if num_stats["min"] is not None else "",
                "numeric_max": num_stats["max"] if num_stats["max"] is not None else "",
                "numeric_mean": num_stats["mean"] if num_stats["mean"] is not None else "",
                "numeric_median": num_stats["median"] if num_stats["median"] is not None else "",
                "numeric_std": num_stats["std"] if num_stats["std"] is not None else "",
                "date_min": date_min or "",
                "date_max": date_max or "",
                "unique_months": unique_months,
                "unique_regions_count": len(regions),
                "area_values": "|".join(sorted(area_counts.keys())),
                "recommendation": target.recommendation,
            }
        )

    file_profile = {
        "source_dataset": target.source_dataset,
        "file_name": target.path.name,
        "relative_path": target.path.relative_to(PROJECT_ROOT).as_posix(),
        "file_size_bytes": file_size_bytes,
        "sha256_prefix": sha256,
        "banner_line": banner,
        "row_count": row_count,
        "non_empty_row_count": non_empty_rows,
        "column_count": col_count,
        "empty_row_count": empty_row_count,
        "exact_duplicate_all_rows": exact_dup_all,
        "exact_duplicate_non_empty_rows": exact_dup_non_empty,
        "logical_key": logical_key,
        "logical_key_duplicates": logical_dup_count,
        "date_min": date_min,
        "date_max": date_max,
        "valid_date_count": valid_date_count,
        "invalid_date_count": invalid_date_count,
        "unique_months": unique_months,
        "frequency_counts": freq_counts,
        "unique_region_count": len(regions),
        "regions": regions,
        "area_counts": area_counts,
        "region_group_counts": region_group_counts,
        "columns": column_profiles,
        "recommendation": target.recommendation,
        "recommendation_reason": target.recommendation_reason,
    }
    return file_profile, schema_rows


def _prepare_clean_monthly(path: Path, skiprows: int = 0, area_value: str | None = None) -> pd.DataFrame:
    """Prepare a read-only analytical copy for cross-file overlap comparison."""
    df = pd.read_csv(path, skiprows=skiprows).dropna(how="all").copy()
    df.columns = [_normalise_header(str(c)) for c in df.columns]
    df["region"] = df["region"].astype("string").str.strip()
    df["date"] = pd.to_datetime(df["date"].astype("string").str.strip(), dayfirst=True, errors="coerce")
    df["month"] = df["date"].dt.to_period("M").astype("string")
    if area_value is not None:
        df["area"] = area_value
    elif "area" in df.columns:
        df["area"] = df["area"].astype("string").str.strip()
    return df


def _weighted_state_month(df: pd.DataFrame) -> pd.DataFrame:
    """Compute labour-force-weighted state-month estimates from area rows."""
    work = df.copy()
    denom = 1.0 - work["unemployment_rate"] / 100.0
    work["lf"] = np.where(work["estimated_employed"].notna() & denom.gt(0), work["estimated_employed"] / denom, np.nan)
    work["unemp"] = work["lf"] - work["estimated_employed"]
    lpr_frac = work["labour_participation_rate"] / 100.0
    work["wap"] = np.where(work["lf"].notna() & lpr_frac.gt(0), work["lf"] / lpr_frac, np.nan)

    grouped = (
        work.groupby(["region", "month"], as_index=False)
        .agg(
            estimated_employed=("estimated_employed", "sum"),
            estimated_labour_force=("lf", "sum"),
            estimated_unemployed=("unemp", "sum"),
            implied_wap=("wap", "sum"),
            area_rows=("area", "count"),
        )
    )
    grouped["unemployment_rate"] = grouped["estimated_unemployed"] / grouped["estimated_labour_force"] * 100.0
    grouped["labour_participation_rate"] = grouped["estimated_labour_force"] / grouped["implied_wap"] * 100.0
    return grouped


def compute_cross_dataset_comparisons() -> dict[str, Any]:
    """Quantify overlaps, coverage gaps, and vintage discrepancies across Dataset A and B."""
    a1 = _prepare_clean_monthly(RAW_DATASET_A_DIR / "Unemployment in India.csv")
    a2 = _prepare_clean_monthly(RAW_DATASET_A_DIR / "Unemployment_Rate_upto_11_2020.csv")
    bm_rural = _prepare_clean_monthly(RAW_DATASET_B_DIR / "Unemployment_Rate_M_Rural.txt", skiprows=1, area_value="Rural")
    bm_urban = _prepare_clean_monthly(RAW_DATASET_B_DIR / "Unemployment_Rate_M_Urban.txt", skiprows=1, area_value="Urban")
    bm_total = _prepare_clean_monthly(RAW_DATASET_B_DIR / "Unemployment_Rate_M_Total.txt", skiprows=1, area_value="Total")

    # 1. A1 vs B (M_Rural + M_Urban) at exact (region, month, area) grain
    bm_ru = pd.concat([bm_rural, bm_urban], ignore_index=True)
    m_a1_b = a1.merge(bm_ru, on=["region", "month", "area"], suffixes=("_a1", "_b"), how="outer", indicator=True)
    both_a1_b = m_a1_b[m_a1_b["_merge"] == "both"].copy()
    ur_diff_a1_b = (both_a1_b["unemployment_rate_a1"] - both_a1_b["unemployment_rate_b"]).abs()
    emp_diff_a1_b = (both_a1_b["estimated_employed_a1"] - both_a1_b["estimated_employed_b"]).abs()
    lpr_diff_a1_b = (both_a1_b["labour_participation_rate_a1"] - both_a1_b["labour_participation_rate_b"]).abs()

    a1_months = set(a1["month"].unique())
    only_b_in_a1_window = m_a1_b[(m_a1_b["_merge"] == "right_only") & (m_a1_b["month"].isin(a1_months))]

    # 2. A1 weighted state-month vs A2 (Jan-Jun 2020)
    a1_sm = _weighted_state_month(a1)
    m_a1_a2 = a1_sm.merge(a2, on=["region", "month"], suffixes=("_a1_weighted", "_a2"), how="inner")
    m_a1_a2["ur_diff"] = (m_a1_a2["unemployment_rate_a1_weighted"] - m_a1_a2["unemployment_rate_a2"]).abs()
    m_a1_a2["emp_diff"] = (m_a1_a2["estimated_employed_a1_weighted"] - m_a1_a2["estimated_employed_a2"]).abs()
    m_a1_a2["lpr_diff"] = (m_a1_a2["labour_participation_rate_a1_weighted"] - m_a1_a2["labour_participation_rate_a2"]).abs()

    # 3. A2 vs B (M_Total) in Jan-Oct 2020
    m_a2_bt = a2.merge(bm_total, on=["region", "month"], suffixes=("_a2", "_bt"), how="inner")
    ur_diff_a2_bt = (m_a2_bt["unemployment_rate_a2"] - m_a2_bt["unemployment_rate_bt"]).abs()
    emp_diff_a2_bt = (m_a2_bt["estimated_employed_a2"] - m_a2_bt["estimated_employed_bt"]).abs()

    # 4. Internal CMIE weighting check on Dataset B: Weighted(M_Rural + M_Urban) vs M_Total
    bm_ru_states = bm_ru[bm_ru["region"] != "India"]
    bm_sm = _weighted_state_month(bm_ru_states)
    m_bm = bm_sm.merge(bm_total[bm_total["region"] != "India"], on=["region", "month"], suffixes=("_weighted", "_total"))
    m_bm_both = m_bm[m_bm["area_rows"] == 2].copy()
    bm_ur_diff = (m_bm_both["unemployment_rate_weighted"] - m_bm_both["unemployment_rate_total"]).abs()

    # 5. A1 quality diagnostics: state coverage gaps & extreme values & whitespace
    a1_state_cov = (
        a1.groupby("region")
        .agg(
            valid_rows=("area", "count"),
            unique_months=("month", "nunique"),
            rural_months=("area", lambda s: int((s == "Rural").sum())),
            urban_months=("area", lambda s: int((s == "Urban").sum())),
        )
        .reset_index()
    )
    incomplete_states = a1_state_cov[
        (a1_state_cov["rural_months"] < 14) | (a1_state_cov["urban_months"] < 14)
    ].to_dict(orient="records")

    return {
        "a1_vs_b_rural_urban": {
            "matched_rows": int(len(both_a1_b)),
            "a1_rows_absent_from_b": int((m_a1_b["_merge"] == "left_only").sum()),
            "b_rows_in_a1_window_absent_from_a1": int(len(only_b_in_a1_window)),
            "b_rows_in_a1_window_absent_breakdown": {
                str(k): int(v) for k, v in only_b_in_a1_window["region"].value_counts().items()
            },
            "unemployment_rate_nonzero_diffs": int((ur_diff_a1_b > 1e-6).sum()),
            "unemployment_rate_max_abs_diff_pp": round(float(ur_diff_a1_b.max()), 4),
            "estimated_employed_nonzero_diffs": int((emp_diff_a1_b > 1e-6).sum()),
            "estimated_employed_max_abs_diff": round(float(emp_diff_a1_b.max()), 2),
            "labour_participation_nonzero_diffs": int((lpr_diff_a1_b > 1e-6).sum()),
            "labour_participation_max_abs_diff_pp": round(float(lpr_diff_a1_b.max()), 4),
            "top_ur_discrepancies": [
                {
                    "region": str(row["region"]),
                    "month": str(row["month"]),
                    "area": str(row["area"]),
                    "a1_rate": round(float(row["unemployment_rate_a1"]), 2),
                    "b_rate": round(float(row["unemployment_rate_b"]), 2),
                    "abs_diff_pp": round(float(abs(row["unemployment_rate_a1"] - row["unemployment_rate_b"])), 2),
                }
                for _, row in both_a1_b.assign(diff=ur_diff_a1_b).sort_values("diff", ascending=False).head(5).iterrows()
            ],
        },
        "a1_weighted_vs_a2": {
            "overlap_months": sorted(m_a1_a2["month"].unique().tolist()),
            "matched_state_months": int(len(m_a1_a2)),
            "ur_diffs_gt_0_5_pp": int((m_a1_a2["ur_diff"] > 0.5).sum()),
            "ur_max_abs_diff_pp": round(float(m_a1_a2["ur_diff"].max()), 4),
            "ur_median_abs_diff_pp": round(float(m_a1_a2["ur_diff"].median()), 4),
            "emp_max_abs_diff": round(float(m_a1_a2["emp_diff"].max()), 2),
            "lpr_max_abs_diff_pp": round(float(m_a1_a2["lpr_diff"].max()), 4),
            "top_ur_discrepancies": [
                {
                    "region": str(row["region"]),
                    "month": str(row["month"]),
                    "a1_area_rows": int(row["area_rows"]),
                    "a1_weighted_rate": round(float(row["unemployment_rate_a1_weighted"]), 2),
                    "a2_rate": round(float(row["unemployment_rate_a2"]), 2),
                    "abs_diff_pp": round(float(row["ur_diff"]), 2),
                }
                for _, row in m_a1_a2.sort_values("ur_diff", ascending=False).head(5).iterrows()
            ],
        },
        "a2_vs_b_total": {
            "matched_state_months": int(len(m_a2_bt)),
            "ur_nonzero_diffs": int((ur_diff_a2_bt > 1e-6).sum()),
            "ur_max_abs_diff_pp": round(float(ur_diff_a2_bt.max()), 4),
            "emp_nonzero_diffs": int((emp_diff_a2_bt > 1e-6).sum()),
            "emp_max_abs_diff": round(float(emp_diff_a2_bt.max()), 2),
            "months_with_diffs": sorted(
                m_a2_bt.loc[ur_diff_a2_bt > 1e-6, "month"].unique().tolist()
            ),
        },
        "dataset_b_weighting_validation": {
            "two_area_state_months_tested": int(len(m_bm_both)),
            "max_abs_diff_vs_reported_total_pp": round(float(bm_ur_diff.max()), 6),
            "median_abs_diff_vs_reported_total_pp": round(float(bm_ur_diff.median()), 6),
        },
        "a1_coverage_and_anomalies": {
            "total_states_uts": int(len(a1_state_cov)),
            "complete_28_row_states": int((len(a1_state_cov) - len(incomplete_states))),
            "incomplete_states": incomplete_states,
            "zero_rate_rows": int((a1["unemployment_rate"] == 0).sum()),
            "ge_50_rate_rows": int((a1["unemployment_rate"] >= 50).sum()),
            "a2_swapped_coordinates_note": (
                f"a2 'longitude' range [{a2['longitude'].min():.2f}, {a2['longitude'].max():.2f}] "
                f"is Indian latitude; 'latitude' range [{a2['latitude'].min():.2f}, {a2['latitude'].max():.2f}] "
                f"is Indian longitude."
            ),
        },
    }


def build_targets() -> list[AuditTarget]:
    """Define the deterministic list of raw files across Dataset A and Dataset B."""
    return [
        AuditTarget(
            source_dataset="dataset_a",
            path=RAW_DATASET_A_DIR / "Unemployment in India.csv",
            skiprows=0,
            recommendation="Primary canonical candidate",
            recommendation_reason=(
                "Provides state-month-area (Rural/Urban) granularity across 28 Indian "
                "states/UTs (May 2019-Jun 2020) with all three required CMIE metrics."
            ),
        ),
        AuditTarget(
            source_dataset="dataset_a",
            path=RAW_DATASET_A_DIR / "Unemployment_Rate_upto_11_2020.csv",
            skiprows=0,
            recommendation="Supplementary candidate (separate track only; do not concatenate)",
            recommendation_reason=(
                "State-month Total grain only (Jan-Oct 2020, ends Oct despite filename), "
                "excludes Chandigarh, has swapped lat/long headers and duplicate 'Region' "
                "column, and differs from A1 weighted rates by up to 20.08 pp in May 2020."
            ),
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_M_Rural.txt",
            skiprows=1,
            recommendation="Rejected for merging (reference only)",
            recommendation_reason=(
                "Comma-separated .txt with title banner; mixes national 'India' row with "
                "27 states (excludes Chandigarh); later CMIE revision vintage differs from "
                "A1 by up to 22.37 pp in overlapping May 2020 Rural observations."
            ),
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_M_Urban.txt",
            skiprows=1,
            recommendation="Rejected for merging (reference only)",
            recommendation_reason=(
                "Comma-separated .txt with title banner; mixes national 'India' row with "
                "28 states/UTs; later CMIE revision vintage differs from A1 by up to "
                "19.60 pp in overlapping May 2020 Urban observations."
            ),
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_M_Total.txt",
            skiprows=1,
            recommendation="Rejected for merging (internal formula check only)",
            recommendation_reason=(
                "Comma-separated .txt with title banner; Total state+India grain lacking "
                "Chandigarh; differs from A2 in Sept-Oct 2020 revisions. Used only to "
                "empirically confirm weighted(Rural+Urban) matches CMIE Total within 0.009 pp."
            ),
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_W_Rural.txt",
            skiprows=1,
            recommendation="Rejected (incompatible grain/frequency)",
            recommendation_reason="Weekly national ('India' only) Rural series; no state breakdown.",
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_W_Urban.txt",
            skiprows=1,
            recommendation="Rejected (incompatible grain/frequency)",
            recommendation_reason="Weekly national ('India' only) Urban series; no state breakdown.",
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_W_Total.txt",
            skiprows=1,
            recommendation="Rejected (incompatible grain/frequency)",
            recommendation_reason="Weekly national ('India' only) Total series; no state breakdown.",
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_-_Trailing_30_days_D_Rural.txt",
            skiprows=1,
            recommendation="Rejected (incompatible grain/schema)",
            recommendation_reason="Daily 30-day trailing national Rural rate ('Value' only); no states or counts.",
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_-_Trailing_30_days_D_Urban.txt",
            skiprows=1,
            recommendation="Rejected (incompatible grain/schema)",
            recommendation_reason="Daily 30-day trailing national Urban rate ('Value' only); no states or counts.",
        ),
        AuditTarget(
            source_dataset="dataset_b",
            path=RAW_DATASET_B_DIR / "Unemployment_Rate_-_Trailing_30_days_D_Total.txt",
            skiprows=1,
            recommendation="Rejected (incompatible grain/schema)",
            recommendation_reason="Daily 30-day trailing national Total rate ('Value' only); no states or counts.",
        ),
    ]


def render_markdown_report(audit: dict[str, Any]) -> str:
    """Format the complete dataset audit findings as a Markdown report."""
    lines: list[str] = [
        "# Dataset Audit Report — Unemployment Analysis in India",
        "",
        f"**Audit Timestamp (UTC):** `{audit['audit_timestamp_utc']}`",
        "**Raw Data Policy:** All files under `data/raw/` were inspected read-only and never modified.",
        "",
        "## 1. Source Metadata & Licence Summary",
        "",
        "| Dataset | Kaggle Ref | Creator | Version | Last Updated | Total Archive Payload | Kaggle API Licence | Upstream Source |",
        "|---|---|---|---|---|---:|---|---|",
    ]
    for key in ("dataset_a", "dataset_b"):
        meta = audit["sources"][key]
        lines.append(
            f"| {meta['name']} | `{meta['kaggle_ref']}` | {meta['creator']} | "
            f"v{meta['version']} | `{meta['last_updated']}` | "
            f"{meta['total_bytes']:,} B | `{meta['license_kaggle_api']}` | "
            f"{meta['upstream_source']} |"
        )

    lines.extend(
        [
            "",
            "> **Kaggle Description Warning (Dataset A):** The Kaggle listing text states "
            "`Estimated Employed = percentage of people employed`, which is factually incorrect. "
            "Inspection confirms `Estimated Employed` is an absolute headcount (49,420 to 45,777,509).",
            "",
            "## 2. File-Level Inventory Summary",
            "",
            "| Source | File | Size (B) | Raw Rows | Non-Empty | Empty | Exact Dups (Non-Empty) | Logical Dups | Cols | Date Range | Unique Months | Regions | Frequency | Recommendation |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---|",
        ]
    )

    for fp in audit["files"]:
        freqs = ", ".join(f"{k}:{v}" for k, v in fp["frequency_counts"].items())
        ldup = fp["logical_key_duplicates"] if fp["logical_key_duplicates"] is not None else "N/A"
        lines.append(
            f"| `{fp['source_dataset']}` | `{fp['file_name']}` | {fp['file_size_bytes']:,} | "
            f"{fp['row_count']} | {fp['non_empty_row_count']} | {fp['empty_row_count']} | "
            f"{fp['exact_duplicate_non_empty_rows']} | {ldup} | {fp['column_count']} | "
            f"{fp['date_min']} to {fp['date_max']} | {fp['unique_months']} | "
            f"{fp['unique_region_count']} | `{freqs}` | {fp['recommendation']} |"
        )

    lines.extend(["", "## 3. Detailed Per-File Profiles", ""])
    for fp in audit["files"]:
        lines.extend(
            [
                f"### `{fp['relative_path']}`",
                "",
                f"- **File size / SHA-256 prefix:** {fp['file_size_bytes']:,} bytes (`{fp['sha256_prefix']}`)",
                f"- **Banner header skipped (`skiprows`):** `{fp['banner_line']}`" if fp["banner_line"] else "- **Banner header skipped (`skiprows`):** None (`skiprows=0`)",
                f"- **Shape:** {fp['row_count']} rows × {fp['column_count']} columns ({fp['empty_row_count']} fully empty rows; {fp['non_empty_row_count']} non-empty rows)",
                f"- **Duplicates:** {fp['exact_duplicate_all_rows']} exact duplicates across all rows ({fp['exact_duplicate_non_empty_rows']} among non-empty rows); logical key `{' + '.join(fp['logical_key'])}` duplicates = `{fp['logical_key_duplicates']}`",
                f"- **Dates:** {fp['valid_date_count']} valid, {fp['invalid_date_count']} invalid | `{fp['date_min']}` to `{fp['date_max']}` ({fp['unique_months']} unique months)",
                f"- **Area values:** `{fp['area_counts'] or 'Not present'}`",
                f"- **Region / State coverage ({fp['unique_region_count']}):** {', '.join(fp['regions'])}",
                f"- **Conclusion:** **{fp['recommendation']}** — {fp['recommendation_reason']}",
                "",
                "| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |",
                "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for col in fp["columns"]:
            ns = col["numeric_stats"]
            fmt = lambda v: f"{v:,.4f}" if isinstance(v, float) else (str(v) if v is not None else "—")
            lines.append(
                f"| `{col['raw_column']}` | `{col['normalised_column']}` | `{col['dtype']}` | "
                f"{col['non_null_count']} | {col['null_count']} | {col['null_pct']:.2f}% | "
                f"{fmt(ns['min'])} | {fmt(ns['max'])} | {fmt(ns['mean'])} | {fmt(ns['median'])} | {fmt(ns['std'])} |"
            )
        lines.append("")

    comp = audit["comparisons"]
    a1_b = comp["a1_vs_b_rural_urban"]
    a1_a2 = comp["a1_weighted_vs_a2"]
    a2_bt = comp["a2_vs_b_total"]
    bm_val = comp["dataset_b_weighting_validation"]
    cov = comp["a1_coverage_and_anomalies"]

    lines.extend(
        [
            "## 4. Cross-Dataset Overlap & Compatibility Analysis",
            "",
            "### 4.1 Dataset A Primary (`Unemployment in India.csv`) vs Dataset B Monthly Rural+Urban",
            f"- **Matched `(region, month, area)` rows:** {a1_b['matched_rows']} (all 740 non-empty rows of A1 exist in Dataset B's Rural/Urban monthly files).",
            f"- **Rows in Dataset B during May 2019–Jun 2020 absent from A1:** {a1_b['b_rows_in_a1_window_absent_from_a1']} (`{a1_b['b_rows_in_a1_window_absent_breakdown']}`, primarily because Dataset B embeds national `'India'` aggregate rows inside state files).",
            f"- **Overlapping value discrepancies:** {a1_b['unemployment_rate_nonzero_diffs']} rows differ in unemployment rate (max diff **{a1_b['unemployment_rate_max_abs_diff_pp']:.2f} pp**); {a1_b['estimated_employed_nonzero_diffs']} rows differ in estimated employed (max diff **{a1_b['estimated_employed_max_abs_diff']:,.0f}**); {a1_b['labour_participation_nonzero_diffs']} rows differ in participation rate (max diff **{a1_b['labour_participation_max_abs_diff_pp']:.2f} pp**).",
            "- **Cause:** CMIE retrospective revisions between the mid-2020 snapshot (Dataset A primary) and September 2021 snapshot (Dataset B), concentrated in Sept 2019 and May–June 2020.",
            "",
            "| Region | Month | Area | A1 Rate (%) | B Rate (%) | Abs Diff (pp) |",
            "|---|---|---|---:|---:|---:|",
        ]
    )
    for row in a1_b["top_ur_discrepancies"]:
        lines.append(
            f"| {row['region']} | {row['month']} | {row['area']} | {row['a1_rate']:.2f} | {row['b_rate']:.2f} | {row['abs_diff_pp']:.2f} |"
        )

    lines.extend(
        [
            "",
            "### 4.2 Dataset A Primary Weighted vs Dataset A Supplementary (`Unemployment_Rate_upto_11_2020.csv`)",
            f"- **Overlapping months:** {', '.join(a1_a2['overlap_months'])} ({a1_a2['matched_state_months']} state-month pairs).",
            f"- **Discrepancies:** {a1_a2['ur_diffs_gt_0_5_pp']} pairs differ by >0.5 pp (median diff {a1_a2['ur_median_abs_diff_pp']:.4f} pp; max diff **{a1_a2['ur_max_abs_diff_pp']:.2f} pp**).",
            f"- **Coordinate header bug in A2:** {cov['a2_swapped_coordinates_note']}",
            f"- **Duplicate header bug in A2:** Raw header contains `Region` twice (`Region` = state, `Region.1` = macro-region).",
            f"- **A2 vs Dataset B `M_Total.txt`:** Across {a2_bt['matched_state_months']} pairs (Jan–Oct 2020), Jan–Aug 2020 match identically (`0.00 pp`), while {a2_bt['ur_nonzero_diffs']} pairs in {', '.join(a2_bt['months_with_diffs'])} differ by up to {a2_bt['ur_max_abs_diff_pp']:.2f} pp due to later revisions.",
            "",
            "### 4.3 Empirical Verification of Labour-Force Weighting Formula",
            f"- Tested `Weighted(M_Rural + M_Urban)` against reported `M_Total` across **{bm_val['two_area_state_months_tested']}** two-area state-months in Dataset B.",
            f"- **Maximum discrepancy:** `{bm_val['max_abs_diff_vs_reported_total_pp']:.6f} pp` (median `{bm_val['median_abs_diff_vs_reported_total_pp']:.6f} pp`), confirming the specification's labour-force-weighted formula matches CMIE's published Total aggregation within two-decimal rounding.",
            "",
            "## 5. Data Quality Concerns in Selected Canonical Source (`Unemployment in India.csv`)",
            "",
            "- **28 fully empty rows:** 14 empty separator rows between Rural and Urban blocks (0-based indices 359–372) plus 14 trailing empty rows (754–767); removing them leaves exactly **740 valid rows** with 0 remaining nulls and 0 exact/logical duplicates.",
            "- **Whitespace artifacts:** Leading/trailing spaces exist in column names, in all 740 `Date` strings, and in 359 `Frequency` strings (`' Monthly'` vs `'Monthly'`).",
            f"- **Incomplete state/area coverage:** {cov['complete_28_row_states']} of {cov['total_states_uts']} states/UTs have full 14-month Rural+Urban coverage (28 rows). Four have fewer than 14 unique months (`Chandigarh`: 12 Urban-only; `Sikkim`: 5 Rural + 12 Urban across 12 months; `Jammu & Kashmir`: 11 Rural + 10 Urban across 12 months; `Goa`: 12 Rural + 12 Urban across 13 months), and four others (`Assam`, `Meghalaya`, `Puducherry`, `Uttarakhand`) have 14 months with 1–2 missing Rural or Urban cells.",
            f"- **Extreme values:** {cov['zero_rate_rows']} rows report `0.00%` unemployment (small states/UTs) and {cov['ge_50_rate_rows']} rows report `>= 50.00%` (all occurring during the April–May 2020 lockdown shock, peaking at 76.74% in Puducherry Urban in April 2020). Valid observations—must be retained and contextualized, not dropped.",
            "",
            "## 6. Audit Acceptance Gate Decision",
            "",
            "1. **Does Dataset B or A2 add unique months or dimensions?** Dataset B monthly files span Jan 2016–Aug 2021 (68 months) and A2 spans Jan–Oct 2020 (10 months, Total only).",
            "2. **Are observations at the same state-month-area grain?** No — A2 and B_Total omit `Area`, B's daily/weekly files are national-only, and B's monthly files mix `'India'` rows with states inside separate Rural/Urban/Total `.txt` files.",
            "3. **Are rate definitions and units comparable?** Monthly CMIE files share metric definitions (except Daily `Value`), while `Estimated Employed` is a headcount across all monthly files.",
            "4. **Are overlapping values consistent enough to justify a harmonised merge?** **No.** Vintage differences create discrepancies up to **22.37 pp** (`A1` vs `B`) and **20.08 pp** (`A1 weighted` vs `A2`) during May–June 2020. Concatenating or splicing snapshots would introduce artificial structural breaks.",
            "5. **Does the licence allow intended use with attribution?** Yes — both sources originate from CMIE (`https://unemploymentinindia.cmie.com/`) and are publicly hosted on Kaggle with attribution.",
            "",
            "**FINAL SELECTION:** Use **`data/raw/dataset_a/Unemployment in India.csv`** exclusively as the canonical primary source for the EDA pipeline and chronological 80/20 split. Reject merging Dataset B and keep `Unemployment_Rate_upto_11_2020.csv` out of the canonical dataset (compatible only as a separately documented external reference if needed).",
        ]
    )
    return "\n".join(lines) + "\n"


def run_audit() -> dict[str, Any]:
    """Execute the full non-destructive audit and persist summary artifacts."""
    OUTPUT_TABLES_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    targets = build_targets()
    file_profiles: list[dict[str, Any]] = []
    schema_rows: list[dict[str, Any]] = []

    for target in targets:
        if not target.path.exists():
            raise FileNotFoundError(f"Expected raw dataset file missing: {target.path}")
        profile, rows = profile_file(target)
        file_profiles.append(profile)
        schema_rows.extend(rows)

    comparisons = compute_cross_dataset_comparisons()
    audit_payload = {
        "audit_timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sources": DATASET_METADATA,
        "files": file_profiles,
        "comparisons": comparisons,
        "decision": {
            "canonical_primary_file": "data/raw/dataset_a/Unemployment in India.csv",
            "dataset_a_supplementary": "Keep separate; do not merge with primary due to grain mismatch and 20.08 pp May 2020 vintage gap.",
            "dataset_b": "Rejected for merging due to .txt banner format, mixed India/state rows, grain differences, and 22.37 pp May 2020 vintage gap.",
        },
    }

    pd.DataFrame(schema_rows).to_csv(
        OUTPUT_TABLES_DIR / "dataset_schema_summary.csv", index=False
    )
    (OUTPUT_REPORTS_DIR / "dataset_audit.json").write_text(
        json.dumps(audit_payload, indent=2), encoding="utf-8"
    )
    (OUTPUT_REPORTS_DIR / "dataset_audit.md").write_text(
        render_markdown_report(audit_payload), encoding="utf-8"
    )
    return audit_payload


if __name__ == "__main__":
    result = run_audit()
    print(f"Audited {len(result['files'])} files successfully.")
    print("Canonical choice:", result["decision"]["canonical_primary_file"])
