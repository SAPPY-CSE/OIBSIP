# Unemployment Analysis in India — Project Specification & Antigravity Build Guide

> **Project type:** Exploratory Data Analysis (EDA) / Data Science  
> **Primary tools:** Python, pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook  
> **Development environment:** Google Antigravity  
> **Primary research question:** How did unemployment vary across Indian states and over time around the COVID-19 lockdown period?

---

## 1. Project objective

Build a reproducible, well-documented exploratory data analysis project that examines unemployment patterns across Indian states and regions, with particular attention to the period around the COVID-19 pandemic and the nationwide lockdown beginning in March 2020.

The project must do more than generate charts. It must:

1. Audit the available datasets before selecting or combining them.
2. Load and clean the selected source data through reusable Python modules.
3. Preserve the original source files and record every cleaning decision.
4. Examine temporal, regional, and rural/urban differences where the data supports them.
5. Compare the pre-COVID period with the COVID/lockdown period using a clearly stated date boundary.
6. Explain each major result in Markdown cells placed next to the relevant notebook output.
7. Produce a clean, executable Jupyter Notebook and reusable analysis code.
8. Avoid unsupported causal claims, misleading averages, and inaccurate metric labels.

### 1.1 Core questions to answer

- How did the unemployment rate change from month to month?
- Which Indian states had the highest average unemployment rates in the observed period?
- Which states experienced the largest increases during the COVID/lockdown period?
- How did unemployment differ between rural and urban areas?
- What happened to estimated employment and labour-force participation during the same period?
- How are unemployment, estimated employment, and labour-force participation associated in the available observations?
- Did the unemployment rate return towards its pre-COVID level by the last month available in the selected source?

### 1.2 Scope boundaries

This is a **descriptive EDA project**, not a forecasting system and not a causal-impact study. A before/during comparison can show that the labour-market measures changed around the pandemic and lockdown period. It cannot, by itself, prove that COVID-19 or a particular government policy caused every observed change.

The selected primary source (Dataset B monthly track) spans **January 2016 to August 2021 (68 consecutive months)**, providing `50` pre-COVID months (`2016-01` to `2020-02`) and `18` COVID-period months (`2020-03` to `2021-08`). It captures both the initial March–May 2020 nationwide lockdown shock (Wave 1) and the May 2021 Delta surge (Wave 2), though it ends mid-pandemic rather than capturing long-term post-pandemic recovery. Always refer to March 2020 onward as the **COVID/lockdown & pandemic period**, not as a `"Post-COVID"` period.

---

## 2. Dataset investigation and selection

Two Kaggle datasets were audited during Phase 0 ([dataset_audit.md](outputs/reports/dataset_audit.md) and [dataset_selection_addendum.md](outputs/reports/dataset_selection_addendum.md)). Dataset selection is strictly evidence-led: incompatible CMIE export snapshots must never be concatenated or spliced together.

### 2.1 Dataset B (Monthly Track) — approved primary source

