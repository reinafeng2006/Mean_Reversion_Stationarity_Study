# Parquet Data Inventory

## Scope and safeguards

Inventory generated on 2026-08-20 Asia/Shanghai, before the architecture reorganization. The inventoried files are now preserved under `data/raw/metadata/taxonomy/` and `data/raw/legacy_exports/`. Raw files were read only; no raw data was cleaned, merged, transformed, or overwritten.

## File summary

| File | Size (bytes) | Rows | Columns | Date-like columns | Ticker/security-like columns |
|---|---|---|---|---|---|
| company(1)(1).parquet | 33371 | 1172 | 6 | None detected | codenum |
| company(2).parquet | 60124 | 2483 | 6 | None detected | codenum |
| finance_deriv(1)(1).parquet | 2450019 | 48486 | 7 | fd | codenum |
| finance_deriv(2).parquet | 5397256 | 105922 | 7 | fd | codenum |
| finance_raw(1)(1).parquet | 4001440 | 49885 | 11 | fd, ad | codenum |
| finance_raw(2).parquet | 8880212 | 111065 | 11 | fd, ad | codenum |
| index_csi1000_synth(1).parquet | 74641 | 2918 | 4 | td | None detected |

## `company(1)(1).parquet`

- Size: 33,371 bytes
- Shape: 1,172 rows × 6 columns
- Column names: `codenum`, `name`, `Prov`, `c1_name`, `c2_name`, `c3_name`
- Date-like columns: None detected
- Ticker/security-like columns: `codenum`

### Columns and quality

| Column | dtype | Missing | Missing % | Unique | Date range | Unique securities | Single-column duplicates |
|---|---|---|---|---|---|---|---|
| codenum | str | 0 | 0.0000% | 1172 | — | 1172 | 0 |
| name | str | 0 | 0.0000% | 1172 | — | — | 0 |
| Prov | str | 0 | 0.0000% | 32 | — | — | 1140 |
| c1_name | str | 0 | 0.0000% | 31 | — | — | 1141 |
| c2_name | str | 0 | 0.0000% | 130 | — | — | 1042 |
| c3_name | str | 0 | 0.0000% | 287 | — | — | 885 |

### First 5 rows

| codenum | name | Prov | c1_name | c2_name | c3_name |
|---|---|---|---|---|---|
| 000006.SZ | 深振业A | 广东 | 房地产 | 房地产开发 | 住宅开发 |
| 000008.SZ | 神州高铁 | 北京 | 机械设备 | 轨交设备 | 轨交设备 |
| 000009.SZ | 中国宝安 | 广东 | 电力设备 | 电池 | 电池化学品 |
| 000012.SZ | 南玻A | 广东 | 建筑材料 | 玻璃制造 | 玻璃制造 |
| 000021.SZ | 深科技 | 广东 | 电子 | 消费电子 | 消费电子零部件及组装 |

### Candidate keys and duplicate checks

Candidate primary keys with zero missing and zero duplicate rows: `codenum`.

| Plausible key | Rows with missing key | Duplicate rows beyond first |
|---|---|---|
| codenum | 0 | 0 |

## `company(2).parquet`

- Size: 60,124 bytes
- Shape: 2,483 rows × 6 columns
- Column names: `codenum`, `name`, `Prov`, `c1_name`, `c2_name`, `c3_name`
- Date-like columns: None detected
- Ticker/security-like columns: `codenum`

### Columns and quality

| Column | dtype | Missing | Missing % | Unique | Date range | Unique securities | Single-column duplicates |
|---|---|---|---|---|---|---|---|
| codenum | str | 0 | 0.0000% | 2483 | — | 2483 | 0 |
| name | str | 0 | 0.0000% | 2483 | — | — | 0 |
| Prov | str | 0 | 0.0000% | 31 | — | — | 2452 |
| c1_name | str | 0 | 0.0000% | 30 | — | — | 2453 |
| c2_name | str | 0 | 0.0000% | 133 | — | — | 2350 |
| c3_name | str | 0 | 0.0000% | 319 | — | — | 2164 |

