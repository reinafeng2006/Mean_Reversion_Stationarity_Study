# Paper: BRUNETTI2023

## Admission audit

- Complete full text reviewed: Yes — all 30 PDF pages, including footnotes,
  tables, robustness sections, declarations, and references.
- Evidence-note schema: v2.
- Identity: Marianna Brunetti and Roberta De Luca (2023), “Pre-selection in
  cointegration-based pairs trading,” *Statistical Methods & Applications*
  32, 1611–1640, DOI `10.1007/s10260-023-00702-4`.
- Local source: `literature/papers/Pre‑selection in cointegration‑based pairs
  trading_2023.pdf` (the filename contains a non-breaking hyphen).
- Verified SHA-256:
  `3487aa397a07b42f6d2a1b63172d4b02b6c70eb4b3a727c177694cbbce7649ab`.
- Review date: 2026-08-26.
- Publication status: peer reviewed.
- Admission meaning: the paper and the claims below are traceable; admission
  does not accept every claim.

## Paper-level design and evidence boundaries

- Market and universe: stocks belonging to the S&P 500 on the final sample
  date, with 373–505 available stocks over time. This is not a point-in-time
  constituent universe.
- Data: Thomson Reuters DataStream dividend-adjusted daily closing prices,
  1998-01-01 to 2018-10-30 (5,434 observations).
- Formation/trading: one-year formation, following six-month trading period,
  monthly roll. Six overlapping portfolios are averaged into each of 225
  reported monthly observations after endpoint exclusions.
- Pair count: for every pre-selection metric, candidate pairs are tested in
  rank order until 20 cointegrated pairs are found. The design therefore
  compares composition and performance conditional on 20 selected pairs; it
  cannot estimate market-wide cointegration prevalence.
- Cointegration: baseline Johansen trace test for rank one, with intercepts in
  cointegrating vectors and deterministic linear trends in levels; lag length
  selected by BIC. Gregory–Hansen is used after a baseline failure to allow one
  formation-period break. Engle–Granger is an alternative robustness design.
- Trading: fixed formation alpha/beta; entry outside plus/minus two formation
  spread standard deviations; exit on re-entry, at 50 trading days, at a 7%
  stop loss, or at six months. A zero-spread exit is tested separately.
- Costs/execution: time-varying commissions and a separate flat 20-bps market-
  impact exercise are modeled. Bid–ask spread, borrow cost/availability,
  slippage, latency, and an explicit next-observation execution rule are not.

## Logic graph

```text
A computational burden
  -> B seven metrics define different candidate orderings (C01-C02)
     -> C ordering changes how many candidates are tested (C03)
        -> D fixed-20 Johansen rule changes selected composition (C04-C06)
           -> E trading opportunities/portfolios differ (C07)
              -> F economic outcomes differ (C08)
                 -> I pre-selection is substantive (C09)

G robustness:
  commissions/cut rules (C11)
  zero-spread exit (C12)
  market impact (C13)
  Engle-Granger alternative (C14)
      -> corroborate heterogeneity, but do not identify a universal winner (C10)

H factor exposures differ by selected portfolio (C15-C16)

End-of-sample constituent selection (C17)
  -> qualifies C07-C16 and especially external generalization (C20)

Incomplete execution-cost model (C18) -> qualifies economic claims C08-C13
Unreported 50/100-pair and EWMA checks (C19) -> weak corroboration only
```

The graph deliberately separates “ranking changes pair composition” from
“one ranking is superior.” The former is directly observed; the latter is not
stable across outcome measures and specifications.

## Seven pre-selection metrics

All metrics use the formation period. Volatility-standardized (“homoskedastic”)
series are constructed with stock-specific EWMA variances.

| Metric | Ranked object | Ordering |
|---|---|---|
| SSD | squared distance between normalized homoskedastic log prices | ascending |
| Price ratio | normalized homoskedastic log-price ratio | closest to one |
| Log-price correlation | absolute Pearson correlation of homoskedastic log prices | descending |
| Return correlation | absolute Pearson correlation of homoskedastic returns | descending |
| Log-price covariance | covariance of homoskedastic log prices | descending |
| Return covariance | covariance of homoskedastic returns | descending |
| Coherence | magnitude-squared coherence at frequency zero between differenced log prices | descending |

## Claim records

Every claim below has `claim_evidence_mode = empirical`. Scores are component
sums, not an overall paper grade. IECS components are Directness (D),
Identification (I), Statistical support (S), Robustness (R), and Temporal
integrity (T), each out of 20. PTS components are Market (M), Asset (A),
Frequency (F), Method (Me), and Trading (Tr), each out of 20.

### Claim BRUNETTI2023-C01 — metrics define materially different rankings