**Kaggle:** [Impact of COVID19 on unemployment rate in India — ysthehurricane](https://www.kaggle.com/datasets/ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india)  
**Licence & Attribution:** `Database: Open Database, Contents: Database Contents` (ODbL/DbCL), CMIE source (`https://unemploymentinindia.cmie.com/`).

Local audit verified **9 comma-separated `.txt` files** (each preceded by a 1-line title banner requiring `skiprows=1`), across three frequencies. Only the **three monthly files** belong in the primary analytical pipeline:

| File | Audited structure | Role in approved architecture |
|---|---|---|
| `Unemployment_Rate_M_Total.txt` | 1,822 non-empty rows (`68` national `'India'` + `1,754` state-month rows across `27` states; Chandigarh omitted); `2016-01-31` to `2021-08-31` (`68` consecutive months); 0 nulls, 0 duplicates; 6 columns | **Canonical primary source** for national (`'India'`) and state-level (`27` states) unemployment, employment counts, labour participation, rankings, correlations, COVID comparison, and the `54/14` chronological split. |
| `Unemployment_Rate_M_Rural.txt` | 1,775 non-empty rows (`68` `'India'` + `1,707` state-month rows across `27` states); `2016-01-31` to `2021-08-31`; 0 nulls, 0 duplicates; 6 columns | **Dedicated Rural track** (`M_Rural['India']` for national rural trend; common state-months for rural/urban analysis and independent weighted validation vs `M_Total`). |
| `Unemployment_Rate_M_Urban.txt` | 1,882 non-empty rows (`68` `'India'` + `1,814` state-month rows across `28` states/UTs including `Chandigarh` `67/68` mos); `2016-01-31` to `2021-08-31`; 0 nulls, 0 duplicates; 6 columns | **Dedicated Urban track** (`M_Urban['India']` for national urban trend; common state-months for rural/urban analysis and independent weighted validation vs `M_Total`). |
| `Unemployment_Rate_W_*.txt` (3 files) & `Unemployment_Rate_-_Trailing_30_days_D_*.txt` (3 files) | Weekly (`298` rows each) and Daily (`2,053` rows each), `'India'` national aggregate only | **Excluded from primary monthly pipeline.** Not required for monthly state-level EDA. |

Commonly documented columns across Dataset B's three monthly files:

| Original column | Meaning | Canonical internal name |
|---|---|---|
| `Region` | State name or `'India'` national aggregate (must be separated cleanly) | `region` |
| `Date` | Observation date (month-end `DD-MM-YYYY`) | `date` |
| `Frequency` | Observation frequency (`M`) | `frequency` |
| `Estimated Unemployment Rate (%)` | Estimated unemployment rate as a percentage | `unemployment_rate` |
| `Estimated Employed` | Estimated number of employed people; this is a count, not a percentage | `estimated_employed` |
| `Estimated Labour Participation Rate (%)` | Estimated labour-force participation rate as a percentage | `labour_participation_rate` |

**Why Dataset B (Monthly Track) is selected:**
1. Covers **68 consecutive months** (`2016-01` to `2021-08`), delivering `50` Pre-COVID baseline months and `18` COVID-period months (capturing both Wave 1 lockdown Apr–May 2020 and Wave 2 May 2021).
2. Provides a consistent national `'India'` series across all **68/68 months** (`M_Total`, `M_Rural`, `M_Urban`), avoiding small-territory omission bias.
3. Reconciles internally across all **1,700 two-area state-months** (`Weighted(M_Rural + M_Urban)` matches `M_Total` within `0.009141 pp`) and all **68 national `'India'` months** (`within 0.008945 pp`).
4. Enables a meaningful **54-month train / 14-month test** chronological 80/20 split instead of a 3-month shock-only holdout.

### 2.2 Dataset A — external historical-vintage reference only (do not merge)

**Kaggle:** [Unemployment in India — gokulrajkmv](https://www.kaggle.com/datasets/gokulrajkmv/unemployment-in-india)  
**Licence & Attribution:** `Other (specified in description)`, CMIE source (`https://unemploymentinindia.cmie.com/`).

Dataset A contains two CSVs audited in `outputs/reports/dataset_audit.md`:
- `Unemployment in India.csv` (`768` raw rows / `28` blank rows / `740` usable rows across `14` months `2019-05` to `2020-06`, `28` states/UTs with Rural/Urban `Area` column).
- `Unemployment_Rate_upto_11_2020.csv` (`267` rows across `10` months `2020-01` to `2020-10`, `27` states Total only, with duplicate `Region` header and swapped `longitude`/`latitude` headers).

**Why Dataset A is NOT merged or spliced into Dataset B:** Local overlap checks revealed **89 unemployment-rate discrepancies** (up to **`22.37 pp`** in Telangana May 2020 Rural) and **313 employment-count discrepancies** between `Unemployment in India.csv` (mid-2020 preliminary CMIE release) and Dataset B (September 2021 revised CMIE release). Dataset A is preserved strictly as a documented external vintage-comparison reference and is never combined with Dataset B.

### 2.3 Final data strategy

Use this strict separation of tracks:

1. **Primary national & state-level series (`M_Total`):** Separate `region == "India"` (`68` rows) as the national benchmark series from state rows (`region != "India"`, `1,754` rows across `27` states). Never include `'India'` in state rankings, averages, sums, or state correlations.
2. **Dedicated Rural / Urban tracks (`M_Rural`, `M_Urban`):** Separate `'India'` national Rural/Urban rows (`68` months each) from state rows (`1,707` Rural / `1,814` Urban). Use common two-area coverage (`1,700` state-months) for state-level rural/urban comparisons and independent weighted validation against `M_Total`.
3. **External historical-vintage reference (`Dataset A`):** Keep `Unemployment in India.csv` outside the primary analytical pipeline and cite only as a documented external snapshot comparison where relevant.

Every analytical module and notebook must remain 100% runnable from Dataset B's three monthly files without touching weekly/daily `.txt` files or merging Dataset A.

### 2.4 Rules for combining files

**Never do this without validation:**

```python
# Do not blindly concatenate different files.
combined = pd.concat([dataset_a, dataset_b], ignore_index=True)
```

Before any combination, compare:

- The observational grain (for example, state-month-area versus state-month).
- Time coverage and frequency.
- Definitions and units of each measure.
- Region-name standardisation.
- Rural/urban or other group dimensions.
- Duplicate and overlapping region-month records.
- Whether the underlying source and methodology are the same.

If one file is rural/urban and another is a state-level aggregate, first aggregate the rural/urban observations to a state-month estimate using defensible weights. Compare the resulting state-month values with the second file in overlapping months. Report the discrepancy. Do not average incompatible estimates to force them to agree.

If the files do not agree within a reasonable, documented tolerance, keep them in separate analysis tracks and explain why.

### 2.5 Dataset references used for the preliminary investigation

- [Kaggle Dataset A](https://www.kaggle.com/datasets/gokulrajkmv/unemployment-in-india)
- [Kaggle Dataset B](https://www.kaggle.com/datasets/ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india)
- [Independent file-level inspection describing the two CSVs, row counts, coverage, and granularity differences](https://github.com/les-k/unemployment-india)
- [Example project documenting the commonly used columns and EDA workflow](https://github.com/yassinebouachrine/CodeAlpha_Unemployment-Analysis-with-Python)

The GitHub inspections are secondary references, not a replacement for auditing the downloaded CSVs. The project must display the actual row counts and date ranges calculated from the files that are present locally.

---

## 3. Important analytical definitions and decisions

These decisions must be implemented consistently in the Python modules and explained in the notebook.

### 3.1 COVID period boundary

Use the following main split:

- **Pre-COVID baseline:** observations before `2020-03-01`.
- **COVID/lockdown period:** observations from `2020-03-01` onwards.

March 2020 is included in the COVID/lockdown period because the nationwide lockdown began in March. The first full month under the lockdown was April 2020, so include a separate observation or note for April and May when discussing the immediate lockdown shock.

Do not call the second group `Post-COVID`. Even though Dataset B extends through August 2021, Wave 2 occurred in May 2021 (`11.84%` national unemployment) and August 2021 remains within the pandemic timeline. Describe March 2020–August 2021 as the **COVID/lockdown & pandemic period** (noting Wave 1 April–May 2020, late-2020 easing, and Wave 2 May 2021 explicitly), not as a completed post-pandemic era.

Perform an optional sensitivity comparison that treats March 2020 as a transition month and compares pre-COVID observations with April 2020 onward. Clearly label this as a secondary definition; do not silently change the primary split.

### 3.2 Employment count is not employment rate

The primary source contains `Estimated Employed`, which is a numerical estimate/count. It is **not** an employment-rate percentage.

The requested correlation heatmap should therefore use these correctly named variables:

1. `unemployment_rate` — percentage.
2. `estimated_employed` — estimated count of employed people.
3. `labour_participation_rate` — percentage.

Label the chart accordingly. Do not rename `estimated_employed` to `employment_rate` just to match the checklist wording.

If a genuine employment-to-working-age-population rate is required, an appropriate working-age population denominator must be obtained from a reliable compatible source. Do not invent a denominator. The identity `1 - unemployment_rate` is the employed share of the labour force, not the employment-to-population rate, and would be mechanically redundant with unemployment rate.

### 3.3 Avoid misleading arithmetic averages

A simple mean of state rates treats a small state and a large state equally. A simple mean of rural and urban rates also gives both areas equal weight, regardless of their labour-force sizes.

For the main state-month and all-India estimates:

- **Published `M_Total` figures (`India` and state rows):** Retain CMIE's published `M_Total` figures without double-aggregating them. Use `M_Total['India']` (`68/68` months) for the published national monthly trend and clearly document its provenance (includes Chandigarh and smaller territories omitted from state-level `M_Total` rows).
- **Weighted aggregation & validation (`M_Rural` + `M_Urban` and state-sum checks):** Calculate labour-force-weighted unemployment and participation rates whenever combining Rural and Urban rows or summing across states. Never use an unweighted arithmetic mean of state or area rates.

For each row, derive:

\[
\text{Estimated Labour Force} = \frac{\text{Estimated Employed}}{1 - \text{Unemployment Rate}/100}
\]

\[
\text{Estimated Unemployed} = \text{Estimated Labour Force} - \text{Estimated Employed}
\]

Then for a group of rows:

\[
\text{Weighted Unemployment Rate} =
\frac{\sum \text{Estimated Unemployed}}{\sum \text{Estimated Labour Force}} \times 100
\]

This derivation assumes the estimated employed count and the unemployment-rate percentage refer to the same population, period, and survey estimation basis. Document the assumption and handle rows with an unemployment rate of 100% or missing values safely; do not divide by zero.

For a weighted labour-force participation estimate, derive the implied working-age population:

\[
\text{Implied Working-Age Population} =
\frac{\text{Estimated Labour Force}}{\text{Labour Participation Rate}/100}
\]

Then calculate the grouped participation rate as:

\[
\text{Weighted Participation Rate} =
\frac{\sum \text{Estimated Labour Force}}{\sum \text{Implied Working-Age Population}} \times 100
\]

If the data does not satisfy the assumptions for a particular file, use the available source-level rates without claiming they are weighted national estimates. Record that limitation.

### 3.4 Define the top-10 and coverage-aware state rankings

For state-level summaries and the top-10 bar chart:

1. **Exclude national `'India'` rows** from every state-level aggregation, summary table, ranking, and chart.
2. Calculate each state's mean, median, minimum, and maximum monthly unemployment rate from the state-month `M_Total` observations (already at one weighted Total record per state-month; if working from area rows, first aggregate Rural/Urban to one weighted state-month observation).
3. Sort descending and select the 10 highest for the all-states ranking.
4. **Report valid-month counts explicitly** alongside every state mean (`months_covered` out of `68`), because three Northeast states entered CMIE's published state series later (`Tripura` `47/68`, `Meghalaya` `44/68`, `Sikkim` `33/68`) and `Goa`/`Jammu & Kashmir` have `67/68` months.
5. **Include a coverage-aware sensitivity ranking restricted to states with at least `54` valid months** (`months_covered >= 54`, i.e., states covering at least 80% of the 68-month timeline) so readers can see how late-entering states like Tripura affect the top-10 ordering.

Do not rank states from raw mixed national+state tables or unaggregated rural/urban rows.

### 3.5 Select three states for the time-series chart

Select three states from the state-level `M_Total` table (excluding `'India'`). Use a transparent, data-driven selection: the three states with the highest median `estimated_employed` across observed months, provided each has adequate month coverage (`>= 54` months). On Dataset B `M_Total`, this selects **Uttar Pradesh**, **Maharashtra**, and **West Bengal** (all `68/68` months). State this selection rule in the notebook, and never describe a state as “major” solely because the chart looks interesting.

### 3.6 Correlation is not causation

A correlation heatmap is descriptive. It does not prove that employment levels cause unemployment to rise or fall.

The raw estimated employment count varies with state size. A pooled correlation across all states can therefore be dominated by population scale. Explain this limitation. As an optional robustness check, calculate correlations within states or on state-level standardised values, and compare the pattern with the pooled heatmap.

### 3.7 80/20 train/test split for the time-series data

Create an **80% training / 20% testing holdout split** as an additional project feature. Because the observations are monthly and time-dependent, this must be a **chronological split by unique month**, not a random row-level split.

Rules:

1. Perform the split on the cleaned, validated canonical dataset after dates have been parsed and the `month` field has been created. If an approved supplementary source is harmonised, split the final approved analytical dataset only after the compatibility decision is complete.
2. Sort unique months chronologically. Assign the earliest approximately 80% of unique months to the training set and the latest approximately 20% to the test set.
3. Keep every record from the same calendar month in exactly one partition. This includes all states and, where present, both Rural and Urban observations. Never allow rows from the same month to appear in both sets.
4. Do not shuffle observations. A random split could place later months in training and earlier months in testing, leaking future-period information into a time-series evaluation.
5. Since months cannot be divided, the split is 80/20 by **number of unique months** and may not equal exactly 80/20 by row count. Report both the month counts/percentages and row counts/percentages.
6. Use the training partition for fitting any future predictive model and the test partition only for final holdout evaluation. Do not fit, tune, select features, or choose thresholds using the test partition.
7. This project remains an EDA project: do not invent a predictive model or report model accuracy unless a model is explicitly added as a separately scoped extension. The split is still created, saved, tested, and documented so that a future modelling extension has a leakage-safe holdout.
8. **All existing descriptive EDA, charts, regional rankings, correlation analysis, and COVID-period comparisons must continue to use the complete cleaned dataset.** The train/test split must not reduce the data available to the required EDA deliverables.
9. If fewer than two unique months are available, raise a clear error because a chronological train/test split cannot be created. Always report the actual date ranges and split sizes.

For example, on Dataset B's `68`-month `M_Total` state-level series (`1,754` state-month observations excluding `'India'`), the dynamic `floor(68 * 0.8)` rule places the first **54 months (`January 2016 – June 2020`, `79.4%` of months; `1,376` rows, `78.4%`)** in training and the final **14 months (`July 2020 – August 2021`, `20.6%` of months; `378` rows, `21.6%`)** in testing. The matching `'India'` national series splits identically by month (`54` train / `14` test rows). Always calculate the split dynamically from the input DataFrame; never hardcode dates or counts.

---

## 4. Required deliverables and acceptance criteria

The project is complete only when all items below are satisfied.

### 4.1 Required deliverables

- A clean Jupyter Notebook: `notebooks/02_unemployment_eda.ipynb`.
- A dataset audit notebook or script: `notebooks/01_dataset_audit.ipynb` and/or `scripts/audit_datasets.py`.
- Reusable modules in `src/unemployment_eda/`.
- `requirements.txt` or `pyproject.toml` with the required dependencies.
- `README.md` explaining setup, dataset download, execution, findings, and limitations.
- `AGENTS.md` with concise Antigravity project rules.
- Generated charts saved under `outputs/figures/`.
- Summary tables saved under `outputs/tables/`.
- Tests under `tests/`.
- A source and data dictionary / dataset audit report under `outputs/reports/`.
- Chronological 80/20 train/test partitions saved under `data/processed/`, plus a split summary/report under `outputs/tables/` and `outputs/reports/`.

### 4.2 Feature checklist

- [ ] Download Dataset A and Dataset B separately and record Kaggle sources and licence information.
- [ ] Preserve historical audit ([dataset_audit.md](outputs/reports/dataset_audit.md)) and standalone selection addendum ([dataset_selection_addendum.md](outputs/reports/dataset_selection_addendum.md)) without merging Dataset A and B.
- [ ] Compare file names, file sizes, shapes, columns, dates, nulls, duplicates, and region coverage.
- [ ] Select and document Dataset B's monthly track (`M_Total` canonical; `M_Rural` & `M_Urban` rural/urban & validation tracks; exclude weekly/daily files).
- [ ] Load data using project-relative paths (supporting `skiprows=1` banner headers in Dataset B `.txt` files).
- [ ] Inspect shape, data types, null values, duplicates, and summary statistics.
- [ ] Standardise column names, convert dates/numeric columns, and separate national `'India'` rows from state rows cleanly.
- [ ] Validate unemployment and participation percentages and confirm `Weighted(M_Rural + M_Urban)` vs `M_Total` reconciliation.
- [ ] Create an 80/20 chronological train/test split by unique month on `M_Total` state-month data (`54` train `2016-01`–`2020-06` / `14` test `2020-07`–`2021-08`), keeping all rows from a month together and reporting actual month and row proportions.
- [ ] Save the train and test partitions and a split metadata report; verify that their month ranges do not overlap and together account for every eligible cleaned row.
- [ ] Keep the full `68`-month cleaned dataset for every existing EDA chart, regional summary, correlation analysis, and COVID-period comparison.
- [ ] Keep the national monthly trend based on `M_Total['India']` (documenting provenance) and compute weighted aggregations for Rural+Urban validation and 27-state comparison checks.
- [ ] Exclude `'India'` from every state-level aggregation and ranking; compute region-wise average unemployment rates with valid-month counts plus a coverage-aware sensitivity ranking for states with `>= 54` valid months.
- [ ] Calculate month-wise unemployment trends across national, state, and Rural/Urban series.
- [ ] Create a time-series chart for at least three states/regions (`Uttar Pradesh`, `Maharashtra`, `West Bengal`).
- [ ] Create a top-10 states bar chart showing valid-month counts (plus sensitivity check for `>= 54` months).
- [ ] Create a heatmap for unemployment rate, estimated employed count, and labour-force participation rate.
- [ ] Compare the pre-COVID baseline (`2016-01`–`2020-02`, 50 mos) and COVID/pandemic period (`2020-03`–`2021-08`, 18 mos).
- [ ] Include a rural-versus-urban comparison from `M_Rural` and `M_Urban` (national `'India'` trend + common two-area state summary).
- [ ] Add Markdown observations between charts.
- [ ] Save each major chart and summary table as an output artifact.
- [ ] Execute the notebook from top to bottom without errors.
- [ ] Run the test suite and resolve all failures.
- [ ] Confirm no raw dataset, API token, or local absolute path has been committed.

### 4.3 Definition of done

The notebook must be understandable to a student or reviewer who has not seen the code before. Every chart must have a meaningful title, axis labels, units, legend where required, and an accompanying interpretation. Every claim containing a numerical result must be generated from the current cleaned data, not typed in from an example or copied from another project.

---

## 5. Recommended architecture

Use a small, modular, functional architecture. Keep the notebook focused on analysis narration and execution. Put reusable loading, cleaning, aggregation, statistical calculations, and plotting code in `src/`.

Do not over-engineer the project with classes, services, web APIs, a database, or a dashboard. Those are outside the scope of this EDA assignment.

### 5.1 Folder structure

```text
unemployment-analysis-india/
│
├── AGENTS.md
├── README.md
├── PROJECT_SPEC.md                    # Optional copy/short version of this specification
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── raw/
│   │   ├── dataset_a/                  # Original Kaggle download; never edit manually
│   │   └── dataset_b/                  # Downloaded only for audit until approved
│   ├── interim/                        # Temporary harmonised/inspection files
│   └── processed/                      # Cleaned canonical data
│
├── notebooks/
│   ├── 01_dataset_audit.ipynb
│   └── 02_unemployment_eda.ipynb
│
├── src/
│   └── unemployment_eda/
│       ├── __init__.py
│       ├── config.py
│       ├── data/
│       │   ├── __init__.py
│       │   ├── loader.py
│       │   ├── schema.py
│       │   ├── cleaning.py
│       │   ├── validation.py
│       │   ├── harmonization.py
│       │   └── splitting.py             # Chronological 80/20 train/test partition
│       ├── analysis/
│       │   ├── __init__.py
│       │   ├── aggregation.py
│       │   ├── regional.py
│       │   ├── temporal.py
│       │   ├── covid_comparison.py
│       │   └── correlation.py
│       ├── visualization/
│       │   ├── __init__.py
│       │   ├── style.py
│       │   └── charts.py
│       └── reporting/
│           ├── __init__.py
│           └── summaries.py
│
├── scripts/
│   └── audit_datasets.py
│
├── tests/
│   ├── conftest.py
│   ├── test_cleaning.py
│   ├── test_validation.py
│   ├── test_aggregation.py
│   ├── test_covid_comparison.py
│   ├── test_harmonization.py
│   └── test_splitting.py
│
└── outputs/
    ├── figures/
    ├── tables/
    └── reports/
```

### 5.2 Responsibilities by layer

| Module | Responsibility | Must not do |
|---|---|---|
| `config.py` | Project paths, column names, date boundary, output folders, chart constants | Load or clean data |
| `data/loader.py` | Read CSV/banner `.txt` files (`skiprows` explicit) and identify source files explicitly | Silently merge files |
| `data/schema.py` | Define expected and canonical column names and aliases | Perform statistical analysis |
| `data/cleaning.py` | Trim text, normalise headers, parse dates, convert numeric columns, separate `'India'` vs state rows, remove empty rows and exact duplicates | Invent missing values |
| `data/validation.py` | Check required columns, ranges, duplicates, date coverage, and missingness | Automatically “fix” questionable records without logging |
| `data/harmonization.py` | Map compatible source schemas to the canonical schema and document compatibility decisions | Merge sources with incompatible granularity |
| `data/splitting.py` | Create a reproducible chronological 80/20 split by unique month and return split metadata | Randomly shuffle rows or mix months across partitions |
| `analysis/aggregation.py` | Derive labour-force estimates and calculate weighted state-month / national measures | Draw charts |
| `analysis/regional.py` | State ranking and region-wise summaries | Load raw CSVs |
| `analysis/temporal.py` | Monthly trends and selected-state series | Change the COVID boundary |
| `analysis/covid_comparison.py` | Pre-COVID vs COVID-period tables and changes | Claim causation |
| `analysis/correlation.py` | Correlation matrix and optional robustness checks | Call a correlation causal |
| `visualization/style.py` | Reusable chart theme, font sizes, figure defaults | Calculate analytical metrics |
| `visualization/charts.py` | Generate charts from prepared tables | Clean raw data |
| `reporting/summaries.py` | Export CSV summary tables and concise data-driven insight values | Hard-code chart findings |
| Notebook | Orchestrate modules, show outputs, explain findings in Markdown | Contain duplicated versions of all module logic |

### 5.3 Dependency direction

Keep dependencies flowing in one direction:

```text
Notebook / scripts
       │
       ▼
Analysis + reporting + visualisation
       │
       ▼
Data cleaning + validation + harmonisation
       │
       ▼
Data loading + configuration
```

The data modules must not import the notebook. Plotting modules should receive already-prepared DataFrames and should not re-read the raw CSV files.

---

## 6. Environment setup and dataset download

### 6.1 Python environment

Use Python 3.11 or 3.12 for a stable notebook environment. Create a project-local virtual environment from the project root.

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name unemployment-analysis --display-name "Python (Unemployment Analysis)"
```

If Python 3.11 is not installed, use another supported Python version and ensure the selected Jupyter kernel points to this project's `.venv`.

### 6.2 Suggested `requirements.txt`

Use a lightweight dependency set. Do not install machine-learning or deep-learning packages; this project does not need them.

```text
pandas>=2.2,<3.0
numpy>=1.26,<3.0
matplotlib>=3.8,<4.0
seaborn>=0.13,<1.0
jupyterlab>=4.2,<5.0
ipykernel>=6.29,<7.0
pytest>=8.0,<10.0
kaggle>=1.6,<2.0
```

The Kaggle CLI is only needed for downloading the source datasets. If it is already installed, do not add a second installation path.

### 6.3 Kaggle download

The user should download the datasets through Kaggle's official download mechanism or browser. For CLI access, configure a Kaggle API token locally. Never paste the token into the notebook, source code, prompt, README, or Git repository.

Typical PowerShell commands from the project root:

```powershell
kaggle datasets download -d gokulrajkmv/unemployment-in-india -p data/raw/dataset_a --unzip
kaggle datasets download -d ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india -p data/raw/dataset_b --unzip
```

If Kaggle authentication is not configured, download the ZIP files in the browser and extract them into the corresponding folders. Kaggle's API token file should stay in the user's private Kaggle configuration directory, not in this repository.

### 6.4 Raw data policy

- Keep downloaded source files unchanged under `data/raw/`.
- Never modify a raw CSV in Excel or save cleaned values over it.
- Record the source URL, local filename, download date, and licence/attribution information in the audit report.
- Do not commit raw datasets unless their licence explicitly permits redistribution and the repository owner chooses to do so.
- Add `.venv/`, `.ipynb_checkpoints/`, `data/raw/`, `data/interim/`, `data/processed/`, and generated temporary files to `.gitignore`. Generated figures and small summary tables may be committed if appropriate.

Example `.gitignore`:

```gitignore
.venv/
__pycache__/
.pytest_cache/
.ipynb_checkpoints/
*.py[cod]
.env
.kaggle/
data/raw/
data/interim/
data/processed/
```

---

## 7. Dataset audit: mandatory first implementation phase

Do not begin with charts. Start by listing every downloaded file and generating a dataset audit report.

### 7.1 Audit outputs

Create:

- `outputs/reports/dataset_audit.md`
- `outputs/reports/dataset_audit.json` (optional machine-readable version)
- `outputs/tables/dataset_schema_summary.csv`
- `notebooks/01_dataset_audit.ipynb`

The report must show per-file:

- Filename, source dataset, and file size.
- Row count and column count.
- Column name, dtype, non-null count, null count, and null percentage.
- Fully empty row count.
- Exact duplicate row count.
- Date minimum, date maximum, and unique-month count where a date field exists.
- Unique region/state count and region names.
- Unique `Area` values, if present.
- Numeric minimum, maximum, mean, median, and standard deviation.
- A short conclusion: primary candidate, supplementary candidate, duplicate, or rejected.

### 7.2 Audit acceptance gate

Before using Dataset B or the supplementary CSV, Antigravity must show the audit report and answer:

1. Does this file add unique months or distinct dimensions?
2. Are its observations at the same state-month-area or state-month grain?
3. Are rate definitions and units comparable?
4. Are overlapping values consistent enough to justify a harmonised analysis?
5. Does the data licence allow the intended use and attribution?

Only then decide whether to incorporate it. Historical audit outputs ([dataset_audit.md](outputs/reports/dataset_audit.md)) and the standalone re-evaluation ([dataset_selection_addendum.md](outputs/reports/dataset_selection_addendum.md)) document why Dataset B's monthly track (`M_Total`, `M_Rural`, `M_Urban`) was approved as the standalone primary source while rejecting blind merges with Dataset A.

---

## 8. Data pipeline implementation requirements

### 8.1 Canonical schema

Normalise source columns to the following internal names where the source supports them:

```text
region
 date
 month
 frequency
 unemployment_rate
 estimated_employed
 labour_participation_rate
 area
 region_group
 longitude
 latitude
 source_dataset
 source_file
```

`month` should be a month-level timestamp (for example, the first day of the month) generated from `date`. Optional fields such as `area`, `region_group`, `longitude`, and `latitude` may be absent in a source. Do not fabricate them.

### 8.2 Header normalisation

- Strip leading/trailing whitespace.
- Match headers case-insensitively.
- Replace known source headers using an explicit alias dictionary.
- Keep the original header names in the audit report.
- Raise a clear error if any mandatory source field cannot be mapped.

At a minimum, map:

```python
COLUMN_ALIASES = {
    "region": "region",
    "date": "date",
    "frequency": "frequency",
    "estimated unemployment rate (%)": "unemployment_rate",
    "estimated employed": "estimated_employed",
    "estimated labour participation rate (%)": "labour_participation_rate",
    "estimated labor participation rate (%)": "labour_participation_rate",
    "area": "area",
    "region.1": "region_group",
    "longitude": "longitude",
    "latitude": "latitude",
}
```

### 8.3 Date conversion

- The source commonly uses day-month-year text such as `31-05-2019`.
- Strip whitespace before parsing.
- Use day-first parsing for this known source.
- Use `errors="coerce"` and count invalid dates.
- Do not silently keep an invalid date as a string.
- Sort data chronologically after conversion.

Suggested logic:

```python
cleaned["date"] = pd.to_datetime(
    cleaned["date"].astype("string").str.strip(),
    dayfirst=True,
    errors="coerce",
)
cleaned["month"] = cleaned["date"].dt.to_period("M").dt.to_timestamp()
```

### 8.4 Numeric conversion

Convert the following columns using `pd.to_numeric(..., errors="coerce")` when present:

- `unemployment_rate`
- `estimated_employed`
- `labour_participation_rate`
- `longitude`
- `latitude`

After conversion, report how many values became null. Do not replace missing numeric values with zero. Zero would represent a real measured value and could corrupt averages and charts.

### 8.5 Missing-value handling

- Remove completely empty rows, recording the count removed.
- For analytical rows, require a valid region and date.
- Keep a row with a valid unemployment rate even if another optional metric is missing; this allows the unemployment-only analysis to use it.
- Use metric-specific non-null subsets for correlations and derived measures.
- Do not fill unemployment rates with a state mean or overall mean.
- Do not drop a whole state just because one month is missing.

### 8.6 Duplicates and series separation

Check exact duplicate rows and logical-key duplicates separately.

For Dataset B's monthly files (`M_Total`, `M_Rural`, `M_Urban`), the logical key is:

```text
region + month
```

When `M_Rural` and `M_Urban` are combined into a dedicated rural/urban analytical frame, the logical key becomes:

```text
region + month + area
```

**Critical separation rule:** In Dataset B monthly files, `region == "India"` is the national aggregate series mixed alongside individual states. Always separate `'India'` rows into a national table and exclude `'India'` from state-level tables so national rows never enter state rankings, correlations, or state sums. Confirm the real grain from the audit and never arbitrarily keep a conflicting duplicate row.

### 8.7 Range and consistency checks

At a minimum:

- `unemployment_rate` must be between 0 and 100 inclusive.
- `labour_participation_rate` must be between 0 and 100 inclusive.
- `estimated_employed` must be non-negative.
- `region` must not be blank.
- `date` must parse successfully for rows used in time-series analysis.
- `area`, when present, should use consistent category labels such as `Rural` and `Urban`.
- Report rather than silently remove unusual but valid values. Investigate extreme values against the raw record and neighbouring months.

### 8.8 Data lineage

Add `source_dataset` and `source_file` columns to prepared data. Preserve a copy of the cleaned data before derived calculations. This makes it possible to trace suspicious records to the exact source file.

### 8.9 Chronological 80/20 train/test split

Implement the split in `data/splitting.py`. Run it on the cleaned and validated canonical dataset after the `month` field exists and before any future model fitting. Do not split raw files independently and do not split before the source compatibility decision.

Required behaviour:

- Default to `train_fraction=0.8` and `date_column="month"`.
- Use sorted unique calendar months, not individual rows, to determine the split boundary.
- Put the earliest 80% of months into training and the latest 20% into testing. Use a deterministic boundary such as `floor(number_of_months * train_fraction)`, constrained so both partitions contain at least one month.
- Keep all records belonging to a month in the same partition, including all regions and Rural/Urban rows.
- Do not shuffle. Do not use a random `train_test_split` call for this time-series partition.
- Preserve all eligible input rows. The train and test DataFrames must be disjoint by month, and their combined rows must account for all eligible rows.
- Return split metadata containing the method, requested fraction, train/test month counts, actual month percentages, train/test row counts, actual row percentages, and the first/last month in each partition.
- Save the cleaned partitions as `data/processed/train.csv` and `data/processed/test.csv`. Save a human-readable report as `outputs/reports/train_test_split_report.md` and a compact summary as `outputs/tables/train_test_split_summary.csv`.
- If the dataset has fewer than two unique months, or contains invalid/missing dates that were not resolved by the cleaning/validation stage, fail with a clear message instead of silently dropping rows.

The split is a holdout preparation feature, not a request to add a prediction model. Keep the full cleaned dataset as the input to the existing EDA workflow. If a future predictive model is added, fit preprocessing and model parameters using training data only, then evaluate once on the untouched test data.

---

## 9. Analytical implementation requirements

### 9.1 State-month series & Rural/Urban cross-validation

Because `M_Total` is already at one observation per `region + month`, separate `'India'` (`68` rows) from state rows (`1,754` rows across `27` states) and retain the validated `M_Total` state rows without double-aggregating them.

Separately, derive labour-force and unemployed estimates on `M_Rural` + `M_Urban` (`1,700` common two-area state-months) using the weighted formula in Section 3.3 to validate `M_Total` independently (audit tolerance `< 0.01 pp`).

The state-month result should contain at least:

```text
region
month
unemployment_rate
estimated_employed
estimated_labour_force
estimated_unemployed
labour_participation_rate
```

### 9.2 National monthly trend (`M_Total` `'India'` series)

Use the published **`M_Total` `'India'` series (`68/68` consecutive months, `2016-01`–`2021-08`)** as the primary national monthly trend and document its CMIE provenance explicitly (includes Chandigarh and smaller UTs not reported individually in state rows).

In addition, compute a labour-force-weighted sum across the `27` state rows (`aggregate_india_monthly`) as a transparency cross-check, reporting state coverage counts (`23–27` states per month) and the small discrepancy vs published `'India'` (`median 0.0245 pp`, `max 0.4272 pp` in `2020-04`). Never use an unweighted arithmetic mean of state rates.

### 9.3 Region-wise average unemployment & coverage-aware sensitivity ranking

Create tables from state-level `M_Total` observations (**excluding `'India'`**), with one row per state:

- Mean monthly unemployment rate.
- Median monthly unemployment rate.
- Minimum and maximum monthly rate.
- Number of valid months (`months_covered` out of `68`).
- Pre-COVID mean (`2016-01`–`2020-02`), COVID-period mean (`2020-03`–`2021-08`), and change in percentage points.

Provide BOTH:
1. **All-states ranking** (`27` states, showing valid-month counts explicitly, e.g. `Tripura 47/68`, `Meghalaya 44/68`, `Sikkim 33/68`).
2. **Coverage-aware sensitivity ranking restricted to states with at least `54` valid months (`>= 54` months)** (`24` states covering >=80% of the timeline) to test whether late-entering states alter the top-10 ordering.

### 9.4 Month-wise trends

Clearly distinguish the three analytical series:
- **National series (`M_Total['India']`):** Unemployment rate, labour-force participation rate, and estimated employed count (`68` months).
- **State-level series (`M_Total`, excluding `'India'`):** Monthly unemployment rates for the three representative states (**Uttar Pradesh**, **Maharashtra**, **West Bengal**, all `68/68` months).
- **Rural vs Urban series (`M_Rural`, `M_Urban`):** National `'India'` Rural vs Urban trends (`68/68` months each), backed by common two-area state-month coverage (`1,700` pairs) with valid-month counts reported.

Do not smooth away the April/May 2020 (Wave 1) or May 2021 (Wave 2) spikes. A moving average can be an optional secondary line, but the raw monthly observation must remain visible.

### 9.5 COVID-period comparison

For each period calculate:

- Mean monthly unemployment rate.
- Median monthly unemployment rate.
- Mean monthly labour-force participation rate.
- Mean estimated employed count (state this is a monthly estimate/count, not a rate).
- Number of months included.

Calculate:

\[
\text{Absolute Change (pp)} = \text{COVID Mean Rate} - \text{Pre-COVID Mean Rate}
\]

\[
\text{Relative Change (\%)} =
\frac{\text{COVID Mean Rate} - \text{Pre-COVID Mean Rate}}
{\text{Pre-COVID Mean Rate}} \times 100
\]

The absolute change is measured in **percentage points (pp)**. Do not call a percentage-point change a percentage increase.

Also calculate state-level changes so that regional differences are visible. Sort by largest increase and include valid-month counts.

### 9.6 Correlation analysis

Build the correlation matrix from the state-month analytical data using pairwise complete numeric observations for:

- `unemployment_rate`
- `estimated_employed`
- `labour_participation_rate`

Use Pearson correlation as the main descriptive measure. Optionally compare with Spearman correlation if outliers and non-linearity are material. Display the number of observations used for each correlation if feasible.

Important interpretation notes:

- Employment is a count; its relationship with rates may reflect population size.
- Pooled correlation can be confounded by differences in state sizes.
- Rural/urban aggregation and source differences can affect results.
- Correlation does not establish causation.

Optional robustness: demean or standardise variables within each state before examining whether within-state monthly movements produce a different correlation pattern. Explain exactly what was transformed.

---

## 10. Visualisation specifications

All charts must be readable, consistent, and saved to `outputs/figures/` in PNG format at high resolution (for example, 150–200 DPI). Avoid unnecessary decorative styling and 3D charts.

Use a common chart theme in `visualization/style.py`. Apply clear titles, axis labels, units, legends, date formatting, and source notes.

### 10.1 Chart 1 — All-India unemployment over time

- Type: line chart.
- Source: published `M_Total` `'India'` national series (`68` consecutive months, `2016-01` to `2021-08`).
- X-axis: month.
- Y-axis: unemployment rate (%).
- Show a vertical marker or shaded background beginning March 2020 (`2020-03-01`).
- Highlight Wave 1 (`April–May 2020`) and Wave 2 (`May 2021`) peaks in the narrative without hiding any observations.
- Add a source/provenance note stating the series comes from CMIE's published `M_Total` `'India'` aggregate.
- Output: `outputs/figures/01_india_unemployment_trend.png`.

### 10.2 Chart 2 — Three-state time-series line chart

- Type: line chart with three distinct lines.
- Source: `M_Total` state-level rows (excluding `'India'`).
- X-axis: month.
- Y-axis: unemployment rate (%).
- States: the three selected using the median estimated-employed selection rule with adequate coverage (`Uttar Pradesh`, `Maharashtra`, `West Bengal`; all `68/68` months).
- Show the COVID/lockdown marker at March 2020.
- Legend must show state names.
- Output: `outputs/figures/02_three_state_trends.png`.

### 10.3 Chart 3 — Top 10 states by average unemployment rate

- Type: horizontal bar chart (preferred for long state names).
- Source: `M_Total` state-level rows (excluding `'India'`).
- Y-axis: state (with valid-month count annotated, e.g., `(47/68 mos)`).
- X-axis: average unemployment rate (%).
- Sort descending.
- Show value labels to a sensible precision.
- State that this is the mean of available monthly estimates and include a companion coverage-aware sensitivity comparison restricted to states with `>= 54` valid months (`outputs/tables/top_10_states_min54m.csv` or alongside in `regional_summary`).
- Output: `outputs/figures/03_top_10_states.png`.

### 10.4 Chart 4 — Correlation heatmap

- Type: Seaborn heatmap.
- Variables: unemployment rate, estimated employed count, labour-force participation rate.
- Annotate correlation coefficients.
- Use a diverging palette centred at zero and a range of -1 to +1.
- Title and note must make it clear that `estimated_employed` is a count, not an employment-rate percentage.
- Output: `outputs/figures/04_metric_correlation_heatmap.png`.

### 10.5 Chart 5 — Pre-COVID vs COVID-period comparison

- Type: grouped bar chart or point plot.
- Compare mean monthly unemployment rates for the two date-defined periods.
- Show exact period dates in the subtitle or x-axis labels.
- Add a compact summary table with absolute change in percentage points.
- Output: `outputs/figures/05_covid_period_comparison.png`.

### 10.6 Chart 6 — Rural vs Urban trend

Create this chart from Dataset B's dedicated `M_Rural` and `M_Urban` monthly files.

- Type: two-line chart.
- Lines: Rural (`M_Rural['India']`) and Urban (`M_Urban['India']`), `68` consecutive months each.
- X-axis: month.
- Y-axis: unemployment rate (%).
- Companion note/table: report common two-area state-month alignment (`1,700` state-months) and independent weighted validation against `M_Total`.
- Output: `outputs/figures/06_rural_urban_trend.png`.

### 10.7 Optional Chart 7 — State-by-month heatmap

A state-by-month heatmap can help identify states with high/low unemployment in particular months. This is distinct from the required metric-correlation heatmap. Use a consistent ordered state list and label the colour bar as unemployment rate (%).

---

## 11. Notebook design and narrative requirements

The notebook is the main presentation artifact. It should read like a compact data investigation, not a collection of disconnected code cells.

### 11.1 Notebook title and introduction

Start with a Markdown title and a short explanation of:

- The problem being investigated.
- Why the COVID-19 period is relevant.
- The datasets selected and why.
- The observation period actually available.
- The limitations of drawing conclusions from a short descriptive time series.

### 11.2 Recommended section sequence

1. **Project Overview** — objective, questions, scope, and expected results.
2. **Dataset Sources and Selection** — Kaggle links, dataset comparison, chosen file, date coverage, and why no blind merge is performed.
3. **Imports and Configuration** — import project modules; keep imports and constants in one place.
4. **Data Loading** — load raw source through the loader module.
5. **Initial Inspection** — `shape`, `head`, `info`, dtypes, null counts, duplicates, and descriptive statistics.
6. **Data Cleaning** — explain each cleaning operation and show before/after row counts.
7. **Data Validation** — show range checks, date range, state coverage, and any warnings.
8. **Feature Engineering and Aggregation** — explain month extraction and weighted state-month calculations.
9. **80/20 Train/Test Split** — show the chronological month boundary, month and row counts, date ranges, and the reason for keeping the latest months as the holdout. Explain that this split is separate from the full-data EDA.
10. **Overall Temporal Trend** — plot and explain the national monthly trend.
11. **State-wise Analysis** — regional averages, top-10 ranking, and three-state comparison.
12. **Rural vs Urban Analysis** — include only if the canonical data supports it.
13. **Correlation Analysis** — heatmap and metric-definition caveat.
14. **Pre-COVID vs COVID/Lockdown Comparison** — period table, change calculations, and interpretation.
15. **Key Findings** — concise, numerical observations generated from the current data.
16. **Limitations and Future Improvements** — short coverage, estimates, source compatibility, no causal identification, and the limited size of the chronological test window.
17. **Conclusion** — answer the original questions without overstating the evidence.

### 11.3 Markdown observation cell after every major chart

Every chart section must follow this pattern:

1. Markdown cell describing the question and metric.
2. Code cell generating the chart.
3. Markdown cell interpreting the actual output.

The observation cell must describe:

- The overall pattern.
- Important peaks, dips, or differences.
- The specific months or states involved.
- The size of a change where it has been calculated.
- A cautious explanation that separates observation from interpretation.

Do not use generic statements such as “the graph shows that unemployment increased.” Explain **when**, **where**, and **by how much**, based on the executed data.

The agent must generate the numerical findings from the analysis results and then write the Markdown interpretation. If the code or dataset changes, rerun the notebook and refresh the narrative. Never invent example values in final findings.

### 11.4 Notebook code quality

- Use descriptive variable names.
- Avoid one-letter variable names other than conventional mathematical symbols.
- Do not repeat large data-cleaning blocks in different sections.
- Keep plotting code in `src/unemployment_eda/visualization/` and call it from notebook cells.
- Keep notebook cells relatively short and focused.
- Do not suppress all warnings globally. Fix meaningful warnings; suppress only known harmless warnings with a comment.
- Do not leave debugging output, abandoned cells, or failed charts in the final notebook.
- Execute all cells from a fresh kernel before declaring completion.

---

## 12. Module-level implementation contract

Implement the following functions. Names can be adjusted slightly if the agent has a strong reason, but responsibilities must remain separated.

### 12.1 `config.py`

Responsibilities:

- Resolve the project root from the package file location, not from a hard-coded drive path.
- Define `RAW_DATA_DIR`, `PROCESSED_DATA_DIR`, `OUTPUT_FIGURES_DIR`, `OUTPUT_TABLES_DIR`, and `OUTPUT_REPORTS_DIR`.
- Define `COVID_START_DATE = "2020-03-01"`, `NATIONAL_REGION_NAME = "India"`, and `MIN_SENSITIVITY_MONTHS = 54`.
- Create output directories through a small `ensure_output_directories()` function.
- Store the canonical column names and explicit file paths for Dataset B monthly files (`M_Total`, `M_Rural`, `M_Urban`) plus Dataset A external reference paths.

### 12.2 `data/loader.py`

Required functions:

```python
from pathlib import Path
import pandas as pd


def load_csv(path: Path, skiprows: int = 0) -> pd.DataFrame:
    """Load a delimited file (supporting 1-line banner skiprows) and raise FileNotFoundError when missing."""


def discover_csv_files(directory: Path, pattern: str = "*.csv") -> list[Path]:
    """Return matching data files under one source directory in deterministic order."""
```

Do not automatically concatenate all discovered files. Loading and combining are separate operations; never mix weekly or daily `.txt` files into the monthly pipeline.

### 12.3 `data/schema.py`

Required constants/functions:

- `COLUMN_ALIASES`
- `REQUIRED_COLUMNS`
- `normalise_column_name(name: str) -> str`
- `rename_to_canonical_schema(df: pd.DataFrame) -> pd.DataFrame`

Raise a readable error if two source columns map to the same canonical name unexpectedly.

### 12.4 `data/cleaning.py`

Required function:

```python
def clean_unemployment_data(
    raw_df: pd.DataFrame,
    source_dataset: str,
    source_file: str,
) -> tuple[pd.DataFrame, dict]:
    """Return a cleaned copy and a report of rows changed/removed."""
```

The report should include initial rows, fully empty rows removed, invalid dates, exact duplicates removed, numeric coercions, and final rows. Do not mutate the original DataFrame.

### 12.5 `data/validation.py`

Required functions:

```python
def validate_schema(df: pd.DataFrame) -> list[str]:
    """Return schema errors; empty list means the required schema passed."""


def build_quality_report(df: pd.DataFrame) -> dict:
    """Return null, range, duplicate, date-coverage, and region-coverage diagnostics."""
```

Do not silently repair invalid values in the validator. Validation should identify problems, not hide them.

### 12.6 `data/harmonization.py`

Required function:

```python
def assess_source_compatibility(
    primary: pd.DataFrame,
    candidate: pd.DataFrame,
) -> dict:
    """Compare schema, grain, time coverage, regions, units, and overlap."""
```

The result should include `compatible`, `reasons`, `overlap_months`, `unique_candidate_months`, and `grain_assessment`. If not compatible, explain why and stop the merge path.

### 12.7 `analysis/aggregation.py`

Required functions:

```python
def add_labour_force_estimates(df: pd.DataFrame) -> pd.DataFrame:
    """Derive labour-force and unemployed estimates where inputs permit."""


def aggregate_state_month(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate area rows to one weighted observation per state and month."""


def aggregate_india_monthly(df: pd.DataFrame) -> pd.DataFrame:
    """Create labour-force-weighted all-India monthly estimates."""
```

The functions must handle missing/invalid denominators safely and must not return `inf` or `-inf` values.

### 12.8 `data/splitting.py`

Required function:

```python
def chronological_train_test_split(
    df: pd.DataFrame,
    date_column: str = "month",
    train_fraction: float = 0.8,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    "Split records chronologically by unique month; never shuffle rows."
```

The function must validate the fraction, date column, and valid date coverage. It must keep all rows from a given month in one partition, preserve every eligible row, and return metadata with the split boundary, month counts/percentages, row counts/percentages, and date ranges. Return copies rather than mutating the input DataFrame. Raise a clear `ValueError` when fewer than two unique months are available or dates are invalid.

### 12.9 `analysis/regional.py`

Required functions:

```python
def regional_summary(
    state_month_df: pd.DataFrame,
    min_months: int = 1,
) -> pd.DataFrame:
    """Return state-wise mean, median, min, max, and valid-month count (excluding 'India')."""


def top_regions(
    summary_df: pd.DataFrame,
    n: int = 10,
    min_months: int = 1,
) -> pd.DataFrame:
    """Return the n states with the highest mean unemployment rate, optionally filtered by min_months."""


def select_representative_regions(
    state_month_df: pd.DataFrame,
    n: int = 3,
    min_months: int = 54,
) -> list[str]:
    """Select states (excluding 'India') by median estimated employment with adequate coverage."""
```

### 12.10 `analysis/temporal.py`

Required functions:

```python
def monthly_national_trend(india_monthly_df: pd.DataFrame) -> pd.DataFrame:
    """Return the all-India monthly trend in chronological order."""


def selected_state_trends(
    state_month_df: pd.DataFrame,
    regions: list[str],
) -> pd.DataFrame:
    """Return long-form monthly observations for the chosen states."""
```

### 12.11 `analysis/covid_comparison.py`

Required functions:

```python
def add_covid_period_label(
    df: pd.DataFrame,
    covid_start: str = "2020-03-01",
) -> pd.DataFrame:
    """Label observations as Pre-COVID or COVID/lockdown."""


def compare_covid_periods(india_monthly_df: pd.DataFrame) -> pd.DataFrame:
    """Return period means, medians, month counts, and percentage-point change."""


def compare_regions_by_period(state_month_df: pd.DataFrame) -> pd.DataFrame:
    """Return state-wise pre-COVID and COVID-period rates and changes."""
```

### 12.12 `analysis/correlation.py`

Required function:

```python
def metric_correlation(state_month_df: pd.DataFrame) -> pd.DataFrame:
    """Return Pearson correlations for the correctly labelled three metrics."""
```

The function must not rename the estimated employed count as an employment rate.

### 12.13 `visualization/charts.py`

Create one function per chart. Each function should:

- Accept a prepared DataFrame, output path, and optional chart parameters.
- Return the Matplotlib `Figure` or `Axes` object when useful for notebook display.
- Save the figure to the requested path.
- Close figures only after the notebook no longer needs them.
- Use clear chart labels and units.
- Avoid data processing beyond selecting columns needed for the plot.

Suggested functions:

- `plot_india_unemployment_trend(...)`
- `plot_three_state_trends(...)`
- `plot_top_10_states(...)`
- `plot_correlation_heatmap(...)`
- `plot_covid_comparison(...)`
- `plot_rural_urban_trend(...)` (optional)
- `plot_state_month_heatmap(...)` (optional)

### 12.14 `reporting/summaries.py`

Required functions:

- Export dataset audit tables.
- Export regional summary and top-10 ranking CSVs.
- Export COVID comparison and region-wise change tables.
- Export correlation matrix.
- Produce a small dictionary or table of actual calculated headline findings for the notebook.

Do not let this module write hard-coded prose conclusions.

---

## 13. Example implementation patterns

These snippets show the expected style. Antigravity should implement complete functions in the correct modules, add type hints and docstrings, and write tests. Do not paste all logic into the notebook.

### 13.1 Weighted rate derivation

```python
import numpy as np
import pandas as pd


def add_labour_force_estimates(df: pd.DataFrame) -> pd.DataFrame:
    """Derive labour force and unemployed estimates from source measures."""
    result = df.copy()

    unemployment_fraction = result["unemployment_rate"] / 100.0
    participation_fraction = result["labour_participation_rate"] / 100.0

    denominator = 1.0 - unemployment_fraction
    valid_employment = result["estimated_employed"].notna() & denominator.gt(0)

    result["estimated_labour_force"] = np.nan
    result.loc[valid_employment, "estimated_labour_force"] = (
        result.loc[valid_employment, "estimated_employed"]
        / denominator.loc[valid_employment]
    )

    result["estimated_unemployed"] = (
        result["estimated_labour_force"] - result["estimated_employed"]
    )

    valid_participation = (
        result["estimated_labour_force"].notna()
        & participation_fraction.gt(0)
    )
    result["implied_working_age_population"] = np.nan
    result.loc[valid_participation, "implied_working_age_population"] = (
        result.loc[valid_participation, "estimated_labour_force"]
        / participation_fraction.loc[valid_participation]
    )

    return result
```

### 13.2 Weighted group aggregation pattern

```python
def weighted_group_summary(
    df: pd.DataFrame,
    group_columns: list[str],
) -> pd.DataFrame:
    """Aggregate row estimates using labour-force denominators."""
    grouped = (
        df.groupby(group_columns, dropna=False)
        .agg(
            estimated_employed=("estimated_employed", "sum"),
            estimated_labour_force=("estimated_labour_force", "sum"),
            estimated_unemployed=("estimated_unemployed", "sum"),
            implied_working_age_population=(
                "implied_working_age_population", "sum"
            ),
        )
        .reset_index()
    )

    grouped["unemployment_rate"] = (
        grouped["estimated_unemployed"]
        / grouped["estimated_labour_force"]
        * 100.0
    )
    grouped["labour_participation_rate"] = (
        grouped["estimated_labour_force"]
        / grouped["implied_working_age_population"]
        * 100.0
    )

    grouped = grouped.replace([np.inf, -np.inf], np.nan)
    return grouped
```

In the actual implementation, use `min_count=1` or explicit valid-row counts where appropriate. Avoid converting a group with all missing values to a misleading zero. Keep valid source row counts alongside aggregated results.

### 13.3 COVID period labels

```python
import pandas as pd


def add_covid_period_label(
    df: pd.DataFrame,
    covid_start: str = "2020-03-01",
) -> pd.DataFrame:
    result = df.copy()
    boundary = pd.Timestamp(covid_start)
    result["covid_period"] = "Pre-COVID"
    result.loc[result["month"] >= boundary, "covid_period"] = "COVID/lockdown"
    return result
```

### 13.4 Correlation input

```python
CORRELATION_COLUMNS = [
    "unemployment_rate",
    "estimated_employed",
    "labour_participation_rate",
]

correlation_matrix = state_month_df[CORRELATION_COLUMNS].corr(method="pearson")
```

The plotting layer should apply display labels such as `Unemployment rate (%)`, `Estimated employed (count)`, and `Labour-force participation rate (%)`.

### 13.5 Chronological 80/20 split pattern

The implementation belongs in `data/splitting.py`. This example shows the required month-based boundary logic; the production function must also validate inputs and return the full metadata described in Section 8.9.

```python
import math
import pandas as pd


def chronological_train_test_split(
    df: pd.DataFrame,
    date_column: str = "month",
    train_fraction: float = 0.8,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    "Split a time-series DataFrame by unique month without shuffling."
    if not 0.0 < train_fraction < 1.0:
        raise ValueError("train_fraction must be between 0 and 1.")
    if date_column not in df.columns:
        raise ValueError(f"Missing date column: {date_column}")

    parsed_dates = pd.to_datetime(df[date_column], errors="coerce")
    if parsed_dates.isna().any():
        raise ValueError(
            "The split requires valid dates for every row. "
            "Resolve invalid dates during cleaning before splitting."
        )

    row_months = parsed_dates.dt.to_period("M")
    unique_months = sorted(row_months.unique())
    if len(unique_months) < 2:
        raise ValueError("At least two unique months are required for a train/test split.")

    split_index = math.floor(len(unique_months) * train_fraction)
    split_index = max(1, min(split_index, len(unique_months) - 1))
    first_test_month = unique_months[split_index]

    train_mask = row_months < first_test_month
    test_mask = row_months >= first_test_month
    train_df = df.loc[train_mask].copy().sort_values(date_column)
    test_df = df.loc[test_mask].copy().sort_values(date_column)

    train_month_count = len(unique_months[:split_index])
    test_month_count = len(unique_months) - train_month_count
    metadata = {
        "method": "chronological_by_unique_month",
        "train_fraction_requested": train_fraction,
        "train_month_count": train_month_count,
        "test_month_count": test_month_count,
        "train_month_fraction": train_month_count / len(unique_months),
        "test_month_fraction": test_month_count / len(unique_months),
        "train_row_count": len(train_df),
        "test_row_count": len(test_df),
        "train_row_fraction": len(train_df) / len(df),
        "test_row_fraction": len(test_df) / len(df),
        "train_start_month": str(unique_months[0]),
        "train_end_month": str(unique_months[split_index - 1]),
        "test_start_month": str(unique_months[split_index]),
        "test_end_month": str(unique_months[-1]),
        "shuffle": False,
    }
    return train_df, test_df, metadata
```

Do not assume the row fractions will be exactly 80/20: months can contain different numbers of state and area records. The split target applies to unique months. The notebook/report must show both month- and row-level proportions. Add explicit checks that no month occurs in both partitions and that no eligible row is lost.

---

## 14. Testing and quality assurance

Use `pytest` for deterministic unit tests. Tests should use small synthetic DataFrames; they must not depend on downloading Kaggle files or internet access.

### 14.1 Required test cases

**Cleaning & separation tests**

- Column headers with spaces and mixed case are normalised.
- Banner-prefixed `.txt` files load cleanly with `skiprows=1`.
- The source date string `31-05-2019` parses as 31 May 2019.
- Numeric strings are converted to numbers.
- Fully empty rows are counted and removed.
- Invalid dates become missing and are reported.
- National `'India'` rows are cleanly separated from state rows and excluded from state rankings/aggregations.
- Original input DataFrame is not mutated.

**Regional ranking & coverage sensitivity tests**

- National `'India'` row is excluded from `regional_summary`, `top_regions`, and `select_representative_regions`.
- `top_regions(..., min_months=54)` filters out states with fewer than `54` valid months cleanly.

**Validation tests**

- Missing required columns produce readable errors.
- Unemployment rates below 0 or above 100 are flagged.
- Participation rates outside 0–100 are flagged.
- Negative employment estimates are flagged.
- Exact duplicates and logical-key duplicates are reported separately.

**Aggregation tests**

- Two area rows aggregate to the mathematically correct labour-force-weighted unemployment rate.
- A simple arithmetic average is not accidentally used where weights are available.
- Missing denominators do not produce infinite values.
- A 100% unemployment edge case is handled safely.
- All-missing groups do not become zero-valued results.

**COVID comparison tests**

- February 2020 is labelled `Pre-COVID`.
- March 2020 is labelled `COVID/lockdown`.
- April 2020 remains in the COVID/lockdown period.
- Percentage-point change is calculated with the correct sign and units.

**Harmonisation tests**

- A compatible state-month file can pass the schema/grain check.
- An incompatible rural/urban versus state-month source is not silently concatenated.
- Overlapping periods are identified.
- Duplicate region-month records are not silently retained.

**Train/test split tests**

- The default split uses approximately 80% of unique months for training and the latest 20% for testing.
- All rows from the same month are assigned to the same partition.
- The training months are strictly earlier than the testing months.
- No month appears in both partitions.
- The union of train and test rows accounts for every eligible input row exactly once.
- Metadata reports correct month counts, row counts, date ranges, and actual proportions.
- Invalid `train_fraction` values and missing date columns raise readable errors.
- Invalid dates and datasets with fewer than two unique months raise clear errors.
- The input DataFrame is not mutated.

### 14.2 Manual QA before delivery

- Restart the notebook kernel and run all cells from the top.
- Check that all charts display correctly and are saved to the expected directory.
- Check that state names are legible and no legend overlaps data.
- Check that every chart has a Markdown observation cell.
- Reconcile the period comparison table with the corresponding chart.
- Reconcile top-10 chart values with the exported regional summary table.
- Inspect extreme unemployment-rate values against source rows.
- Confirm the number of valid months used for every state mean.
- Confirm the 80/20 split is chronological, uses unique months as the split unit, and has no month overlap.
- Confirm train/test rows together account for all eligible cleaned rows and inspect the actual month and row percentages.
- Confirm the main EDA charts and COVID comparison still use the full cleaned dataset, not only the training partition.
- Confirm the final notebook contains no broken local paths.
- Run `pytest -q` from the repository root.

### 14.3 Quality gate

The agent must not declare the project complete if the notebook only executes in the agent's current kernel session. It must execute from a fresh kernel with the project's documented environment and file layout.

---

## 15. Antigravity plugin and workflow strategy

The goal is to use the available tools to improve project quality and reduce wasted model context—not to invoke every plugin on every message. First verify which version and commands are actually installed in the current Antigravity workspace. Plugin commands and integration details can change.

### 15.1 Antigravity built-in capabilities

Use the IDE's built-in capabilities as follows:

- **Workspace/file tools:** inspect the existing project tree before creating files; never overwrite user files without checking them.
- **Terminal:** create the virtual environment, install dependencies, download datasets, run audit scripts, execute tests, and validate notebook outputs.
- **Browser/research:** inspect Kaggle dataset pages, official pandas/Matplotlib/Seaborn documentation, and source/licence details. Prefer primary documentation.
- **Agent Manager / subagents, if available in the installed version:** delegate independent review tasks, but keep one lead agent responsible for architecture and final integration.
- **Git/source control:** work in small, reviewable changes. Check `git status` before and after each phase.

Do not use an agent to invent findings before the CSV has been loaded and inspected.

### 15.2 GSD — planning, phase execution, and verification

Use GSD as the project's execution framework. Its purpose here is to preserve milestones, plans, decisions, and verification results across long sessions.

Suggested milestones:

| Milestone | Scope | Completion condition |
|---|---|---|
| 0 — Dataset audit | Download, inspect, profile, compare Dataset A and Dataset B | Audit report produced; primary source approved; no blind merge |
| 1 — Project scaffold | Environment, package layout, config, README, `.gitignore` | Package imports and environment works |
| 2 — Data pipeline | Loader, schema, cleaning, validation, harmonisation gate, chronological 80/20 split | Unit tests pass on synthetic data; raw data preserved; train/test months do not overlap |
| 3 — Analysis layer | Weighted aggregation, state rankings, time series, COVID comparison, correlations | Analytical tables validated and exported; existing EDA uses the full cleaned dataset |
| 4 — Visualisation and notebook | Required charts, notebook structure, Markdown observations | Notebook runs top-to-bottom and outputs exist |
| 5 — QA and handover | Tests, fresh-kernel run, documentation, repository review | Acceptance checklist passes |

Use the installed GSD command set surfaced by Antigravity. In GSD builds that expose the namespaced workflow, the usual sequence is conceptually:

```text
/gsd:new-project
/gsd:discuss-phase 0
/gsd:plan-phase 0
/gsd:execute-phase 0
/gsd:verify-work 0
```

Then repeat discuss → plan → execute → verify for each milestone. Some GSD versions expose `/gsd` and `/gsd auto` instead of the namespaced commands; use the actual commands shown by the installed plugin. Prefer step-by-step execution with review gates for this data project. Do not use a single full-auto run to download, merge, analyse, write, and declare success without inspection.

GSD should store its own project state and roadmap in the directory structure it manages. Do not manually overwrite GSD-managed files. At the end of each phase, ask it to record:

- What changed.
- Files created or changed.
- Tests and commands executed.
- Results and failures.
- Decisions made and why.
- Remaining work and next phase.

### 15.3 Ponytail — consistent agent behaviour and review

Ponytail is an agent skill/rules distribution, not a data-analysis library. Use the skills that are actually installed and exposed by Antigravity for consistent task framing, review, and context discipline.

Recommended use:

- Keep project-specific, always-on rules in the repository-root `AGENTS.md`.
- Ask the agent to apply its available review/critique skill before accepting the data pipeline, statistical aggregation, and final notebook.
- Use one review pass to check whether code is readable, modular, and understandable to a beginner.
- Use another review pass to challenge statistical assumptions and unsupported conclusions.

Important integration distinction: Ponytail's current portability documentation says Antigravity IDE uses `AGENTS.md` as always-on project rules; its Antigravity CLI adapter can install skills and commands. Do not assume a persistent `/ponytail` mode or lifecycle hook exists in every Antigravity surface. Check the installed plugin's available skills/commands and invoke only those that are listed.

### 15.4 RTK — reduce noisy terminal output

RTK (Rust Token Killer) can rewrite supported command calls and reduce terminal output entering the model context. It is useful for repeated inspection, test, and Git commands. It does not replace a project plan or guarantee that the agent will remember work after a session restart.

For a workspace-scoped Antigravity installation, the current RTK documentation describes:

```powershell
rtk init --agent antigravity
```

Run this from the project root only if RTK is installed and not already configured. Review the changes it makes, then restart/reopen the workspace if required by the installed version. RTK's Antigravity integration may use plugin hooks and an awareness rules file; check that the generated plugin/rule files exist and that the terminal commands are actually being rewritten.

Use RTK for compact commands such as:

```powershell
rtk git status
rtk git diff --stat
rtk pytest -q
```

If detailed output is needed to debug a failure, request the relevant uncompressed output or rerun the specific failing command normally. Do not let a compressed summary hide a real test error.

### 15.5 Context7 — current library documentation

Use Context7 to look up up-to-date official documentation when implementing or debugging APIs for:

- pandas: CSV reading, datetime parsing, grouping, aggregation, missing values.
- Matplotlib: date axes, figure saving, legends, tick formatting.
- Seaborn: heatmap and plotting parameters.
- Jupyter/IPython: kernel and notebook execution behaviour.
- Kaggle CLI: download and authentication syntax, if needed.

Workflow:

1. Resolve the library identifier for the exact library.
2. Query the relevant documentation for the specific API question.
3. Use only the smallest relevant documentation context.
4. Do not query the same docs repeatedly when the API details have already been confirmed.

Context7 is a documentation lookup tool. It is not a runtime dependency for the finished notebook.

### 15.6 Graphify — understand the code structure across sessions

Use Graphify after the package structure and main modules exist. It can create a queryable representation of the relationships between source files, functions, imports, and documentation. This is useful when returning to the project after a token/session reset.

Suggested workflow:

1. Check whether Graphify is already installed and configured for Antigravity.
2. If not, consult the installed plugin instructions; the current Graphify project documents an Antigravity setup path (`graphify antigravity install`). Do not reinstall or overwrite an existing configuration blindly.
3. Build/rebuild the graph after substantial architecture changes.
4. Ask focused questions, for example:
   - “Trace how the raw CSV becomes the state-month analytical DataFrame.”
   - “Which functions create the weighted unemployment rate?”
   - “Which modules generate the top-10 chart and COVID comparison table?”
   - “Are there duplicated cleaning or aggregation implementations?”
5. Use the graph to retrieve a scoped answer rather than asking the agent to re-read the entire project.

Do not feed the raw CSV files into a code graph unless the installed Graphify integration explicitly supports and needs data-file indexing. Keep raw datasets out of the code graph by default; index source code, README, `AGENTS.md`, and concise project documentation.

### 15.7 Parallel agent usage

If Antigravity's Agent Manager supports independent agents, keep the task split small and explicit:

| Agent | Task | Output |
|---|---|---|
| Dataset auditor | Inspect both downloaded dataset folders; report schemas, dates, duplicates, and compatibility | `dataset_audit.md` findings only; must not modify raw data |
| Statistical reviewer | Review weighted aggregation, COVID split, correlation interpretation, and possible pitfalls | Short review with concrete issues |
| QA reviewer | Run tests, inspect notebook order/outputs, verify figures and documentation | QA checklist and failure report |

The lead agent owns implementation and final decisions. Do not let two agents independently edit the same module or notebook. Parallel work is optional; if it increases coordination cost, use one agent.

### 15.8 Token/context efficiency rules

- Ask the agent to read `AGENTS.md`, this project specification, and the GSD state/roadmap first when resuming.
- Do not ask it to re-read every notebook cell or raw CSV when an audit report and Graphify graph answer the question.
- Use RTK/filtered output for routine shell commands; request full logs only for failures.
- Use Context7 only for concrete documentation questions.
- Keep each GSD phase focused on one deliverable group.
- Write decisions and test outcomes back into project files rather than leaving them only in chat.
- Keep `README.md` and `AGENTS.md` concise; this specification is the detailed source of truth.
- Never delete project state or generated audit evidence simply to reduce context size.

---

## 16. Suggested root `AGENTS.md`

Create this file in the project root. Keep it short enough to be read at the start of every session.

```markdown
# Project Rules — Unemployment Analysis in India

## Source of truth
- Read `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` before making project-level changes.
- Use GSD-managed roadmap/state files when GSD is enabled.
- On session resumption, inspect `git status`, `.planning/STATE.md`, `.planning/ROADMAP.md`, `outputs/reports/dataset_audit.md`, and `outputs/reports/dataset_selection_addendum.md` before coding.

## Architecture
- Keep reusable code in `src/unemployment_eda/`.
- Keep notebooks focused on orchestration, outputs, and Markdown explanations.
- Do not duplicate data-cleaning or statistical logic in notebooks.
- Do not use hard-coded machine-specific absolute paths.

## Data integrity
- Never modify files under `data/raw/`.
- Use Dataset B monthly track (`M_Total` canonical, `M_Rural` & `M_Urban` rural/urban & validation); keep Dataset A as external historical-vintage reference only without merging/splicing.
- Separate national `'India'` rows from state rows; exclude `'India'` from every state-level aggregation, ranking, and correlation.
- Never combine datasets until schema, units, observational grain, date coverage, and overlapping values have been checked.
- Never fill missing rates with zero or a convenient mean.
- Preserve source-file lineage in prepared data.
- Keep estimated employment labelled as a count, not an employment rate.

## Statistical integrity
- Keep the national monthly trend based on published `M_Total` `'India'`, while using labour-force-weighted aggregation for Rural+Urban validation and state-sum checks.
- Report valid-month counts for every state and include a sensitivity ranking restricted to states with `>= 54` valid months.
- State the COVID boundary: pre-COVID is before 2020-03-01; COVID/lockdown starts 2020-03-01.
- Use percentage points for absolute rate differences.
- Create the 80/20 partition chronologically by unique month, without shuffling; keep all rows from a month together.
- Never use test-period observations for model fitting, feature selection, preprocessing fit, or hyperparameter tuning in any future predictive extension.
- Keep all cleaned observations for the existing descriptive EDA; the holdout split must not remove data from the required charts or comparisons.
- Do not claim correlation proves causation or that a descriptive comparison proves a causal COVID effect.
- Never invent numeric findings; calculate them from the current data.

## Code quality
- Use type hints, docstrings, clear names, and small functions.
- Add/update pytest tests for data and calculation changes.
- Do not suppress all warnings.
- Save required charts and tables under `outputs/`.
- Execute the complete notebook from a fresh kernel before completion.

## Completion report
- List changed files, commands/tests executed, test results, charts generated, and known limitations.
- Do not report completion while tests or notebook execution are failing.
```

---

## 17. Exact kickoff prompt for Antigravity

After placing this specification in the project root and opening the project folder in Antigravity, use the following as the first project instruction:

```text
Read UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE.md and AGENTS.md completely before editing files.

We are building the Unemployment Analysis in India EDA project. Follow the architecture, dataset-selection rules, statistical definitions, testing requirements, and plugin workflow in the specification.

FIRST TASK — DATASET AUDIT ONLY:
1. Inspect the current workspace and preserve any existing files.
2. Check the installed GSD, Ponytail, RTK, Context7, and Graphify integrations. Use the commands/skills actually exposed by this Antigravity installation; do not invent plugin commands or reinstall tools that are already configured.
3. Download or locate the two user-provided Kaggle datasets in separate folders under data/raw/.
4. Inspect every CSV file without editing it.
5. Produce a file-level audit with row counts, columns, dtypes, missing values, duplicates, date ranges, regions, area categories, units, and licence/source information.
6. Compare observational grain and overlapping periods. Do not concatenate the files.
7. Recommend the canonical primary file and explain whether any supplementary file is genuinely compatible and useful.
8. Create outputs/reports/dataset_audit.md and outputs/tables/dataset_schema_summary.csv.
9. Stop after the audit and present the findings and selection decision. Do not build charts or write fabricated findings yet.

Use GSD's phase workflow if installed. Keep raw data unchanged. Record commands and decisions so the work can be resumed after a session reset.
```

### 17.1 Follow-up prompt after approving the audit

```text
The dataset audit is approved. Execute the next GSD milestone only: project scaffold and data pipeline.

Create the documented src/ package structure, environment requirements, config, loader, schema mapping, cleaning, validation, source-compatibility gate, and chronological 80/20 train/test split module. The split must be by unique month without shuffling, keep every row from a month together, save train/test partitions and split metadata, and reject invalid dates or fewer than two unique months. Add pytest unit tests using synthetic DataFrames, including split-integrity tests. Keep notebooks out of the implementation logic. Do not start final visualisations until the cleaning, splitting, and aggregation tests pass.

Use Context7 only for concrete API documentation questions. Use RTK for routine terminal output if its Antigravity hook is active. Update GSD state and report changed files, tests, and remaining work.
```

### 17.2 Follow-up prompt for analysis and notebook

```text
The data pipeline and unit tests are approved. Implement the analysis and visualisation modules and complete notebooks/02_unemployment_eda.ipynb.

Use the validated canonical dataset. Apply the weighted aggregation and period definitions in the project specification. Create and display the 80/20 chronological split summary (month boundary, date ranges, month counts, and row counts) while keeping the full cleaned dataset for every existing EDA chart and comparison. Do not fit or claim a predictive model. Create all required charts and export the supporting tables. Add a Markdown interpretation immediately after each major chart, using only values calculated from the current DataFrames. Clearly state that estimated_employed is a count, that March 2020 onward is the COVID/lockdown period, and that the analysis is descriptive rather than causal.

Run the notebook from a fresh kernel, run pytest, inspect all saved figures, and update the README and GSD verification records. Do not declare completion if any required step fails.
```

---

## 18. README expectations

The README should be shorter than this specification and suitable for a GitHub visitor. Include:

1. Project title and one-paragraph summary.
2. Objective and questions investigated.
3. Dataset source links and selected file.
4. Important data caveats: limited date coverage, rural/urban granularity, and employment count versus rate.
5. Tech stack.
6. Project structure overview.
7. Setup instructions.
8. Kaggle download instructions without publishing credentials.
9. How to run the audit and notebook.
10. Required visualisations.
11. The chronological 80/20 train/test split method and the actual train/test date ranges and sizes.
12. Key findings generated from the final run.
13. Limitations and attribution/licence information.

Do not write key findings in the README until the notebook has been executed against the selected local data.

---

## 19. Expected final project presentation

The final repository should look like a professional student data-science project:

- One obvious entry-point notebook.
- A separate dataset-audit artifact.
- Reusable, logically separated source modules.
- A reproducible Python environment.
- Raw data kept separate from processed data.
- Meaningful chart filenames and exported summary tables.
- Markdown explanations written in clear, simple language.
- Small tests that protect the cleaning, statistical logic, and chronological split integrity.
- A README that allows another person to reproduce the work.
- No hard-coded personal paths, passwords, Kaggle tokens, or unused dependencies.

### Final completion checklist

- [x] Dataset A and Dataset B were separately audited (`outputs/reports/dataset_audit.md`).
- [x] Dataset B's monthly track (`M_Total`, `M_Rural`, `M_Urban`) was selected via evidence-led addendum (`outputs/reports/dataset_selection_addendum.md`) under Section 19's local-evidence rule.
- [ ] Dataset A and Dataset B were not merged or spliced across incompatible vintages.
- [ ] National `'India'` observations are excluded from every state-level aggregation, ranking, and correlation.
- [ ] The national monthly trend uses published `M_Total['India']` with provenance explained.
- [ ] Coverage-aware state rankings report valid-month counts and include a sensitivity ranking for states with `>= 54` valid months.
- [ ] The selected period and metrics are documented.
- [ ] Estimated employment is labelled as a count.
- [ ] Weighted aggregation logic is tested (including independent `Weighted(M_Rural + M_Urban)` vs `M_Total` validation).
- [ ] The chronological 80/20 train/test split (`54` train `2016-01`–`2020-06` / `14` test `2020-07`–`2021-08`) is created, saved, and tested by unique month with no shuffle or month overlap.
- [ ] Train/test metadata reports the actual month and row proportions and date ranges.
- [ ] Existing EDA outputs continue to use the full cleaned dataset.
- [ ] Region-wise averages are based on state-month data.
- [ ] Month-wise trends are chronological.
- [ ] At least three states appear in the time-series chart.
- [ ] Top 10 states chart is sorted correctly.
- [ ] Correlation heatmap is correctly labelled and caveated.
- [ ] Pre-COVID and COVID/lockdown comparison is calculated using the stated date split.
- [ ] Markdown interpretations are present between charts.
- [ ] All figures and tables are saved under `outputs/`.
- [ ] Notebook executes from a fresh kernel.
- [ ] `pytest -q` passes.
- [ ] README, AGENTS rules, and GSD status are updated.
- [ ] Git status contains no raw data, environment folder, or secret credentials.

---

## 20. Important limitations to discuss in the conclusion

1. **Pandemic-ending time window:** Dataset B's monthly series spans `68` months (`2016-01`–`2021-08`), ending shortly after India's Wave 2 peak (`May 2021`), so it still represents the COVID/pandemic period rather than long-term post-pandemic recovery.
2. **Estimates:** employment and labour-market values are CMIE survey estimates; they should not be described as exact census counts of every employed or unemployed person.
3. **Dataset comparability:** supplementary files and Dataset A come from different CMIE export vintages or granularities (up to `22.37 pp` discrepancy in May 2020). Never concatenate incompatible snapshots.
4. **Metric distinction:** employment count (`estimated_employed`) and employment rate are not interchangeable.
5. **Aggregation & national provenance choices:** `M_Total['India']` reflects CMIE's full national universe (including smaller UTs), whereas summing the `27` published states excludes omitted territories (`median 0.0245 pp`, `max 0.4272 pp` gap). Always state which series is displayed.
6. **State & UT coverage gaps:** `Tripura` (`47/68`), `Meghalaya` (`44/68`), and `Sikkim` (`33/68`) entered CMIE's published state tables in 2017–2018; `Goa` (`67/68`) misses `2016-04`, `Jammu & Kashmir` (`67/68`) misses `2020-04`, and `Chandigarh` appears only in `M_Urban` (`67/68`). Always display valid month counts and report the `>= 54`-month sensitivity ranking.
7. **Causal inference:** a temporal change around lockdown or Wave 2 is not proof of causality. Other economic conditions and changes in labour-force participation may also matter.
8. **Correlation:** pooled state-month correlations are descriptive and can be confounded by differences in state population size (`estimated_employed` scale) and other structural confounders.
9. **Train/test window size:** an 80/20 chronological split on `68` months (`54` train `2016-01`–`2020-06` / `14` test `2020-07`–`2021-08`) yields a leakage-safe holdout covering reopening and Wave 2, but remains a descriptive evaluation partition only; no predictive accuracy is claimed without an explicitly scoped model.

A strong conclusion should say what the observed data supports, what it suggests, and what cannot be determined from this dataset. It should not claim that a short EDA has established the total economic impact of COVID-19 on India.

---

**End of project specification.**
