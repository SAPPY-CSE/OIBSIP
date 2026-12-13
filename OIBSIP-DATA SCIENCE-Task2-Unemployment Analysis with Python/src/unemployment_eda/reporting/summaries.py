"""Export summary tables, calculated headline findings, and Phase 3 analytical report."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from unemployment_eda.analysis.aggregation import (
    aggregate_state_month,
    build_national_comparison_table,
)
from unemployment_eda.analysis.correlation import (
    correlation_observation_counts,
    metric_correlation,
    within_state_demeaned_correlation,
)
from unemployment_eda.analysis.covid_comparison import (
    compare_covid_period_sensitivity,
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
from unemployment_eda.config import (
    MIN_SENSITIVITY_MONTHS,
    OUTPUT_REPORTS_DIR,
    OUTPUT_TABLES_DIR,
    PROCESSED_DATA_DIR,
    ensure_output_directories,
)


def export_table(
    df: pd.DataFrame,
    output_path: Path,
    index: bool = False,
) -> Path:
    """Write a prepared summary DataFrame cleanly to CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=index)
    return path


def build_headline_findings(
    national_comparison_df: pd.DataFrame,
    national_trend_df: pd.DataFrame,
    all_states_ranking_df: pd.DataFrame,
    sensitivity_ranking_df: pd.DataFrame,
    covid_summary_df: pd.DataFrame,
    state_covid_df: pd.DataFrame,
    rural_urban_df: pd.DataFrame,
    corr_pearson_df: pd.DataFrame,
    corr_counts_df: pd.DataFrame,
    corr_within_state_df: pd.DataFrame,
    representative_states: list[str],
) -> dict[str, Any]:
    """Compute data-driven numerical summary values exclusively from analytical DataFrames."""
    peak_row = national_trend_df.loc[national_trend_df["unemployment_rate"].idxmax()]
    latest_row = national_trend_df.iloc[-1]
    pre_rows = national_trend_df.loc[national_trend_df["covid_period"] == "Pre-COVID"]
    pre_peak_row = pre_rows.loc[pre_rows["unemployment_rate"].idxmax()]

    # Wave 2 peak (2021-01 onwards)
    y2021 = national_trend_df.loc[national_trend_df["month"] >= pd.Timestamp("2021-01-01")]
    wave2_peak = y2021.loc[y2021["unemployment_rate"].idxmax()] if len(y2021) else latest_row

    primary_covid = covid_summary_df.loc[
        covid_summary_df["definition"].str.startswith("Primary")
    ]
    pre_cov_row = primary_covid.loc[primary_covid["covid_period"] == "Pre-COVID"].iloc[0]
    dur_cov_row = primary_covid.loc[primary_covid["covid_period"] == "COVID/lockdown"].iloc[0]

    top_all = all_states_ranking_df.iloc[0]
    top_sens = sensitivity_ranking_df.iloc[0]
    top_covid_jump = state_covid_df.iloc[0]

    return {
        "total_months": int(len(national_trend_df)),
        "start_month": str(national_trend_df["month_label"].iloc[0]),
        "end_month": str(national_trend_df["month_label"].iloc[-1]),
        "national_peak_month": str(peak_row["month_label"]),
        "national_peak_ur": round(float(peak_row["unemployment_rate"]), 2),
        "national_wave2_month": str(wave2_peak["month_label"]),
        "national_wave2_ur": round(float(wave2_peak["unemployment_rate"]), 2),
        "national_latest_month": str(latest_row["month_label"]),
        "national_latest_ur": round(float(latest_row["unemployment_rate"]), 2),
        "national_precovid_peak_month": str(pre_peak_row["month_label"]),
        "national_precovid_peak_ur": round(float(pre_peak_row["unemployment_rate"]), 2),
        "national_discrepancy_median_pp": round(
            float(national_comparison_df["abs_ur_discrepancy_pp"].median()), 4
        ),
        "national_discrepancy_max_pp": round(
            float(national_comparison_df["abs_ur_discrepancy_pp"].max()), 4
        ),
        "national_discrepancy_max_month": str(
            national_comparison_df.loc[
                national_comparison_df["abs_ur_discrepancy_pp"].idxmax(), "month_label"
            ]
        ),
        "precovid_mean_ur": round(float(pre_cov_row["mean_unemployment_rate"]), 2),
        "precovid_months": int(pre_cov_row["month_count"]),
        "covid_mean_ur": round(float(dur_cov_row["mean_unemployment_rate"]), 2),
        "covid_months": int(dur_cov_row["month_count"]),
        "covid_abs_change_pp": round(float(dur_cov_row["abs_change_ur_pp"]), 2),
        "covid_rel_change_pct": round(float(dur_cov_row["rel_change_ur_pct"]), 2),
        "covid_lpr_change_pp": round(float(dur_cov_row["abs_change_lpr_pp"]), 2),
        "top_all_state": str(top_all["region"]),
        "top_all_mean_ur": round(float(top_all["mean_unemployment_rate"]), 2),
        "top_all_valid_months": int(top_all["valid_months"]),
        "top_min54_state": str(top_sens["region"]),
        "top_min54_mean_ur": round(float(top_sens["mean_unemployment_rate"]), 2),
        "top_min54_valid_months": int(top_sens["valid_months"]),
        "largest_covid_jump_state": str(top_covid_jump["region"]),
        "largest_covid_jump_pp": round(float(top_covid_jump["abs_change_pp"]), 2),
        "representative_states": representative_states,
        "ru_common_months": int(len(rural_urban_df)),
        "ru_common_mean_rural_ur": round(
            float(rural_urban_df["common_states_rural_unemployment_rate"].mean()), 2
        ),
        "ru_common_mean_urban_ur": round(
            float(rural_urban_df["common_states_urban_unemployment_rate"].mean()), 2
        ),
        "ru_india_mean_rural_ur": round(
            float(rural_urban_df["published_india_rural_unemployment_rate"].mean()), 2
        ),
        "ru_india_mean_urban_ur": round(
            float(rural_urban_df["published_india_urban_unemployment_rate"].mean()), 2
        ),
        "corr_ur_employed_pearson": round(
            float(corr_pearson_df.loc["unemployment_rate", "estimated_employed"]), 4
        ),
        "corr_ur_lpr_pearson": round(
            float(corr_pearson_df.loc["unemployment_rate", "labour_participation_rate"]), 4
        ),
        "corr_employed_lpr_pearson": round(
            float(corr_pearson_df.loc["estimated_employed", "labour_participation_rate"]), 4
        ),
        "corr_pair_n": int(corr_counts_df.loc["unemployment_rate", "estimated_employed"]),
        "corr_within_ur_employed": round(
            float(corr_within_state_df.loc["unemployment_rate", "estimated_employed"]), 4
        ),
        "corr_within_ur_lpr": round(
            float(corr_within_state_df.loc["unemployment_rate", "labour_participation_rate"]), 4
        ),
    }


