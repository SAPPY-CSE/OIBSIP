"""Unit tests for regional rankings, temporal trends, Rural/Urban pairing, and correlations."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from unemployment_eda.analysis.correlation import (
    correlation_observation_counts,
    metric_correlation,
    within_state_demeaned_correlation,
)
from unemployment_eda.analysis.regional import (
    regional_summary,
    select_representative_regions,
    top_regions,
)
from unemployment_eda.analysis.temporal import (
    monthly_national_trend,
    rural_urban_monthly_comparison,
    selected_state_trends,
)


def _make_state_panel() -> pd.DataFrame:
    months_4 = pd.to_datetime(["2020-01-01", "2020-02-01", "2020-03-01", "2020-04-01"])
    rows: list[dict[str, object]] = []
    for m, ur in zip(months_4, [50.0, 50.0, 50.0, 50.0]):
        rows.append(
            {
                "region": "India",
                "month": m,
                "unemployment_rate": ur,
                "estimated_employed": 999999.0,
                "labour_participation_rate": 42.0,
            }
        )
    # FullHigh has 4 valid months, HighSparse has higher UR but only 2 valid months
    for m, ur in zip(months_4, [12.0, 14.0, 16.0, 18.0]):
        rows.append(
            {
                "region": "FullHigh",
                "month": m,
                "unemployment_rate": ur,
                "estimated_employed": 300.0,
                "labour_participation_rate": 41.0,
            }
        )
    for m, ur in zip(months_4[:2], [30.0, 32.0]):
        rows.append(
            {
                "region": "HighSparse",
                "month": m,
                "unemployment_rate": ur,
                "estimated_employed": 500.0,
                "labour_participation_rate": 43.0,
            }
        )
    for m, ur in zip(months_4, [4.0, 5.0, 6.0, 7.0]):
        rows.append(
            {
                "region": "FullLargeEmp",
                "month": m,
                "unemployment_rate": ur,
                "estimated_employed": 1000.0,
                "labour_participation_rate": 45.0,
            }
        )
    return pd.DataFrame(rows)


def test_regional_summary_sensitivity_and_representative_selection() -> None:
    df = _make_state_panel()
    summary = regional_summary(df, min_months=1)
    assert "India" not in set(summary["region"])
    assert summary["region"].tolist() == ["HighSparse", "FullHigh", "FullLargeEmp"]

    top_all = top_regions(summary, n=2, min_months=1)
    assert top_all["region"].tolist() == ["HighSparse", "FullHigh"]

    top_sens = top_regions(summary, n=2, min_months=4)
    assert top_sens["region"].tolist() == ["FullHigh", "FullLargeEmp"]
    assert top_sens["rank"].tolist() == [1, 2]

    reps = select_representative_regions(df, n=2, min_months=4)
    assert reps == ["FullLargeEmp", "FullHigh"]
    assert "HighSparse" not in reps

    with pytest.raises(ValueError):
        select_representative_regions(df, n=3, min_months=4)


def test_temporal_national_selected_states_and_rural_urban_pairing() -> None:
    df = _make_state_panel()
    nat = monthly_national_trend(df)
    assert len(nat) == 4
    assert (nat["region"] == "India").all()
    assert nat["month_label"].tolist() == ["2020-01", "2020-02", "2020-03", "2020-04"]

    with pytest.raises(ValueError):
        selected_state_trends(df, ["India", "FullHigh"])

    trends = selected_state_trends(df, ["FullLargeEmp", "FullHigh"])
    assert set(trends["region"]) == {"FullLargeEmp", "FullHigh"}
    assert len(trends) == 8

    # Common RU: State A has both Rural and Urban; State B only Urban (must be dropped); India excluded
    ru_df = pd.DataFrame(
        {
            "region": ["India", "India", "State A", "State A", "State B"],
            "month": pd.to_datetime(["2020-01-01"] * 5),
            "area": ["Rural", "Urban", "Rural", "Urban", "Urban"],
            "unemployment_rate": [50.0, 50.0, 5.0, 15.0, 80.0],
            "estimated_employed": [900.0, 900.0, 95.0, 85.0, 200.0],
            "labour_participation_rate": [40.0, 40.0, 50.0, 50.0, 50.0],
        }
    )
    ru_comp = rural_urban_monthly_comparison(ru_df)
    assert len(ru_comp) == 1
    assert ru_comp.loc[0, "common_contributing_states"] == 1
    assert ru_comp.loc[0, "common_states_rural_unemployment_rate"] == pytest.approx(5.0)
    assert ru_comp.loc[0, "common_states_urban_unemployment_rate"] == pytest.approx(15.0)
    assert ru_comp.loc[0, "common_states_urban_minus_rural_pp"] == pytest.approx(10.0)

    # Empty matching pairs returns empty DataFrame cleanly without KeyError
    unmatched_only = ru_df.loc[ru_df["region"] == "State B"].copy()
    empty_comp = rural_urban_monthly_comparison(unmatched_only)
    assert len(empty_comp) == 0


def test_correlations_exclude_india_count_valid_pairs_and_within_state_robustness() -> None:
    # Construct two states with opposite pooled vs within-state correlation between UR and employed:
    # SmallState: lower UR AND small employment count
    # BigState: higher UR AND huge employment count -> positive pooled corr(UR, employed)
    # Within each state, higher UR accompanies lower employment -> negative within-state corr
    df = pd.DataFrame(
        {
            "region": [
                "India",
                "SmallState",
                "SmallState",
                "SmallState",
                "BigState",
                "BigState",
                "BigState",
            ],
            "month": pd.to_datetime(["2020-01-01", "2020-01-01", "2020-02-01", "2020-03-01"] * 2)[:7],
            "unemployment_rate": [50.0, 2.0, 4.0, 6.0, 12.0, 14.0, 16.0],
            "estimated_employed": [1e9, 120.0, 110.0, 100.0, 1020.0, 1010.0, 1000.0],
            "labour_participation_rate": [40.0, 45.0, 44.0, np.nan, 50.0, 49.0, 48.0],
        }
    )
    counts = correlation_observation_counts(df)
    assert counts.loc["unemployment_rate", "estimated_employed"] == 6
    assert counts.loc["unemployment_rate", "labour_participation_rate"] == 5

    pooled = metric_correlation(df)
    assert pooled.loc["unemployment_rate", "estimated_employed"] > 0.8

    within = within_state_demeaned_correlation(df)
    assert within.loc["unemployment_rate", "estimated_employed"] == pytest.approx(-1.0)
