"""Descriptive correlation matrix, observation counts, and within-state robustness."""

from __future__ import annotations

import pandas as pd

from unemployment_eda.config import NATIONAL_REGION_NAME

CORRELATION_COLUMNS: tuple[str, ...] = (
    "unemployment_rate",
    "estimated_employed",
    "labour_participation_rate",
)


def _state_numeric_subset(
    state_month_df: pd.DataFrame,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Exclude 'India' and select the three numeric metrics without renaming."""
    states = state_month_df.loc[
        state_month_df["region"].astype("string").str.strip() != national_region
    ].copy()
    missing = [col for col in CORRELATION_COLUMNS if col not in states.columns]
    if missing:
        raise ValueError(f"Missing correlation columns: {', '.join(missing)}")
    return states


def metric_correlation(
    state_month_df: pd.DataFrame,
    method: str = "pearson",
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return pairwise complete correlations for unemployment_rate, estimated_employed, and LPR."""
    states = _state_numeric_subset(state_month_df, national_region=national_region)
    return states[list(CORRELATION_COLUMNS)].corr(method=method)


def correlation_observation_counts(
    state_month_df: pd.DataFrame,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return pairwise non-null observation counts corresponding to metric_correlation."""
    states = _state_numeric_subset(state_month_df, national_region=national_region)
    cols = list(CORRELATION_COLUMNS)
    counts = pd.DataFrame(0, index=cols, columns=cols, dtype=int)
    for col_a in cols:
        for col_b in cols:
            valid = states[col_a].notna() & states[col_b].notna()
            counts.loc[col_a, col_b] = int(valid.sum())
    return counts


def within_state_demeaned_correlation(
    state_month_df: pd.DataFrame,
    method: str = "pearson",
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Compute correlations on within-state demeaned metrics to control for state population scale."""
    states = _state_numeric_subset(state_month_df, national_region=national_region)
    cols = list(CORRELATION_COLUMNS)
    demeaned = states[cols] - states.groupby("region")[cols].transform("mean")
    return demeaned.corr(method=method)