### First 5 rows

| codenum | name | Prov | c1_name | c2_name | c3_name |
|---|---|---|---|---|---|
| 000005.SZ | 世纪星源 | 广东 | 公用事业 | 环境治理 | 综合环境治理 |
| 000006.SZ | 深振业A | 广东 | 房地产 | 房地产开发 | 住宅开发 |
| 000007.SZ | 全新好 | 广东 | 商贸零售 | 一般零售 | 商业物业经营 |
| 000008.SZ | 神州高铁 | 北京 | 机械设备 | 轨交设备 | 轨交设备 |
| 000010.SZ | 美丽生态 | 广东 | 建筑装饰 | 园林工程 | 园林工程 |

### Candidate keys and duplicate checks

Candidate primary keys with zero missing and zero duplicate rows: `codenum`.

| Plausible key | Rows with missing key | Duplicate rows beyond first |
|---|---|---|
| codenum | 0 | 0 |

## `finance_deriv(1)(1).parquet`

- Size: 2,450,019 bytes
- Shape: 48,486 rows × 7 columns
- Column names: `fd`, `codenum`, `EPS`, `BVPS`, `ROE_Q`, `grossmargin`, `netprofitrate`
- Date-like columns: `fd`
- Ticker/security-like columns: `codenum`

### Columns and quality

| Column | dtype | Missing | Missing % | Unique | Date range | Unique securities | Single-column duplicates |
|---|---|---|---|---|---|---|---|
| fd | int64 | 0 | 0.0000% | 44 | 2015-03-31 to 2025-12-31 | — | 48442 |
| codenum | str | 0 | 0.0000% | 1202 | — | 1202 | 47284 |
| EPS | float64 | 810 | 1.6706% | 47676 | — | — | 809 |
| BVPS | float64 | 801 | 1.6520% | 47685 | — | — | 800 |
| ROE_Q | float64 | 60 | 0.1237% | 48426 | — | — | 59 |
| grossmargin | float64 | 326 | 0.6724% | 46793 | — | — | 1692 |
| netprofitrate | float64 | 115 | 0.2372% | 48370 | — | — | 115 |

### First 5 rows

| fd | codenum | EPS | BVPS | ROE_Q | grossmargin | netprofitrate |
|---|---|---|---|---|---|---|
| 20150331 | 000006.SZ | 0.1493502655 | 3.2122996697 | 0.0475690028 | 0.3325819052 | 0.1515348246 |
| 20150331 | 000008.SZ | 0.0702777062 | 3.4554916664 | 0.019503701 | 0.4550880298 | 0.2438697768 |
| 20150331 | 000009.SZ | 0.0349094744 | 2.3408214076 | 0.0189211581 | 0.3417775041 | 0.1170028651 |
| 20150331 | 000012.SZ | 0.0396085991 | 4.0911924624 | 0.0102059231 | 0.2079827311 | 0.0583490841 |
| 20150331 | 000021.SZ | 0.0344559757 | 3.5263846507 | 0.0098704263 | 0.0408386283 | 0.0127927067 |

### Candidate keys and duplicate checks

Candidate primary keys with zero missing and zero duplicate rows: `codenum` + `fd`; `fd` + `codenum`.

| Plausible key | Rows with missing key | Duplicate rows beyond first |
|---|---|---|
| fd | 0 | 48442 |
| codenum | 0 | 47284 |
| codenum + fd | 0 | 0 |
| fd + codenum | 0 | 0 |

## `finance_deriv(2).parquet`

- Size: 5,397,256 bytes
- Shape: 105,922 rows × 7 columns
- Column names: `fd`, `codenum`, `EPS`, `BVPS`, `ROE_Q`, `grossmargin`, `netprofitrate`
- Date-like columns: `fd`
- Ticker/security-like columns: `codenum`

