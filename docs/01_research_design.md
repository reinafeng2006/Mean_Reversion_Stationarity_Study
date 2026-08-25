# Research design

## Motivation

Pairs that appear mean-reverting in one sample may lose that relationship out
of sample. This project studies the temporal stability of stock-pair spread
mean reversion, with an emphasis on transparent walk-forward evaluation rather
than a single full-sample result.

## Research question

How stable are mean-reverting relationships between economically related China
A-share stocks when formation and evaluation are separated through annual
walk-forward windows?

## Hypotheses

These are research hypotheses, not findings:

1. Some within-industry pairs will exhibit formation-period residual-spread
   stationarity under the baseline procedure.
2. Formation-period evidence will not persist uniformly across later trading
   windows.
3. Pair-level stability will vary across time and may be sensitive to coverage,
   selection, spread, signal, and transaction-cost assumptions.

## Scope

The prototype main sample is the static 63-stock chemical pharmaceutical
preparations taxonomy universe in China A-shares. Sina data are available for
59 stocks under the current provider decision. The project uses daily data and
keeps 2026 YTD separate from complete annual out-of-sample windows.

The static universe is not a point-in-time industry-membership reconstruction.
Results must therefore be interpreted subject to survivorship and taxonomy
snapshot limitations.

## Core research pipeline

1. Define the economic universe from the selected taxonomy path. **Complete.**
2. Verify listing metadata and provider availability. **Complete.**
3. Acquire and validate per-stock raw prices. **Complete for 59 Sina-available stocks.**
4. Evaluate walk-forward formation eligibility without deleting economic-universe members. **Complete.**
5. Build a final clean price panel under approved alignment rules. **Not started.**
6. Screen candidate pairs using formation-period return correlation. **Not started.**
7. Estimate formation-period log-price OLS spreads and apply the ADF screen. **Not started.**
8. Evaluate rolling-Z-score trading rules and stability out of sample. **Not started.**
9. Run transaction-cost and parameter robustness analyses. **Not started.**
10. Evaluate separately specified adaptive extensions only after the core baseline. **Not started.**

See `research_decisions.md` for decision status and `03_methodology.md` for the
prospective baseline procedure.
