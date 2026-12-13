"""Labour-force-weighted derivations and national/state aggregation helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd

from unemployment_eda.config import NATIONAL_REGION_NAME


def _sum_min_one(series: pd.Series) -> float:
    """Sum numeric values while returning NaN for all-missing groups."""
    return float(series.sum(min_count=1))


def add_labour_force_estimates(df: pd.DataFrame) -> pd.DataFrame:
    """Derive labour force, unemployed count, and implied working-age population safely.

    Assumes estimated_employed and rate percentages share the same survey basis.
    Handles missing inputs, zero/negative denominators, and 100% unemployment without inf.
    """
    result = df.copy()

    ur = pd.to_numeric(result["unemployment_rate"], errors="coerce")
    emp = pd.to_numeric(result["estimated_employed"], errors="coerce")
    lpr = pd.to_numeric(result["labour_participation_rate"], errors="coerce")

    denominator = 1.0 - (ur / 100.0)
    valid_lf = emp.notna() & emp.ge(0) & ur.ge(0) & denominator.gt(0)

    result["estimated_labour_force"] = np.nan
    result.loc[valid_lf, "estimated_labour_force"] = (
        emp.loc[valid_lf] / denominator.loc[valid_lf]
    )

    result["estimated_unemployed"] = result["estimated_labour_force"] - emp
    result.loc[~valid_lf, "estimated_unemployed"] = np.nan

    lpr_fraction = lpr / 100.0
    valid_wap = (
        result["estimated_labour_force"].notna()
        & lpr_fraction.gt(0)
        & lpr.le(100.0)
    )
    result["implied_working_age_population"] = np.nan
    result.loc[valid_wap, "implied_working_age_population"] = (
        result.loc[valid_wap, "estimated_labour_force"] / lpr_fraction.loc[valid_wap]
    )

    return result


def weighted_group_summary(
    df: pd.DataFrame,
    group_columns: list[str],
) -> pd.DataFrame:
    """Aggregate labour-force components using denominator weighting without zero-filling."""
    enriched = (
        df.copy()
        if "estimated_labour_force" in df.columns
        and "estimated_unemployed" in df.columns
        and "implied_working_age_population" in df.columns
        else add_labour_force_estimates(df)
    )

    grouped = (
        enriched.groupby(group_columns, dropna=False, sort=True)
        .agg(
            estimated_employed=("estimated_employed", _sum_min_one),
            estimated_labour_force=("estimated_labour_force", _sum_min_one),
            estimated_unemployed=("estimated_unemployed", _sum_min_one),
            implied_working_age_population=("implied_working_age_population", _sum_min_one),
            valid_observation_count=("estimated_labour_force", "count"),
            total_row_count=("unemployment_rate", "size"),
        )
        .reset_index()
    )

    valid_lf = grouped["estimated_labour_force"].gt(0)
    grouped["unemployment_rate"] = np.nan
    grouped.loc[valid_lf, "unemployment_rate"] = (
        grouped.loc[valid_lf, "estimated_unemployed"]
        / grouped.loc[valid_lf, "estimated_labour_force"]
        * 100.0
    )

    valid_wap = grouped["implied_working_age_population"].gt(0)
    grouped["labour_participation_rate"] = np.nan
    grouped.loc[valid_wap, "labour_participation_rate"] = (
        grouped.loc[valid_wap, "estimated_labour_force"]
        / grouped.loc[valid_wap, "implied_working_age_population"]
        * 100.0
    )

    return grouped.replace([np.inf, -np.inf], np.nan)


def aggregate_state_month(
    df: pd.DataFrame,
    exclude_national: bool = True,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Produce state-month analytical observations without double-aggregating M_Total.

    If df is already at unique (region, month) grain without area sub-rows, validated
    source observations are retained and enriched with implied labour-force estimates.
    If df contains multiple rows per (region, month) (e.g. Rural + Urban), rows are
    aggregated via labour-force weighting.
    """
    work = df.copy()
    work["month"] = pd.to_datetime(work["month"])
    if exclude_national and "region" in work.columns:
        work = work.loc[work["region"].astype("string").str.strip() != national_region].copy()

    has_multiple_per_key = bool(work.duplicated(subset=["region", "month"]).any())
    has_area = "area" in work.columns and work["area"].notna().any()

    if not has_multiple_per_key and not has_area:
        enriched = add_labour_force_estimates(work)
        enriched["months_covered"] = (
            enriched.groupby("region")["unemployment_rate"].transform("count")
        )
        return enriched.sort_values(["month", "region"], kind="mergesort").reset_index(drop=True)

    grouped = weighted_group_summary(work, ["region", "month"])
    grouped["months_covered"] = grouped.groupby("region")["unemployment_rate"].transform("count")
    return grouped.sort_values(["month", "region"], kind="mergesort").reset_index(drop=True)


