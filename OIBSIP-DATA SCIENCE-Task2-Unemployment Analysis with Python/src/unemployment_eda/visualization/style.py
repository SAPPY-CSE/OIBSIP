"""Shared visual theme, validation helpers, and figure export utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
import pandas as pd
import seaborn as sns

from unemployment_eda.config import COVID_START_DATE, FIGURE_DPI

# Consistent high-contrast, colourblind-conscious palette
PALETTE = {
    "primary": "#1F4E78",
    "secondary": "#2A9D8F",
    "accent": "#D95F02",
    "alert": "#B22222",
    "neutral": "#5C677D",
    "muted": "#94A3B8",
    "covid_shade": "#FCA5A5",
    "missing_cell": "#CBD5E1",
}

DEFAULT_FIGSIZE = (11.5, 5.8)


def apply_chart_theme() -> None:
    """Apply consistent Matplotlib/Seaborn styling across all project charts."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.titlepad": 22,
            "axes.labelsize": 10.5,
            "axes.labelweight": "bold",
            "axes.labelcolor": "#1E293B",
            "xtick.color": "#334155",
            "ytick.color": "#334155",
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "-",
            "grid.linewidth": 0.7,
            "legend.frameon": True,
            "legend.facecolor": "white",
            "legend.edgecolor": "#E2E8F0",
            "legend.fontsize": 9.2,
            "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial", "sans-serif"],
        }
    )


def validate_chart_dataframe(
    df: pd.DataFrame,
    required_columns: Iterable[str],
    chart_name: str,
    numeric_columns: Iterable[str] = (),
) -> pd.DataFrame:
    """Validate input DataFrame structure, emptiness, and numeric presence without mutating it."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"{chart_name}: expected a pandas DataFrame, got {type(df).__name__}.")

    req = list(required_columns)
    missing = [col for col in req if col not in df.columns]
    if missing:
        raise ValueError(f"{chart_name}: missing required column(s): {', '.join(missing)}.")

    if df.empty:
        raise ValueError(f"{chart_name}: cannot render chart from an empty DataFrame.")

    work = df.copy()
    num_cols = list(numeric_columns)
    if num_cols and work[num_cols].notna().sum().sum() == 0:
        raise ValueError(
            f"{chart_name}: all required numeric values in ({', '.join(num_cols)}) are missing."
        )
    return work


def format_date_axis(ax: Axes, interval_months: int = 6) -> None:
    """Format monthly datetime x-axes cleanly with readable YYYY-MM ticks."""
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=interval_months))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.tick_params(axis="x", rotation=30)


def add_covid_boundary(
    ax: Axes,
    months: pd.Series,
    covid_start: str = COVID_START_DATE,
    label: str = "COVID/lockdown period (>= Mar 2020)",
) -> None:
    """Shade the COVID/pandemic window and draw a crisp onset line when within data bounds."""
    boundary = pd.Timestamp(covid_start)
    max_month = pd.to_datetime(months).max()
    min_month = pd.to_datetime(months).min()
    if pd.isna(max_month) or pd.isna(min_month) or max_month < boundary:
        return

    shade_start = max(boundary, min_month)
    ax.axvspan(shade_start, max_month, color=PALETTE["covid_shade"], alpha=0.14, zorder=0)
    ax.axvline(
        boundary,
        color=PALETTE["alert"],
        linestyle="--",
        linewidth=1.35,
        alpha=0.85,
        label=label,
        zorder=2,
    )


def finalize_and_save_figure(
    fig: Figure,
    output_path: Path | str,
    source_note: str | None = None,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Apply margins, place source/methodology note, save PNG at high DPI, and optionally close."""
    bottom_margin = 0.14 if source_note else 0.06
    fig.tight_layout(rect=(0.0, bottom_margin, 1.0, 0.96))

    if source_note:
        fig.text(
            0.015,
            0.018,
            source_note,
            fontsize=8.3,
            color="#475569",
            ha="left",
            va="bottom",
            wrap=True,
        )

    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=dpi, bbox_inches="tight", facecolor="white")

    if close:
        plt.close(fig)
    return fig
