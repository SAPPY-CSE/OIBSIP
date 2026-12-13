"""Chronological 80/20 train/test splitting by unique month without shuffling."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pandas as pd

from unemployment_eda.config import (
    DEFAULT_TRAIN_FRACTION,
    OUTPUT_REPORTS_DIR,
    OUTPUT_TABLES_DIR,
    PROCESSED_DATA_DIR,
)


def chronological_train_test_split(
    df: pd.DataFrame,
    date_column: str = "month",
    train_fraction: float = DEFAULT_TRAIN_FRACTION,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Split records chronologically by unique sorted month without shuffling rows."""
    if not 0.0 < train_fraction < 1.0:
        raise ValueError("train_fraction must be between 0 and 1.")
    if date_column not in df.columns:
        raise ValueError(f"Missing date column: {date_column}")
    if len(df) == 0:
        raise ValueError("Cannot split an empty DataFrame.")

    parsed_dates = pd.to_datetime(df[date_column], errors="coerce")
    if parsed_dates.isna().any():
        bad_count = int(parsed_dates.isna().sum())
        raise ValueError(
            f"The split requires valid dates for every row ({bad_count} invalid/missing). "
            "Resolve invalid dates during cleaning before splitting."
        )

    row_months = parsed_dates.dt.to_period("M")
    unique_months = sorted(row_months.unique())
    if len(unique_months) < 2:
        raise ValueError("At least two unique months are required for a train/test split.")

    split_index = math.floor(len(unique_months) * train_fraction)
    split_index = max(1, min(split_index, len(unique_months) - 1))
    first_test_month = unique_months[split_index]

    train_mask = row_months < first_test_month
    test_mask = row_months >= first_test_month

    sort_cols = [date_column] + [c for c in ("region", "area") if c in df.columns and c != date_column]
    train_df = df.loc[train_mask].copy().sort_values(sort_cols, kind="mergesort").reset_index(drop=True)
    test_df = df.loc[test_mask].copy().sort_values(sort_cols, kind="mergesort").reset_index(drop=True)

    train_months = set(row_months.loc[train_mask].unique())
    test_months = set(row_months.loc[test_mask].unique())
    overlap_months = train_months & test_months
    if overlap_months:
        raise AssertionError(f"Month overlap detected between train and test: {overlap_months}")
    if len(train_df) + len(test_df) != len(df):
        raise AssertionError("Row count mismatch after chronological splitting.")

    train_month_count = len(train_months)
    test_month_count = len(test_months)
    total_months = len(unique_months)
    total_rows = len(df)

    metadata: dict[str, Any] = {
        "method": "chronological_by_unique_month",
        "train_fraction_requested": train_fraction,
        "total_month_count": total_months,
        "train_month_count": train_month_count,
        "test_month_count": test_month_count,
        "train_month_fraction": round(train_month_count / total_months, 6),
        "test_month_fraction": round(test_month_count / total_months, 6),
        "total_row_count": total_rows,
        "train_row_count": int(len(train_df)),
        "test_row_count": int(len(test_df)),
        "train_row_fraction": round(len(train_df) / total_rows, 6),
        "test_row_fraction": round(len(test_df) / total_rows, 6),
        "train_start_month": str(unique_months[0]),
        "train_end_month": str(unique_months[split_index - 1]),
        "test_start_month": str(unique_months[split_index]),
        "test_end_month": str(unique_months[-1]),
        "month_overlap_count": 0,
        "shuffle": False,
    }
    return train_df, test_df, metadata


