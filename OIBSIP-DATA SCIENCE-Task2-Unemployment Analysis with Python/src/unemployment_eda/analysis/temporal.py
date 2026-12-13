"""Chronological national, state-level, and rural/urban monthly trend helpers."""

from __future__ import annotations

import pandas as pd

from unemployment_eda.analysis.aggregation import weighted_group_summary
from unemployment_eda.analysis.covid_comparison import add_covid_period_label
from unemployment_eda.config import COVID_START_DATE, NATIONAL_REGION_NAME


def monthly_national_trend(
    india_monthly_df: pd.DataFrame,
    covid_start: str = COVID_START_DATE,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return the chronological national monthly trend from M_Total 'India' rows."""
    work = india_monthly_df.copy()
    work["month"] = pd.to_datetime(work["month"])
    if "region" in work.columns:
        work = work.loc[work["region"].astype("string").str.strip() == national_region].copy()

    work = add_covid_period_label(work, covid_start=covid_start)
    work["month_label"] = work["month"].dt.strftime("%Y-%m")
    return work.sort_values("month", kind="mergesort").reset_index(drop=True)


def selected_state_trends(
    state_month_df: pd.DataFrame,
    regions: list[str],
    covid_start: str = COVID_START_DATE,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Return chronological monthly observations for the selected states (excluding 'India')."""
    if national_region in {r.strip() for r in regions}:
        raise ValueError(f"National aggregate '{national_region}' cannot be included in state trends.")

    work = state_month_df.copy()
    work["month"] = pd.to_datetime(work["month"])
    work["region"] = work["region"].astype("string").str.strip()
    filtered = work.loc[work["region"].isin(regions) & (work["region"] != national_region)].copy()
    filtered = add_covid_period_label(filtered, covid_start=covid_start)
    filtered["month_label"] = filtered["month"].dt.strftime("%Y-%m")

    cols = [
        c
        for c in (
            "region",
            "month",
            "month_label",
            "covid_period",
            "unemployment_rate",
            "estimated_employed",
            "labour_participation_rate",
            "estimated_labour_force",
            "estimated_unemployed",
        )
        if c in filtered.columns
    ]
    return filtered[cols].sort_values(["region", "month"], kind="mergesort").reset_index(drop=True)


def rural_urban_monthly_comparison(
    common_ru_state_df: pd.DataFrame,
    rural_india_df: pd.DataFrame | None = None,
    urban_india_df: pd.DataFrame | None = None,
    national_region: str = NATIONAL_REGION_NAME,
) -> pd.DataFrame:
    """Compute monthly Rural vs Urban comparison strictly on matching state-month pairs.

    Verifies each included (region, month) has both Rural and Urban observations before
    computing labour-force-weighted monthly Rural and Urban rates. Optionally appends the
    published national M_Rural['India'] and M_Urban['India'] series alongside.
    """
    work = common_ru_state_df.copy()
    work["month"] = pd.to_datetime(work["month"])
    work["region"] = work["region"].astype("string").str.strip()
    work = work.loc[work["region"] != national_region].copy()

    # Keep only exact matching (region, month) pairs present in both Rural and Urban
    area_counts = work.groupby(["region", "month"])["area"].nunique()
    balanced_keys = area_counts.loc[area_counts == 2].index
    expected_cols = [
        "month",
        "common_states_rural_unemployment_rate",
        "common_states_rural_estimated_employed",
        "common_states_rural_labour_participation_rate",
        "common_states_rural_estimated_labour_force",
        "common_states_urban_unemployment_rate",
        "common_states_urban_estimated_employed",
        "common_states_urban_labour_participation_rate",
        "common_states_urban_estimated_labour_force",
        "common_contributing_states",
        "month_label",
        "common_states_urban_minus_rural_pp",
    ]
    if len(balanced_keys) == 0:
        return pd.DataFrame(columns=expected_cols)

    work = work.set_index(["region", "month"]).loc[balanced_keys].reset_index()

    weighted_ru = weighted_group_summary(work, ["month", "area"])
    state_cov = (
        work.groupby("month")["region"]
        .nunique()
        .rename("common_contributing_states")
    )

    pivoted = weighted_ru.pivot(
        index="month",
        columns="area",
        values=["unemployment_rate", "estimated_employed", "labour_participation_rate", "estimated_labour_force"],
    )
    out = pd.DataFrame(index=pivoted.index)
    for area_name in ("Rural", "Urban"):
        prefix = area_name.lower()
        out[f"common_states_{prefix}_unemployment_rate"] = pivoted[("unemployment_rate", area_name)]
        out[f"common_states_{prefix}_estimated_employed"] = pivoted[("estimated_employed", area_name)]
        out[f"common_states_{prefix}_labour_participation_rate"] = pivoted[("labour_participation_rate", area_name)]
        out[f"common_states_{prefix}_estimated_labour_force"] = pivoted[("estimated_labour_force", area_name)]

    out = out.reset_index().merge(state_cov.reset_index(), on="month", how="left")
    out["month_label"] = out["month"].dt.strftime("%Y-%m")
    out["common_states_urban_minus_rural_pp"] = (
        out["common_states_urban_unemployment_rate"] - out["common_states_rural_unemployment_rate"]
    )

    if rural_india_df is not None and urban_india_df is not None:
        r_ind = rural_india_df.copy()
        u_ind = urban_india_df.copy()
        r_ind["month"] = pd.to_datetime(r_ind["month"])
        u_ind["month"] = pd.to_datetime(u_ind["month"])
        r_ind = r_ind.loc[r_ind["region"].astype("string").str.strip() == national_region, ["month", "unemployment_rate", "estimated_employed", "labour_participation_rate"]].rename(
            columns={
                "unemployment_rate": "published_india_rural_unemployment_rate",
                "estimated_employed": "published_india_rural_estimated_employed",
                "labour_participation_rate": "published_india_rural_labour_participation_rate",
            }
        )
        u_ind = u_ind.loc[u_ind["region"].astype("string").str.strip() == national_region, ["month", "unemployment_rate", "estimated_employed", "labour_participation_rate"]].rename(
            columns={
                "unemployment_rate": "published_india_urban_unemployment_rate",
                "estimated_employed": "published_india_urban_estimated_employed",
                "labour_participation_rate": "published_india_urban_labour_participation_rate",
            }
        )
        out = out.merge(r_ind, on="month", how="left").merge(u_ind, on="month", how="left")
        out["published_india_urban_minus_rural_pp"] = (
            out["published_india_urban_unemployment_rate"] - out["published_india_rural_unemployment_rate"]
        )

    return out.sort_values("month", kind="mergesort").reset_index(drop=True)
