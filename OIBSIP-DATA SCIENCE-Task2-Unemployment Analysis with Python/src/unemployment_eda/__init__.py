"""Unemployment Analysis in India — reusable EDA package."""

from unemployment_eda.config import (
    COVID_START_DATE,
    MIN_SENSITIVITY_MONTHS,
    NATIONAL_REGION_NAME,
    PROJECT_ROOT,
    ensure_output_directories,
)

__version__ = "0.1.0"

__all__ = [
    "COVID_START_DATE",
    "MIN_SENSITIVITY_MONTHS",
    "NATIONAL_REGION_NAME",
    "PROJECT_ROOT",
    "__version__",
    "ensure_output_directories",
]
