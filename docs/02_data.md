# Data

## Economic universe

The economic universe is a fixed static snapshot of 63 China A-share stocks
matching this exact taxonomy path:

- `c1_name = 医药生物`
- `c2_name = 化学制药`
- `c3_name = 医药化学制剂`

The broader `company(2).parquet` snapshot was selected after overlap diagnostics
showed broader security coverage; it was not blindly concatenated with the
smaller company file. The exact extraction is documented in
`universe_definition.md`.

## Data providers and raw layout

- Company/taxonomy snapshots: `data/raw/metadata/taxonomy/`.
- Uniform prototype daily-price source: Sina through
  `ak.stock_zh_a_daily`.
- Per-stock prices: `data/raw/prices/sina/{ticker}.parquet`.
- Isolated Eastmoney validation artifact:
  `data/raw/prices/eastmoney_prototype/`; it is excluded from the uniform Sina
  dataset.
- Non-core historical exports and source logs: `data/raw/legacy_exports/`.

Raw files are ignored by Git and must not be silently filled, cleaned, merged,
or overwritten.

## Price convention

The price files use `provider = "sina"` and `adjustment = "qfq"`. This is a
uniform prototype convention, not a claim that the data are point-in-time
adjusted or production quality. No automatic fallback to Eastmoney or another
provider is allowed in the Sina dataset.

## Availability and listing metadata

- Economic-universe members: 63.
- Sina-available: 59.
- Sina-unavailable under the current provider: 4.
- The four unavailable stocks remain members of the economic universe.
- Verified listing dates are preserved in the intermediate universe metadata.
- Current/static metadata must not be treated as historical ST, suspension, or
  point-in-time industry-membership data.

Universe artifacts are stored under `data/intermediate/universe/`.

## Walk-forward eligibility

Eligibility is evaluated separately by formation window. The baseline requires:

1. Sina availability;
2. verified listing date no later than formation start;
3. observable coverage across the requested formation span; and
4. at least 95% formation-window coverage against one common A-share calendar.

Liquidity is reported through amount diagnostics but has no threshold yet.
Missing prices are not forward-filled, and ineligibility does not remove a stock
from the 63-stock economic universe.

## Approved A-share trading calendar

Expected market days must use
`data/processed/panels/a_share_trading_calendar.parquet`; they must not be
derived from any downloaded stock's observed dates.

The primary source is AKShare's `ak.tool_trade_date_hist_sina()` interface,
backed by the Sina Finance stock trading-calendar endpoint. Exchange-day
equality is validated independently with the date histories returned by:

- `ak.stock_zh_index_daily(symbol="sh000001")` for the SSE Composite; and
- `ak.stock_zh_index_daily(symbol="sz399001")` for the SZSE Component.

From 2015-01-01 through the common latest realized market date, 2026-08-20,
the SSE and SZSE comparison sets contain the same 2,827 trading dates, with no
exchange-only discrepancies; the primary calendar matches them exactly. One
common regular-equity A-share calendar is therefore approved for SH and SZ
stocks over this period.

The saved artifact contains one row for every calendar date, with
`is_trading_day` identifying common sessions. Although the primary source
currently includes scheduled future dates through 2026-12-31, the artifact is
capped at the latest realized date present in both exchange proxies. It must be
refreshed before later market dates are analyzed. Exchange rules and annual
closure notices remain the authoritative institutional references; the AKShare
release does not expose separate official historical SSE and SZSE calendar
tables. Full provenance and annual validation are documented in
`outputs/diagnostics/trading_calendar_report.md`.

## Clean master price panel

The shared observed-price dataset is
`data/processed/panels/pharma_prices_clean.parquet`. It is built reproducibly
from the 59 validated per-stock Sina files and enriched with verified name,
exchange, and listing-date metadata. The panel uses long format: each row is
one observed `(date, ticker)` record, sorted by ticker and date, with a unique
composite key.

The panel retains Sina's observed OHLC, volume, amount, outstanding-share, and
turnover fields together with explicit `provider = "sina"` and
`adjustment = "qfq"` provenance. It is not filtered by walk-forward
eligibility. The four Sina-unavailable stocks remain in the 63-stock economic
universe metadata but have no rows in the price panel.

The construction policy is observation-preserving:

- no forward filling;
- no synthetic rows for market sessions on which a stock has no observation;
- no interpolation, winsorization, or automatic removal of extreme values;
- no removal solely because a stock is ineligible in a particular window.

Window-specific eligibility remains a separate relation in
`data/intermediate/universe/eligibility_by_window.parquet` and must be joined
or applied by later research code for each formation window. Consequently,
the economic universe, price-data universe, and window-specific eligible
universe are distinct objects.

## Daily feature panel

`data/processed/panels/pharma_daily_features.parquet` preserves the clean
panel columns and adds two daily features:

```text
log_price_t = ln(close_t)
log_return_t = log_price_t - log_price_(t-1)
```

The difference is calculated independently within each ticker after sorting
by date. It never crosses ticker boundaries. The first available observation
for every ticker has `log_return = NaN`; missing returns are not filled. No
standardization, demeaning, neutralization, or other return transformation is
performed at this stage.

## Data limitations

- The industry universe is a static snapshot and is subject to survivorship and
  look-ahead concerns.
- Historical ST/*ST and suspension histories are not reliably available from
  the verified metadata interfaces.
- Provider coverage gaps are recorded but not automatically classified as
  suspension, delisting, or endpoint error.
- `qfq` adjusted prices are not asserted to be point-in-time adjusted.
- Provider licensing, redistribution rights, and legacy-export provenance need
  manual confirmation.
- 2026 YTD is incomplete and not directly comparable to full calendar-year OOS
  windows.

Supporting records are in `data_inventory.md` and the generated diagnostics in
`outputs/diagnostics/`.
