"""Unit tests for Pre-COVID vs COVID/pandemic period comparison helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from unemployment_eda.analysis.covid_comparison import (
    add_covid_period_label,
    compare_covid_period_sensitivity,
    compare_covid_periods,
    compare_regions_by_period,
)


def test_add_covid_period_label_respects_march_2020_boundary() -> None:
    df = pd.DataFrame(
        {
            "month": pd.to_datetime(["2020-02-01", "2020-03-01", "2020-04-01"]),
            "unemployment_rate": [7.8, 8.8, 23.5],
        }
    )
    labelled = add_covid_period_label(df, covid_start="2020-03-01")
    assert labelled["covid_period"].tolist() == [
        "Pre-COVID",
        "COVID/lockdown",
        "COVID/lockdown",
    ]


def test_compare_covid_periods_and_march_sensitivity() -> None:
    df = pd.DataFrame(
        {
            "month": pd.to_datetime(["2020-01-01", "2020-02-01", "2020-03-01", "2020-04-01"]),
            "unemployment_rate": [5.0, 7.0, 10.0, 14.0],
            "estimated_employed": [100.0, 120.0, 80.0, 90.0],
            "labour_participation_rate": [40.0, 42.0, 36.0, 38.0],
        }
    )
    primary = compare_covid_periods(df, covid_start="2020-03-01")
    assert primary["covid_period"].tolist() == ["Pre-COVID", "COVID/lockdown"]
    assert primary["month_count"].tolist() == [2, 2]
    assert pd.isna(primary.loc[0, "abs_change_ur_pp"])

    cov_row = primary.loc[1]
    assert cov_row["mean_unemployment_rate"] == pytest.approx(12.0)
    assert cov_row["abs_change_ur_pp"] == pytest.approx(6.0)
    assert cov_row["rel_change_ur_pct"] == pytest.approx(100.0)
    assert cov_row["abs_change_lpr_pp"] == pytest.approx(-4.0)
    assert cov_row["abs_change_employed_count"] == pytest.approx(-25.0)
    assert cov_row["rel_change_employed_pct"] == pytest.approx(-25.0 / 110.0 * 100.0)

    sens = compare_covid_period_sensitivity(df, primary_start="2020-03-01", transition_month="2020-03-01")
    assert len(sens) == 4
    sens_cov = sens.loc[
        sens["definition"].str.startswith("Sensitivity")
        & (sens["covid_period"] == "COVID/lockdown")
    ].iloc[0]
    assert sens_cov["month_count"] == 1
    assert sens_cov["mean_unemployment_rate"] == pytest.approx(14.0)
    assert sens_cov["abs_change_ur_pp"] == pytest.approx(8.0)


def test_compare_regions_by_period_excludes_india_and_handles_edge_cases() -> None:
    df = pd.DataFrame(
        {
            "region": [
                "India",
                "India",
                "ZeroPre",
                "ZeroPre",
                "JumpState",
                "JumpState",
                "OnlyPre",
            ],
            "month": pd.to_datetime(
                [
                    "2020-02-01",
                    "2020-04-01",
                    "2020-02-01",
                    "2020-04-01",
                    "2020-02-01",
                    "2020-04-01",
                    "2020-02-01",
                ]
            ),
            "unemployment_rate": [8.0, 20.0, 0.0, 5.0, 5.0, 15.0, 4.0],
            "labour_participation_rate": [42.0, 36.0, 40.0, 38.0, 45.0, 40.0, 44.0],
        }
    )
    out = compare_regions_by_period(df, covid_start="2020-03-01")

    assert "India" not in set(out["region"])
    # JumpState (+10.0 pp) before ZeroPre (+5.0 pp), then OnlyPre (NaN last)
    assert out["region"].tolist() == ["JumpState", "ZeroPre", "OnlyPre"]

    jump = out.loc[out["region"] == "JumpState"].iloc[0]
    assert jump["abs_change_pp"] == pytest.approx(10.0)
    assert jump["rel_change_pct"] == pytest.approx(200.0)

    zero_pre = out.loc[out["region"] == "ZeroPre"].iloc[0]
    assert zero_pre["abs_change_pp"] == pytest.approx(5.0)
    assert pd.isna(zero_pre["rel_change_pct"])

    only_pre = out.loc[out["region"] == "OnlyPre"].iloc[0]
    assert only_pre["covid_valid_months"] == 0
    assert pd.isna(only_pre["abs_change_pp"])
    assert not np.isinf(out[["abs_change_pp", "rel_change_pct"]].fillna(0.0).to_numpy()).any()
