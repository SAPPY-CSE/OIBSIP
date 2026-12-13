"""Unit tests for Phase 4 visualization styling, charts, error handling, and missing-data safety."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from unemployment_eda.visualization import (
    plot_correlation_heatmap,
    plot_covid_comparison,
    plot_india_unemployment_trend,
    plot_rural_urban_trend,
    plot_state_month_heatmap,
    plot_three_state_trends,
    plot_top_10_states,
)


def _assert_valid_png(path: Path) -> None:
    assert path.exists()
    data = path.read_bytes()
    assert len(data) > 1000
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert plt.get_fignums() == []


def test_all_seven_charts_save_expected_filenames_without_mutating_inputs(tmp_path: Path) -> None:
    months = pd.date_range("2020-01-01", periods=6, freq="MS")

    india_df = pd.DataFrame(
        {
            "month": months,
            "published_unemployment_rate": [7.2, 7.8, 8.8, 23.5, 21.7, 10.2],
            "reconstructed_unemployment_rate": [7.3, 7.8, 8.8, 23.9, 21.8, 10.2],
            "contributing_states": [26, 26, 27, 26, 27, 27],
        }
    )
    india_orig = india_df.copy(deep=True)
    p1 = tmp_path / "01_india_unemployment_trend.png"
    plot_india_unemployment_trend(india_df, p1, close=True)
    _assert_valid_png(p1)
    pd.testing.assert_frame_equal(india_df, india_orig)

    three_df = pd.DataFrame(
        {
            "region": ["Uttar Pradesh"] * 6 + ["Maharashtra"] * 6 + ["West Bengal"] * 6,
            "month": list(months) * 3,
            "unemployment_rate": [
                8.0, 9.0, 10.0, 21.5, 20.0, 9.5,
                5.0, 4.7, 5.8, 20.9, 15.8, 9.0,
                5.5, 4.9, 6.9, 17.4, 17.4, 6.5,
            ],
        }
    )
    p2 = tmp_path / "02_three_state_trends.png"
    plot_three_state_trends(three_df, p2, close=True)
    _assert_valid_png(p2)

    top_df = pd.DataFrame(
        {
            "region": ["India", "Tripura", "Haryana", "Delhi"],
            "mean_unemployment_rate": [9.0, 22.9, 18.6, 11.7],
            "valid_months": [68, 47, 68, 68],
        }
    )
    p3 = tmp_path / "03_top_10_states.png"
    plot_top_10_states(top_df, p3, close=True)
    _assert_valid_png(p3)

    corr_csv_style = pd.DataFrame(
        {
            "Unnamed: 0": ["unemployment_rate", "estimated_employed", "labour_participation_rate"],
            "unemployment_rate": [1.0, -0.21, 0.04],
            "estimated_employed": [-0.21, 1.0, -0.04],
            "labour_participation_rate": [0.04, -0.04, 1.0],
        }
    )
    p4 = tmp_path / "04_metric_correlation_heatmap.png"
    plot_correlation_heatmap(corr_csv_style, p4, observation_count=1754, close=True)
    _assert_valid_png(p4)

    covid_df = pd.DataFrame(
        {
            "definition": [
                "Primary (Pre-COVID < 2020-03-01 vs COVID >= 2020-03-01)",
                "Primary (Pre-COVID < 2020-03-01 vs COVID >= 2020-03-01)",
                "Sensitivity (2020-03 transition excluded; >= 2020-04-01)",
                "Sensitivity (2020-03 transition excluded; >= 2020-04-01)",
            ],
            "covid_period": ["Pre-COVID", "COVID/lockdown", "Pre-COVID", "COVID/lockdown"],
            "month_count": [50, 18, 50, 17],
            "start_month": ["2016-01", "2020-03", "2016-01", "2020-04"],
            "end_month": ["2020-02", "2021-08", "2020-02", "2021-08"],
            "mean_unemployment_rate": [6.59, 9.63, 6.59, 9.68],
            "median_unemployment_rate": [6.68, 8.145, 6.68, 7.97],
            "abs_change_ur_pp": [np.nan, 3.04, np.nan, 3.09],
            "rel_change_ur_pct": [np.nan, 46.17, np.nan, 46.95],
        }
    )
    p5 = tmp_path / "05_covid_period_comparison.png"
    fig5 = plot_covid_comparison(covid_df, p5, close=True)
    legend_texts = [t.get_text() for t in fig5.axes[0].get_legend().get_texts()]
    assert any("8.145%" in text and "6.680%" in text for text in legend_texts)
    _assert_valid_png(p5)

    ru_df = pd.DataFrame(
        {
            "month": months,
            "common_states_rural_unemployment_rate": [6.5, 7.4, 8.3, 23.6, 21.2, 8.0],
            "common_states_urban_unemployment_rate": [8.1, 8.6, 9.4, 25.7, 23.1, 10.5],
            "common_contributing_states": [25, 26, 24, 25, 24, 26],
        }
    )
    p6 = tmp_path / "06_rural_urban_trend.png"
    plot_rural_urban_trend(ru_df, p6, close=True)
    _assert_valid_png(p6)

    state_month_df = three_df.copy()
    p7 = tmp_path / "07_state_month_heatmap.png"
    plot_state_month_heatmap(state_month_df, p7, close=True)
    _assert_valid_png(p7)


def test_charts_validate_missing_columns_empty_inputs_and_missing_months(tmp_path: Path) -> None:
    empty = pd.DataFrame()
    with pytest.raises(ValueError, match="missing required column"):
        plot_india_unemployment_trend(empty, tmp_path / "empty.png")

    with pytest.raises(ValueError, match="empty DataFrame"):
        plot_top_10_states(
            pd.DataFrame(columns=["region", "mean_unemployment_rate", "valid_months"]),
            tmp_path / "empty_top.png",
        )

    with pytest.raises(ValueError, match="missing required column"):
        plot_rural_urban_trend(pd.DataFrame({"month": ["2020-01-01"]}), tmp_path / "bad_ru.png")

    with pytest.raises(ValueError, match="missing expected metric"):
        plot_correlation_heatmap(pd.DataFrame({"a": [1.0]}, index=["a"]), tmp_path / "bad_corr.png")

    with pytest.raises(ValueError, match="must be excluded"):
        plot_three_state_trends(
            pd.DataFrame(
                {
                    "region": ["India", "Maharashtra"],
                    "month": pd.to_datetime(["2020-01-01", "2020-01-01"]),
                    "unemployment_rate": [7.5, 5.0],
                }
            ),
            tmp_path / "bad_india.png",
        )

    # Missing monthly observations (NaN gaps) render cleanly without zero-filling or failure
    gapped = pd.DataFrame(
        {
            "region": ["State A", "State A", "State A", "State B", "State B"],
            "month": pd.to_datetime(["2020-01-01", "2020-02-01", "2020-04-01", "2020-01-01", "2020-04-01"]),
            "unemployment_rate": [5.0, np.nan, 20.0, 8.0, 25.0],
        }
    )
    out_gap_ts = tmp_path / "gap_ts.png"
    out_gap_hm = tmp_path / "gap_hm.png"
    plot_three_state_trends(gapped, out_gap_ts, close=True)
    plot_state_month_heatmap(gapped, out_gap_hm, close=True)
    _assert_valid_png(out_gap_ts)
    _assert_valid_png(out_gap_hm)