def save_split_outputs(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    metadata: dict[str, Any],
    india_metadata: dict[str, Any] | None = None,
    processed_dir: Path = PROCESSED_DATA_DIR,
    tables_dir: Path = OUTPUT_TABLES_DIR,
    reports_dir: Path = OUTPUT_REPORTS_DIR,
) -> None:
    """Persist train/test CSVs, summary table, and Markdown split report."""
    processed_dir.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    train_df.to_csv(processed_dir / "train.csv", index=False)
    test_df.to_csv(processed_dir / "test.csv", index=False)

    summary_rows = [
        {
            "series": "M_Total_states",
            "partition": "train",
            "month_count": metadata["train_month_count"],
            "month_pct": round(metadata["train_month_fraction"] * 100.0, 2),
            "row_count": metadata["train_row_count"],
            "row_pct": round(metadata["train_row_fraction"] * 100.0, 2),
            "start_month": metadata["train_start_month"],
            "end_month": metadata["train_end_month"],
            "shuffle": metadata["shuffle"],
        },
        {
            "series": "M_Total_states",
            "partition": "test",
            "month_count": metadata["test_month_count"],
            "month_pct": round(metadata["test_month_fraction"] * 100.0, 2),
            "row_count": metadata["test_row_count"],
            "row_pct": round(metadata["test_row_fraction"] * 100.0, 2),
            "start_month": metadata["test_start_month"],
            "end_month": metadata["test_end_month"],
            "shuffle": metadata["shuffle"],
        },
    ]
    if india_metadata is not None:
        summary_rows.extend(
            [
                {
                    "series": "M_Total_India",
                    "partition": "train",
                    "month_count": india_metadata["train_month_count"],
                    "month_pct": round(india_metadata["train_month_fraction"] * 100.0, 2),
                    "row_count": india_metadata["train_row_count"],
                    "row_pct": round(india_metadata["train_row_fraction"] * 100.0, 2),
                    "start_month": india_metadata["train_start_month"],
                    "end_month": india_metadata["train_end_month"],
                    "shuffle": india_metadata["shuffle"],
                },
                {
                    "series": "M_Total_India",
                    "partition": "test",
                    "month_count": india_metadata["test_month_count"],
                    "month_pct": round(india_metadata["test_month_fraction"] * 100.0, 2),
                    "row_count": india_metadata["test_row_count"],
                    "row_pct": round(india_metadata["test_row_fraction"] * 100.0, 2),
                    "start_month": india_metadata["test_start_month"],
                    "end_month": india_metadata["test_end_month"],
                    "shuffle": india_metadata["shuffle"],
                },
            ]
        )

    pd.DataFrame(summary_rows).to_csv(
        tables_dir / "train_test_split_summary.csv", index=False
    )

    lines = [
        "# Chronological 80/20 Train/Test Split Report",
        "",
        f"- **Method:** `{metadata['method']}` (`shuffle={metadata['shuffle']}`)",
        f"- **Requested train fraction:** `{metadata['train_fraction_requested']}`",
        f"- **Month overlap between train & test:** `{metadata['month_overlap_count']}`",
        "- **EDA usage policy:** The full 68-month cleaned dataset remains intact for all descriptive EDA charts, regional comparisons, correlations, and COVID-period summaries. This holdout split prepares leakage-safe partitions without adding or claiming a predictive model.",
        "",
        "## State-Month Partition (`M_Total`, Excluding `'India'`)",
        "",
        "| Partition | Months | Month % | Rows | Row % | Start Month | End Month |",
        "|---|---:|---:|---:|---:|---|---|",
        f"| Train | {metadata['train_month_count']} | {metadata['train_month_fraction'] * 100.0:.2f}% | {metadata['train_row_count']} | {metadata['train_row_fraction'] * 100.0:.2f}% | `{metadata['train_start_month']}` | `{metadata['train_end_month']}` |",
        f"| Test | {metadata['test_month_count']} | {metadata['test_month_fraction'] * 100.0:.2f}% | {metadata['test_row_count']} | {metadata['test_row_fraction'] * 100.0:.2f}% | `{metadata['test_start_month']}` | `{metadata['test_end_month']}` |",
    ]
    if india_metadata is not None:
        lines.extend(
            [
                "",
                "## National `'India'` Partition (`M_Total`, Separated From States)",
                "",
                "| Partition | Months | Month % | Rows | Row % | Start Month | End Month |",
                "|---|---:|---:|---:|---:|---|---|",
                f"| Train | {india_metadata['train_month_count']} | {india_metadata['train_month_fraction'] * 100.0:.2f}% | {india_metadata['train_row_count']} | {india_metadata['train_row_fraction'] * 100.0:.2f}% | `{india_metadata['train_start_month']}` | `{india_metadata['train_end_month']}` |",
                f"| Test | {india_metadata['test_month_count']} | {india_metadata['test_month_fraction'] * 100.0:.2f}% | {india_metadata['test_row_count']} | {india_metadata['test_row_fraction'] * 100.0:.2f}% | `{india_metadata['test_start_month']}` | `{india_metadata['test_end_month']}` |",
            ]
        )
    (reports_dir / "train_test_split_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