- Claim: The seven definitions order the candidate universe differently.
- claim_evidence_mode: empirical
- Unit of analysis: candidate unordered stock pair.
- Denominator: roughly 100,600 candidate pairs per formation window; the paper
  does not report full rank-correlation denominators.
- Comparison set: seven formation-only ranking rules.
- Evidence: distinct definitions plus different candidates reached and limited
  overlap among ultimately selected pairs; full ranking distances are absent.
- Observation-level leakage: formation observations only for metrics, but the
  stock universe is defined at the sample end.
- Researcher-level adaptation / holdout reuse: no disclosed outcome-based
  metric selection; whether new metrics were refined after inspection is
  unknown.
- Dependencies: `C02 -> C01` (corroborative: final composition demonstrates
  consequential ordering differences).
- Downstream: C03-C09.
- IECS: D18 + I15 + S14 + R13 + T13 = **73/100**.
- PTS: M8 + A17 + F18 + Me17 + Tr8 = **68/100**.
- Status/direct-use boundary: usable with limitation; cite for heterogeneous
  ordering, not a quantified full-ranking distance.
- missing_link: full pair-rank correlations by window.
- validation_test: calculate rank agreement under identical candidates.
- project_testability: yes, only in a separately approved selection-robustness
  extension.
- relevant_project_stage: future Stage VIII robustness decision.

### Claim BRUNETTI2023-C02 — selected-pair overlap is limited

- Claim: The fixed-20 selected samples have limited overlap across metrics.
- claim_evidence_mode: empirical
- Unit of analysis: selected cointegrated pair and metric-pair comparison.
- Denominator: 20 pairs per metric/window; overlap shares summarized across
  metric combinations (maximum reported overlap 0.41, many near zero).
- Comparison set: all seven ranking methods after the common test pipeline.
- Observation-level leakage: formation-only selection; end-date universe bias.
- Researcher-level adaptation / holdout reuse: no outcome enters overlap.
- Dependencies: C04 (necessary: fixed-count rule defines the denominator).
- Downstream: C01, C07-C09.
- IECS: D19 + I18 + S17 + R15 + T14 = **83/100**.
- PTS: M8 + A17 + F18 + Me17 + Tr8 = **68/100**.
- Status/direct-use boundary: established within the source design; no claim
  that the same overlap holds in A-shares.
- missing_link: window-level overlap distribution and uncertainty.
- validation_test: reproduce Jaccard/overlap matrices by walk-forward window.
- project_testability: yes after a separate methodology decision.
- relevant_project_stage: Stage VIII selection robustness.

### Claim BRUNETTI2023-C03 — rankings change search burden

- Claim: Ranking method changes the number of candidates tested to obtain the
  first 20 cointegrated pairs (approximately 21–31 in Table 1).
- claim_evidence_mode: empirical
- Unit of analysis: formation-window metric search.
- Denominator: about 100,639–100,646 possible pairs; 20 accepted pairs.
- Comparison set: seven ranking methods.
- Observation-level leakage: formation-only testing; universe look-ahead.
- Researcher-level adaptation / holdout reuse: no disclosed tuning to search
  counts.
- Dependencies: C04 (necessary), C01 (contextual).
- Downstream: computational-motivation conclusion only.
- IECS: D20 + I18 + S17 + R13 + T14 = **82/100**.
- PTS: M10 + A18 + F18 + Me13 + Tr5 = **64/100**.
- Status/direct-use boundary: usable within this implementation; counts are not
  prevalence estimates and computational savings depend on baseline ordering.
- missing_link: runtime and scaling evidence.
- validation_test: benchmark candidate tests/runtime on other universes.
- project_testability: yes, but not needed by frozen VIII-A.
- relevant_project_stage: future engineering robustness.

### Claim BRUNETTI2023-C04 — fixed 20 estimates composition, not prevalence

- Claim: Searching until 20 successes conditions every method on the same
  selected count and cannot estimate the prevalence of cointegration.
- claim_evidence_mode: empirical
- Unit of analysis: formation-window selection procedure.
- Denominator: exactly 20 accepted pairs per method, not all candidate pairs.
- Comparison set: stopping rule versus a hypothetical exhaustive screen.
- Observation-level leakage: none beyond the end-date universe definition.
- Researcher-level adaptation / holdout reuse: stopping count is stated ex
  ante; 50/100 checks are asserted but not shown.
- Dependencies: none.
- Downstream: C02-C03, C05-C10.
- IECS: D20 + I20 + S18 + R17 + T15 = **90/100**.
- PTS: M15 + A19 + F19 + Me15 + Tr8 = **76/100**.
- Status/direct-use boundary: established procedural interpretation; prohibits
  market-wide prevalence claims.
