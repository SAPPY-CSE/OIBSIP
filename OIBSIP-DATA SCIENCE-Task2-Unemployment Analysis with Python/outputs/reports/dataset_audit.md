# Dataset Audit Report — Unemployment Analysis in India

**Audit Timestamp (UTC):** `2026-11-27T18:42:37Z`
**Raw Data Policy:** All files under `data/raw/` were inspected read-only and never modified.

## 1. Source Metadata & Licence Summary

| Dataset | Kaggle Ref | Creator | Version | Last Updated | Total Archive Payload | Kaggle API Licence | Upstream Source |
|---|---|---|---|---|---:|---|---|
| Dataset A — Unemployment in India | `gokulrajkmv/unemployment-in-india` | Gokul Raj Kuppan | v5 | `2020-11-05T12:41:41.57Z` | 65,317 B | `Other (specified in description)` | https://unemploymentinindia.cmie.com/ |
| Dataset B — Impact of COVID19 on unemployment rate in India | `ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india` | Yash Patel | v1 | `2021-09-17T03:07:23.853Z` | 500,855 B | `Database: Open Database, Contents: Database Contents` | https://unemploymentinindia.cmie.com/ |

> **Kaggle Description Warning (Dataset A):** The Kaggle listing text states `Estimated Employed = percentage of people employed`, which is factually incorrect. Inspection confirms `Estimated Employed` is an absolute headcount (49,420 to 45,777,509).

## 2. File-Level Inventory Summary

| Source | File | Size (B) | Raw Rows | Non-Empty | Empty | Exact Dups (Non-Empty) | Logical Dups | Cols | Date Range | Unique Months | Regions | Frequency | Recommendation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---|
| `dataset_a` | `Unemployment in India.csv` | 47,043 | 768 | 740 | 28 | 0 | 0 | 7 | 2019-05-31 to 2020-06-30 | 14 | 28 | `Monthly:740` | Primary canonical candidate |
| `dataset_a` | `Unemployment_Rate_upto_11_2020.csv` | 18,274 | 267 | 267 | 0 | 0 | 0 | 9 | 2020-01-31 to 2020-10-31 | 10 | 27 | `M:267` | Supplementary candidate (separate track only; do not concatenate) |
| `dataset_b` | `Unemployment_Rate_M_Rural.txt` | 91,928 | 1775 | 1775 | 0 | 0 | 0 | 6 | 2016-01-31 to 2021-08-31 | 68 | 28 | `M:1775` | Rejected for merging (reference only) |
| `dataset_b` | `Unemployment_Rate_M_Urban.txt` | 96,791 | 1882 | 1882 | 0 | 0 | 0 | 6 | 2016-01-31 to 2021-08-31 | 68 | 29 | `M:1882` | Rejected for merging (reference only) |
| `dataset_b` | `Unemployment_Rate_M_Total.txt` | 94,466 | 1822 | 1822 | 0 | 0 | 0 | 6 | 2016-01-31 to 2021-08-31 | 68 | 28 | `M:1822` | Rejected for merging (internal formula check only) |
| `dataset_b` | `Unemployment_Rate_W_Rural.txt` | 14,772 | 298 | 298 | 0 | 0 | 0 | 6 | 2016-01-03 to 2021-09-12 | 69 | 1 | `W:298` | Rejected (incompatible grain/frequency) |
| `dataset_b` | `Unemployment_Rate_W_Urban.txt` | 14,799 | 298 | 298 | 0 | 0 | 0 | 6 | 2016-01-03 to 2021-09-12 | 69 | 1 | `W:298` | Rejected (incompatible grain/frequency) |
| `dataset_b` | `Unemployment_Rate_W_Total.txt` | 14,774 | 298 | 298 | 0 | 0 | 0 | 6 | 2016-01-03 to 2021-09-12 | 69 | 1 | `W:298` | Rejected (incompatible grain/frequency) |
| `dataset_b` | `Unemployment_Rate_-_Trailing_30_days_D_Rural.txt` | 57,676 | 2053 | 2053 | 0 | 0 | 0 | 4 | 2016-01-29 to 2021-09-14 | 69 | 1 | `D:2053` | Rejected (incompatible grain/schema) |
| `dataset_b` | `Unemployment_Rate_-_Trailing_30_days_D_Urban.txt` | 57,961 | 2053 | 2053 | 0 | 0 | 0 | 4 | 2016-01-29 to 2021-09-14 | 69 | 1 | `D:2053` | Rejected (incompatible grain/schema) |
| `dataset_b` | `Unemployment_Rate_-_Trailing_30_days_D_Total.txt` | 57,688 | 2053 | 2053 | 0 | 0 | 0 | 4 | 2016-01-29 to 2021-09-14 | 69 | 1 | `D:2053` | Rejected (incompatible grain/schema) |