### Columns and quality

| Column | dtype | Missing | Missing % | Unique | Date range | Unique securities | Single-column duplicates |
|---|---|---|---|---|---|---|---|
| fd | int64 | 0 | 0.0000% | 48 | 2014-03-31 to 2025-12-31 | — | 105874 |
| codenum | str | 0 | 0.0000% | 2546 | — | 2546 | 103376 |
| EPS | float64 | 2066 | 1.9505% | 103855 | — | — | 2066 |
| BVPS | float64 | 2055 | 1.9401% | 103863 | — | — | 2058 |
| ROE_Q | float64 | 92 | 0.0869% | 105822 | — | — | 99 |
| grossmargin | float64 | 226 | 0.2134% | 105108 | — | — | 813 |
| netprofitrate | float64 | 149 | 0.1407% | 105770 | — | — | 151 |

### First 5 rows

| fd | codenum | EPS | BVPS | ROE_Q | grossmargin | netprofitrate |
|---|---|---|---|---|---|---|
| 20140331 | 000005.SZ | -0.0094956858 | 0.6732354294 | -0.0141045545 | 0.1803102212 | -0.7127376338 |
| 20140331 | 000006.SZ | 0.0227564511 | 3.0279348909 | 0.0072220574 | 0.3530649701 | 0.1148503251 |
| 20140331 | 000007.SZ | -0.0205699167 | 1.4817456978 | -0.018563994 | 0.7875983228 | -0.2222366601 |
| 20140331 | 000008.SZ | 0.0158169876 | 1.8721432293 | 0.0084485991 | 0.4335299839 | 0.0676531164 |
| 20140331 | 000010.SZ | -0.0097746599 | 1.045504523 | -0.0101185161 | 0.17805707 | -0.1593744081 |

### Candidate keys and duplicate checks

Candidate primary keys with zero missing and zero duplicate rows: `codenum` + `fd`; `fd` + `codenum`.

| Plausible key | Rows with missing key | Duplicate rows beyond first |
|---|---|---|
| fd | 0 | 105874 |
| codenum | 0 | 103376 |
| codenum + fd | 0 | 0 |
| fd + codenum | 0 | 0 |

## `finance_raw(1)(1).parquet`

- Size: 4,001,440 bytes
- Shape: 49,885 rows × 11 columns
- Column names: `fd`, `ad`, `codenum`, `net_profit`, `profit_to_parent_company`, `total_operating_revenue`, `operating_cost`, `total_assets`, `total_liabilities`, `total_shareholders_equity`, `net_operating_cashflow`
- Date-like columns: `fd`, `ad`
- Ticker/security-like columns: `codenum`

### Columns and quality

| Column | dtype | Missing | Missing % | Unique | Date range | Unique securities | Single-column duplicates |
|---|---|---|---|---|---|---|---|
| fd | int64 | 0 | 0.0000% | 44 | 2015-03-31 to 2025-12-31 | — | 49841 |
| ad | int64 | 0 | 0.0000% | 1592 | 2015-04-07 to 2026-04-30 | — | 48293 |
| codenum | str | 0 | 0.0000% | 1202 | — | 1202 | 48683 |
| net_profit | float64 | 2 | 0.0040% | 49882 | — | — | 2 |
| profit_to_parent_company | float64 | 0 | 0.0000% | 49885 | — | — | 0 |
| total_operating_revenue | float64 | 1774 | 3.5562% | 48104 | — | — | 1780 |
| operating_cost | float64 | 1882 | 3.7727% | 47988 | — | — | 1896 |
| total_assets | float64 | 34 | 0.0682% | 49851 | — | — | 33 |
| total_liabilities | float64 | 43 | 0.0862% | 49842 | — | — | 42 |
| total_shareholders_equity | float64 | 76 | 0.1524% | 49809 | — | — | 75 |
| net_operating_cashflow | float64 | 34 | 0.0682% | 49848 | — | — | 36 |