- missing_link: exhaustive cointegration rate.
- validation_test: test every candidate using a frozen multiplicity protocol.
- project_testability: technically yes but outside frozen Stage VIII-A.
- relevant_project_stage: none without a new decision.

### Claim BRUNETTI2023-C05 — downstream cointegration steps are substantially common

- Claim: Baseline comparisons hold the Johansen rank-one rule, deterministic
  case, BIC lag selection, and fixed-count stopping logic constant while the
  candidate ordering changes.
- claim_evidence_mode: empirical
- Unit of analysis: candidate pair tested in each formation window.
- Denominator: ranked candidates tested until 20 acceptances per method.
- Comparison set: seven rankings through one baseline test pipeline.
- Observation-level leakage: formation data only; end-date constituents.
- Researcher-level adaptation / holdout reuse: implementation is documented;
  no outcome-driven downstream switching reported.
- Dependencies: C04 (necessary).
- Downstream: C06-C09.
- IECS: D19 + I17 + S16 + R15 + T14 = **81/100**.
- PTS: M9 + A17 + F17 + Me12 + Tr8 = **63/100**.
- Status/direct-use boundary: usable for an internally controlled ranking
  comparison, not equivalence to the project's Engle–Granger pipeline.
- missing_link: code-level reproducibility and common candidate-test failures.
- validation_test: rerun all rankings through identical saved test code.
- project_testability: yes, with a new Stage VIII robustness specification.
- relevant_project_stage: future Stage VIII robustness.

### Claim BRUNETTI2023-C06 — rankings produce different cointegrated samples

- Claim: With downstream screening substantially held constant, ranking changes
  which 20 cointegrated pairs are selected.
- claim_evidence_mode: empirical
- Unit of analysis: selected pair per formation window.
- Denominator: 20 pairs per method/window.
- Comparison set: seven ranking-conditioned selected samples.
- Observation-level leakage: formation-only test, qualified by universe
  survivorship/look-ahead.
- Researcher-level adaptation / holdout reuse: no OOS outcome used in selection.
- Dependencies: C02 (corroborative), C04-C05 (necessary).
- Downstream: C07-C09.
- IECS: D19 + I18 + S17 + R16 + T14 = **84/100**.
- PTS: M8 + A17 + F18 + Me14 + Tr8 = **65/100**.
- Status/direct-use boundary: strongest usable source claim; it is conditional
  on the fixed-count/Johansen design.
- missing_link: external replication under point-in-time universes.
- validation_test: frozen multi-metric replication with identical screening.
- project_testability: yes only after separate approval.
- relevant_project_stage: future Stage VIII robustness.

### Claim BRUNETTI2023-C07 — selected samples change trading-opportunity composition

- Claim: Different selected pairs feed different spread paths, trades, and
  overlapping portfolios into the common trading design.
- claim_evidence_mode: empirical
- Unit of analysis: pair trade and overlapping 20-pair portfolio.
- Denominator: six overlapping portfolios per month; 225 monthly portfolio
  observations after endpoint exclusions.
- Comparison set: seven metric-conditioned portfolios.
- Observation-level leakage: formation estimates precede trading, but close-
  based signal/fill timing is not explicit and the universe uses final-date
  membership.
- Researcher-level adaptation / holdout reuse: no disclosed OOS reselection.
- Dependencies: C06 (necessary).
- Downstream: C08-C16.
- IECS: D18 + I16 + S16 + R15 + T12 = **77/100**.
- PTS: M8 + A16 + F16 + Me13 + Tr11 = **64/100**.
- Status/direct-use boundary: usable as a mechanism, not causal proof that the
  metric alone determines performance.
- missing_link: pair-level attribution holding pair characteristics constant.
- validation_test: decompose composition and metric effects.
- project_testability: possible but not frozen.
- relevant_project_stage: future Stage VIII heterogeneity analysis.

### Claim BRUNETTI2023-C08 — economic outcomes differ by ranking-conditioned sample

- Claim: Mean/median return, dispersion, Sharpe, positive-month share, and trade
  duration differ materially across the seven selected portfolios.
- claim_evidence_mode: empirical
- Unit of analysis: monthly overlapping-portfolio return.
- Denominator: 225 months; each monthly return averages six active portfolios.
- Comparison set: seven metric-conditioned strategies under a common baseline.
- Observation-level leakage: sequential formation/trading but final-date
  universe and same-close execution ambiguity.
- Researcher-level adaptation / holdout reuse: many outcomes/specifications;
  Hansen SPA addresses multiple strategy means, not the entire reporting family.
