"""Unit tests for source compatibility gate and Rural/Urban harmonisation."""

from __future__ import annotations

import pandas as pd

from unemployment_eda.data.harmonization import (
    assess_source_compatibility,
    harmonize_rural_urban_pair,
)


def _make_state_month_df(
    rows: list[tuple[str, str, float, float, float]],
    area: str | None = None,
) -> pd.DataFrame:
    df = pd.DataFrame(
        rows,
        columns=[
            "region",
            "month",
            "unemployment_rate",
            "estimated_employed",
            "labour_participation_rate",
        ],
    )
    df["date"] = pd.to_datetime(df["month"]) + pd.offsets.MonthEnd(0)
    df["month"] = pd.to_datetime(df["month"])
    if area is not None:
        df["area"] = area
    return df


def test_assess_source_compatibility_passes_aligned_extensions() -> None:
    primary = _make_state_month_df(
        [
            ("Bihar", "2020-01-01", 10.0, 27_000_000, 39.0),
            ("Bihar", "2020-02-01", 11.0, 26_500_000, 39.2),
        ]
    )
    candidate = _make_state_month_df(
        [
            ("Bihar", "2020-02-01", 11.05, 26_500_000, 39.2),
            ("Bihar", "2020-03-01", 15.0, 25_000_000, 38.5),
        ]
    )
    result = assess_source_compatibility(primary, candidate, rate_tolerance_pp=0.5)
    assert result["compatible"] is True
    assert result["overlap_months"] == ["2020-02"]
    assert result["unique_candidate_months"] == ["2020-03"]


def test_assess_source_compatibility_blocks_grain_mismatch_duplicates_and_vintage_gap() -> None:
    primary_ru = _make_state_month_df(
        [
            ("Bihar", "2020-05-01", 20.0, 20_000_000, 38.0),
        ],
        area="Rural",
    )
    candidate_total = _make_state_month_df(
        [
            ("Bihar", "2020-05-01", 40.0, 25_000_000, 38.0),
        ]
    )
    mismatch = assess_source_compatibility(primary_ru, candidate_total)
    assert mismatch["compatible"] is False
    assert any("Mismatch" in r for r in mismatch["reasons"])

    # Same grain, but duplicate key and large discrepancy -> incompatible
    dup_candidate = _make_state_month_df(
        [
            ("Bihar", "2020-05-01", 35.0, 20_000_000, 38.0),
            ("Bihar", "2020-05-01", 36.0, 20_000_000, 38.0),
        ],
        area="Rural",
    )
    blocked = assess_source_compatibility(primary_ru, dup_candidate, rate_tolerance_pp=0.5)
    assert blocked["compatible"] is False
    assert any("duplicate" in r.lower() for r in blocked["reasons"])
    assert any("diverge" in r.lower() for r in blocked["reasons"])


def test_harmonize_rural_urban_pair_uses_common_coverage_and_validates_weighting() -> None:
    # Rural: 900 employed at 10% UR => LF = 1000, unemp = 100
    # Urban: 800 employed at 20% UR => LF = 1000, unemp = 200
    # Combined weighted UR = 300 / 2000 * 100 = 15.0% (NOT arithmetic mean 15%? wait: make LF unequal!)
    # Rural: 900 employed at 10% UR => LF = 1000, unemp = 100
    # Urban: 400 employed at 20% UR => LF = 500, unemp = 100
    # Combined weighted UR = 200 / 1500 * 100 = 13.3333% (vs unweighted mean 15.0%)
    rural_states = _make_state_month_df(
        [
            ("Bihar", "2020-01-01", 10.0, 900.0, 45.0),
            ("Goa", "2020-01-01", 5.0, 190.0, 40.0),  # Rural-only
        ]
    )
    urban_states = _make_state_month_df(
        [
            ("Bihar", "2020-01-01", 20.0, 400.0, 40.0),
            ("Chandigarh", "2020-01-01", 12.0, 300.0, 38.0),  # Urban-only
        ]
    )
    total_states = _make_state_month_df(
        [
            ("Bihar", "2020-01-01", 13.33, 1300.0, 43.2),
        ]
    )

    common_long, report = harmonize_rural_urban_pair(
        rural_state_df=rural_states,
        urban_state_df=urban_states,
        total_state_df=total_states,
        rate_tolerance_pp=0.05,
    )

    assert report["common_state_month_pairs"] == 1
    assert report["common_long_rows"] == 2
    assert set(common_long["region"]) == {"Bihar"}
    assert report["rural_only_excluded"] == {"Goa": 1}
    assert report["urban_only_excluded"] == {"Chandigarh": 1}
    assert report["state_level_weighted_vs_total"]["matched_two_area_state_months"] == 1
    assert report["state_level_weighted_vs_total"]["max_ur_diff_pp"] < 0.01
    assert report["state_level_weighted_vs_total"]["exceeding_tolerance"] == 0


def test_harmonize_handles_100_percent_unemployment_without_inf() -> None:
    rural = _make_state_month_df([("Goa", "2020-04-01", 100.0, 0.0, 30.0)])
    urban = _make_state_month_df([("Goa", "2020-04-01", 100.0, 0.0, 35.0)])
    total = _make_state_month_df([("Goa", "2020-04-01", 100.0, 0.0, 32.0)])

    common_long, report = harmonize_rural_urban_pair(
        rural_state_df=rural,
        urban_state_df=urban,
        total_state_df=total,
    )
    assert len(common_long) == 2
    assert report["state_level_weighted_vs_total"]["matched_two_area_state_months"] == 1
    assert report["state_level_weighted_vs_total"]["max_ur_diff_pp"] is None

