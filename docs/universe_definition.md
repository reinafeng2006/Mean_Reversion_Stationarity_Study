# Prototype Universe Definition

## Research designation

The researcher designated the following exact taxonomy path as the prototype main research universe:

- `c1_name = 医药生物`
- `c2_name = 化学制药`
- `c3_name = 医药化学制剂`

This narrow C3 path was selected to create a focused, comparatively homogeneous pharmaceutical-industry prototype universe before any price-based analysis. The selection is taxonomy-led and researcher-specified; it was not optimized using returns, correlations, stationarity tests, liquidity, or backtests.

## Exact inclusion rule

Starting from `data/raw/metadata/taxonomy/company(2).parquet`, include every row satisfying all three exact string equalities above. No additional exclusions, deduplication removals, listing-age screens, ST filters, exchange filters, liquidity filters, or price-data requirements are applied.

## Raw universe size and metadata

- Rows: 63
- Unique stocks: 63
- Duplicate `codenum` rows: 0
- Exchange suffix counts: {"SZ": 43, "SH": 20}
- Source columns: `codenum`, `name`, `Prov`, `c1_name`, `c2_name`, `c3_name`
- Listing date available: No
- Dedicated listing/status/exchange fields available: No
- `exchange` in the processed CSV is derived mechanically from the `.SH`/`.SZ` suffix in `codenum`.
- Company names containing an `ST` or `*ST` marker in this snapshot: 0

The company name can expose an ST marker when one is embedded in the snapshot name, but there is no authoritative status field or status history. Therefore ST/*ST status cannot be reliably established from this dataset alone, and no stocks are removed on this basis.

## Compact preview

| codenum | name | Prov | c1_name | c2_name | c3_name | exchange | source_file |
|---|---|---|---|---|---|---|---|
| 000153.SZ | 丰原药业 | 安徽 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 000566.SZ | 海南海药 | 海南 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 000597.SZ | 东北制药 | 辽宁 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 000766.SZ | 通化金马 | 吉林 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 000788.SZ | 北大医药 | 重庆 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 000813.SZ | 德展健康 | 新疆 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 000915.SZ | 华特达因 | 山东 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 000931.SZ | 中关村 | 北京 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 002004.SZ | 华邦健康 | 重庆 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |
| 002019.SZ | 亿帆医药 | 浙江 | 医药生物 | 化学制药 | 医药化学制剂 | SZ | data/raw/metadata/taxonomy/company(2).parquet |

## Current limitations

- **Static snapshot:** The file does not identify its taxonomy effective date or taxonomy provider/version.
- **Not point-in-time membership:** Current labels cannot establish each stock's historical industry membership on prior research dates.
- **Survivorship bias:** The snapshot may omit firms that delisted, changed names/codes, or left the category, and may include firms that entered only later.
- **Listing history unavailable:** No listing date is present, so listing-age or contemporaneous eligibility cannot yet be assessed.
- **Status history unavailable:** ST/*ST and other trading-status histories cannot be reconstructed from the company-name field.
- **No market-data eligibility checks:** Price coverage, suspensions, liquidity, and tradability have not been evaluated.

This universe is therefore suitable only as a static-snapshot prototype pending point-in-time membership, listing, status, and market-data validation.
