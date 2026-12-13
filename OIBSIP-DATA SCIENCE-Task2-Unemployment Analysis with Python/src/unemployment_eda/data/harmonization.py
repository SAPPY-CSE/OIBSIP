"""Source compatibility gate, rural/urban alignment, and Phase 2 pipeline orchestration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from unemployment_eda.config import (
    DATASET_A_PRIMARY_PATH,
    INTERIM_DATA_DIR,
    NATIONAL_REGION_NAME,
    OUTPUT_REPORTS_DIR,
    OUTPUT_TABLES_DIR,
    PROCESSED_DATA_DIR,
    ensure_output_directories,
)
from unemployment_eda.data.cleaning import (
    clean_unemployment_data,
    split_national_and_state_rows,
)
from unemployment_eda.data.loader import load_csv, load_dataset_b_monthly
from unemployment_eda.data.schema import REQUIRED_COLUMNS
from unemployment_eda.data.splitting import (
    chronological_train_test_split,
    save_split_outputs,
)
from unemployment_eda.data.validation import build_quality_report


def _normalise_month_strings(df: pd.DataFrame) -> pd.Series:
    """Return YYYY-MM month strings from 'month' or 'date' column."""
    source_col = "month" if "month" in df.columns else "date"
    return pd.to_datetime(df[source_col], errors="coerce").dt.to_period("M").astype("string")


def _derive_weighted_area_totals(combined_ru: pd.DataFrame) -> pd.DataFrame:
    """Compute labour-force-weighted totals across Rural and Urban rows per region-month."""
    work = combined_ru.copy()
    ur_frac = work["unemployment_rate"] / 100.0
    lpr_frac = work["labour_participation_rate"] / 100.0
    denom = 1.0 - ur_frac
    valid_lf = work["estimated_employed"].notna() & denom.gt(0)

    work["estimated_labour_force"] = np.where(
        valid_lf,
        work["estimated_employed"] / denom,
        np.nan,
    )
    work["estimated_unemployed"] = work["estimated_labour_force"] - work["estimated_employed"]
    work["implied_wap"] = np.where(
        work["estimated_labour_force"].notna() & lpr_frac.gt(0),
        work["estimated_labour_force"] / lpr_frac,
        np.nan,
    )

    def _sum_valid(series: pd.Series) -> float:
        return float(series.sum(min_count=1))

    grouped = (
        work.groupby(["region", "month"], as_index=False)
        .agg(
            area_count=("area", "nunique"),
            estimated_employed_weighted=("estimated_employed", _sum_valid),
            estimated_labour_force=("estimated_labour_force", _sum_valid),
            estimated_unemployed=("estimated_unemployed", _sum_valid),
            implied_wap=("implied_wap", _sum_valid),
        )
    )
    grouped["unemployment_rate_weighted"] = (
        grouped["estimated_unemployed"] / grouped["estimated_labour_force"] * 100.0
    )
    grouped["labour_participation_rate_weighted"] = (
        grouped["estimated_labour_force"] / grouped["implied_wap"] * 100.0
    )
    return grouped.replace([np.inf, -np.inf], np.nan)


def assess_source_compatibility(
    primary: pd.DataFrame,
    candidate: pd.DataFrame,
    rate_tolerance_pp: float = 0.5,
) -> dict[str, Any]:
    """Compare schema, grain, coverage, duplicates, and overlap between two sources."""
    reasons: list[str] = []

    missing_primary = [c for c in REQUIRED_COLUMNS if c not in primary.columns]
    missing_candidate = [c for c in REQUIRED_COLUMNS if c not in candidate.columns]
    if missing_primary:
        reasons.append(f"Primary missing required columns: {', '.join(missing_primary)}")
    if missing_candidate:
        reasons.append(f"Candidate missing required columns: {', '.join(missing_candidate)}")
    if missing_primary or missing_candidate:
        return {
            "compatible": False,
            "reasons": reasons,
            "overlap_months": [],
            "unique_candidate_months": [],
            "grain_assessment": "Incompatible schema: missing required columns.",
            "discrepancy_summary": {},
        }

    p = primary.copy()
    c = candidate.copy()
    p["_month_str"] = _normalise_month_strings(p)
    c["_month_str"] = _normalise_month_strings(c)
    p["region"] = p["region"].astype("string").str.strip()
    c["region"] = c["region"].astype("string").str.strip()

    primary_has_area = "area" in p.columns and p["area"].notna().any()
    candidate_has_area = "area" in c.columns and c["area"].notna().any()
    if primary_has_area != candidate_has_area:
        grain = (
            "Mismatch: one source has Rural/Urban area granularity while the other is aggregated."
        )
        reasons.append(grain)
    else:
        grain = (
            "Both sources share state-month-area grain."
            if primary_has_area
            else "Both sources share region-month grain."
        )

    p_key = ["region", "_month_str"] + (["area"] if primary_has_area else [])
    c_key = ["region", "_month_str"] + (["area"] if candidate_has_area else [])
    p_dups = int(p.duplicated(subset=p_key).sum())
    c_dups = int(c.duplicated(subset=c_key).sum())
    if p_dups > 0:
        reasons.append(f"Primary contains {p_dups} duplicate {' + '.join(p_key)} records.")
    if c_dups > 0:
        reasons.append(f"Candidate contains {c_dups} duplicate {' + '.join(c_key)} records.")

    p_months = set(p["_month_str"].dropna().unique())
    c_months = set(c["_month_str"].dropna().unique())
    overlap_months = sorted(p_months & c_months)
    unique_candidate_months = sorted(c_months - p_months)

    discrepancy_summary: dict[str, Any] = {}
    if primary_has_area == candidate_has_area and overlap_months:
        join_cols = ["region", "_month_str"] + (["area"] if primary_has_area else [])
        merged = p.merge(c, on=join_cols, suffixes=("_primary", "_candidate"), how="inner")
        discrepancy_summary["matched_overlapping_rows"] = int(len(merged))
        if len(merged) > 0:
            ur_diff = (
                merged["unemployment_rate_primary"] - merged["unemployment_rate_candidate"]
            ).abs()
            emp_diff = (
                merged["estimated_employed_primary"] - merged["estimated_employed_candidate"]
            ).abs()
            max_ur_diff = float(ur_diff.max())
            exceeding = int((ur_diff > rate_tolerance_pp).sum())
            discrepancy_summary.update(
                {
                    "max_abs_ur_diff_pp": round(max_ur_diff, 4),
                    "median_abs_ur_diff_pp": round(float(ur_diff.median()), 4),
                    "rows_exceeding_tolerance": exceeding,
                    "rate_tolerance_pp": rate_tolerance_pp,
                    "max_abs_employed_diff": round(float(emp_diff.max()), 2),
                }
            )
            if exceeding > 0:
                reasons.append(
                    f"Overlapping values diverge by up to {max_ur_diff:.2f} pp "
                    f"({exceeding} rows exceed {rate_tolerance_pp:.2f} pp tolerance)."
                )
    elif primary_has_area != candidate_has_area and overlap_months:
        # Aggregate area-level source to state-month before checking overlapping discrepancies.
        area_df = p if primary_has_area else c
        agg_df = c if primary_has_area else p
        area_weighted = _derive_weighted_area_totals(
            area_df.assign(month=area_df["_month_str"])
        )
        merged = area_weighted.merge(
            agg_df.assign(month=agg_df["_month_str"]),
            on=["region", "month"],
            how="inner",
        )
        discrepancy_summary["matched_overlapping_state_months"] = int(len(merged))
        if len(merged) > 0:
            ur_diff = (merged["unemployment_rate_weighted"] - merged["unemployment_rate"]).abs()
            max_ur_diff = float(ur_diff.max())
            discrepancy_summary["max_abs_ur_diff_pp"] = round(max_ur_diff, 4)
            discrepancy_summary["median_abs_ur_diff_pp"] = round(float(ur_diff.median()), 4)
            if max_ur_diff > rate_tolerance_pp:
                reasons.append(
                    f"Weighted area estimates disagree with aggregate source by up to {max_ur_diff:.2f} pp."
                )

    compatible = len(reasons) == 0
    if compatible:
        reasons.append("Schema, grain, uniqueness, and overlapping values are compatible.")

    return {
        "compatible": compatible,
        "reasons": reasons,
        "overlap_months": overlap_months,
        "unique_candidate_months": unique_candidate_months,
        "grain_assessment": grain,
        "discrepancy_summary": discrepancy_summary,
    }


def _summarize_validation_diffs(
    comp: pd.DataFrame,
    count_key: str,
    rate_tolerance_pp: float,
) -> dict[str, Any]:
    """Summarise absolute weighted-vs-total differences without NaN/empty warnings."""
    ur_diff = (comp["unemployment_rate_weighted"] - comp["unemployment_rate"]).abs().dropna()
    emp_diff = (comp["estimated_employed_weighted"] - comp["estimated_employed"]).abs().dropna()
    lpr_diff = (
        (comp["labour_participation_rate_weighted"] - comp["labour_participation_rate"])
        .abs()
        .dropna()
    )
    return {
        count_key: int(len(comp)),
        "max_ur_diff_pp": round(float(ur_diff.max()), 6) if len(ur_diff) else None,
        "median_ur_diff_pp": round(float(ur_diff.median()), 6) if len(ur_diff) else None,
        "max_employed_diff": round(float(emp_diff.max()), 2) if len(emp_diff) else None,
        "max_lpr_diff_pp": round(float(lpr_diff.max()), 6) if len(lpr_diff) else None,
        "exceeding_tolerance": int((ur_diff > rate_tolerance_pp).sum()) if len(ur_diff) else 0,
    }


def harmonize_rural_urban_pair(
    rural_state_df: pd.DataFrame,
    urban_state_df: pd.DataFrame,
    total_state_df: pd.DataFrame | None = None,
    rural_india_df: pd.DataFrame | None = None,
    urban_india_df: pd.DataFrame | None = None,
    total_india_df: pd.DataFrame | None = None,
    rate_tolerance_pp: float = 0.05,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Align matching Rural/Urban state-months and validate weighted totals vs M_Total."""
    rural = rural_state_df.copy()
    urban = urban_state_df.copy()
    rural["area"] = "Rural"
    urban["area"] = "Urban"

    outer_keys = rural[["region", "month"]].merge(
        urban[["region", "month"]],
        on=["region", "month"],
        how="outer",
        indicator=True,
    )
    common_keys = outer_keys.loc[outer_keys["_merge"] == "both", ["region", "month"]]
    rural_only = outer_keys.loc[outer_keys["_merge"] == "left_only", "region"].value_counts().to_dict()
    urban_only = outer_keys.loc[outer_keys["_merge"] == "right_only", "region"].value_counts().to_dict()

    rural_common = rural.merge(common_keys, on=["region", "month"], how="inner")
    urban_common = urban.merge(common_keys, on=["region", "month"], how="inner")
    common_long = (
        pd.concat([rural_common, urban_common], ignore_index=True)
        .sort_values(["month", "region", "area"], kind="mergesort")
        .reset_index(drop=True)
    )

    state_validation: dict[str, Any] = {}
    if total_state_df is not None:
        weighted_sm = _derive_weighted_area_totals(common_long)
        comp = weighted_sm.merge(total_state_df, on=["region", "month"], how="inner")
        state_validation = _summarize_validation_diffs(
            comp, "matched_two_area_state_months", rate_tolerance_pp
        )

    india_validation: dict[str, Any] = {}
    if rural_india_df is not None and urban_india_df is not None and total_india_df is not None:
        ind_ru = pd.concat(
            [rural_india_df.assign(area="Rural"), urban_india_df.assign(area="Urban")],
            ignore_index=True,
        )
        ind_weighted = _derive_weighted_area_totals(ind_ru)
        ind_comp = ind_weighted.merge(total_india_df, on=["region", "month"], how="inner")
        india_validation = _summarize_validation_diffs(
            ind_comp, "matched_india_months", rate_tolerance_pp
        )

    report: dict[str, Any] = {
        "common_state_month_pairs": int(len(common_keys)),
        "common_long_rows": int(len(common_long)),
        "common_states_count": int(common_keys["region"].nunique()) if len(common_keys) else 0,
        "rural_only_excluded": {str(k): int(v) for k, v in rural_only.items()},
        "urban_only_excluded": {str(k): int(v) for k, v in urban_only.items()},
        "state_level_weighted_vs_total": state_validation,
        "national_india_weighted_vs_total": india_validation,
        "rate_tolerance_pp": rate_tolerance_pp,
    }
    return common_long, report


