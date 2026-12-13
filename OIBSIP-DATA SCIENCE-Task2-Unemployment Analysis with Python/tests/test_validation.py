"""Unit tests for schema validation and quality diagnostics."""

from __future__ import annotations

import pandas as pd

from unemployment_eda.data.validation import build_quality_report, validate_schema


def test_validate_schema_flags_missing_columns_and_empty_frame() -> None:
    bad_df = pd.DataFrame({"region": ["Bihar"], "date": ["2020-01-31"]})
    errors = validate_schema(bad_df)
    assert len(errors) == 1
    assert "unemployment_rate" in errors[0]
    assert "estimated_employed" in errors[0]

    empty_valid_cols = pd.DataFrame(
        columns=["region", "date", "unemployment_rate", "estimated_employed", "labour_participation_rate"]
    )
    empty_errors = validate_schema(empty_valid_cols)
    assert "zero rows" in empty_errors[0].lower()


def test_build_quality_report_flags_ranges_and_duplicate_types() -> None:
    df = pd.DataFrame(
        {
            "region": ["India", "Bihar", "Bihar", "Bihar", "Tripura"],
            "date": pd.to_datetime(
                ["2020-01-31", "2020-01-31", "2020-01-31", "2020-01-31", "2020-02-29"]
            ),
            "month": pd.to_datetime(
                ["2020-01-01", "2020-01-01", "2020-01-01", "2020-01-01", "2020-02-01"]
            ),
            "unemployment_rate": [8.0, -2.0, -2.0, 105.0, 15.0],
            "estimated_employed": [400_000_000, -50, -50, 1000, 500_000],
            "labour_participation_rate": [42.0, 110.0, 110.0, 35.0, 48.0],
            "source_dataset": ["dataset_b"] * 5,
            "source_file": ["f1", "f1", "f2", "f1", "f1"],
        }
    )

    report = build_quality_report(df)
    assert report["passed_critical_checks"] is False
    assert report["range_violations"]["unemployment_rate_lt_0"] == 2
    assert report["range_violations"]["unemployment_rate_gt_100"] == 1
    assert report["range_violations"]["labour_participation_rate_gt_100"] == 2
    assert report["range_violations"]["estimated_employed_lt_0"] == 2

    # Analytical exact dup excludes source_file ('f1' vs 'f2' on Bihar -2.0 row) -> 1 exact dup
    assert report["exact_duplicate_count"] == 1
    # Logical key ('region', 'month') has 2 duplicates across the 3 Bihar 2020-01 rows
    assert report["logical_key_duplicate_count"] == 2

    rc = report["region_coverage"]
    assert rc["includes_national_india"] is True
    assert rc["national_row_count"] == 1
    assert rc["state_count"] == 2
    assert rc["incomplete_states"] == {"Bihar": 1, "Tripura": 1}


def test_build_quality_report_tracks_min_sensitivity_months() -> None:
    months = pd.date_range("2016-01-01", periods=60, freq="MS")
    full_state = pd.DataFrame(
        {
            "region": ["Maharashtra"] * 60,
            "date": months,
            "month": months,
            "unemployment_rate": [5.0] * 60,
            "estimated_employed": [40_000_000] * 60,
            "labour_participation_rate": [42.0] * 60,
        }
    )
    partial_state = pd.DataFrame(
        {
            "region": ["Tripura"] * 40,
            "date": months[-40:],
            "month": months[-40:],
            "unemployment_rate": [20.0] * 40,
            "estimated_employed": [1_400_000] * 40,
            "labour_participation_rate": [50.0] * 40,
        }
    )
    combined = pd.concat([full_state, partial_state], ignore_index=True)
    report = build_quality_report(combined, min_sensitivity_months=54)
    assert report["passed_critical_checks"] is True
    assert report["region_coverage"]["states_below_min_sensitivity_months"] == {"Tripura": 40}
