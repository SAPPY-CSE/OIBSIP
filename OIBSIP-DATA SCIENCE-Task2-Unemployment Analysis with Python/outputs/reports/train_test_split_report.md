# Chronological 80/20 Train/Test Split Report

- **Method:** `chronological_by_unique_month` (`shuffle=False`)
- **Requested train fraction:** `0.8`
- **Month overlap between train & test:** `0`
- **EDA usage policy:** The full 68-month cleaned dataset remains intact for all descriptive EDA charts, regional comparisons, correlations, and COVID-period summaries. This holdout split prepares leakage-safe partitions without adding or claiming a predictive model.

## State-Month Partition (`M_Total`, Excluding `'India'`)

| Partition | Months | Month % | Rows | Row % | Start Month | End Month |
|---|---:|---:|---:|---:|---|---|
| Train | 54 | 79.41% | 1376 | 78.45% | `2016-01` | `2020-06` |
| Test | 14 | 20.59% | 378 | 21.55% | `2020-07` | `2021-08` |

## National `'India'` Partition (`M_Total`, Separated From States)

| Partition | Months | Month % | Rows | Row % | Start Month | End Month |
|---|---:|---:|---:|---:|---|---|
| Train | 54 | 79.41% | 54 | 79.41% | `2016-01` | `2020-06` |
| Test | 14 | 20.59% | 14 | 20.59% | `2020-07` | `2021-08` |