def _render_pipeline_report(summary: dict[str, Any]) -> str:
    """Render a concise Markdown report of Phase 2 loading, cleaning, validation, and harmonisation."""
    lines = [
        "# Phase 2 Data Pipeline & Harmonisation Report",
        "",
        "## 1. Monthly Tracks Cleaned & National/State Separation",
        "",
        "| Track | Source File | Banner Skipped | Raw Rows | Empty Removed | Exact Dups Removed | Final Valid Rows | National `'India'` Rows | State-Month Rows | States | Date Range (Months) | Critical Validation |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for track_name in ("total", "rural", "urban"):
        info = summary["tracks"][track_name]
        cl = info["cleaning"]
        qv = info["state_quality"]
        dc = qv["date_coverage"]
        rc = qv["region_coverage"]
        lines.append(
            f"| `M_{track_name.title()}` | `{cl['source_file']}` | `{info['banner']}` | "
            f"{cl['initial_rows']} | {cl['empty_rows_removed']} | {cl['exact_duplicates_removed']} | "
            f"{cl['final_rows']} | {info['national_rows']} | {info['state_rows']} | "
            f"{rc['state_count']} | `{dc['min_month']}` to `{dc['max_month']}` ({dc['unique_months']}) | "
            f"{'PASS' if qv['passed_critical_checks'] and info['national_quality']['passed_critical_checks'] else 'CHECK'} |"
        )

    harm = summary["harmonization"]
    sv = harm["state_level_weighted_vs_total"]
    iv = harm["national_india_weighted_vs_total"]
    ext = summary["external_dataset_a_compatibility"]

    lines.extend(
        [
            "",
            "## 2. State Coverage Diagnostics (`M_Total` State Track, Excluding `'India'`)",
            "",
            f"- **Incomplete states (< 68 months):** `{summary['tracks']['total']['state_quality']['region_coverage']['incomplete_states']}`",
            f"- **States below `54` valid-month sensitivity threshold:** `{summary['tracks']['total']['state_quality']['region_coverage']['states_below_min_sensitivity_months']}`",
            f"- **Chandigarh status:** Absent from `M_Total` and `M_Rural`; present in `M_Urban` for `{summary['chandigarh_urban_months']}` months.",
            "",
            "## 3. Rural/Urban Harmonisation & Weighted Validation vs `M_Total`",
            "",
            f"- **Common two-area state-months (`Rural` & `Urban` both present):** `{harm['common_state_month_pairs']}` pairs (`{harm['common_long_rows']}` long rows across `{harm['common_states_count']}` states).",
            f"- **Excluded unbalanced observations:** Rural-only = `{harm['rural_only_excluded']}`; Urban-only = `{harm['urban_only_excluded']}`.",
            f"- **State-level validation (`Weighted(M_Rural + M_Urban)` vs `M_Total` across `{sv['matched_two_area_state_months']}` pairs):** max UR diff = `{sv['max_ur_diff_pp']} pp`, median = `{sv['median_ur_diff_pp']} pp`, max employed diff = `{sv['max_employed_diff']}`, max LPR diff = `{sv['max_lpr_diff_pp']} pp` (`{sv['exceeding_tolerance']}` exceeding `{harm['rate_tolerance_pp']} pp`).",
            f"- **National `'India'` validation (`Weighted(M_Rural['India'] + M_Urban['India'])` vs `M_Total['India']` across `{iv['matched_india_months']}` months):** max UR diff = `{iv['max_ur_diff_pp']} pp`, max employed diff = `{iv['max_employed_diff']}`, max LPR diff = `{iv['max_lpr_diff_pp']} pp`.",
            "",
            "## 4. External Dataset A Compatibility Check (Merge Blocked)",
            "",
            f"- **Compatible for merge with Dataset B `M_Rural`+`M_Urban`?** `{ext['compatible']}`",
            f"- **Grain assessment:** {ext['grain_assessment']}",
            f"- **Discrepancy summary:** `{ext['discrepancy_summary']}`",
            f"- **Reasons:** {'; '.join(ext['reasons'])}",
        ]
    )
    return "\n".join(lines) + "\n"


def run_phase2_pipeline(
    processed_dir: Path = PROCESSED_DATA_DIR,
    interim_dir: Path = INTERIM_DATA_DIR,
    tables_dir: Path = OUTPUT_TABLES_DIR,
    reports_dir: Path = OUTPUT_REPORTS_DIR,
    include_external_check: bool = True,
) -> dict[str, Any]:
    """Execute the full Phase 2 cleaning, separation, validation, harmonisation, and split pipeline."""
    ensure_output_directories()
    processed_dir.mkdir(parents=True, exist_ok=True)
    interim_dir.mkdir(parents=True, exist_ok=True)

    loaded = load_dataset_b_monthly()
    cleaned_tracks: dict[str, dict[str, Any]] = {}

    for track_name, payload in loaded.items():
        cleaned_df, clean_report = clean_unemployment_data(
            payload["df"],
            source_dataset=payload["source_dataset"],
            source_file=payload["source_file"],
            area_label=payload["area_label"],
        )
        nat_df, state_df = split_national_and_state_rows(cleaned_df, NATIONAL_REGION_NAME)
        cleaned_tracks[track_name] = {
            "banner": payload["banner"],
            "all": cleaned_df,
            "national": nat_df,
            "state": state_df,
            "cleaning": clean_report,
            "national_rows": int(len(nat_df)),
            "state_rows": int(len(state_df)),
            "national_quality": build_quality_report(nat_df),
            "state_quality": build_quality_report(state_df),
        }

        cleaned_df.to_csv(interim_dir / f"m_{track_name}_all_cleaned.csv", index=False)
        nat_df.to_csv(processed_dir / f"m_{track_name}_india.csv", index=False)
        state_df.to_csv(processed_dir / f"m_{track_name}_states.csv", index=False)

    common_ru_df, harm_report = harmonize_rural_urban_pair(
        rural_state_df=cleaned_tracks["rural"]["state"],
        urban_state_df=cleaned_tracks["urban"]["state"],
        total_state_df=cleaned_tracks["total"]["state"],
        rural_india_df=cleaned_tracks["rural"]["national"],
        urban_india_df=cleaned_tracks["urban"]["national"],
        total_india_df=cleaned_tracks["total"]["national"],
    )
    common_ru_df.to_csv(processed_dir / "m_rural_urban_common_states.csv", index=False)

    # Chronological 80/20 split on canonical M_Total state-month data and matching India series
    state_train, state_test, state_split_meta = chronological_train_test_split(
        cleaned_tracks["total"]["state"],
        date_column="month",
        train_fraction=0.8,
    )
    india_train, india_test, india_split_meta = chronological_train_test_split(
        cleaned_tracks["total"]["national"],
        date_column="month",
        train_fraction=0.8,
    )
    save_split_outputs(
        state_train,
        state_test,
        state_split_meta,
        india_metadata=india_split_meta,
        processed_dir=processed_dir,
        tables_dir=tables_dir,
        reports_dir=reports_dir,
    )
    india_train.to_csv(processed_dir / "india_train.csv", index=False)
    india_test.to_csv(processed_dir / "india_test.csv", index=False)

    ext_compat: dict[str, Any] = {
        "compatible": False,
        "reasons": ["External Dataset A check skipped."],
        "grain_assessment": "Not evaluated",
        "discrepancy_summary": {},
    }
    if include_external_check and DATASET_A_PRIMARY_PATH.is_file():
        a1_raw = load_csv(DATASET_A_PRIMARY_PATH, skiprows=0)
        a1_clean, _ = clean_unemployment_data(
            a1_raw,
            source_dataset="dataset_a",
            source_file=DATASET_A_PRIMARY_PATH.name,
        )
        b_ru_states = pd.concat(
            [cleaned_tracks["rural"]["state"], cleaned_tracks["urban"]["state"]],
            ignore_index=True,
        )
        ext_compat = assess_source_compatibility(b_ru_states, a1_clean, rate_tolerance_pp=0.5)

    urban_states = cleaned_tracks["urban"]["state"]
    chd_months = int(
        urban_states.loc[urban_states["region"] == "Chandigarh", "month"].nunique()
    )

    summary = {
        "tracks": cleaned_tracks,
        "harmonization": harm_report,
        "state_split_metadata": state_split_meta,
        "india_split_metadata": india_split_meta,
        "external_dataset_a_compatibility": ext_compat,
        "chandigarh_urban_months": chd_months,
    }
    (reports_dir / "data_pipeline_report.md").write_text(
        _render_pipeline_report(summary), encoding="utf-8"
    )
    return summary
