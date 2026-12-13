"""Central project configuration using relative paths from package location."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
RAW_DATASET_A_DIR = RAW_DATA_DIR / "dataset_a"
RAW_DATASET_B_DIR = RAW_DATA_DIR / "dataset_b"
INTERIM_DATA_DIR = DATA_DIR / "interim"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
OUTPUT_FIGURES_DIR = OUTPUTS_DIR / "figures"
OUTPUT_TABLES_DIR = OUTPUTS_DIR / "tables"
OUTPUT_REPORTS_DIR = OUTPUTS_DIR / "reports"

# Approved primary monthly files (Dataset B) and external vintage reference (Dataset A)
DATASET_B_TOTAL_PATH = RAW_DATASET_B_DIR / "Unemployment_Rate_M_Total.txt"
DATASET_B_RURAL_PATH = RAW_DATASET_B_DIR / "Unemployment_Rate_M_Rural.txt"
DATASET_B_URBAN_PATH = RAW_DATASET_B_DIR / "Unemployment_Rate_M_Urban.txt"
DATASET_B_SKIPROWS = 1

DATASET_A_PRIMARY_PATH = RAW_DATASET_A_DIR / "Unemployment in India.csv"
DATASET_A_SUPPLEMENTARY_PATH = RAW_DATASET_A_DIR / "Unemployment_Rate_upto_11_2020.csv"

# Analytical and splitting constants
COVID_START_DATE = "2020-03-01"
TRANSITION_SENSITIVITY_COVID_START_DATE = "2020-04-01"
NATIONAL_REGION_NAME = "India"
MIN_SENSITIVITY_MONTHS = 54
DEFAULT_TRAIN_FRACTION = 0.8
FIGURE_DPI = 200

CORE_METRIC_COLUMNS = (
    "unemployment_rate",
    "estimated_employed",
    "labour_participation_rate",
)

CANONICAL_COLUMNS = (
    "region",
    "date",
    "month",
    "frequency",
    "unemployment_rate",
    "estimated_employed",
    "labour_participation_rate",
    "area",
    "region_group",
    "longitude",
    "latitude",
    "source_dataset",
    "source_file",
)


def ensure_output_directories() -> None:
    """Create interim, processed, and output directories if they do not exist."""
    for directory in (
        INTERIM_DATA_DIR,
        PROCESSED_DATA_DIR,
        OUTPUT_FIGURES_DIR,
        OUTPUT_TABLES_DIR,
        OUTPUT_REPORTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