- Dependencies: C05-C07 (necessary); C17-C18 (contextual qualifiers).
- Downstream: C09-C10.
- IECS: D19 + I15 + S17 + R16 + T11 = **78/100**.
- PTS: M7 + A16 + F16 + Me12 + Tr12 = **63/100**.
- Status/direct-use boundary: usable within S&P 500/source execution scope;
  not evidence that an outcome-maximizing metric transfers.
- missing_link: untouched external validation and realistic execution.
- validation_test: pre-registered replication in held-out markets/industries.
- project_testability: yes only after split and rules are frozen.
- relevant_project_stage: Stage VIII held-out validation.

### Claim BRUNETTI2023-C09 — pre-selection is a substantive design component

- Claim: Because ranking changes selected pairs and resulting outcomes,
  pre-selection is not merely a neutral computational shortcut.
- claim_evidence_mode: empirical
- Unit of analysis: ranking-method portfolio over monthly evaluation.
- Denominator: seven strategies, 225 monthly observations each.
- Comparison set: common downstream pipeline with alternative rankings.
- Observation-level leakage: source-scope qualifications from C17-C18.
- Researcher-level adaptation / holdout reuse: no independent external holdout.
- Dependencies: C06 and C08 (necessary); C02 and C11-C14 (corroborative).
- Downstream: project selection-freeze implication.
- IECS: D18 + I16 + S17 + R17 + T11 = **79/100**.
- PTS: M9 + A18 + F18 + Me17 + Tr10 = **72/100**.
- Status/direct-use boundary: strong usable principle; it supports freezing a
  ranking rule, not changing the frozen project's rule.
- missing_link: independent market/industry replication.
- validation_test: pre-register ranking rule and compare only in a future
  robustness layer.
- project_testability: yes; requires separate researcher decision.
- relevant_project_stage: Stage VIII design governance.

### Claim BRUNETTI2023-C10 — one metric is universally superior

- Claim: A single pre-selection metric consistently dominates alternatives.
- claim_evidence_mode: empirical
- Unit of analysis: monthly strategy outcome across specifications.
- Denominator: 225 months per strategy in principal tables.
- Comparison set: seven metrics and several trading/test alternatives.
- Observation-level leakage: same limitations as C08.
- Researcher-level adaptation / holdout reuse: no final untouched comparison;
  winner changes with outcome and specification.
- Dependencies: C08 (necessary), C11-C14 (corroborative but conflicting with a
  universal-winner interpretation).
- Downstream: none.
- IECS: D10 + I7 + S10 + R8 + T9 = **44/100**.
- PTS: M6 + A14 + F14 + Me12 + Tr10 = **56/100**.
- Status/direct-use boundary: **not supported**; log-price correlation often
  performs well, but superiority is not universal.
- missing_link: pre-specified primary metric/outcome and external holdout.
- validation_test: untouched-market comparison with multiplicity correction.
- project_testability: possible only as a future experiment.
- relevant_project_stage: future Stage VIII robustness.

### Claim BRUNETTI2023-C11 — heterogeneity persists with commissions and cut rules

- Claim: After time-varying commissions, stop loss, and maximum duration are
  jointly applied, performance heterogeneity remains, although significance
  and magnitudes change.
- claim_evidence_mode: empirical
- Unit of analysis: monthly portfolio return.
- Denominator: 225 months per metric.
- Comparison set: no-cost/no-cut baseline versus bundled costs/cuts.
- Observation-level leakage: no disclosed OOS parameter updating; execution
  omissions remain.
- Researcher-level adaptation / holdout reuse: bundled specification prevents
  component attribution; independent holdout absent.
- Dependencies: C08 (necessary); C18 (contextual).
- Downstream: C09 corroboration.
- IECS: D18 + I12 + S16 + R15 + T11 = **72/100**.
- PTS: M7 + A15 + F15 + Me12 + Tr12 = **61/100**.
- Status/direct-use boundary: narrow robustness; direction of heterogeneity,
  not a stable winner or complete cost robustness.
- missing_link: separate cost/cut effects.
- validation_test: factorial ablation under executable timing.
- project_testability: yes only in future robustness.
- relevant_project_stage: Stage VIII-D or later.

### Claim BRUNETTI2023-C12 — heterogeneity persists with zero-spread exit

- Claim: Requiring convergence to zero rather than boundary re-entry preserves
  cross-metric heterogeneity, while duration and forced exits change.
- claim_evidence_mode: empirical
- Unit of analysis: monthly portfolio return/trade duration.
- Denominator: 225 months per metric; trade denominator varies by metric and is
  not the monthly-return denominator.
- Comparison set: boundary exit versus zero-spread exit.
- Observation-level leakage: trading-period rule is mechanical; same-close
  execution remains unspecified.