### First 5 rows

| fd | ad | codenum | net_profit | profit_to_parent_company | total_operating_revenue | operating_cost | total_assets | total_liabilities | total_shareholders_equity | net_operating_cashflow |
|---|---|---|---|---|---|---|---|---|---|---|
| 20150331 | 20150424 | 000006.SZ | 210517130.38 | 201622858.44 | 1389232679.27 | 927199028.01 | 12169108201.38 | 7743597511.25 | 4425510690.13 | -739415098.21 |
| 20150331 | 20150429 | 000008.SZ | 56289927.34 | 56443118.09 | 230819612.34 | 125776369.71 | 3417706569.6 | 531591401.13 | 2886115168.47 | -20136975.08 |
| 20150331 | 20150429 | 000009.SZ | 105690559.42 | 55579723.26 | 906697053.59 | 594582908.31 | 15028314294.66 | 9442474430.95 | 5585839863.71 | -109472530.59 |
| 20150331 | 20150430 | 000012.SZ | 89811307.0 | 82201310.0 | 1539206800.0 | 1219078366.0 | 15361037178.0 | 6561117193.0 | 8799919985.0 | 37738405.0 |
| 20150331 | 20150428 | 000021.SZ | 52142978.36 | 50693698.8 | 4075992637.72 | 3909534689.28 | 14161645108.75 | 8878896747.92 | 5282748360.83 | -279573691.53 |

### Candidate keys and duplicate checks

Candidate primary keys with zero missing and zero duplicate rows: `codenum` + `fd`; `fd` + `codenum`.

| Plausible key | Rows with missing key | Duplicate rows beyond first |
|---|---|---|
| fd | 0 | 49841 |
| ad | 0 | 48293 |
| codenum | 0 | 48683 |
| codenum + fd | 0 | 0 |
| codenum + ad | 0 | 5119 |
| fd + ad | 0 | 47606 |
| fd + codenum | 0 | 0 |
| ad + codenum | 0 | 5119 |

## `finance_raw(2).parquet`

- Size: 8,880,212 bytes
- Shape: 111,065 rows × 11 columns
- Column names: `fd`, `ad`, `codenum`, `net_profit`, `profit_to_parent_company`, `total_operating_revenue`, `operating_cost`, `total_assets`, `total_liabilities`, `total_shareholders_equity`, `net_operating_cashflow`
- Date-like columns: `fd`, `ad`
- Ticker/security-like columns: `codenum`

### Columns and quality

| Column | dtype | Missing | Missing % | Unique | Date range | Unique securities | Single-column duplicates |
|---|---|---|---|---|---|---|---|
| fd | int64 | 0 | 0.0000% | 48 | 2014-03-31 to 2025-12-31 | — | 111017 |
| ad | float64 | 1 | 0.0009% | 2223 | 2014-04-09 to 2026-04-30 | — | 108841 |
| codenum | str | 0 | 0.0000% | 2546 | — | 2546 | 108519 |
| net_profit | float64 | 26 | 0.0234% | 111038 | — | — | 26 |
| profit_to_parent_company | float64 | 1 | 0.0009% | 111062 | — | — | 2 |
| total_operating_revenue | float64 | 727 | 0.6546% | 110302 | — | — | 762 |
| operating_cost | float64 | 856 | 0.7707% | 110163 | — | — | 901 |
| total_assets | float64 | 39 | 0.0351% | 111026 | — | — | 38 |
| total_liabilities | float64 | 67 | 0.0603% | 110997 | — | — | 67 |
| total_shareholders_equity | float64 | 224 | 0.2017% | 110841 | — | — | 223 |
| net_operating_cashflow | float64 | 39 | 0.0351% | 111016 | — | — | 48 |

### First 5 rows