## 3. Detailed Per-File Profiles

### `data/raw/dataset_a/Unemployment in India.csv`

- **File size / SHA-256 prefix:** 47,043 bytes (`e7a4cc847297`)
- **Banner header skipped (`skiprows`):** None (`skiprows=0`)
- **Shape:** 768 rows × 7 columns (28 fully empty rows; 740 non-empty rows)
- **Duplicates:** 27 exact duplicates across all rows (0 among non-empty rows); logical key `region + month + area` duplicates = `0`
- **Dates:** 740 valid, 0 invalid | `2019-05-31` to `2020-06-30` (14 unique months)
- **Area values:** `{'Urban': 381, 'Rural': 359}`
- **Region / State coverage (28):** Andhra Pradesh, Assam, Bihar, Chandigarh, Chhattisgarh, Delhi, Goa, Gujarat, Haryana, Himachal Pradesh, Jammu & Kashmir, Jharkhand, Karnataka, Kerala, Madhya Pradesh, Maharashtra, Meghalaya, Odisha, Puducherry, Punjab, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh, Uttarakhand, West Bengal
- **Conclusion:** **Primary canonical candidate** — Provides state-month-area (Rural/Urban) granularity across 28 Indian states/UTs (May 2019-Jun 2020) with all three required CMIE metrics.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 740 | 28 | 3.65% | — | — | — | — | — |
| ` Date` | `date` | `str` | 740 | 28 | 3.65% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 740 | 28 | 3.65% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 740 | 28 | 3.65% | 0.0000 | 76.7400 | 11.7879 | 8.3500 | 10.7213 |
| ` Estimated Employed` | `estimated_employed` | `float64` | 740 | 28 | 3.65% | 49,420.0000 | 45,777,509.0000 | 7,204,460.0257 | 4,744,178.5000 | 8,087,988.4295 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 740 | 28 | 3.65% | 13.3300 | 72.5700 | 42.6301 | 41.1600 | 8.1111 |
| `Area` | `area` | `str` | 740 | 28 | 3.65% | — | — | — | — | — |

### `data/raw/dataset_a/Unemployment_Rate_upto_11_2020.csv`

