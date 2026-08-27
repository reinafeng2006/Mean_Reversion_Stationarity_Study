# 2026-08-27 — Stage VIII-A development replication

- **Milestone:** Stage VIII-A frozen-M0 cross-industry replication.
- **Authority:** GREEN execution under the researcher-authorized pre-outcome
  protocol; held-out access remained prohibited.
- **Inputs:** the frozen 18-industry development assignment, verified technical
  metadata, independent A-share calendar, and sequential Sina/qfq histories.
- **Acquisition:** 396 of 396 Sina-available development securities completed;
  no held-out security and no fallback provider was requested.
- **Panel validation:** 1,014,887 observed rows across 396 tickers; no duplicate
  keys, missing/non-positive/inconsistent OHLC, pre-listing observations, or
  trading-calendar violations within calendar coverage. The preserved 1,584
  observations after 2026-08-20 were explicitly classified as post-calendar-
  coverage observations rather than calendar violations.
- **Execution:** 18 industries, 9,416 Stage-I candidates, and 1,708 selected
  pair-windows. Pair IDs and formation alpha/beta reconcile exactly through
  Stages II–IV.
- **Outcome:** under the frozen development-only rules, EQ3, EQ4, and EQ5 are
  `REPLICATED`; the overall classification is `BROADLY REPLICATED`.
- **Protection audit:** zero held-out industries were inspected. Results are
  development evidence and not final external validation.
- **Validation:** the standard Python 3.11.9 runtime and project `.venv` were
  restored without changing dependency metadata. The full suite passed 117
  tests; Ruff lint and format checks passed. A deterministic reconciliation
  reproduced all 134 Stage VIII-A artifact SHA-256 hashes exactly.
- **Next gate:** local milestone freezing or authorization of the next research
  stage is YELLOW. Held-out validation remains separately unauthorized.