| fd | ad | codenum | net_profit | profit_to_parent_company | total_operating_revenue | operating_cost | total_assets | total_liabilities | total_shareholders_equity | net_operating_cashflow |
|---|---|---|---|---|---|---|---|---|---|---|
| 20140331 | 20140426.0 | 000005.SZ | -8682228.39 | -8682228.39 | 12181520.91 | 9985068.18 | 1193893687.75 | 578331644.66 | 615562043.09 | 1469963.36 |
| 20140331 | 20140423.0 | 000006.SZ | 30196417.5 | 30721208.97 | 262919739.06 | 170091989.26 | 10128976089.49 | 5947838271.99 | 4181137817.5 | -91132535.48 |
| 20140331 | 20140426.0 | 000007.SZ | -6437984.0 | -4750930.8 | 28969045.87 | 6153073.93 | 693862589.3 | 347063081.44 | 346799507.86 | -81354975.94 |
| 20140331 | 20140424.0 | 000008.SZ | 4802069.06 | 4802069.06 | 70980751.77 | 40208467.6 | 627329265.34 | 58942836.64 | 568386428.7 | 8919278.37 |
| 20140331 | 20140429.0 | 000010.SZ | -6277346.75 | -5748184.27 | 39387420.0 | 32374211.4 | 789092851.02 | 168710704.42 | 620382146.6 | -27991482.78 |

### Candidate keys and duplicate checks

Candidate primary keys with zero missing and zero duplicate rows: `codenum` + `fd`; `fd` + `codenum`.

| Plausible key | Rows with missing key | Duplicate rows beyond first |
|---|---|---|
| fd | 0 | 111017 |
| ad | 1 | 108841 |
| codenum | 0 | 108519 |
| codenum + fd | 0 | 0 |
| codenum + ad | 1 | 12494 |
| fd + ad | 1 | 107187 |
| fd + codenum | 0 | 0 |
| ad + codenum | 1 | 12494 |

## `index_csi1000_synth(1).parquet`

- Size: 74,641 bytes
- Shape: 2,918 rows × 4 columns
- Column names: `td`, `ret`, `n`, `close`
- Date-like columns: `td`
- Ticker/security-like columns: None detected

### Columns and quality

| Column | dtype | Missing | Missing % | Unique | Date range | Unique securities | Single-column duplicates |
|---|---|---|---|---|---|---|---|
| td | int64 | 0 | 0.0000% | 2918 | 2014-01-03 to 2025-12-31 | — | 0 |
| ret | float64 | 0 | 0.0000% | 2918 | — | — | 0 |
| n | int64 | 0 | 0.0000% | 28 | — | — | 2890 |
| close | float64 | 0 | 0.0000% | 2918 | — | — | 0 |

### First 5 rows

| td | ret | n | close |
|---|---|---|---|
| 20140103 | -0.0026883292921422567 | 922 | 997.3116707078577 |
| 20140106 | -0.02780480697072031 | 922 | 969.5816122141791 |
| 20140107 | 0.009799893845230731 | 922 | 979.0834090881659 |
| 20140108 | 0.007917784232468795 | 922 | 986.8355802669158 |
| 20140109 | -0.01579461971249069 | 922 | 971.2488875578448 |

### Candidate keys and duplicate checks

Candidate primary keys with zero missing and zero duplicate rows: `td`.

| Plausible key | Rows with missing key | Duplicate rows beyond first |
|---|---|---|
| td | 0 | 0 |

## Cross-file group comparisons

### `company*`

- Files: `company(1)(1).parquet`, `company(2).parquet`
- Schemas identical: **Yes**
- Column names/order identical: **Yes**
- Schemas type-compatible for concatenation: **Yes**
- Schema differences: None
- Likely row-wise partitions: **No / not established**
- Cross-file identical full-row groups: 689
- Tested cross-file keys: None available
- Cross-file duplicate key checks: Not tested
- Safe row-wise concatenation appears possible: **No / requires review**

Date overlap evidence:

No common date-like column was detected.

Ticker/security overlap evidence:

