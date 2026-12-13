"""Reusable chart styling and Matplotlib/Seaborn figure generation."""

from unemployment_eda.visualization.charts import (
    CORRELATION_DISPLAY_LABELS,
    plot_correlation_heatmap,
    plot_covid_comparison,
    plot_india_unemployment_trend,
    plot_rural_urban_trend,
    plot_state_month_heatmap,
    plot_three_state_trends,
    plot_top_10_states,
)
from unemployment_eda.visualization.style import (
    PALETTE,
    add_covid_boundary,
    apply_chart_theme,
    finalize_and_save_figure,
    format_date_axis,
    validate_chart_dataframe,
)

__all__ = [
    "CORRELATION_DISPLAY_LABELS",
    "PALETTE",
    "add_covid_boundary",
    "apply_chart_theme",
    "finalize_and_save_figure",
    "format_date_axis",
    "plot_correlation_heatmap",
    "plot_covid_comparison",
    "plot_india_unemployment_trend",
    "plot_rural_urban_trend",
    "plot_state_month_heatmap",
    "plot_three_state_trends",
    "plot_top_10_states",
    "validate_chart_dataframe",
]