- Researcher-level adaptation / holdout reuse: robustness timing is not stated
  as pre-registered.
- Dependencies: C08 (necessary).
- Downstream: C09 corroboration.
- IECS: D18 + I14 + S15 + R15 + T11 = **73/100**.
- PTS: M7 + A15 + F15 + Me12 + Tr13 = **62/100**.
- Status/direct-use boundary: narrow exit-definition robustness only.
- missing_link: independent confirmation and next-observation execution.
- validation_test: pre-frozen exit comparison on held-out industries.
- project_testability: possible after a new decision.
- relevant_project_stage: Stage VIII-D or later.

### Claim BRUNETTI2023-C13 — flat market-impact adjustment preserves only limited profitability

- Claim: With a flat 20-bps market-impact charge, metric differences remain but
  most positive mean returns lose statistical significance; log-price
  correlation is the limited exception reported at 10%.
- claim_evidence_mode: empirical
- Unit of analysis: monthly portfolio return.
- Denominator: 225 months per metric.
- Comparison set: commission/cut portfolio with versus without flat impact.
- Observation-level leakage: mechanically applied charge; not security/time-
  varying and no bid–ask/borrow/slippage model.
- Researcher-level adaptation / holdout reuse: 20 bps is externally motivated
  but not source-sample estimated; exercise is not an independent holdout.
- Dependencies: C08 (necessary); C18 (necessary qualifier).
- Downstream: C09 limited corroboration; weakens broad profitability claims.
- IECS: D18 + I12 + S15 + R13 + T11 = **69/100**.
- PTS: M6 + A14 + F14 + Me10 + Tr13 = **57/100**.
- Status/direct-use boundary: usable only as a narrow sensitivity result.
- missing_link: security/date-specific executable costs and borrow constraints.
- validation_test: quote-aware, delayed-execution cost reconstruction.
- project_testability: not with current daily close artifacts.
- relevant_project_stage: future execution study.

### Claim BRUNETTI2023-C14 — heterogeneity persists under Engle–Granger robustness

- Claim: Replacing baseline Johansen with bidirectional Engle–Granger screening
  changes samples/results but preserves cross-metric heterogeneity.
- claim_evidence_mode: empirical
- Unit of analysis: metric-conditioned monthly portfolio.
- Denominator: fixed 20 accepted pairs per method/window and 225 months per
  strategy; the candidate sample changes relative to baseline.
- Comparison set: Johansen versus bidirectional Engle–Granger (OLS each
  direction; residual ADF with constant, no trend; 5% critical value -3.37).
- Observation-level leakage: formation-only tests; end-date universe remains.
- Researcher-level adaptation / holdout reuse: alternative is a reported
  robustness exercise, not an untouched validation sample.
- Dependencies: C05-C08 (necessary).
- Downstream: C09 corroboration.
- IECS: D18 + I14 + S16 + R16 + T12 = **76/100**.
- PTS: M8 + A17 + F17 + Me18 + Tr10 = **70/100**.
- Status/direct-use boundary: relevant to the project's Engle–Granger design,
  but orientation, windows, universe, and fixed-count rule differ.
- missing_link: direct frozen-project replication of alternative rankings.
- validation_test: apply identical downstream Engle–Granger rules across
  pre-frozen ranking metrics.
- project_testability: yes only after separate approval.
- relevant_project_stage: future Stage VIII robustness.

### Claim BRUNETTI2023-C15 — factor exposures differ by selected portfolio

- Claim: Seven-factor loadings and market-neutrality evidence vary across the
  metric-conditioned portfolios.
- claim_evidence_mode: empirical
- Unit of analysis: monthly portfolio return.
- Denominator: 225 months per metric.
- Comparison set: seven separate factor regressions using MKT, SMB, HML, CMA,
  RMW, short-term reversal, and momentum.
- Observation-level leakage: factor regression is ex post descriptive;
  end-date universe applies.
- Researcher-level adaptation / holdout reuse: multiple coefficients without a
  family-wide multiplicity adjustment.
- Dependencies: C07 (necessary).
- Downstream: C16.
- IECS: D18 + I12 + S14 + R11 + T11 = **66/100**.
- PTS: M6 + A15 + F15 + Me12 + Tr9 = **57/100**.
- Status/direct-use boundary: descriptive within sample, not causal attribution
  of risk exposures to ranking definitions.
- missing_link: common-pair/factor decomposition and external validation.
- validation_test: factor-exposure comparison with fixed composition controls.
- project_testability: not central to frozen Stage VIII-A.
- relevant_project_stage: optional Stage VIII-B.

### Claim BRUNETTI2023-C16 — Price Ratio alone has significant reported alpha

