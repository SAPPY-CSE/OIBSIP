# Graph Report - OIBSIP-DATA SCIENCE-Task2-Unemployment Analysis with Python  (2026-11-28)

## Corpus Check
- Corpus is ~44,277 words - fits in a single context window. You may not need a graph.

## Summary
- 367 nodes · 878 edges · 20 communities (14 shown, 6 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 38 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Analytical Layer & Correlation Analysis
- Matplotlib/Seaborn Visualisation & EDA Notebook
- Phase 0 Dataset Audit Script
- Labour-Force-Weighted Aggregation & Tests
- Source Compatibility Gate & Rural/Urban Parity
- Project Configuration & Relative Paths
- Dataset A vs B Audit Findings
- Data Cleaning & India Separation
- CMIE Delimited File Loader
- Schema Validation & Quality Diagnostics
- Chronological 80/20 Train/Test Split
- Canonical Schema & Alias Normalisation
- Phase 2 Pipeline Orchestration & Reports
- Dataset Strategy & Project Governance
- Package Scaffold Smoke Tests
- Shared Pytest Synthetic Fixtures
- COVID Boundary & Descriptive EDA Scope
- GSD Roadmap, Requirements & State
- Python 3.12 uv Environment Setup
- Package Metadata (pyproject)

## God Nodes (most connected - your core abstractions)
1. `run_phase3_analysis()` - 27 edges
2. `run_phase2_pipeline()` - 21 edges
3. `plot_india_unemployment_trend()` - 18 edges
4. `plot_rural_urban_trend()` - 16 edges
5. `chronological_train_test_split()` - 15 edges
6. `plot_three_state_trends()` - 15 edges
7. `clean_unemployment_data()` - 14 edges
8. `plot_top_10_states()` - 14 edges
9. `plot_covid_comparison()` - 14 edges
10. `plot_state_month_heatmap()` - 14 edges

## Surprising Connections (you probably didn't know these)
- `Full 68-Month Descriptive EDA Policy` --rationale_for--> `run_phase3_analysis()`  [INFERRED]
  .planning/phases/03-analysis-layer/03-CONTEXT.md → src/unemployment_eda/reporting/summaries.py
- `run_phase3_analysis()` --implements--> `Unidirectional Layered Module Architecture`  [INFERRED]
  src/unemployment_eda/reporting/summaries.py → UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md
- `run_audit()` --references--> `Phase 0 Dataset Audit Report`  [INFERRED]
  scripts/audit_datasets.py → outputs/reports/dataset_audit.md
- `add_labour_force_estimates()` --implements--> `Labour-Force-Weighted Aggregation Formula`  [EXTRACTED]
  src/unemployment_eda/analysis/aggregation.py → UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md
- `Pooled vs Within-State Demeaned Correlation` --conceptually_related_to--> `metric_correlation()`  [INFERRED]
  outputs/reports/analysis_report.md → src/unemployment_eda/analysis/correlation.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Dataset B Monthly Track Governance & Statistical Integrity Guardrails** — planning_project_descriptive_eda_scope, planning_project_covid_period_boundary, planning_phases_00_dataset_audit_00_context_no_blind_merge, agents_data_and_statistical_integrity, outputs_reports_dataset_selection_addendum_standalone_dataset_b_decision [EXTRACTED 1.00]
- **Chronological 54/14 Holdout vs Full 68-Month EDA Policy** — planning_phases_03_analysis_layer_03_context_full_68_month_eda_policy, outputs_reports_train_test_split_report_split_report, src_unemployment_eda_data_splitting_chronological_train_test_split, src_unemployment_eda_reporting_summaries_run_phase3_analysis [INFERRED 0.95]
- **Dataset B Monthly Track & Weighted Reconciliation** — unemployment_analysis_project_guide_updated_dataset_b_monthly_track, outputs_reports_dataset_audit_dataset_b_monthly_files, outputs_reports_dataset_audit_rural_urban_formula_verification, unemployment_analysis_project_guide_updated_labour_force_weighted_aggregation, src_unemployment_eda_analysis_aggregation_add_labour_force_estimates [EXTRACTED 1.00]
- **Phase 0 Audit & Source Compatibility Gate** — scripts_audit_datasets_run_audit, src_unemployment_eda_data_harmonization_assess_source_compatibility, outputs_reports_dataset_audit_report, outputs_reports_dataset_audit_vintage_discrepancy_check, outputs_reports_dataset_audit_audit_acceptance_gate [INFERRED 0.95]
- **Chronological 80/20 Split vs Full 68-Month EDA Scope** — unemployment_analysis_project_guide_updated_chronological_train_test_split, src_unemployment_eda_data_splitting_chronological_train_test_split, unemployment_analysis_project_guide_updated_eda_notebook [EXTRACTED 1.00]

## Communities (20 total, 6 thin omitted)

### Community 0 - "Analytical Layer & Correlation Analysis"
Cohesion: 0.06
Nodes (35): National Pre-COVID vs COVID Findings (6.59% to 9.63%), Phase 3 Analytical Layer Report, State Rankings & >=54-Month Coverage Sensitivity, Pooled vs Within-State Demeaned Correlation, Chandigarh & Partial NE State Coverage Caveats, Phase 3 Analytical Layer Verification, correlation_observation_counts(), metric_correlation() (+27 more)

### Community 1 - "Matplotlib/Seaborn Visualisation & EDA Notebook"
Cohesion: 0.10
Nodes (18): Executed 16-Section EDA Notebook & 7 Charts, Phase 4 Visualisation & Notebook Verification, plot_correlation_heatmap(), plot_covid_comparison(), plot_india_unemployment_trend(), plot_rural_urban_trend(), plot_state_month_heatmap(), plot_three_state_trends() (+10 more)

### Community 2 - "Phase 0 Dataset Audit Script"
Cohesion: 0.10
Nodes (13): Phase 0 Dataset Audit Verification, AuditTarget, build_targets(), compute_cross_dataset_comparisons(), _infer_logical_key(), _normalise_header(), _prepare_clean_monthly(), profile_file() (+5 more)

### Community 3 - "Labour-Force-Weighted Aggregation & Tests"
Cohesion: 0.11
Nodes (15): add_labour_force_estimates(), aggregate_india_monthly(), aggregate_state_month(), build_national_comparison_table(), _sum_min_one(), weighted_group_summary(), test_add_labour_force_estimates_handles_normal_100pct_and_zero_denominators(), test_aggregate_india_monthly_and_national_comparison_table() (+7 more)

### Community 4 - "Source Compatibility Gate & Rural/Urban Parity"
Cohesion: 0.15
Nodes (10): assess_source_compatibility(), _derive_weighted_area_totals(), harmonize_rural_urban_pair(), _normalise_month_strings(), _summarize_validation_diffs(), _make_state_month_df(), test_assess_source_compatibility_blocks_grain_mismatch_duplicates_and_vintage_gap(), test_assess_source_compatibility_passes_aligned_extensions() (+2 more)

### Community 6 - "Dataset A vs B Audit Findings"
Cohesion: 0.18
Nodes (15): Phase 0 Audit Acceptance Gate Decision, Dataset A Primary (Unemployment in India.csv), Dataset A Supplementary (Unemployment_Rate_upto_11_2020.csv), Dataset B Monthly Files (M_Rural, M_Urban, M_Total), Dataset B Weekly & Trailing-30-Day Daily Files, Phase 0 Dataset Audit Report, Empirical Rural+Urban Weighted Formula Verification, Cross-Dataset CMIE Vintage Discrepancy Check (+7 more)

### Community 7 - "Data Cleaning & India Separation"
Cohesion: 0.14
Nodes (7): clean_unemployment_data(), split_national_and_state_rows(), _standardise_area_series(), test_clean_unemployment_data_handles_whitespace_dates_numerics_and_immutability(), test_clean_unemployment_data_reports_invalid_dates_and_numeric_coercions(), test_split_national_and_state_rows_excludes_india(), National 'India' vs State-Level Series Separation

### Community 8 - "CMIE Delimited File Loader"
Cohesion: 0.17
Nodes (7): discover_csv_files(), load_cmie_table(), load_csv(), load_dataset_b_monthly(), read_banner_line(), test_discover_csv_files_deterministic_and_non_merging(), test_load_cmie_table_skips_banner_and_missing_raises()

### Community 9 - "Schema Validation & Quality Diagnostics"
Cohesion: 0.19
Nodes (7): _analytical_columns(), build_quality_report(), validate_schema(), test_build_quality_report_flags_ranges_and_duplicate_types(), test_build_quality_report_tracks_min_sensitivity_months(), test_validate_schema_flags_missing_columns_and_empty_frame(), Canonical Analytical Schema & Header Aliases

### Community 10 - "Chronological 80/20 Train/Test Split"
Cohesion: 0.20
Nodes (4): Chronological 80/20 Train/Test Split Report (54/14 Months), chronological_train_test_split(), save_split_outputs(), Chronological 80/20 Unique-Month Train/Test Split

### Community 11 - "Canonical Schema & Alias Normalisation"
Cohesion: 0.27
Nodes (3): normalise_column_name(), rename_to_canonical_schema(), test_schema_normalisation_and_collision_error()

### Community 12 - "Phase 2 Pipeline Orchestration & Reports"
Cohesion: 0.22
Nodes (6): Phase 2 Data Pipeline & Harmonisation Report, Rural/Urban Weighted Reconciliation (1,700 Pairs), Banner-Aware CMIE Cleaning & India Separation, Phase 2 Pipeline & Split Verification, _render_pipeline_report(), run_phase2_pipeline()

### Community 13 - "Dataset Strategy & Project Governance"
Cohesion: 0.25
Nodes (5): Project Architecture & Integrity Rules, Dataset Selection Addendum, Dataset A External Historical-Vintage Reference, Dataset B Monthly Track (M_Total, M_Rural, M_Urban), Project README & Reproducibility Guide

### Community 17 - "GSD Roadmap, Requirements & State"
Cohesion: 0.67
Nodes (3): Milestone Requirements (AUD, SCF, DAT, ANA, VIZ, QAS), Six-Phase Project Roadmap (Phases 0-5), Project State (Phase 4 Complete, Ready for Phase 5)

## Knowledge Gaps
- **20 isolated node(s):** `unemployment-eda`, `COVID Period Boundary (2020-03-01)`, `Milestone Requirements (AUD, SCF, DAT, ANA, VIZ, QAS)`, `Project State (Phase 4 Complete, Ready for Phase 5)`, `Phase 0 Dataset Audit Verification` (+15 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 157 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run_phase2_pipeline()` connect `Phase 2 Pipeline Orchestration & Reports` to `Analytical Layer & Correlation Analysis`, `Source Compatibility Gate & Rural/Urban Parity`, `Project Configuration & Relative Paths`, `Data Cleaning & India Separation`, `CMIE Delimited File Loader`, `Schema Validation & Quality Diagnostics`, `Chronological 80/20 Train/Test Split`, `Canonical Schema & Alias Normalisation`, `Dataset Strategy & Project Governance`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `run_phase3_analysis()` (e.g. with `Full 68-Month Descriptive EDA Policy` and `Unidirectional Layered Module Architecture`) actually correct?**
  _`run_phase3_analysis()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `unemployment-eda`, `COVID Period Boundary (2020-03-01)`, `Milestone Requirements (AUD, SCF, DAT, ANA, VIZ, QAS)` to the rest of the system?**
  _20 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Analytical Layer & Correlation Analysis` be split into smaller, more focused modules?**
  _Cohesion score 0.060534822215692036 - nodes in this community are weakly interconnected._
- **Why does `run_phase3_analysis()` connect `Analytical Layer & Correlation Analysis` to `Matplotlib/Seaborn Visualisation & EDA Notebook`, `Labour-Force-Weighted Aggregation & Tests`, `Project Configuration & Relative Paths`, `Chronological 80/20 Train/Test Split`, `Dataset Strategy & Project Governance`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `run_phase2_pipeline()` (e.g. with `Phase 2 Data Pipeline & Harmonisation Report` and `Banner-Aware CMIE Cleaning & India Separation`) actually correct?**
  _`run_phase2_pipeline()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Matplotlib/Seaborn Visualisation & EDA Notebook` be split into smaller, more focused modules?**
  _Cohesion score 0.10303030303030303 - nodes in this community are weakly interconnected._