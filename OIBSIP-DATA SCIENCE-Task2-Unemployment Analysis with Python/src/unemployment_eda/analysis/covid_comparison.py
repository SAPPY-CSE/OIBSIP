"""Pre-COVID vs COVID/pandemic period comparison helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd

from unemployment_eda.config import COVID_START_DATE, NATIONAL_REGION_NAME


def add_covid_period_label(
    df: pd.DataFrame,
    covid_start: str = COVID_START_DATE,
) -> pd.DataFrame:
    """Label observations as Pre-COVID (< covid_start) or COVID/lockdown (>= covid_start)."""
    result = df.copy()
    months = pd.to_datetime(result["month"])
    boundary = pd.Timestamp(covid_start)
    result["covid_period"] = "Pre-COVID"
    result.loc[months >= boundary, "covid_period"] = "COVID/lockdown"
    return result


def compare_covid_periods(
    monthly_df: pd.DataFrame,
    covid_start: str = COVID_START_DATE,
    definition_label: str = "Primary (COVID starts 2020-03-01)",
    rate_col: str = "unemployment_rate",
    employed_col: str = "estimated_employed",
    lpr_col: str = "labour_participation_rate",
) -> pd.DataFrame:
    """Return period means, medians, month counts, absolute pp change, and relative % change."""
    labelled = add_covid_period_label(monthly_df, covid_start=covid_start)
    labelled["month"] = pd.to_datetime(labelled["month"])

    summary = (
        labelled.groupby("covid_period", as_index=False)
        .agg(
            month_count=("month", "nunique"),
            start_month=("month", lambda s: s.min().strftime("%Y-%m")),
            end_month=("month", lambda s: s.max().strftime("%Y-%m")),
            mean_unemployment_rate=(rate_col, "mean"),
            median_unemployment_rate=(rate_col, "median"),
            mean_labour_participation_rate=(lpr_col, "mean"),
            mean_estimated_employed_count=(employed_col, "mean"),
        )
    )

    order_map = {"Pre-COVID": 0, "COVID/lockdown": 1}
    summary["_order"] = summary["covid_period"].map(order_map)
    summary = summary.sort_values("_order").drop(columns=["_order"]).reset_index(drop=True)
    summary.insert(0, "definition", definition_label)

    pre_rows = summary.loc[summary["covid_period"] == "Pre-COVID"]
    cov_rows = summary.loc[summary["covid_period"] == "COVID/lockdown"]

    summary["abs_change_ur_pp"] = np.nan
    summary["rel_change_ur_pct"] = np.nan
    summary["abs_change_lpr_pp"] = np.nan
    summary["abs_change_employed_count"] = np.nan
    summary["rel_change_employed_pct"] = np.nan

    if len(pre_rows) == 1 and len(cov_rows) == 1:
        pre_ur = float(pre_rows["mean_unemployment_rate"].iloc[0])
        cov_ur = float(cov_rows["mean_unemployment_rate"].iloc[0])
        pre_lpr = float(pre_rows["mean_labour_participation_rate"].iloc[0])
        cov_lpr = float(cov_rows["mean_labour_participation_rate"].iloc[0])
        pre_emp = float(pre_rows["mean_estimated_employed_count"].iloc[0])
        cov_emp = float(cov_rows["mean_estimated_employed_count"].iloc[0])

        abs_ur_pp = cov_ur - pre_ur
        rel_ur_pct = (abs_ur_pp / pre_ur * 100.0) if pre_ur != 0 else np.nan
        abs_lpr_pp = cov_lpr - pre_lpr
        abs_emp = cov_emp - pre_emp
        rel_emp_pct = (abs_emp / pre_emp * 100.0) if pre_emp != 0 else np.nan

        cov_idx = summary["covid_period"] == "COVID/lockdown"
        summary.loc[cov_idx, "abs_change_ur_pp"] = abs_ur_pp
        summary.loc[cov_idx, "rel_change_ur_pct"] = rel_ur_pct
        summary.loc[cov_idx, "abs_change_lpr_pp"] = abs_lpr_pp
        summary.loc[cov_idx, "abs_change_employed_count"] = abs_emp
        summary.loc[cov_idx, "rel_change_employed_pct"] = rel_emp_pct

    return summary


def compare_covid_period_sensitivity(
    monthly_df: pd.DataFrame,
    primary_start: str = COVID_START_DATE,
    transition_month: str = "2020-03-01",
    rate_col: str = "unemployment_rate",
    employed_col: str = "estimated_employed",
    lpr_col: str = "labour_participation_rate",
) -> pd.DataFrame:
    """Compare Primary definition with secondary sensitivity excluding March 2020 transition."""
    primary = compare_covid_periods(
        monthly_df,
        covid_start=primary_start,
        definition_label="Primary (Pre-COVID < 2020-03-01 vs COVID >= 2020-03-01)",
        rate_col=rate_col,
        employed_col=employed_col,
        lpr_col=lpr_col,
    )

    work = monthly_df.copy()
    work["month"] = pd.to_datetime(work["month"])
    trans_ts = pd.Timestamp(transition_month)
    no_march = work.loc[work["month"] != trans_ts].copy()
    secondary = compare_covid_periods(
        no_march,
        covid_start="2020-04-01",
        definition_label="Sensitivity (2020-03 transition excluded; >= 2020-04-01)",
        rate_col=rate_col,
        employed_col=employed_col,
        lpr_col=lpr_col,
    )
    return pd.concat([primary, secondary], ignore_index=True)


def compare_regions_by_period(
    state_month_df: pd.DataFrame,
    covid_start: str = COVID_START_DATE,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return state-wise Pre-COVID vs COVID-period rates, pp changes, and valid month counts."""
    states = state_month_df.loc[
        state_month_df["region"].astype("string").str.strip() != national_region
    ].copy()
    labelled = add_covid_period_label(states, covid_start=covid_start)
    labelled["month"] = pd.to_datetime(labelled["month"])

    pre = (
        labelled.loc[labelled["covid_period"] == "Pre-COVID"]
        .groupby("region", as_index=False)
        .agg(
            pre_covid_mean_ur=("unemployment_rate", "mean"),
            pre_covid_median_ur=("unemployment_rate", "median"),
            pre_covid_mean_lpr=("labour_participation_rate", "mean"),
            pre_covid_valid_months=("unemployment_rate", "count"),
        )
    )
    cov = (
        labelled.loc[labelled["covid_period"] == "COVID/lockdown"]
        .groupby("region", as_index=False)
        .agg(
            covid_mean_ur=("unemployment_rate", "mean"),
            covid_median_ur=("unemployment_rate", "median"),
            covid_mean_lpr=("labour_participation_rate", "mean"),
            covid_valid_months=("unemployment_rate", "count"),
        )
    )

    merged = pre.merge(cov, on="region", how="outer")
    merged["pre_covid_valid_months"] = merged["pre_covid_valid_months"].fillna(0).astype(int)
    merged["covid_valid_months"] = merged["covid_valid_months"].fillna(0).astype(int)
    merged["total_valid_months"] = merged["pre_covid_valid_months"] + merged["covid_valid_months"]
    merged["abs_change_pp"] = merged["covid_mean_ur"] - merged["pre_covid_mean_ur"]
    merged["rel_change_pct"] = np.where(
        merged["pre_covid_mean_ur"].notna() & merged["pre_covid_mean_ur"].ne(0),
        merged["abs_change_pp"] / merged["pre_covid_mean_ur"] * 100.0,
        np.nan,
    )
    merged["lpr_change_pp"] = merged["covid_mean_lpr"] - merged["pre_covid_mean_lpr"]

    return merged.sort_values(
        ["abs_change_pp", "total_valid_months", "region"],
        ascending=[False, False, True],
        kind="mergesort",
        na_position="last",
    ).reset_index(drop=True)
