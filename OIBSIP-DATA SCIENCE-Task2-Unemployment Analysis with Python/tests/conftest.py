"""Pytest configuration and shared synthetic test fixtures."""

from __future__ import annotations

import pandas as pd
import pytest


@pytest.fixture()
def synthetic_raw_cmie_df() -> pd.DataFrame:
    """Small synthetic DataFrame mimicking CMIE header spaces, empty rows, and 'India' row."""
    return pd.DataFrame(
        {
            "Region": [
                "India",
                " Maharashtra ",
                "Bihar",
                None,
                " Maharashtra ",
                "Tripura",
            ],
            " Date": [
                " 31-05-2019",
                " 31-05-2019 ",
                "30-06-2019",
                None,
                " 31-05-2019 ",
                "31-07-2019",
            ],
            " Frequency": [" M", "M ", "M", None, "M ", "M"],
            " Estimated Unemployment Rate (%)": ["7.03", "4.50", "12.25", None, "4.50", "25.00"],
            " Estimated Employed": ["400000000", "42000000", "27000000", None, "42000000", "1400000"],
            " Estimated Labour Participation Rate (%)": ["43.10", "41.5", "39.0", None, "41.5", "55.0"],
        }
    )
