"""Statistical aggregation, regional rankings, temporal trends, COVID comparisons, and correlations."""

from unemployment_eda.analysis.aggregation import (
    add_labour_force_estimates,
    aggregate_india_monthly,
    aggregate_state_month,
    build_national_comparison_table,
)
from unemployment_eda.analysis.correlation import (
    CORRELATION_COLUMNS,
    correlation_observation_counts,
    metric_correlation,
    within_state_demeaned_correlation,
)
from unemployment_eda.analysis.covid_comparison import (
    add_covid_period_label,
    compare_covid_period_sensitivity,
    compare_covid_periods,
    compare_regions_by_period,
)
from unemployment_eda.analysis.regional import (
    regional_summary,
    select_representative_regions,
    top_regions,
)
from unemployment_eda.analysis.temporal import (
    monthly_national_trend,
    rural_urban_monthly_comparison,
    selected_state_trends,
)

__all__ = [
    "CORRELATION_COLUMNS",
    "add_covid_period_label",
    "add_labour_force_estimates",
    "aggregate_india_monthly",
    "aggregate_state_month",
    "build_national_comparison_table",
    "compare_covid_period_sensitivity",
    "compare_covid_periods",
    "compare_regions_by_period",
    "correlation_observation_counts",
    "metric_correlation",
    "monthly_national_trend",
    "regional_summary",
    "rural_urban_monthly_comparison",
    "select_representative_regions",
    "selected_state_trends",
    "top_regions",
    "within_state_demeaned_correlation",
]