- Claim: Table 4 and its immediate discussion report a significant intercept
  for Price Ratio only; other intercepts are not significant.
- claim_evidence_mode: empirical
- Unit of analysis: monthly portfolio return regression.
- Denominator: 225 months per metric.
- Comparison set: seven factor-adjusted strategies.
- Observation-level leakage: descriptive full-sample regression.
- Researcher-level adaptation / holdout reuse: multiple tests; no independent
  holdout.
- Dependencies: C15 (necessary).
- Downstream: none.
- IECS: D18 + I12 + S14 + R7 + T11 = **62/100**.
- PTS: M6 + A15 + F14 + Me10 + Tr10 = **55/100**.
- Status/direct-use boundary: usable only with contradiction
  `BRUNETTI2023-X01` disclosed; no universal-alpha conclusion.
- missing_link: authoritative correction of the conclusion sentence.
- validation_test: author/publisher clarification and replicated regression.
- project_testability: no.
- relevant_project_stage: none.

### Claim BRUNETTI2023-C17 — universe uses end-of-sample constituents

- Claim: The backtest universe is defined by S&P 500 membership on the last day
  of the sample, producing survivorship/look-ahead exposure in earlier windows.
- claim_evidence_mode: empirical
- Unit of analysis: stock eligibility in each formation/trading window.
- Denominator: 373–505 available final-date constituents over time.
- Comparison set: stated universe rule versus point-in-time membership.
- Observation-level leakage: **present and material**; future index survival/
  membership informs historical inclusion.
- Researcher-level adaptation / holdout reuse: not applicable to the universe
  fact; no correction is reported.
- Dependencies: none.
- Downstream: qualifies C01-C16 and is necessary to limit C20.
- IECS: D20 + I20 + S19 + R18 + T20 = **97/100**.
- PTS: M12 + A18 + F18 + Me16 + Tr8 = **72/100**.
- Status/direct-use boundary: established source limitation. Relative method
  comparisons can remain informative conditional on the same selected
  universe; absolute performance and external validity are more exposed.
- missing_link: point-in-time constituents, delistings, and inactive securities.
- validation_test: repeat with historical constituent membership and delisting
  returns.
- project_testability: only if independently sourced metadata become available.
- relevant_project_stage: Stage VIII data governance.

### Claim BRUNETTI2023-C18 — all economically relevant costs are modeled

- Claim: The paper's commissions and impact exercises capture all relevant
  implementation frictions.
- claim_evidence_mode: empirical
- Unit of analysis: trade/portfolio notional.
- Denominator: all simulated trades, but trade counts and borrow feasibility are
  not comprehensively reported.
- Comparison set: modeled commissions/flat impact versus omitted frictions.
- Observation-level leakage: close signal/fill timing is ambiguous.
- Researcher-level adaptation / holdout reuse: cost schedules are externally
  motivated, but large-cap liquidity is used to justify omissions.
- Dependencies: C11 and C13 (corroborative but insufficient).
- Downstream: qualifies C08-C13.
- IECS: D7 + I5 + S8 + R7 + T8 = **35/100**.
- PTS: M5 + A13 + F13 + Me9 + Tr10 = **50/100**.
- Status/direct-use boundary: **not supported**. “Costs were modeled” is valid;
  “all economically relevant costs were modeled” is not.
- missing_link: bid–ask, borrow fee/availability, slippage, latency, and dynamic
  market impact.
- validation_test: executable quote/borrow-aware simulation.
- project_testability: no with current data.
- relevant_project_stage: future execution study.

### Claim BRUNETTI2023-C19 — unreported checks establish broad robustness

- Claim: Similar unreported results for 50/100 pairs and EWMA `k=0.06`
  establish broad robustness.
- claim_evidence_mode: empirical
- Unit of analysis: unspecified alternative portfolio/window.
- Denominator: not reported.
- Comparison set: 20 versus 50/100 pairs; optimized versus fixed EWMA decay.
- Observation-level leakage: cannot be audited from reported results.
- Researcher-level adaptation / holdout reuse: unknown.
- Dependencies: none; corroborative to C09 only if supplied.
- Downstream: none.
- IECS: D7 + I6 + S5 + R5 + T7 = **30/100**.
- PTS: M8 + A16 + F16 + Me14 + Tr8 = **62/100**.
- Status/direct-use boundary: hypothesis-generating only; “available on
  request” and footnote assertions are not reported evidence.
- missing_link: complete tables/code for both sensitivity families.
- validation_test: reproduce and publish denominators/results.
- project_testability: possible only as new robustness work.
- relevant_project_stage: future Stage VIII robustness.

### Claim BRUNETTI2023-C20 — findings generalize to pairs trading broadly

