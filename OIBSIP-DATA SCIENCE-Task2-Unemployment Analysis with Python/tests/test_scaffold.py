"""Phase 1 scaffold smoke tests verifying configuration and package structure."""

from __future__ import annotations

import importlib

import unemployment_eda
from unemployment_eda import config


def test_package_imports() -> None:
    """Verify every scaffolded module imports cleanly."""
    modules = (
        "unemployment_eda",
        "unemployment_eda.config",
        "unemployment_eda.data",
        "unemployment_eda.data.loader",
        "unemployment_eda.data.schema",
        "unemployment_eda.data.cleaning",
        "unemployment_eda.data.validation",
        "unemployment_eda.data.harmonization",
        "unemployment_eda.data.splitting",
        "unemployment_eda.analysis",
        "unemployment_eda.analysis.aggregation",
        "unemployment_eda.analysis.regional",
        "unemployment_eda.analysis.temporal",
        "unemployment_eda.analysis.covid_comparison",
        "unemployment_eda.analysis.correlation",
        "unemployment_eda.visualization",
        "unemployment_eda.visualization.style",
        "unemployment_eda.visualization.charts",
        "unemployment_eda.reporting",
        "unemployment_eda.reporting.summaries",
    )
    for module_name in modules:
        mod = importlib.import_module(module_name)
        assert mod is not None
    assert unemployment_eda.__version__ == "0.1.0"


def test_config_constants_and_directories() -> None:
    """Verify project-relative paths, analytical constants, and output directories."""
    assert config.PROJECT_ROOT.is_dir()
    assert (config.PROJECT_ROOT / "pyproject.toml").is_file()
    assert config.COVID_START_DATE == "2020-03-01"
    assert config.NATIONAL_REGION_NAME == "India"
    assert config.MIN_SENSITIVITY_MONTHS == 54
    assert config.DATASET_B_SKIPROWS == 1
    assert config.DEFAULT_TRAIN_FRACTION == 0.8

    config.ensure_output_directories()
    for expected_dir in (
        config.INTERIM_DATA_DIR,
        config.PROCESSED_DATA_DIR,
        config.OUTPUT_FIGURES_DIR,
        config.OUTPUT_TABLES_DIR,
        config.OUTPUT_REPORTS_DIR,
    ):
        assert expected_dir.is_dir()