def _render_analysis_report(
    findings: dict[str, Any],
    all_states_ranking_df: pd.DataFrame,
    sensitivity_ranking_df: pd.DataFrame,
    covid_summary_df: pd.DataFrame,
    state_covid_df: pd.DataFrame,
    corr_pearson_df: pd.DataFrame,
    corr_counts_df: pd.DataFrame,
    corr_within_state_df: pd.DataFrame,
) -> str:
    """Format calculated Phase 3 analytical tables and caveats as Markdown."""
    lines = [
        "# Phase 3 Analytical Layer Report — Unemployment Analysis in India",
        "",
        f"**Coverage:** `{findings['start_month']}` to `{findings['end_month']}` (`{findings['total_months']}` consecutive months using the full cleaned Dataset B monthly track; never restricted to the training split).",
        "**Scope Guardrail:** Descriptive analysis only — no causal attribution and no predictive modelling.",
        "",
        "## 1. Methodology & Provenance Distinctions",
        "",
        "- **State-month analytical dataset (`M_Total` states, excluding `'India'`):** Retains CMIE's published state-month observations without double-aggregation and derives `estimated_labour_force` and `estimated_unemployed` cleanly.",
        "- **National series A — Published (`M_Total['India']`):** Used as the canonical national benchmark because it includes smaller territories/Chandigarh omitted from individual state rows.",
        f"- **National series B — Reconstructed state-weighted:** Independently aggregates available states (`23–27` states/month) using labour-force weights. Median absolute discrepancy vs published `'India'` is `{findings['national_discrepancy_median_pp']} pp` (max `{findings['national_discrepancy_max_pp']} pp` in `{findings['national_discrepancy_max_month']}`).",
        "- **Rural vs Urban comparison:** Uses only matching two-area `(region, month)` pairs (`common_states`) for state-level weighted comparison alongside published `M_Rural['India']` and `M_Urban['India']`.",
        "",
        "## 2. National Monthly Headline Findings (`M_Total['India']`)",
        "",
        f"- **Pre-COVID (`2016-01`–`2020-02`, {findings['precovid_months']} months):** Mean `{findings['precovid_mean_ur']}%`, pre-COVID high `{findings['national_precovid_peak_ur']}%` (`{findings['national_precovid_peak_month']}`).",
        f"- **COVID/lockdown & pandemic period (`2020-03`–`2021-08`, {findings['covid_months']} months):** Mean `{findings['covid_mean_ur']}%` (**+{findings['covid_abs_change_pp']} pp**, **+{findings['covid_rel_change_pct']}%** relative), while mean LPR shifted by `{findings['covid_lpr_change_pp']} pp`.",
        f"- **Wave 1 & Wave 2 peaks:** Peaked at `{findings['national_peak_ur']}%` in `{findings['national_peak_month']}` (Wave 1), hit `{findings['national_wave2_ur']}%` in `{findings['national_wave2_month']}` (Wave 2), and stood at `{findings['national_latest_ur']}%` in `{findings['national_latest_month']}`.",
        "",
        "## 3. State Rankings & `>= 54`-Month Coverage Sensitivity (`'India'` Excluded)",
        "",
        "### Ranking 1 — Top 10 Across All 27 Available States",
        "",
        "| Rank | State | Mean UR (%) | Median UR (%) | Valid Months | First–Last Month |",
        "|---:|---|---:|---:|---:|---|",
    ]
    for _, r in all_states_ranking_df.head(10).iterrows():
        lines.append(
            f"| {int(r['rank'])} | {r['region']} | {r['mean_unemployment_rate']:.2f} | "
            f"{r['median_unemployment_rate']:.2f} | {int(r['valid_months'])} | "
            f"{r['first_available_month']}..{r['last_available_month']} |"
        )

    lines.extend(
        [
            "",
            f"### Ranking 2 — Coverage Sensitivity Top 10 (States with >= {MIN_SENSITIVITY_MONTHS} Valid Months)",
            "",
            "| Rank | State | Mean UR (%) | Median UR (%) | Valid Months |",
            "|---:|---|---:|---:|---:|",
        ]
    )
    for _, r in sensitivity_ranking_df.head(10).iterrows():
        lines.append(
            f"| {int(r['rank'])} | {r['region']} | {r['mean_unemployment_rate']:.2f} | "
            f"{r['median_unemployment_rate']:.2f} | {int(r['valid_months'])} |"
        )

    lines.extend(
        [
            "",
            f"- **Selected three states (highest median `estimated_employed` with >= {MIN_SENSITIVITY_MONTHS} months):** {', '.join(findings['representative_states'])}.",
            "",
            "## 4. COVID-Period Comparison & March-Transition Sensitivity (`M_Total['India']`)",
            "",
            "| Definition | Period | Months | Mean UR (%) | Median UR (%) | Mean LPR (%) | Mean Employed (Count) | Abs Change (pp) | Rel Change (%) |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for _, r in covid_summary_df.iterrows():
        abs_s = f"{r['abs_change_ur_pp']:+.2f}" if pd.notna(r["abs_change_ur_pp"]) else "—"
        rel_s = f"{r['rel_change_ur_pct']:+.2f}%" if pd.notna(r["rel_change_ur_pct"]) else "—"
        lines.append(
            f"| {r['definition']} | {r['covid_period']} (`{r['start_month']}`..`{r['end_month']}`) | "
            f"{int(r['month_count'])} | {r['mean_unemployment_rate']:.2f} | {r['median_unemployment_rate']:.2f} | "
            f"{r['mean_labour_participation_rate']:.2f} | {r['mean_estimated_employed_count']:,.0f} | "
            f"{abs_s} | {rel_s} |"
        )

    lines.extend(
        [
            "",
            f"- **Largest state-level COVID increase:** `{findings['largest_covid_jump_state']}` (**+{findings['largest_covid_jump_pp']:.2f} pp**).",
            "",
            "## 5. Rural vs Urban Summary (Matched Common State-Months & Published `'India'`)",
            "",
            f"- **Common two-area state-months (`{findings['ru_common_months']}` months):** Weighted Rural mean = `{findings['ru_common_mean_rural_ur']}%` vs Urban mean = `{findings['ru_common_mean_urban_ur']}%`.",
            f"- **Published `'India'` Rural vs Urban (`{findings['ru_common_months']}` months):** Rural mean = `{findings['ru_india_mean_rural_ur']}%` vs Urban mean = `{findings['ru_india_mean_urban_ur']}%`.",
            "",
            "## 6. Correlation Analysis & Interpretation Caveats",
            "",
            f"- **Pooled Pearson (`n = {findings['corr_pair_n']}` state-months):** `unemployment_rate` vs `estimated_employed` = `{findings['corr_ur_employed_pearson']:+.4f}`, `unemployment_rate` vs `labour_participation_rate` = `{findings['corr_ur_lpr_pearson']:+.4f}`, `estimated_employed` vs `labour_participation_rate` = `{findings['corr_employed_lpr_pearson']:+.4f}`.",
            f"- **Within-state demeaned robustness check:** `unemployment_rate` vs `estimated_employed` = `{findings['corr_within_ur_employed']:+.4f}`, `unemployment_rate` vs `labour_participation_rate` = `{findings['corr_within_ur_lpr']:+.4f}`.",
            "- **Caveats:** `estimated_employed` is an absolute worker headcount (NOT an employment rate), so pooled correlations reflect state population scale; correlation does not establish causation.",
        ]
    )
    return "\n".join(lines) + "\n"


def run_phase3_analysis(
    processed_dir: Path = PROCESSED_DATA_DIR,
    tables_dir: Path = OUTPUT_TABLES_DIR,
    reports_dir: Path = OUTPUT_REPORTS_DIR,
) -> dict[str, Any]:
    """Execute the full Phase 3 analytical layer on the 68-month cleaned Dataset B outputs."""
    ensure_output_directories()

    m_total_states = pd.read_csv(processed_dir / "m_total_states.csv", parse_dates=["date", "month"])
    m_total_india = pd.read_csv(processed_dir / "m_total_india.csv", parse_dates=["date", "month"])
    m_rural_india = pd.read_csv(processed_dir / "m_rural_india.csv", parse_dates=["date", "month"])
    m_urban_india = pd.read_csv(processed_dir / "m_urban_india.csv", parse_dates=["date", "month"])
    common_ru_states = pd.read_csv(
        processed_dir / "m_rural_urban_common_states.csv",
        parse_dates=["date", "month"],
    )

    state_month_analytical = aggregate_state_month(m_total_states, exclude_national=True)
    national_trend_df = monthly_national_trend(m_total_india)
    national_comparison_df = build_national_comparison_table(m_total_india, state_month_analytical)

    state_summary_df = regional_summary(state_month_analytical, min_months=1)
    all_states_ranking_df = top_regions(state_summary_df, n=len(state_summary_df), min_months=1)
    sensitivity_ranking_df = top_regions(
        state_summary_df, n=len(state_summary_df), min_months=MIN_SENSITIVITY_MONTHS
    )

    rep_states = select_representative_regions(
        state_month_analytical, n=3, min_months=MIN_SENSITIVITY_MONTHS
    )
    three_state_df = selected_state_trends(state_month_analytical, rep_states)

    covid_summary_df = compare_covid_period_sensitivity(national_trend_df)
    state_covid_df = compare_regions_by_period(state_month_analytical)
    rural_urban_df = rural_urban_monthly_comparison(
        common_ru_states,
        rural_india_df=m_rural_india,
        urban_india_df=m_urban_india,
    )

    corr_pearson_df = metric_correlation(state_month_analytical, method="pearson")
    corr_counts_df = correlation_observation_counts(state_month_analytical)
    corr_within_state_df = within_state_demeaned_correlation(state_month_analytical, method="pearson")

    exports = {
        "state_month_analytical": export_table(
            state_month_analytical, tables_dir / "state_month_analytical.csv"
        ),
        "national_monthly_trend": export_table(
            national_comparison_df, tables_dir / "national_monthly_trend.csv"
        ),
        "regional_summary": export_table(
            state_summary_df, tables_dir / "regional_summary.csv"
        ),
        "all_states_ranking": export_table(
            all_states_ranking_df, tables_dir / "all_states_ranking.csv"
        ),
        "sensitivity_ranking_min54m": export_table(
            sensitivity_ranking_df, tables_dir / "sensitivity_ranking_min54m.csv"
        ),
        "three_state_monthly_trends": export_table(
            three_state_df, tables_dir / "three_state_monthly_trends.csv"
        ),
        "covid_period_comparison": export_table(
            covid_summary_df, tables_dir / "covid_period_comparison.csv"
        ),
        "state_covid_comparison": export_table(
            state_covid_df, tables_dir / "state_covid_comparison.csv"
        ),
        "rural_urban_monthly_comparison": export_table(
            rural_urban_df, tables_dir / "rural_urban_monthly_comparison.csv"
        ),
        "correlation_matrix": export_table(
            corr_pearson_df, tables_dir / "correlation_matrix.csv", index=True
        ),
        "correlation_within_state": export_table(
            corr_within_state_df, tables_dir / "correlation_within_state_demeaned.csv", index=True
        ),
        "correlation_observation_counts": export_table(
            corr_counts_df, tables_dir / "correlation_observation_counts.csv", index=True
        ),
    }

    findings = build_headline_findings(
        national_comparison_df=national_comparison_df,
        national_trend_df=national_trend_df,
        all_states_ranking_df=all_states_ranking_df,
        sensitivity_ranking_df=sensitivity_ranking_df,
        covid_summary_df=covid_summary_df,
        state_covid_df=state_covid_df,
        rural_urban_df=rural_urban_df,
        corr_pearson_df=corr_pearson_df,
        corr_counts_df=corr_counts_df,
        corr_within_state_df=corr_within_state_df,
        representative_states=rep_states,
    )

    report_path = reports_dir / "analysis_report.md"
    report_path.write_text(
        _render_analysis_report(
            findings=findings,
            all_states_ranking_df=all_states_ranking_df,
            sensitivity_ranking_df=sensitivity_ranking_df,
            covid_summary_df=covid_summary_df,
            state_covid_df=state_covid_df,
            corr_pearson_df=corr_pearson_df,
            corr_counts_df=corr_counts_df,
            corr_within_state_df=corr_within_state_df,
        ),
        encoding="utf-8",
    )

    return {
        "findings": findings,
        "exports": {k: str(v) for k, v in exports.items()},
        "report_path": str(report_path),
    }