- Claim: The empirical rankings and performance results generalize beyond U.S.
  large-cap equities, 1998–2018, and this rolling Johansen/trading design.
- claim_evidence_mode: empirical
- Unit of analysis: external market/industry/design.
- Denominator: no external validation sample.
- Comparison set: source S&P 500 sample only.
- Observation-level leakage: end-date constituents materially weaken external
  validity.
- Researcher-level adaptation / holdout reuse: no held-out market.
- Dependencies: C09 (corroborative within source), C17 (necessary qualifier).
- Downstream: Stage VIII motivation only.
- IECS: D8 + I5 + S7 + R10 + T8 = **38/100**.
- PTS: M5 + A15 + F16 + Me11 + Tr8 = **55/100**.
- Status/direct-use boundary: **requires independent validation**; cannot be
  cited as established A-share or within-industry evidence.
- missing_link: point-in-time, pre-registered external markets/industries.
- validation_test: frozen cross-industry and final held-out replication.
- project_testability: yes in principle, without changing frozen VIII-A.
- relevant_project_stage: Stage VIII-A and final held-out validation.

## Robustness audit

| Alternative | Sample/denominator | Direction | Magnitude | Scope judgment |
|---|---|---|---|---|
| Time-varying commissions + 7% stop + 50-day cap | same 225 monthly observations; trade opportunities change | heterogeneity persists | significance and rankings change | narrow/bundled |
| Exit only at zero | same monthly framework; trade duration/forced exits change | heterogeneity persists | materially changes outcomes | narrow exit robustness |
| Flat 20-bps impact | same monthly framework | differences persist; most profitability disappears | economically material attenuation | narrow cost sensitivity |
| Bidirectional Engle–Granger | fixed 20 but selected pairs change; 225 monthly returns | heterogeneity persists | metric-specific results change | useful test-method robustness |
| Gregory–Hansen after Johansen failure | formation candidates only | some additional acceptances | acceptance share varies by metric | limited one-break robustness |
| 50/100 pairs; fixed EWMA `k` | unspecified/unreported | claimed similar | not auditable | not admitted as robust evidence |

The robustness evidence supports persistence of *heterogeneity*, not a universal
metric winner. Some alternatives change both sample composition and outcome
denominators, so they are not simple one-factor perturbations.

## Temporal-integrity audit

### Observation-level leakage

- Metrics, cointegration tests, alpha/beta, and spread thresholds use the prior
  formation year; trading follows formation.
- No OOS return is explicitly used to select the month's pairs.
- The final-date S&P 500 membership rule imports future membership/survival into
  earlier windows and is the principal leakage problem.
- Signals use closing data, but the paper does not state a next-observation
  execution convention. Same-close signal/fill feasibility is therefore
  ambiguous, not proven invalid.

### Researcher-level adaptation / holdout reuse

- The paper gives literature/methodological motivations for its metrics and
  trading parameters; no hidden tuning should be inferred without evidence.
- There is no independent external holdout. Many specifications and outcomes
  are reported; Hansen's SPA test covers strategy-mean comparison but not every
  coefficient, robustness choice, or narrative conclusion.
- Whether robustness choices were formulated after inspecting results is not
  reported. This remains unknown rather than an allegation.

## Contradiction Ledger

| Contradiction ID | Type | Source locations | Conflicting statements | Affected Claim IDs | Resolution status | Impact on interpretation |
|---|---|---|---|---|---|---|
| BRUNETTI2023-X01 | textual/numerical interpretation | Table 4 and discussion on pp. 1632–1633 versus conclusion p. 1636 | Table 4/immediate text say only Price Ratio has a significant alpha; the conclusion says significant alphas occur independently of metric “with only exception of Price Ratio” | C15, C16 | author clarification required | Treat Table 4 and its immediate discussion as the traceable result; do not cite the inverted conclusion sentence |

No changing-denominator inconsistency was found after distinguishing candidate
pairs, fixed selected pairs, trades, overlapping portfolios, and 225 months.

## Dependency propagation

| Conclusion | Material dependency edges | Weakest dependency | Propagation | Independent rescue? |
|---|---|---|---|---|
| Rankings change selected samples | C04 -> C06 (necessary); C02 -> C06 (corroborative); C05 -> C06 (necessary) | source-code reproducibility under C05 | moderate | direct overlap table corroborates |
| Economic outcomes differ | C06 -> C07 -> C08 (necessary); C17/C18 -> C08 (contextual) | executable-cost and universe integrity | yes, to absolute economic levels | repeated source robustness rescues only heterogeneity |
| Pre-selection is substantive | C06 + C08 -> C09 (necessary); C11-C14 -> C09 (corroborative) | external validation | yes, to generalization | no independent market in this paper |
| One metric is superior | C08 -> C10 (necessary); C11-C14 (corroborative) | winner instability | decisive | no |
| Broad market generalization | C09 -> C20 (corroborative); C17 -> C20 (necessary qualifier) | no external holdout | decisive | requires Stage VIII evidence |