| Column | File pair | Shared values | Left unique | Right unique |
|---|---|---|---|---|
| codenum | company(1)(1).parquet ↔ company(2).parquet | 689 | 1172 | 2483 |

### `finance_raw*`

- Files: `finance_raw(1)(1).parquet`, `finance_raw(2).parquet`
- Schemas identical: **No**
- Column names/order identical: **Yes**
- Schemas type-compatible for concatenation: **Yes**
- Schema differences: [{"column": "ad", "dtypes": {"finance_raw(1)(1).parquet": "int64", "finance_raw(2).parquet": "float64"}}]
- Likely row-wise partitions: **No / not established**
- Cross-file identical full-row groups: 29688
- Tested cross-file keys: codenum + ad; codenum + fd
- Cross-file duplicate key checks: [{"columns": ["codenum", "ad"], "cross_file_duplicate_groups": 26648}, {"columns": ["codenum", "fd"], "cross_file_duplicate_groups": 29688}]
- Safe row-wise concatenation appears possible: **No / requires review**

Date overlap evidence:

| Column | File pair | Ranges overlap | Shared observed dates |
|---|---|---|---|
| ad | finance_raw(1)(1).parquet ↔ finance_raw(2).parquet | True | 1500 |
| fd | finance_raw(1)(1).parquet ↔ finance_raw(2).parquet | True | 44 |

Ticker/security overlap evidence:

| Column | File pair | Shared values | Left unique | Right unique |
|---|---|---|---|---|
| codenum | finance_raw(1)(1).parquet ↔ finance_raw(2).parquet | 703 | 1202 | 2546 |

### `finance_deriv*`

- Files: `finance_deriv(1)(1).parquet`, `finance_deriv(2).parquet`
- Schemas identical: **Yes**
- Column names/order identical: **Yes**
- Schemas type-compatible for concatenation: **Yes**
- Schema differences: None
- Likely row-wise partitions: **No / not established**
- Cross-file identical full-row groups: 29123
- Tested cross-file keys: codenum + fd
- Cross-file duplicate key checks: [{"columns": ["codenum", "fd"], "cross_file_duplicate_groups": 29123}]
- Safe row-wise concatenation appears possible: **No / requires review**

Date overlap evidence:

| Column | File pair | Ranges overlap | Shared observed dates |
|---|---|---|---|
| fd | finance_deriv(1)(1).parquet ↔ finance_deriv(2).parquet | True | 44 |

Ticker/security overlap evidence:

| Column | File pair | Shared values | Left unique | Right unique |
|---|---|---|---|---|
| codenum | finance_deriv(1)(1).parquet ↔ finance_deriv(2).parquet | 703 | 1202 | 2546 |

## Assumptions

- Date-like columns are identified by a datetime dtype or date/time-like column name plus at least 90% successful parsing among non-missing values.
- Ticker/security-like columns are identified only from explicit identifier-like names (for example ticker, symbol, security, stock, or code); no financial meaning is inferred from ambiguous names.
- Duplicate counts are rows beyond the first occurrence for the stated key; cross-file duplicate groups require the same key or full row to appear in more than one source file.
- Candidate primary keys are heuristic: identifier/date candidates with no missing values and no duplicates, including tested ticker-date composites.
- Safe concatenation means structural compatibility and no detected cross-file duplicates on the tested evidence; it does not establish business-semantic compatibility.

## Manual verification required

- Confirm the provider documentation, dataset names, retrieval dates, licenses, and redistribution restrictions; these are not encoded reliably in the Parquet files.
- Confirm the business meaning and units of ambiguous columns against source documentation.
- Confirm that filename pairs are intended partitions rather than revisions, snapshots, or independently generated extracts.
- Confirm the authoritative observation key and whether later records supersede earlier records.
- Confirm timezone, trading calendar, price-adjustment convention, corporate-action handling, and survivorship-bias treatment.
- Review the source log files separately for extraction warnings and provenance; this inventory analyzes only Parquet files.