- **File size / SHA-256 prefix:** 18,274 bytes (`51bdb8f26de8`)
- **Banner header skipped (`skiprows`):** None (`skiprows=0`)
- **Shape:** 267 rows × 9 columns (0 fully empty rows; 267 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + month` duplicates = `0`
- **Dates:** 267 valid, 0 invalid | `2020-01-31` to `2020-10-31` (10 unique months)
- **Area values:** `Not present`
- **Region / State coverage (27):** Andhra Pradesh, Assam, Bihar, Chhattisgarh, Delhi, Goa, Gujarat, Haryana, Himachal Pradesh, Jammu & Kashmir, Jharkhand, Karnataka, Kerala, Madhya Pradesh, Maharashtra, Meghalaya, Odisha, Puducherry, Punjab, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh, Uttarakhand, West Bengal
- **Conclusion:** **Supplementary candidate (separate track only; do not concatenate)** — State-month Total grain only (Jan-Oct 2020, ends Oct despite filename), excludes Chandigarh, has swapped lat/long headers and duplicate 'Region' column, and differs from A1 weighted rates by up to 20.08 pp in May 2020.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 267 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 267 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 267 | 0 | 0.00% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 267 | 0 | 0.00% | 0.5000 | 75.8500 | 12.2369 | 9.6500 | 10.8033 |
| ` Estimated Employed` | `estimated_employed` | `int64` | 267 | 0 | 0.00% | 117,542.0000 | 59,433,759.0000 | 13,962,105.7228 | 9,732,417.0000 | 13,366,318.3597 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 267 | 0 | 0.00% | 16.7700 | 69.6900 | 41.6816 | 40.3900 | 7.8454 |
| `Region.1` | `region_group` | `str` | 267 | 0 | 0.00% | — | — | — | — | — |
| `longitude` | `longitude` | `float64` | 267 | 0 | 0.00% | 10.8505 | 33.7782 | 22.8260 | 23.6102 | 6.2707 |
| `latitude` | `latitude` | `float64` | 267 | 0 | 0.00% | 71.1924 | 92.9376 | 80.5324 | 79.0193 | 5.8317 |

### `data/raw/dataset_b/Unemployment_Rate_M_Rural.txt`

- **File size / SHA-256 prefix:** 91,928 bytes (`4d6de781427b`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate : Rural`
- **Shape:** 1775 rows × 6 columns (0 fully empty rows; 1775 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + month` duplicates = `0`
- **Dates:** 1775 valid, 0 invalid | `2016-01-31` to `2021-08-31` (68 unique months)
- **Area values:** `Not present`
- **Region / State coverage (28):** Andhra Pradesh, Assam, Bihar, Chhattisgarh, Delhi, Goa, Gujarat, Haryana, Himachal Pradesh, India, Jammu & Kashmir, Jharkhand, Karnataka, Kerala, Madhya Pradesh, Maharashtra, Meghalaya, Odisha, Puducherry, Punjab, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh, Uttarakhand, West Bengal
- **Conclusion:** **Rejected for merging (reference only)** — Comma-separated .txt with title banner; mixes national 'India' row with 27 states (excludes Chandigarh); later CMIE revision vintage differs from A1 by up to 22.37 pp in overlapping May 2020 Rural observations.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 1775 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 1775 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 1775 | 0 | 0.00% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 1775 | 0 | 0.00% | 0.0000 | 74.5100 | 7.7198 | 5.7300 | 7.1264 |
| ` Estimated Employed` | `estimated_employed` | `float64` | 1775 | 0 | 0.00% | 49,420.0000 | 288,344,900.0000 | 20,763,105.9746 | 9,483,848.0000 | 51,342,108.9443 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 1775 | 0 | 0.00% | 13.3300 | 79.1300 | 45.1094 | 43.6700 | 7.8978 |

### `data/raw/dataset_b/Unemployment_Rate_M_Urban.txt`

- **File size / SHA-256 prefix:** 96,791 bytes (`9737ec27248a`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate : Urban`
- **Shape:** 1882 rows × 6 columns (0 fully empty rows; 1882 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + month` duplicates = `0`
- **Dates:** 1882 valid, 0 invalid | `2016-01-31` to `2021-08-31` (68 unique months)
- **Area values:** `Not present`
- **Region / State coverage (29):** Andhra Pradesh, Assam, Bihar, Chandigarh, Chhattisgarh, Delhi, Goa, Gujarat, Haryana, Himachal Pradesh, India, Jammu & Kashmir, Jharkhand, Karnataka, Kerala, Madhya Pradesh, Maharashtra, Meghalaya, Odisha, Puducherry, Punjab, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh, Uttarakhand, West Bengal
- **Conclusion:** **Rejected for merging (reference only)** — Comma-separated .txt with title banner; mixes national 'India' row with 28 states/UTs; later CMIE revision vintage differs from A1 by up to 19.60 pp in overlapping May 2020 Urban observations.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 1882 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 1882 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 1882 | 0 | 0.00% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 1882 | 0 | 0.00% | 0.0000 | 76.7400 | 9.6903 | 7.3950 | 7.9286 |
| ` Estimated Employed` | `estimated_employed` | `float64` | 1882 | 0 | 0.00% | 64,538.0000 | 131,823,413.0000 | 9,026,198.0489 | 3,270,313.5000 | 23,048,872.9247 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 1882 | 0 | 0.00% | 20.5100 | 73.0500 | 41.4573 | 41.1500 | 5.7456 |

### `data/raw/dataset_b/Unemployment_Rate_M_Total.txt`

- **File size / SHA-256 prefix:** 94,466 bytes (`dddec13210a1`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate : Total`
- **Shape:** 1822 rows × 6 columns (0 fully empty rows; 1822 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + month` duplicates = `0`
- **Dates:** 1822 valid, 0 invalid | `2016-01-31` to `2021-08-31` (68 unique months)
- **Area values:** `Not present`
- **Region / State coverage (28):** Andhra Pradesh, Assam, Bihar, Chhattisgarh, Delhi, Goa, Gujarat, Haryana, Himachal Pradesh, India, Jammu & Kashmir, Jharkhand, Karnataka, Kerala, Madhya Pradesh, Maharashtra, Meghalaya, Odisha, Puducherry, Punjab, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh, Uttarakhand, West Bengal
- **Conclusion:** **Rejected for merging (internal formula check only)** — Comma-separated .txt with title banner; Total state+India grain lacking Chandigarh; differs from A2 in Sept-Oct 2020 revisions. Used only to empirically confirm weighted(Rural+Urban) matches CMIE Total within 0.009 pp.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 1822 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 1822 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 1822 | 0 | 0.00% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 1822 | 0 | 0.00% | 0.0000 | 75.8500 | 8.3196 | 6.3650 | 7.1748 |
| ` Estimated Employed` | `estimated_employed` | `float64` | 1822 | 0 | 0.00% | 117,542.0000 | 418,463,537.0000 | 29,592,983.8568 | 10,899,773.5000 | 74,000,276.4857 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 1822 | 0 | 0.00% | 16.7700 | 72.3600 | 43.7640 | 42.8350 | 6.5619 |

### `data/raw/dataset_b/Unemployment_Rate_W_Rural.txt`

- **File size / SHA-256 prefix:** 14,772 bytes (`b837aa73e841`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate : Rural`
- **Shape:** 298 rows × 6 columns (0 fully empty rows; 298 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + date` duplicates = `0`
- **Dates:** 298 valid, 0 invalid | `2016-01-03` to `2021-09-12` (69 unique months)
- **Area values:** `Not present`
- **Region / State coverage (1):** India
- **Conclusion:** **Rejected (incompatible grain/frequency)** — Weekly national ('India' only) Rural series; no state breakdown.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 298 | 0 | 0.00% | 2.5100 | 26.6900 | 7.0394 | 6.5650 | 3.6185 |
| ` Estimated Employed` | `estimated_employed` | `float64` | 298 | 0 | 0.00% | 185,213,224.0000 | 307,672,739.0000 | 273,520,395.3188 | 275,847,698.5000 | 15,932,029.8348 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 298 | 0 | 0.00% | 34.0900 | 51.9600 | 44.2678 | 44.1700 | 2.5260 |

### `data/raw/dataset_b/Unemployment_Rate_W_Urban.txt`

- **File size / SHA-256 prefix:** 14,799 bytes (`cf11b87708af`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate : Urban`
- **Shape:** 298 rows × 6 columns (0 fully empty rows; 298 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + date` duplicates = `0`
- **Dates:** 298 valid, 0 invalid | `2016-01-03` to `2021-09-12` (69 unique months)
- **Area values:** `Not present`
- **Region / State coverage (1):** India
- **Conclusion:** **Rejected (incompatible grain/frequency)** — Weekly national ('India' only) Urban series; no state breakdown.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 298 | 0 | 0.00% | 3.3300 | 30.9300 | 8.6968 | 8.0300 | 4.0237 |
| ` Estimated Employed` | `estimated_employed` | `float64` | 298 | 0 | 0.00% | 76,476,809.0000 | 139,815,507.0000 | 125,306,345.9362 | 127,438,062.0000 | 8,369,110.7867 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 298 | 0 | 0.00% | 31.7200 | 46.7800 | 40.7897 | 40.9700 | 2.8544 |

### `data/raw/dataset_b/Unemployment_Rate_W_Total.txt`

- **File size / SHA-256 prefix:** 14,774 bytes (`0ba6abd1fb17`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate : Total`
- **Shape:** 298 rows × 6 columns (0 fully empty rows; 298 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + date` duplicates = `0`
- **Dates:** 298 valid, 0 invalid | `2016-01-03` to `2021-09-12` (69 unique months)
- **Area values:** `Not present`
- **Region / State coverage (1):** India
- **Conclusion:** **Rejected (incompatible grain/frequency)** — Weekly national ('India' only) Total series; no state breakdown.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 298 | 0 | 0.00% | — | — | — | — | — |
| ` Estimated Unemployment Rate (%)` | `unemployment_rate` | `float64` | 298 | 0 | 0.00% | 2.8800 | 27.1100 | 7.5665 | 7.0950 | 3.6436 |
| ` Estimated Employed` | `estimated_employed` | `float64` | 298 | 0 | 0.00% | 270,729,608.0000 | 437,108,777.0000 | 398,826,741.2752 | 402,827,858.5000 | 23,336,395.8572 |
| ` Estimated Labour Participation Rate (%)` | `labour_participation_rate` | `float64` | 298 | 0 | 0.00% | 35.3700 | 49.8100 | 43.0982 | 43.1200 | 2.5588 |

### `data/raw/dataset_b/Unemployment_Rate_-_Trailing_30_days_D_Rural.txt`

- **File size / SHA-256 prefix:** 57,676 bytes (`7db51d38ea9c`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate_-_Trailing_30_days : Rural`
- **Shape:** 2053 rows × 4 columns (0 fully empty rows; 2053 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + date` duplicates = `0`
- **Dates:** 2053 valid, 0 invalid | `2016-01-29` to `2021-09-14` (69 unique months)
- **Area values:** `Not present`
- **Region / State coverage (1):** India
- **Conclusion:** **Rejected (incompatible grain/schema)** — Daily 30-day trailing national Rural rate ('Value' only); no states or counts.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Value` | `value` | `float64` | 2053 | 0 | 0.00% | 2.7300 | 24.6700 | 6.8913 | 6.5900 | 3.1944 |

### `data/raw/dataset_b/Unemployment_Rate_-_Trailing_30_days_D_Urban.txt`

- **File size / SHA-256 prefix:** 57,961 bytes (`10f6eb475443`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate_-_Trailing_30_days : Urban`
- **Shape:** 2053 rows × 4 columns (0 fully empty rows; 2053 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + date` duplicates = `0`
- **Dates:** 2053 valid, 0 invalid | `2016-01-29` to `2021-09-14` (69 unique months)
- **Area values:** `Not present`
- **Region / State coverage (1):** India
- **Conclusion:** **Rejected (incompatible grain/schema)** — Daily 30-day trailing national Urban rate ('Value' only); no states or counts.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Value` | `value` | `float64` | 2053 | 0 | 0.00% | 3.7300 | 26.4900 | 8.5995 | 8.1000 | 3.5463 |

### `data/raw/dataset_b/Unemployment_Rate_-_Trailing_30_days_D_Total.txt`

- **File size / SHA-256 prefix:** 57,688 bytes (`30036a5abba2`)
- **Banner header skipped (`skiprows`):** `Unemployment_Rate_-_Trailing_30_days : Total`
- **Shape:** 2053 rows × 4 columns (0 fully empty rows; 2053 non-empty rows)
- **Duplicates:** 0 exact duplicates across all rows (0 among non-empty rows); logical key `region + date` duplicates = `0`
- **Dates:** 2053 valid, 0 invalid | `2016-01-29` to `2021-09-14` (69 unique months)
- **Area values:** `Not present`
- **Region / State coverage (1):** India
- **Conclusion:** **Rejected (incompatible grain/schema)** — Daily 30-day trailing national Total rate ('Value' only); no states or counts.

| Raw Column | Normalised Name | Dtype | Non-Null | Null | Null % | Min | Max | Mean | Median | Std |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Region` | `region` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Date` | `date` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Frequency` | `frequency` | `str` | 2053 | 0 | 0.00% | — | — | — | — | — |
| ` Value` | `value` | `float64` | 2053 | 0 | 0.00% | 3.0600 | 24.9700 | 7.4352 | 7.1100 | 3.2687 |

## 4. Cross-Dataset Overlap & Compatibility Analysis

### 4.1 Dataset A Primary (`Unemployment in India.csv`) vs Dataset B Monthly Rural+Urban
- **Matched `(region, month, area)` rows:** 740 (all 740 non-empty rows of A1 exist in Dataset B's Rural/Urban monthly files).
- **Rows in Dataset B during May 2019–Jun 2020 absent from A1:** 31 (`{'India': 28, 'Jammu & Kashmir': 2, 'Chandigarh': 1}`, primarily because Dataset B embeds national `'India'` aggregate rows inside state files).
- **Overlapping value discrepancies:** 89 rows differ in unemployment rate (max diff **22.37 pp**); 313 rows differ in estimated employed (max diff **3,139,893**); 89 rows differ in participation rate (max diff **7.95 pp**).
- **Cause:** CMIE retrospective revisions between the mid-2020 snapshot (Dataset A primary) and September 2021 snapshot (Dataset B), concentrated in Sept 2019 and May–June 2020.

| Region | Month | Area | A1 Rate (%) | B Rate (%) | Abs Diff (pp) |
|---|---|---|---:|---:|---:|
| Telangana | 2020-05 | Rural | 34.01 | 11.64 | 22.37 |
| Madhya Pradesh | 2020-05 | Urban | 40.49 | 20.89 | 19.60 |
| Jammu & Kashmir | 2020-05 | Rural | 2.22 | 20.87 | 18.65 |
| Kerala | 2020-06 | Rural | 27.66 | 10.31 | 17.35 |
| Telangana | 2020-05 | Urban | 36.57 | 21.40 | 15.17 |

### 4.2 Dataset A Primary Weighted vs Dataset A Supplementary (`Unemployment_Rate_upto_11_2020.csv`)
- **Overlapping months:** 2020-01, 2020-02, 2020-03, 2020-04, 2020-05, 2020-06 (158 state-month pairs).
- **Discrepancies:** 32 pairs differ by >0.5 pp (median diff 0.0045 pp; max diff **20.08 pp**).
- **Coordinate header bug in A2:** a2 'longitude' range [10.85, 33.78] is Indian latitude; 'latitude' range [71.19, 92.94] is Indian longitude.
- **Duplicate header bug in A2:** Raw header contains `Region` twice (`Region` = state, `Region.1` = macro-region).
- **A2 vs Dataset B `M_Total.txt`:** Across 267 pairs (Jan–Oct 2020), Jan–Aug 2020 match identically (`0.00 pp`), while 19 pairs in 2020-09, 2020-10 differ by up to 1.04 pp due to later revisions.

### 4.3 Empirical Verification of Labour-Force Weighting Formula
- Tested `Weighted(M_Rural + M_Urban)` against reported `M_Total` across **1700** two-area state-months in Dataset B.
- **Maximum discrepancy:** `0.009141 pp` (median `0.002653 pp`), confirming the specification's labour-force-weighted formula matches CMIE's published Total aggregation within two-decimal rounding.

## 5. Data Quality Concerns in Selected Canonical Source (`Unemployment in India.csv`)

- **28 fully empty rows:** 14 empty separator rows between Rural and Urban blocks (0-based indices 359–372) plus 14 trailing empty rows (754–767); removing them leaves exactly **740 valid rows** with 0 remaining nulls and 0 exact/logical duplicates.
- **Whitespace artifacts:** Leading/trailing spaces exist in column names, in all 740 `Date` strings, and in 359 `Frequency` strings (`' Monthly'` vs `'Monthly'`).
- **Incomplete state/area coverage:** 20 of 28 states/UTs have full 14-month Rural+Urban coverage (28 rows). Four have fewer than 14 unique months (`Chandigarh`: 12 Urban-only; `Sikkim`: 5 Rural + 12 Urban across 12 months; `Jammu & Kashmir`: 11 Rural + 10 Urban across 12 months; `Goa`: 12 Rural + 12 Urban across 13 months), and four others (`Assam`, `Meghalaya`, `Puducherry`, `Uttarakhand`) have 14 months with 1–2 missing Rural or Urban cells.
- **Extreme values:** 11 rows report `0.00%` unemployment (small states/UTs) and 9 rows report `>= 50.00%` (all occurring during the April–May 2020 lockdown shock, peaking at 76.74% in Puducherry Urban in April 2020). Valid observations—must be retained and contextualized, not dropped.

## 6. Audit Acceptance Gate Decision

1. **Does Dataset B or A2 add unique months or dimensions?** Dataset B monthly files span Jan 2016–Aug 2021 (68 months) and A2 spans Jan–Oct 2020 (10 months, Total only).
2. **Are observations at the same state-month-area grain?** No — A2 and B_Total omit `Area`, B's daily/weekly files are national-only, and B's monthly files mix `'India'` rows with states inside separate Rural/Urban/Total `.txt` files.
3. **Are rate definitions and units comparable?** Monthly CMIE files share metric definitions (except Daily `Value`), while `Estimated Employed` is a headcount across all monthly files.
4. **Are overlapping values consistent enough to justify a harmonised merge?** **No.** Vintage differences create discrepancies up to **22.37 pp** (`A1` vs `B`) and **20.08 pp** (`A1 weighted` vs `A2`) during May–June 2020. Concatenating or splicing snapshots would introduce artificial structural breaks.
5. **Does the licence allow intended use with attribution?** Yes — both sources originate from CMIE (`https://unemploymentinindia.cmie.com/`) and are publicly hosted on Kaggle with attribution.

**FINAL SELECTION:** Use **`data/raw/dataset_a/Unemployment in India.csv`** exclusively as the canonical primary source for the EDA pipeline and chronological 80/20 split. Reject merging Dataset B and keep `Unemployment_Rate_upto_11_2020.csv` out of the canonical dataset (compatible only as a separately documented external reference if needed).
