"""Unit tests for chronological 80/20 train/test splitting integrity."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from unemployment_eda.data.splitting import chronological_train_test_split, save_split_outputs


def _make_monthly_panel(n_months: int = 68, states: tuple[str, ...] = ("Bihar", "Maharashtra")) -> pd.DataFrame:
    months = pd.date_range("2016-01-01", periods=n_months, freq="MS")
    rows = []
    for month_ts in months:
        for state in states:
            rows.append(
                {
                    "region": state,
                    "month": month_ts,
                    "unemployment_rate": 8.0,
                    "estimated_employed": 10_000_000.0,
                    "labour_participation_rate": 42.0,
                }
            )
    return pd.DataFrame(rows)


def test_chronological_split_68_months_yields_54_train_14_test_without_overlap() -> None:
    df = _make_monthly_panel(n_months=68, states=("Bihar", "Maharashtra", "West Bengal"))
    snapshot = df.copy(deep=True)

    train_df, test_df, meta = chronological_train_test_split(df, date_column="month", train_fraction=0.8)

    pd.testing.assert_frame_equal(df, snapshot)
    assert meta["method"] == "chronological_by_unique_month"
    assert meta["shuffle"] is False
    assert meta["train_month_count"] == 54
    assert meta["test_month_count"] == 14
    assert meta["train_start_month"] == "2016-01"
    assert meta["train_end_month"] == "2020-06"
    assert meta["test_start_month"] == "2020-07"
    assert meta["test_end_month"] == "2021-08"
    assert meta["month_overlap_count"] == 0
    assert len(train_df) == 54 * 3
    assert len(test_df) == 14 * 3
    assert len(train_df) + len(test_df) == len(df)

    train_months = set(train_df["month"].dt.to_period("M"))
    test_months = set(test_df["month"].dt.to_period("M"))
    assert train_months.isdisjoint(test_months)
    assert max(train_months) < min(test_months)


def test_chronological_split_keeps_same_month_rows_together_with_unequal_counts() -> None:
    rows = [
        {"region": "Bihar", "month": "2020-01-01", "val": 1},
        {"region": "Goa", "month": "2020-01-01", "val": 2},
        {"region": "Bihar", "month": "2020-02-01", "val": 3},
        {"region": "Bihar", "month": "2020-03-01", "val": 4},
        {"region": "Bihar", "month": "2020-04-01", "val": 5},
        {"region": "Goa", "month": "2020-05-01", "val": 6},
        {"region": "Maharashtra", "month": "2020-05-01", "val": 7},
    ]
    df = pd.DataFrame(rows)
    df["month"] = pd.to_datetime(df["month"])

    train_df, test_df, meta = chronological_train_test_split(df, train_fraction=0.8)
    assert meta["train_month_count"] == 4
    assert meta["test_month_count"] == 1
    assert set(train_df["month"].dt.strftime("%Y-%m")) == {"2020-01", "2020-02", "2020-03", "2020-04"}
    assert set(test_df["month"].dt.strftime("%Y-%m")) == {"2020-05"}
    assert len(test_df) == 2
    assert len(train_df) + len(test_df) == len(df)


def test_chronological_split_rejects_invalid_inputs() -> None:
    df = _make_monthly_panel(n_months=5)
    with pytest.raises(ValueError, match="train_fraction"):
        chronological_train_test_split(df, train_fraction=1.0)
    with pytest.raises(ValueError, match="Missing date column"):
        chronological_train_test_split(df, date_column="missing_col")
    with pytest.raises(ValueError, match="At least two unique months"):
        chronological_train_test_split(_make_monthly_panel(n_months=1))

    bad_dates = df.copy()
    bad_dates.loc[0, "month"] = pd.NaT
    with pytest.raises(ValueError, match="valid dates"):
        chronological_train_test_split(bad_dates)


def test_save_split_outputs_writes_artifacts(tmp_path: Path) -> None:
    df = _make_monthly_panel(n_months=10)
    train_df, test_df, meta = chronological_train_test_split(df)

    processed = tmp_path / "processed"
    tables = tmp_path / "tables"
    reports = tmp_path / "reports"
    save_split_outputs(
        train_df,
        test_df,
        meta,
        processed_dir=processed,
        tables_dir=tables,
        reports_dir=reports,
    )

    assert (processed / "train.csv").is_file()
    assert (processed / "test.csv").is_file()
    assert (tables / "train_test_split_summary.csv").is_file()
    assert (reports / "train_test_split_report.md").is_file()
    summary = pd.read_csv(tables / "train_test_split_summary.csv")
    assert summary["row_count"].sum() == len(df)
