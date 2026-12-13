"""Data ingestion, schema normalization, cleaning, validation, harmonization, and splitting."""

from unemployment_eda.data.cleaning import (
    clean_unemployment_data,
    split_national_and_state_rows,
)
from unemployment_eda.data.harmonization import (
    assess_source_compatibility,
    harmonize_rural_urban_pair,
    run_phase2_pipeline,
)
from unemployment_eda.data.loader import (
    discover_csv_files,
    load_cmie_table,
    load_csv,
    load_dataset_b_monthly,
    read_banner_line,
)
from unemployment_eda.data.schema import (
    COLUMN_ALIASES,
    REQUIRED_COLUMNS,
    normalise_column_name,
    rename_to_canonical_schema,
)
from unemployment_eda.data.splitting import (
    chronological_train_test_split,
    save_split_outputs,
)
from unemployment_eda.data.validation import build_quality_report, validate_schema

__all__ = [
    "COLUMN_ALIASES",
    "REQUIRED_COLUMNS",
    "assess_source_compatibility",
    "build_quality_report",
    "chronological_train_test_split",
    "clean_unemployment_data",
    "discover_csv_files",
    "harmonize_rural_urban_pair",
    "load_cmie_table",
    "load_csv",
    "load_dataset_b_monthly",
    "normalise_column_name",
    "read_banner_line",
    "rename_to_canonical_schema",
    "run_phase2_pipeline",
    "save_split_outputs",
    "split_national_and_state_rows",
    "validate_schema",
]