Typed edges were used as follows: a necessary edge is required for the stated
conclusion; corroborative evidence can strengthen but cannot establish it;
contextual evidence bounds interpretation. No source claim alone is marked
sufficient for generalization.

## Relation to the frozen pharma core

- The pharma project's frozen return-correlation Top-K pre-screen makes C09
  directly relevant as design governance: keep ranking logic fixed across
  industries.
- Stage VII K sensitivity changed candidate/sample size while preserving the
  direction of R1–R4. This **partially supports** the weaker idea that selection
  choices affect composition/scale while certain qualitative findings can be
  robust.
- The pharma K check varies K within one metric. It does **not test** C01-C02 or
  C10 across seven alternative metrics.
- Consequently, pharma evidence does not establish that the exact metric is
  decisive and does not externally validate Brunetti–De Luca's metric ranking.
- The frozen pharma core is unchanged; these comparisons are evidence mapping,
  not retrospective redesign.

## Stage VIII relevance and direct-use boundaries

- C09 can motivate freezing one candidate-ranking rule across industries.
- C02/C06 can motivate treating selected-pair composition as one possible
  descriptive source of cross-industry heterogeneity.
- C14 can motivate a later test of ranking robustness under a common
  Engle–Granger pipeline.
- C17 supports explicit point-in-time/static-universe disclosure.
- C20 motivates, but does not supply, external validation.
- Any addition of alternative metrics, composition decomposition, or selection
  robustness to Stage VIII **requires a separate researcher decision**. Nothing
  here changes frozen Stage VIII methodology.

## Paper synthesis

### Strongest usable claims

- C04: the fixed-20 design estimates composition/performance, not prevalence.
- C06: different rankings produce different selected cointegrated samples.
- C02: selected-pair overlap is limited.
- C09: pre-selection is a substantive design component within source scope.
- C17: the historical universe uses final-date constituents.

### Usable with limitations

- C01, C03, C05, C07-C09, and C11-C15, with their stated universe,
  denominator, execution, and robustness boundaries.

### Hypothesis-generating / requiring validation

- C19's unreported sensitivities and C20's cross-market generalization.
- Whether alternative ranking metrics explain cross-industry heterogeneity.

### Unsupported

- C10 as a universal-winner claim.
- C18 as a claim of comprehensive transaction-cost coverage.
- Any market-wide cointegration-prevalence inference from the fixed-20 design.

### Methods worth borrowing

- Freeze ranking before outcomes; compare rankings through common downstream
  rules; record selected-pair overlap; separate test-method and trading-rule
  robustness; use explicit factor/execution diagnostics.

### Methods not justified for automatic transfer

- End-of-sample constituent selection; fixed 20 as a prevalence estimator;
  same-close execution assumptions; flat impact as comprehensive costs; or any
  outcome-based choice of a “best” metric.

### Open evidence gaps

- Point-in-time universe replication; alternative markets and industries;
  identical-downstream comparison of ranking metrics; executable costs; full
  reported 50/100-pair and EWMA sensitivity; untouched external validation.

## Schema-v2 feedback

- The empirical/theoretical split was useful: this paper's substantive records
  are empirical, avoiding inappropriate theoretical scoring.
- `unit_of_analysis`, `denominator`, and `comparison_set` were sufficient and
  essential for separating candidate pairs, 20 selected pairs, trades,
  portfolios, and 225 months.
- Typed dependencies worked well, especially distinguishing necessary
  composition links from corroborative robustness checks and contextual
  survivorship limitations.
- Splitting temporal integrity exposed two different issues: final-date
  constituent leakage and the absence of an independent researcher-level
  holdout.
- The Contradiction Ledger was sufficient for the alpha-significance inversion.
- Minor ambiguity remains over whether a claim that merely records a disclosed
  procedure should be typed empirical or methodological; no schema change is
  recommended from one case. `denominator` and `unit_of_analysis` can overlap,
  but both were useful here rather than redundant.

## Validation checklist

- Claim IDs unique: 20/20.
- Dependency references resolve: yes.
- Dependency types valid: necessary, corroborative, and contextual only.
- IECS arithmetic: checked; range 30–97.
- PTS arithmetic: checked; range 50–76.
- Major conclusions traceable: yes.
- Stage VIII direct-use boundaries: explicit.
- SHA-256 matches bibliography: yes.
