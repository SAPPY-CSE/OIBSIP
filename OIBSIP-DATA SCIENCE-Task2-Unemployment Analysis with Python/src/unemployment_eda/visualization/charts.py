"""Reusable Matplotlib and Seaborn chart functions for Phase 4 EDA."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
import seaborn as sns

from unemployment_eda.config import (
    COVID_START_DATE,
    FIGURE_DPI,
    MIN_SENSITIVITY_MONTHS,
    NATIONAL_REGION_NAME,
)
from unemployment_eda.visualization.style import (
    PALETTE,
    add_covid_boundary,
    apply_chart_theme,
    finalize_and_save_figure,
    format_date_axis,
    validate_chart_dataframe,
)

CORRELATION_DISPLAY_LABELS = {
    "unemployment_rate": "Unemployment Rate (%)",
    "estimated_employed": "Estimated Employed\n(Headcount, NOT Rate)",
    "labour_participation_rate": "Labour Participation\nRate (%)",
}


def plot_india_unemployment_trend(
    india_df: pd.DataFrame,
    output_path: Path | str,
    reconstructed_df: pd.DataFrame | None = None,
    covid_start: str = COVID_START_DATE,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Plot published M_Total 'India' monthly trend with optional reconstructed overlay."""
    apply_chart_theme()
    primary_col = (
        "published_unemployment_rate"
        if "published_unemployment_rate" in india_df.columns
        else "unemployment_rate"
    )
    work = validate_chart_dataframe(
        india_df,
        required_columns=("month", primary_col),
        chart_name="plot_india_unemployment_trend",
        numeric_columns=(primary_col,),
    )
    work["month"] = pd.to_datetime(work["month"], errors="coerce")
    work = work.dropna(subset=["month"]).sort_values("month", kind="mergesort")
    if work[primary_col].dropna().empty:
        raise ValueError("plot_india_unemployment_trend: no valid unemployment rate values with dates.")

    fig, ax = plt.subplots(figsize=(12.2, 5.8))
    add_covid_boundary(ax, work["month"], covid_start=covid_start)

    ax.plot(
        work["month"],
        work[primary_col],
        color=PALETTE["primary"],
        linewidth=2.3,
        marker="o",
        markersize=3.3,
        label="Published M_Total ('India' national series)",
        zorder=4,
    )

    cov_note = ""
    if "reconstructed_unemployment_rate" in work.columns and work["reconstructed_unemployment_rate"].notna().any():
        ax.plot(
            work["month"],
            work["reconstructed_unemployment_rate"],
            color=PALETTE["accent"],
            linewidth=1.6,
            linestyle="--",
            alpha=0.9,
            label="Reconstructed state-weighted estimate (excl. 'India')",
            zorder=3,
        )
        if "contributing_states" in work.columns and work["contributing_states"].notna().any():
            c_min = int(work["contributing_states"].min())
            c_max = int(work["contributing_states"].max())
            cov_note = f" | Reconstructed: {c_min}–{c_max} states/month (labour-force weighted)"
    elif reconstructed_df is not None and not reconstructed_df.empty:
        rec = validate_chart_dataframe(
            reconstructed_df,
            required_columns=("month", "unemployment_rate"),
            chart_name="plot_india_unemployment_trend(reconstructed_df)",
            numeric_columns=("unemployment_rate",),
        )
        rec["month"] = pd.to_datetime(rec["month"], errors="coerce")
        rec = rec.dropna(subset=["month"]).sort_values("month", kind="mergesort")
        ax.plot(
            rec["month"],
            rec["unemployment_rate"],
            color=PALETTE["accent"],
            linewidth=1.6,
            linestyle="--",
            alpha=0.9,
            label="Reconstructed state-weighted estimate (excl. 'India')",
            zorder=3,
        )

    # Highlight Apr 2020 & May 2020 Wave 1 shock and May 2021 Wave 2 peak cleanly
    for m_str, txt_prefix, offset in (
        ("2020-04-01", "Apr 2020", (-88, 6)),
        ("2020-05-01", "May 2020", (14, -8)),
        ("2021-05-01", "May 2021", (-36, 18)),
    ):
        sub = work.loc[work["month"] == pd.Timestamp(m_str)]
        if not sub.empty and pd.notna(sub[primary_col].iloc[0]):
            val = float(sub[primary_col].iloc[0])
            ax.scatter([pd.Timestamp(m_str)], [val], color=PALETTE["alert"], s=42, zorder=5)
            ax.annotate(
                f"{txt_prefix}: {val:.2f}%",
                xy=(pd.Timestamp(m_str), val),
                xytext=offset,
                textcoords="offset points",
                fontsize=8.7,
                fontweight="bold",
                color="#1E293B",
                arrowprops={"arrowstyle": "->", "color": "#64748B", "lw": 0.9},
            )

    ax.set_title(
        "All-India Monthly Unemployment Rate (Jan 2016 – Aug 2021)",
        loc="left",
        fontsize=13.5,
        pad=22,
    )
    ax.text(
        0.0,
        1.02,
        "Published CMIE M_Total 'India' series vs independent state-weighted cross-check across 68 consecutive months",
        transform=ax.transAxes,
        fontsize=9.5,
        color="#475569",
    )
    ax.set_xlabel("Month")
    ax.set_ylabel("Unemployment Rate (%)")
    ax.set_ylim(0, max(27.0, float(work[primary_col].max()) * 1.15))
    format_date_axis(ax, interval_months=6)
    ax.legend(loc="upper left")

    note = (
        "Source: CMIE Dataset B (Unemployment_Rate_M_Total.txt; published 'India' includes UTs omitted from state rows)"
        + cov_note
    )
    return finalize_and_save_figure(fig, output_path, source_note=note, dpi=dpi, close=close)