def aggregate_india_monthly(
    state_df: pd.DataFrame,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Reconstruct monthly national weighted estimates from state-level observations."""
    states_only = state_df.loc[
        state_df["region"].astype("string").str.strip() != national_region
    ].copy()
    states_only["month"] = pd.to_datetime(states_only["month"])

    enriched = (
        states_only
        if "estimated_labour_force" in states_only.columns
        and "estimated_unemployed" in states_only.columns
        and "implied_working_age_population" in states_only.columns
        else add_labour_force_estimates(states_only)
    )

    monthly = weighted_group_summary(enriched, ["month"])
    state_counts = (
        enriched.loc[enriched["unemployment_rate"].notna()]
        .groupby("month")["region"]
        .nunique()
        .rename("contributing_states")
    )
    monthly = monthly.merge(state_counts, on="month", how="left")
    monthly["contributing_states"] = monthly["contributing_states"].fillna(0).astype(int)
    monthly["region"] = national_region
    return monthly.sort_values("month", kind="mergesort").reset_index(drop=True)


def build_national_comparison_table(
    published_india_df: pd.DataFrame,
    state_df: pd.DataFrame,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Compare published M_Total 'India' series with reconstructed 27-state weighted estimates."""
    pub = published_india_df.copy()
    pub["month"] = pd.to_datetime(pub["month"])
    pub = pub.loc[pub["region"].astype("string").str.strip() == national_region].copy()
    pub = pub.sort_values("month", kind="mergesort")

    reconstructed = aggregate_india_monthly(state_df, national_region=national_region)

    merged = pub[
        [
            "month",
            "unemployment_rate",
            "estimated_employed",
            "labour_participation_rate",
            "source_file",
        ]
    ].merge(
        reconstructed[
            [
                "month",
                "unemployment_rate",
                "estimated_employed",
                "labour_participation_rate",
                "estimated_labour_force",
                "estimated_unemployed",
                "contributing_states",
            ]
        ],
        on="month",
        how="outer",
        suffixes=("_published", "_reconstructed"),
    )

    merged = merged.rename(
        columns={
            "unemployment_rate_published": "published_unemployment_rate",
            "estimated_employed_published": "published_estimated_employed",
            "labour_participation_rate_published": "published_labour_participation_rate",
            "source_file": "published_source_file",
            "unemployment_rate_reconstructed": "reconstructed_unemployment_rate",
            "estimated_employed_reconstructed": "reconstructed_estimated_employed",
            "labour_participation_rate_reconstructed": "reconstructed_labour_participation_rate",
            "estimated_labour_force": "reconstructed_estimated_labour_force",
            "estimated_unemployed": "reconstructed_estimated_unemployed",
        }
    )

    merged["month_label"] = merged["month"].dt.strftime("%Y-%m")
    merged["ur_discrepancy_pp"] = (
        merged["reconstructed_unemployment_rate"] - merged["published_unemployment_rate"]
    )
    merged["abs_ur_discrepancy_pp"] = merged["ur_discrepancy_pp"].abs()
    merged["employed_discrepancy"] = (
        merged["reconstructed_estimated_employed"] - merged["published_estimated_employed"]
    )
    merged["employed_discrepancy_pct"] = np.where(
        merged["published_estimated_employed"].gt(0),
        merged["employed_discrepancy"] / merged["published_estimated_employed"] * 100.0,
        np.nan,
    )
    merged["lpr_discrepancy_pp"] = (
        merged["reconstructed_labour_participation_rate"]
        - merged["published_labour_participation_rate"]
    )
    merged["published_provenance"] = (
        "CMIE published M_Total India series (includes smaller territories omitted from state rows)"
    )

    return merged.sort_values("month", kind="mergesort").reset_index(drop=True)
