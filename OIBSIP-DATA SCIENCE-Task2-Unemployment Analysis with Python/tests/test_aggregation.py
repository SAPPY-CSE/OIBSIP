"""Unit tests for labour-force weighting and national/state aggregation helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from unemployment_eda.analysis.aggregation import (
    add_labour_force_estimates,
    aggregate_india_monthly,
    aggregate_state_month,
    build_national_comparison_table,
    weighted_group_summary,
)


def test_add_labour_force_estimates_handles_normal_100pct_and_zero_denominators() -> None:
    df = pd.DataFrame(
        {
            "region": ["State A", "State B", "State C", "State D"],
            "month": pd.to_datetime(["2020-01-01"] * 4),
            "unemployment_rate": [20.0, 100.0, 25.0, np.nan],
            "estimated_employed": [80.0, 0.0, 75.0, 100.0],
            "labour_participation_rate": [50.0, 40.0, 0.0, 50.0],
        }
    )
    out = add_labour_force_estimates(df)

    # Normal row: LF = 80 / 0.8 = 100; Unemp = 20; WAP = 100 / 0.5 = 200
    assert out.loc[0, "estimated_labour_force"] == pytest.approx(100.0)
    assert out.loc[0, "estimated_unemployed"] == pytest.approx(20.0)
    assert out.loc[0, "implied_working_age_population"] == pytest.approx(200.0)

    # 100% unemployment: denominator 0 -> NaN without inf
    assert pd.isna(out.loc[1, "estimated_labour_force"])
    assert pd.isna(out.loc[1, "estimated_unemployed"])
    assert pd.isna(out.loc[1, "implied_working_age_population"])

    # Zero LPR: LF finite, WAP NaN without inf
    assert out.loc[2, "estimated_labour_force"] == pytest.approx(100.0)
    assert pd.isna(out.loc[2, "implied_working_age_population"])

    # Missing rate -> NaN derivations
    assert pd.isna(out.loc[3, "estimated_labour_force"])
    assert not np.isinf(
        out[["estimated_labour_force", "estimated_unemployed", "implied_working_age_population"]]
        .fillna(0.0)
        .to_numpy()
    ).any()


def test_weighted_group_summary_uses_labour_force_weights_and_preserves_missing() -> None:
    # Group 2020-01: State A LF=100 (UR=10%, Emp=90), State B LF=900 (UR=50%, Emp=450)
    # Arithmetic mean UR = 30.0%; Labour-force weighted UR = (10 + 450) / 1000 * 100 = 46.0%
    # Group 2020-02: all missing metrics -> NaN, not 0.0
    df = pd.DataFrame(
        {
            "region": ["State A", "State B", "State A"],
            "month": pd.to_datetime(["2020-01-01", "2020-01-01", "2020-02-01"]),
            "unemployment_rate": [10.0, 50.0, np.nan],
            "estimated_employed": [90.0, 450.0, np.nan],
            "labour_participation_rate": [50.0, 50.0, np.nan],
        }
    )
    out = weighted_group_summary(df, ["month"])

    jan = out.loc[out["month"] == pd.Timestamp("2020-01-01")].iloc[0]
    assert jan["unemployment_rate"] == pytest.approx(46.0)
    assert jan["unemployment_rate"] != pytest.approx(30.0)
    assert jan["estimated_employed"] == pytest.approx(540.0)
    assert jan["estimated_labour_force"] == pytest.approx(1000.0)
    assert jan["labour_participation_rate"] == pytest.approx(50.0)

    feb = out.loc[out["month"] == pd.Timestamp("2020-02-01")].iloc[0]
    assert pd.isna(feb["unemployment_rate"])
    assert pd.isna(feb["estimated_employed"])
    assert pd.isna(feb["estimated_labour_force"])
    assert feb["valid_observation_count"] == 0


def test_aggregate_state_month_retains_m_total_and_aggregates_areas() -> None:
    # Unique (region, month) M_Total input with 'India' present
    m_total = pd.DataFrame(
        {
            "region": ["India", "State B", "State A", "State A"],
            "month": pd.to_datetime(["2020-01-01", "2020-01-01", "2020-01-01", "2020-02-01"]),
            "unemployment_rate": [99.0, 10.0, 20.0, 30.0],
            "estimated_employed": [9999.0, 90.0, 80.0, 70.0],
            "labour_participation_rate": [40.0, 50.0, 50.0, 50.0],
        }
    )
    retained = aggregate_state_month(m_total, exclude_national=True)
    assert "India" not in set(retained["region"])
    assert len(retained) == 3
    assert retained.loc[retained["region"] == "State A", "months_covered"].eq(2).all()

    # Area-level input (Rural + Urban for State A in 2020-01) -> weighted combine
    area_df = pd.DataFrame(
        {
            "region": ["India", "State A", "State A"],
            "month": pd.to_datetime(["2020-01-01", "2020-01-01", "2020-01-01"]),
            "area": ["Rural", "Rural", "Urban"],
            "unemployment_rate": [99.0, 10.0, 50.0],
            "estimated_employed": [9999.0, 90.0, 450.0],
            "labour_participation_rate": [40.0, 50.0, 50.0],
        }
    )
    combined = aggregate_state_month(area_df, exclude_national=True)
    assert len(combined) == 1
    assert combined.loc[0, "region"] == "State A"
    assert combined.loc[0, "unemployment_rate"] == pytest.approx(46.0)


def test_aggregate_india_monthly_and_national_comparison_table() -> None:
    states = pd.DataFrame(
        {
            "region": ["India", "State A", "State B"],
            "month": pd.to_datetime(["2020-01-01", "2020-01-01", "2020-01-01"]),
            "unemployment_rate": [7.5, 10.0, 50.0],
            "estimated_employed": [5000.0, 90.0, 450.0],
            "labour_participation_rate": [42.0, 50.0, 50.0],
            "source_file": ["f"] * 3,
        }
    )
    india_rec = aggregate_india_monthly(states)
    assert len(india_rec) == 1
    assert india_rec.loc[0, "region"] == "India"
    assert india_rec.loc[0, "contributing_states"] == 2
    assert india_rec.loc[0, "unemployment_rate"] == pytest.approx(46.0)

    published_india = states.loc[states["region"] == "India"].copy()
    comp = build_national_comparison_table(published_india, states)
    assert len(comp) == 1
    assert comp.loc[0, "published_unemployment_rate"] == pytest.approx(7.5)
    assert comp.loc[0, "reconstructed_unemployment_rate"] == pytest.approx(46.0)
    assert comp.loc[0, "ur_discrepancy_pp"] == pytest.approx(38.5)
    assert comp.loc[0, "abs_ur_discrepancy_pp"] == pytest.approx(38.5)
    assert comp.loc[0, "contributing_states"] == 2