def plot_three_state_trends(
    state_trends_df: pd.DataFrame,
    output_path: Path | str,
    covid_start: str = COVID_START_DATE,
    national_region: str = NATIONAL_REGION_NAME,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Plot monthly unemployment trajectories for Uttar Pradesh, Maharashtra, and West Bengal."""
    apply_chart_theme()
    work = validate_chart_dataframe(
        state_trends_df,
        required_columns=("region", "month", "unemployment_rate"),
        chart_name="plot_three_state_trends",
        numeric_columns=("unemployment_rate",),
    )
    work["region"] = work["region"].astype("string").str.strip()
    if (work["region"] == national_region).any():
        raise ValueError(
            f"plot_three_state_trends: national aggregate '{national_region}' must be excluded."
        )

    work["month"] = pd.to_datetime(work["month"], errors="coerce")
    work = work.dropna(subset=["month"]).sort_values(["region", "month"], kind="mergesort")

    regions = sorted(work["region"].dropna().unique().tolist())
    color_cycle = [PALETTE["primary"], PALETTE["secondary"], PALETTE["accent"], PALETTE["alert"]]

    fig, ax = plt.subplots(figsize=(12.2, 5.8))
    add_covid_boundary(ax, work["month"], covid_start=covid_start)

    for idx, region in enumerate(regions):
        sub = work.loc[work["region"] == region]
        n_valid = int(sub["unemployment_rate"].notna().sum())
        ax.plot(
            sub["month"],
            sub["unemployment_rate"],
            color=color_cycle[idx % len(color_cycle)],
            linewidth=2.0,
            marker="o",
            markersize=2.8,
            label=f"{region} ({n_valid} valid mos)",
            zorder=3,
        )

    ax.set_title(
        "Monthly Unemployment Trends Across Selected Large-Employment States",
        loc="left",
        fontsize=13.5,
        pad=22,
    )
    ax.text(
        0.0,
        1.02,
        "Selected via highest median estimated employed count with >= 54 valid months (excluding 'India')",
        transform=ax.transAxes,
        fontsize=9.5,
        color="#475569",
    )
    ax.set_xlabel("Month")
    ax.set_ylabel("Unemployment Rate (%)")
    max_ur = float(work["unemployment_rate"].max())
    ax.set_ylim(0, max(25.0, max_ur * 1.15))
    format_date_axis(ax, interval_months=6)
    ax.legend(loc="upper left")

    note = "Source: CMIE Dataset B M_Total state rows ('India' excluded). Missing gaps (if any) are left unfilled."
    return finalize_and_save_figure(fig, output_path, source_note=note, dpi=dpi, close=close)


def plot_top_10_states(
    top_states_df: pd.DataFrame,
    output_path: Path | str,
    n: int = 10,
    sensitivity_threshold: int = MIN_SENSITIVITY_MONTHS,
    national_region: str = NATIONAL_REGION_NAME,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Plot horizontal bar chart of top states by mean unemployment rate with valid-month counts."""
    apply_chart_theme()
    work = validate_chart_dataframe(
        top_states_df,
        required_columns=("region", "mean_unemployment_rate", "valid_months"),
        chart_name="plot_top_10_states",
        numeric_columns=("mean_unemployment_rate", "valid_months"),
    )
    work["region"] = work["region"].astype("string").str.strip()
    work = work.loc[work["region"] != national_region].dropna(subset=["mean_unemployment_rate"]).copy()
    if work.empty:
        raise ValueError("plot_top_10_states: no valid state rows available after excluding 'India'.")

    top = (
        work.sort_values(["mean_unemployment_rate", "valid_months", "region"], ascending=[False, False, True], kind="mergesort")
        .head(n)
        .copy()
    )

    max_months = int(work["valid_months"].max())
    labels = [f"{r['region']} ({int(r['valid_months'])}/{max_months} mos)" for _, r in top.iterrows()]
    values = top["mean_unemployment_rate"].astype(float).tolist()
    colors = [
        PALETTE["accent"] if int(r["valid_months"]) < sensitivity_threshold else PALETTE["primary"]
        for _, r in top.iterrows()
    ]

    fig, ax = plt.subplots(figsize=(11.2, 6.2))
    y_pos = np.arange(len(top))
    bars = ax.barh(y_pos, values, color=colors, edgecolor="none", height=0.68, zorder=3)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)

    max_val = max(values)
    ax.set_xlim(0, max_val * 1.18 if max_val > 0 else 1.0)
    for bar, val in zip(bars, values):
        ax.text(
            val + (max_val * 0.015 if max_val > 0 else 0.02),
            bar.get_y() + bar.get_height() / 2.0,
            f"{val:.2f}%",
            va="center",
            ha="left",
            fontsize=9.4,
            fontweight="bold",
            color="#1E293B",
        )

    legend_handles = [
        Patch(facecolor=PALETTE["primary"], label=f"High coverage (>= {sensitivity_threshold} valid months)"),
        Patch(facecolor=PALETTE["accent"], label=f"Partial early coverage (< {sensitivity_threshold} valid months)"),
    ]
    ax.legend(handles=legend_handles, loc="lower right")

    ax.set_title(
        f"Top {len(top)} Indian States by Mean Monthly Unemployment Rate",
        loc="left",
        fontsize=13.2,
        pad=22,
    )
    ax.text(
        0.0,
        1.02,
        "Mean of available M_Total monthly rates ('India' excluded); valid-month counts explicitly annotated",
        transform=ax.transAxes,
        fontsize=9.5,
        color="#475569",
    )
    ax.set_xlabel("Mean Monthly Unemployment Rate (%)")
    ax.set_ylabel("State / UT (Valid Months)")

    partial = top.loc[top["valid_months"] < sensitivity_threshold, "region"].astype(str).tolist()
    partial_note = (
        f" Partial coverage (< {sensitivity_threshold} mos): {', '.join(partial)}; see >= {sensitivity_threshold}-mo sensitivity table."
        if partial
        else f" All shown states meet >= {sensitivity_threshold} valid months."
    )
    note = f"Source: CMIE Dataset B M_Total state rows ('India' excluded).{partial_note}"
    return finalize_and_save_figure(fig, output_path, source_note=note, dpi=dpi, close=close)


