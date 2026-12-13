"""Unit tests for data loading, schema mapping, cleaning, and national/state separation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from unemployment_eda.data.cleaning import (
    clean_unemployment_data,
    split_national_and_state_rows,
)
from unemployment_eda.data.loader import discover_csv_files, load_cmie_table, load_csv
from unemployment_eda.data.schema import normalise_column_name, rename_to_canonical_schema


def test_load_cmie_table_skips_banner_and_missing_raises(tmp_path: Path) -> None:
    sample_txt = tmp_path / "sample_M_Total.txt"
    sample_txt.write_text(
        "Unemployment_Rate : Total\n"
        "Region, Date, Frequency, Estimated Unemployment Rate (%), Estimated Employed, Estimated Labour Participation Rate (%)\n"
        "India, 31-01-2016, M, 8.5, 400000000, 44.0\n",
        encoding="utf-8",
    )
    df, banner = load_cmie_table(sample_txt, skiprows=1)
    assert banner == "Unemployment_Rate : Total"
    assert len(df) == 1
    assert list(df.columns)[0] == "Region"

    with pytest.raises(FileNotFoundError):
        load_csv(tmp_path / "does_not_exist.csv")


def test_discover_csv_files_deterministic_and_non_merging(tmp_path: Path) -> None:
    (tmp_path / "b.csv").write_text("a\n1\n", encoding="utf-8")
    (tmp_path / "a.csv").write_text("a\n2\n", encoding="utf-8")
    (tmp_path / "ignore.txt").write_text("x\n", encoding="utf-8")

    files = discover_csv_files(tmp_path)
    assert [f.name for f in files] == ["a.csv", "b.csv"]


def test_schema_normalisation_and_collision_error() -> None:
    assert normalise_column_name("  Estimated Labor Participation Rate (%) ") == "labour_participation_rate"
    assert normalise_column_name(" Estimated Unemployment Rate (%)") == "unemployment_rate"

    dup_df = pd.DataFrame({"Region": ["Bihar"], " region ": ["Goa"]})
    with pytest.raises(ValueError, match="Duplicate canonical column mapping"):
        rename_to_canonical_schema(dup_df)


def test_clean_unemployment_data_handles_whitespace_dates_numerics_and_immutability(
    synthetic_raw_cmie_df: pd.DataFrame,
) -> None:
    original_snapshot = synthetic_raw_cmie_df.copy(deep=True)
    cleaned, report = clean_unemployment_data(
        synthetic_raw_cmie_df,
        source_dataset="dataset_b",
        source_file="Unemployment_Rate_M_Total.txt",
    )

    # Input DataFrame must never be mutated
    pd.testing.assert_frame_equal(synthetic_raw_cmie_df, original_snapshot)

    assert report["initial_rows"] == 6
    assert report["empty_rows_removed"] == 1
    assert report["exact_duplicates_removed"] == 1
    assert report["invalid_dates_count"] == 0
    assert report["final_rows"] == 4

    assert list(cleaned["region"]) == ["India", "Maharashtra", "Bihar", "Tripura"]
    assert cleaned.loc[1, "date"] == pd.Timestamp("2019-05-31")
    assert cleaned.loc[1, "month"] == pd.Timestamp("2019-05-01")
    assert pd.api.types.is_numeric_dtype(cleaned["unemployment_rate"])
    assert pd.api.types.is_numeric_dtype(cleaned["estimated_employed"])
    assert (cleaned["source_dataset"] == "dataset_b").all()
    assert (cleaned["source_file"] == "Unemployment_Rate_M_Total.txt").all()


def test_clean_unemployment_data_reports_invalid_dates_and_numeric_coercions() -> None:
    df = pd.DataFrame(
        {
            "Region": ["Bihar", "Goa"],
            " Date": ["31-05-2019", "not-a-date"],
            " Estimated Unemployment Rate (%)": ["10.5", "bad_num"],
            " Estimated Employed": ["1000", "2000"],
            " Estimated Labour Participation Rate (%)": ["40.0", "41.0"],
        }
    )
    cleaned, report = clean_unemployment_data(df, "dataset_b", "test.txt")

    assert report["invalid_dates_count"] == 1
    assert report["numeric_coercions"]["unemployment_rate"] == 1
    assert pd.isna(cleaned.loc[1, "date"])
    assert pd.isna(cleaned.loc[1, "month"])
    assert pd.isna(cleaned.loc[1, "unemployment_rate"])


def test_split_national_and_state_rows_excludes_india() -> None:
    df = pd.DataFrame(
        {
            "region": ["India", "Bihar", "Maharashtra", "India"],
            "month": pd.to_datetime(["2020-01-01", "2020-01-01", "2020-01-01", "2020-02-01"]),
        }
    )
    national_df, state_df = split_national_and_state_rows(df)
    assert len(national_df) == 2
    assert set(national_df["region"]) == {"India"}
    assert len(state_df) == 2
    assert "India" not in set(state_df["region"])

    with pytest.raises(ValueError, match="missing 'region'"):
        split_national_and_state_rows(pd.DataFrame({"month": ["2020-01-01"]}))
