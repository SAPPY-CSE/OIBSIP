"""State-level summaries, coverage-aware sensitivity rankings, and state selection."""

from __future__ import annotations

import numpy as np
import pandas as pd

from unemployment_eda.config import (
    COVID_START_DATE,
    MIN_SENSITIVITY_MONTHS,
    NATIONAL_REGION_NAME,
)


def _exclude_national(
    df: pd.DataFrame,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return a copy excluding national aggregate ('India') rows."""
    if "region" not in df.columns:
        raise ValueError("Missing required column 'region'.")
    mask = df["region"].astype("string").str.strip().ne(national_region).fillna(False)
    return df.loc[mask].copy()


def regional_summary(
    state_month_df: pd.DataFrame,
    min_months: int = 1,
    covid_start: str = COVID_START_DATE,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return state-wise unemployment summary stats and valid-month coverage (excluding 'India')."""
    states = _exclude_national(state_month_df, national_region=national_region)
    states["month"] = pd.to_datetime(states["month"])
    valid_ur = states.loc[states["unemployment_rate"].notna()].copy()

    boundary = pd.Timestamp(covid_start)
    valid_ur["is_covid"] = valid_ur["month"] >= boundary

    grouped = (
        valid_ur.groupby("region", as_index=False)
        .agg(
            mean_unemployment_rate=("unemployment_rate", "mean"),
            median_unemployment_rate=("unemployment_rate", "median"),
            min_unemployment_rate=("unemployment_rate", "min"),
            max_unemployment_rate=("unemployment_rate", "max"),
            std_unemployment_rate=("unemployment_rate", "std"),
            valid_months=("month", "nunique"),
            first_available_month=("month", lambda s: s.min().strftime("%Y-%m")),
            last_available_month=("month", lambda s: s.max().strftime("%Y-%m")),
            mean_estimated_employed=("estimated_employed", "mean"),
            median_estimated_employed=("estimated_employed", "median"),
            mean_labour_participation_rate=("labour_participation_rate", "mean"),
        )
    )

    pre = (
        valid_ur.loc[~valid_ur["is_covid"]]
        .groupby("region", as_index=False)
        .agg(
            pre_covid_mean_ur=("unemployment_rate", "mean"),
            pre_covid_months=("month", "nunique"),
        )
    )
    covid = (
        valid_ur.loc[valid_ur["is_covid"]]
        .groupby("region", as_index=False)
        .agg(
            covid_mean_ur=("unemployment_rate", "mean"),
            covid_months=("month", "nunique"),
        )
    )

    summary = grouped.merge(pre, on="region", how="left").merge(covid, on="region", how="left")
    summary["pre_covid_months"] = summary["pre_covid_months"].fillna(0).astype(int)
    summary["covid_months"] = summary["covid_months"].fillna(0).astype(int)
    summary["covid_change_pp"] = summary["covid_mean_ur"] - summary["pre_covid_mean_ur"]

    if min_months > 1:
        summary = summary.loc[summary["valid_months"] >= min_months].copy()

    summary = summary.sort_values(
        ["mean_unemployment_rate", "valid_months", "region"],
        ascending=[False, False, True],
        kind="mergesort",
    ).reset_index(drop=True)
    summary.insert(0, "rank", np.arange(1, len(summary) + 1))
    return summary


def top_regions(
    summary_df: pd.DataFrame,
    n: int = 10,
    min_months: int = 1,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return top n states sorted by mean unemployment rate, optionally filtered by valid months."""
    filtered = _exclude_national(summary_df, national_region=national_region)
    if min_months > 1 and "valid_months" in filtered.columns:
        filtered = filtered.loc[filtered["valid_months"] >= min_months].copy()

    sort_cols = [c for c in ("mean_unemployment_rate", "valid_months", "region") if c in filtered.columns]
    ascending = [False if c != "region" else True for c in sort_cols]
    ranked = filtered.sort_values(sort_cols, ascending=ascending, kind="mergesort").head(n).copy()
    ranked = ranked.reset_index(drop=True)
    if "rank" in ranked.columns:
        ranked["rank"] = np.arange(1, len(ranked) + 1)
    else:
        ranked.insert(0, "rank", np.arange(1, len(ranked) + 1))
    return ranked


def select_representative_regions(
    state_month_df: pd.DataFrame,
    n: int = 3,
    min_months: int = MIN_SENSITIVITY_MONTHS,
    national_region: str = NATIONAL_REGION_NAME,
) -> list[str]:
    """Select n states (excluding 'India') with highest median estimated_employed and adequate coverage."""
    states = _exclude_national(state_month_df, national_region=national_region)
    states["month"] = pd.to_datetime(states["month"])

    stats = (
        states.dropna(subset=["estimated_employed"])
        .groupby("region", as_index=False)
        .agg(
            median_estimated_employed=("estimated_employed", "median"),
            valid_months=("month", "nunique"),
        )
    )
    eligible = stats.loc[stats["valid_months"] >= min_months].copy()
    if len(eligible) < n:
        raise ValueError(
            f"Only {len(eligible)} states meet min_months={min_months}; cannot select {n} states."
        )

    selected = eligible.sort_values(
        ["median_estimated_employed", "valid_months", "region"],
        ascending=[False, False, True],
        kind="mergesort",
    ).head(n)
    return selected["region"].astype(str).tolist()