def plot_correlation_heatmap(
    corr_matrix: pd.DataFrame,
    output_path: Path | str,
    observation_count: int | None = None,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Plot diverging correlation heatmap explicitly labelling estimated_employed as a headcount."""
    apply_chart_theme()
    if not isinstance(corr_matrix, pd.DataFrame) or corr_matrix.empty:
        raise ValueError("plot_correlation_heatmap: correlation matrix must be a non-empty DataFrame.")

    work = corr_matrix.copy()
    if "Unnamed: 0" in work.columns:
        work = work.set_index("Unnamed: 0")

    expected_cols = ("unemployment_rate", "estimated_employed", "labour_participation_rate")
    missing = [col for col in expected_cols if col not in work.columns or col not in work.index]
    if missing:
        raise ValueError(
            f"plot_correlation_heatmap: correlation matrix missing expected metric(s): {', '.join(missing)}."
        )

    ordered = work.loc[list(expected_cols), list(expected_cols)].astype(float)
    display_labels = [CORRELATION_DISPLAY_LABELS[c] for c in expected_cols]
    ordered.index = display_labels
    ordered.columns = display_labels

    fig, ax = plt.subplots(figsize=(9.0, 7.0))
    sns.heatmap(
        ordered,
        annot=True,
        fmt=".4f",
        cmap="RdBu_r",
        center=0.0,
        vmin=-1.0,
        vmax=1.0,
        square=True,
        linewidths=1.2,
        linecolor="white",
        cbar_kws={"label": "Pearson Correlation (r)", "shrink": 0.82},
        annot_kws={"fontsize": 10.5, "fontweight": "bold"},
        ax=ax,
    )
    ax.tick_params(axis="x", rotation=0)
    ax.tick_params(axis="y", rotation=0)

    n_text = f" | n = {observation_count:,}" if observation_count is not None else ""
    ax.set_title(
        "Pearson Correlation Matrix of State-Month Metrics",
        loc="left",
        fontsize=13.2,
        pad=24,
    )
    ax.text(
        0.0,
        1.025,
        f"M_Total state rows excluding 'India'{n_text} (descriptive, non-causal)",
        transform=ax.transAxes,
        fontsize=9.3,
        color="#475569",
    )

    note = (
        "Important: Estimated Employed is an absolute headcount (NOT an employment-rate %); "
        "pooled correlations reflect state population scale."
    )
    return finalize_and_save_figure(fig, output_path, source_note=note, dpi=dpi, close=close)


def plot_covid_comparison(
    period_summary_df: pd.DataFrame,
    output_path: Path | str,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Plot Pre-COVID vs COVID/lockdown mean and median national unemployment rates."""
    apply_chart_theme()
    work = validate_chart_dataframe(
        period_summary_df,
        required_columns=("covid_period", "mean_unemployment_rate", "month_count"),
        chart_name="plot_covid_comparison",
        numeric_columns=("mean_unemployment_rate", "month_count"),
    )

    if "definition" in work.columns and work["definition"].str.startswith("Primary").any():
        work = work.loc[work["definition"].str.startswith("Primary")].copy()

    order_map = {"Pre-COVID": 0, "COVID/lockdown": 1}
    work["_ord"] = work["covid_period"].map(order_map)
    work = work.dropna(subset=["_ord"]).sort_values("_ord").drop(columns=["_ord"]).reset_index(drop=True)
    if len(work) < 2:
        raise ValueError(
            "plot_covid_comparison: requires both 'Pre-COVID' and 'COVID/lockdown' summary rows."
        )

    pre = work.iloc[0]
    cov = work.iloc[1]
    pre_mean = float(pre["mean_unemployment_rate"])
    cov_mean = float(cov["mean_unemployment_rate"])
    abs_pp = (
        float(cov["abs_change_ur_pp"])
        if "abs_change_ur_pp" in cov and pd.notna(cov["abs_change_ur_pp"])
        else cov_mean - pre_mean
    )
    rel_pct = (
        float(cov["rel_change_ur_pct"])
        if "rel_change_ur_pct" in cov and pd.notna(cov["rel_change_ur_pct"])
        else ((abs_pp / pre_mean * 100.0) if pre_mean != 0 else np.nan)
    )

    pre_span = (
        f"{pre['start_month']} to {pre['end_month']}"
        if "start_month" in pre and "end_month" in pre
        else "< 2020-03-01"
    )
    cov_span = (
        f"{cov['start_month']} to {cov['end_month']}"
        if "start_month" in cov and "end_month" in cov
        else ">= 2020-03-01"
    )

    x_labels = [
        f"Pre-COVID Baseline\n({pre_span}, {int(pre['month_count'])} mos)",
        f"COVID/Lockdown & Pandemic\n({cov_span}, {int(cov['month_count'])} mos)",
    ]
    means = [pre_mean, cov_mean]
    colors = [PALETTE["primary"], PALETTE["alert"]]

    fig, ax = plt.subplots(figsize=(8.8, 5.8))
    x = np.arange(2)
    bars = ax.bar(x, means, width=0.46, color=colors, zorder=3)

    if "median_unemployment_rate" in work.columns and work["median_unemployment_rate"].notna().all():
        medians = [float(pre["median_unemployment_rate"]), float(cov["median_unemployment_rate"])]
        ax.scatter(
            x,
            medians,
            color="#0F172A",
            marker="D",
            s=52,
            zorder=4,
            label=f"Period median ({medians[0]:.3f}% vs {medians[1]:.3f}%)",
        )
        ax.legend(loc="upper left")

    top_ylim = max(means) * 1.42
    ax.set_ylim(0, top_ylim)
    ax.set_xticks(x)
    ax.set_xticklabels(x_labels)
    ax.grid(axis="x", visible=False)

    for xi, bar, val in zip(x, bars, means):
        ax.text(
            xi,
            val + top_ylim * 0.025,
            f"Mean: {val:.2f}%",
            ha="center",
            va="bottom",
            fontsize=10.5,
            fontweight="bold",
            color="#1E293B",
        )

    badge_y = max(means) + top_ylim * 0.17
    rel_part = f" (+{rel_pct:.2f}% relative)" if pd.notna(rel_pct) else ""
    ax.annotate(
        f"Absolute shift: {abs_pp:+.2f} pp{rel_part}",
        xy=(1, cov_mean + top_ylim * 0.08),
        xytext=(0.55, badge_y),
        ha="center",
        fontsize=10.0,
        fontweight="bold",
        color=PALETTE["alert"],
        bbox={"boxstyle": "round,pad=0.38", "facecolor": "#FEF2F2", "edgecolor": PALETTE["alert"], "lw": 1.0},
        arrowprops={"arrowstyle": "->", "color": PALETTE["alert"], "lw": 1.1},
    )

    ax.set_title(
        "Pre-COVID vs COVID/Lockdown National Unemployment Rate",
        loc="left",
        fontsize=13.2,
        pad=22,
    )
    ax.text(
        0.0,
        1.02,
        "M_Total 'India': Pre-COVID (< 2020-03-01) vs COVID/lockdown (>= 2020-03-01)",
        transform=ax.transAxes,
        fontsize=9.3,
        color="#475569",
    )
    ax.set_ylabel("Monthly Unemployment Rate (%)")

    sens_note = ""
    if "definition" in period_summary_df.columns:
        sens_cov = period_summary_df.loc[
            period_summary_df["definition"].str.startswith("Sensitivity")
            & (period_summary_df["covid_period"] == "COVID/lockdown")
        ]
        if not sens_cov.empty and pd.notna(sens_cov["abs_change_ur_pp"].iloc[0]):
            s_pp = float(sens_cov["abs_change_ur_pp"].iloc[0])
            s_ur = float(sens_cov["mean_unemployment_rate"].iloc[0])
            sens_note = f" Sensitivity excluding Mar 2020: {s_ur:.2f}% ({s_pp:+.2f} pp vs Pre-COVID)."

    note = f"Source: CMIE Dataset B M_Total['India'].{sens_note}"
    return finalize_and_save_figure(fig, output_path, source_note=note, dpi=dpi, close=close)


def plot_rural_urban_trend(
    rural_urban_df: pd.DataFrame,
    output_path: Path | str,
    covid_start: str = COVID_START_DATE,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Plot matched common-state weighted Rural vs Urban monthly unemployment trends."""
    apply_chart_theme()
    rural_col = "common_states_rural_unemployment_rate"
    urban_col = "common_states_urban_unemployment_rate"
    work = validate_chart_dataframe(
        rural_urban_df,
        required_columns=("month", rural_col, urban_col),
        chart_name="plot_rural_urban_trend",
        numeric_columns=(rural_col, urban_col),
    )
    work["month"] = pd.to_datetime(work["month"], errors="coerce")
    work = work.dropna(subset=["month"]).sort_values("month", kind="mergesort")

    fig, ax = plt.subplots(figsize=(12.2, 5.8))
    add_covid_boundary(ax, work["month"], covid_start=covid_start)

    ax.plot(
        work["month"],
        work[urban_col],
        color=PALETTE["accent"],
        linewidth=2.1,
        marker="o",
        markersize=2.9,
        label="Urban (labour-force weighted across common states)",
        zorder=4,
    )
    ax.plot(
        work["month"],
        work[rural_col],
        color=PALETTE["primary"],
        linewidth=2.1,
        marker="s",
        markersize=2.8,
        label="Rural (labour-force weighted across common states)",
        zorder=3,
    )

    # Highlight Apr 2020 peak gap cleanly
    apr20 = work.loc[work["month"] == pd.Timestamp("2020-04-01")]
    if not apr20.empty:
        u_val = float(apr20[urban_col].iloc[0])
        r_val = float(apr20[rural_col].iloc[0])
        ax.annotate(
            f"Apr 2020: Urban {u_val:.2f}% vs Rural {r_val:.2f}%",
            xy=(pd.Timestamp("2020-04-01"), u_val),
            xytext=(-130, 12),
            textcoords="offset points",
            fontsize=8.7,
            fontweight="bold",
            color="#1E293B",
            arrowprops={"arrowstyle": "->", "color": "#64748B", "lw": 0.9},
        )

    cov_str = ""
    if "common_contributing_states" in work.columns and work["common_contributing_states"].notna().any():
        c_min = int(work["common_contributing_states"].min())
        c_max = int(work["common_contributing_states"].max())
        cov_str = f" ({c_min}–{c_max} matched two-area states/month)"

    ax.set_title(
        "Rural vs Urban Monthly Unemployment Rate on Matched Common State-Months",
        loc="left",
        fontsize=13.2,
        pad=22,
    )
    ax.text(
        0.0,
        1.02,
        f"Exact matching Rural & Urban state-month pairs weighted by implied labour force{cov_str}",
        transform=ax.transAxes,
        fontsize=9.4,
        color="#475569",
    )
    ax.set_xlabel("Month")
    ax.set_ylabel("Weighted Unemployment Rate (%)")
    max_val = max(float(work[urban_col].max()), float(work[rural_col].max()))
    ax.set_ylim(0, max(28.0, max_val * 1.15))
    format_date_axis(ax, interval_months=6)
    ax.legend(loc="upper left")

    note = (
        "Source: CMIE Dataset B M_Rural & M_Urban (common state-month pairs only; Chandigarh Urban-only excluded for parity)."
    )
    return finalize_and_save_figure(fig, output_path, source_note=note, dpi=dpi, close=close)


def plot_state_month_heatmap(
    state_month_df: pd.DataFrame,
    output_path: Path | str,
    state_order: list[str] | None = None,
    covid_start: str = COVID_START_DATE,
    national_region: str = NATIONAL_REGION_NAME,
    dpi: int = FIGURE_DPI,
    close: bool = True,
) -> Figure:
    """Plot a readable 27-state by 68-month heatmap preserving missing observations distinctly."""
    apply_chart_theme()
    work = validate_chart_dataframe(
        state_month_df,
        required_columns=("region", "month", "unemployment_rate"),
        chart_name="plot_state_month_heatmap",
        numeric_columns=("unemployment_rate",),
    )
    work["region"] = work["region"].astype("string").str.strip()
    work = work.loc[work["region"] != national_region].copy()
    work["month"] = pd.to_datetime(work["month"], errors="coerce")
    work = work.dropna(subset=["month"])
    if work.empty:
        raise ValueError("plot_state_month_heatmap: no valid state-month observations available.")

    # Complete continuous monthly grid so missing months are shown explicitly rather than omitted
    full_months = pd.date_range(
        work["month"].min().to_period("M").to_timestamp(),
        work["month"].max().to_period("M").to_timestamp(),
        freq="MS",
    )
    pivot = work.pivot_table(
        index="region",
        columns="month",
        values="unemployment_rate",
        aggfunc="mean",
    ).reindex(columns=full_months)

    if state_order:
        ordered_regions = [r for r in state_order if r in pivot.index]
        remaining = [r for r in pivot.index if r not in ordered_regions]
        pivot = pivot.reindex(index=ordered_regions + sorted(remaining))
    else:
        order = pivot.mean(axis=1).sort_values(ascending=False).index
        pivot = pivot.reindex(index=order)

    fig, ax = plt.subplots(figsize=(14.5, 8.2))
    ax.set_facecolor(PALETTE["missing_cell"])

    vmax = max(45.0, float(np.nanpercentile(pivot.to_numpy(), 99)))
    cmap = plt.get_cmap("YlOrRd").with_extremes(bad=PALETTE["missing_cell"])
    masked_vals = np.ma.masked_invalid(pivot.to_numpy(dtype=float))
    mesh = ax.pcolormesh(
        masked_vals,
        cmap=cmap,
        vmin=0.0,
        vmax=vmax,
        edgecolors="#F8FAFC",
        linewidth=0.35,
    )
    ax.invert_yaxis()
    ax.grid(False)
    cbar = fig.colorbar(mesh, ax=ax, pad=0.015)
    cbar.set_label("Monthly Unemployment Rate (%)")

    month_labels = [m.strftime("%Y-%m") for m in pivot.columns]
    tick_indices = [idx for idx in range(len(month_labels)) if idx % 6 == 0]
    ax.set_xticks([idx + 0.5 for idx in tick_indices])
    ax.set_xticklabels([month_labels[idx] for idx in tick_indices], rotation=30, ha="right")
    ax.set_yticks(np.arange(len(pivot.index)) + 0.5)
    ax.set_yticklabels(list(pivot.index), rotation=0, fontsize=8.8)

    covid_ts = pd.Timestamp(covid_start).to_period("M").to_timestamp()
    if covid_ts in pivot.columns:
        covid_pos = list(pivot.columns).index(covid_ts)
        ax.axvline(covid_pos, color=PALETTE["primary"], linestyle="--", linewidth=1.6, zorder=5)

    missing_patch = Patch(facecolor=PALETTE["missing_cell"], edgecolor="#94A3B8", label="Missing observation (not filled with 0)")
    ax.legend(handles=[missing_patch], loc="lower left", bbox_to_anchor=(0.0, 1.008), frameon=True)

    ax.set_title(
        "State-by-Month Unemployment Rate Heatmap Across 27 Indian States (Jan 2016 – Aug 2021)",
        loc="left",
        fontsize=13.5,
        pad=32,
    )
    ax.set_xlabel("Month (dashed vertical line marks March 2020 COVID/lockdown onset)")
    ax.set_ylabel("State / UT (sorted descending by overall mean unemployment rate)")

    obs_max = float(np.nanmax(pivot.to_numpy()))
    note = (
        f"Source: CMIE Dataset B M_Total state rows ('India' excluded). Colour capped cleanly around {vmax:.0f}% "
        f"(max observed: {obs_max:.2f}%); gray cells = missing."
    )
    return finalize_and_save_figure(fig, output_path, source_note=note, dpi=dpi, close=close)
