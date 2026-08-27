# Cross-Industry Technical Metadata Acquisition Report

## Coverage

- Static taxonomy securities: 2,483.
- Verified listing dates: 2,483 / 2,483.
- Verified termination dates among taxonomy securities: 84.
- Sina assessment required: 1,993; not required because the C3 path is
  already structurally below six stocks: 490.
- Sina assessed: 1,993 / 1,993.
- Sina qfq available: 1,919.
- Sina unavailable after retries: 74.
- Earliest verified Sina date: 1990-12-19.
- Latest verified Sina date: 2026-08-25.

Only dates and date counts were retained from `ak.stock_zh_a_daily`; OHLC and
other returned values were discarded without analysis. Requests were sequential,
checkpointed, retried with backoff, and never fell back to another provider.

## Listing and termination limitations

Current SSE/SZSE rosters and exchange delisting lists supplied 2,482 listing
dates. The sole gap, `300114.SZ`, was verified as 2010-08-27 from the official
SZSE 2010 events record. Termination coverage is limited to what the current
exchange interfaces expose. In particular, AKShare labels the SSE termination
list's date field as `暂停上市日期`; it is retained as exchange-supplied termination
metadata but should not be interpreted as a complete historical status panel.

The Sina failures are provider-technical outcomes only. They do not remove a
security from its economic taxonomy universe and are not research outcomes.
