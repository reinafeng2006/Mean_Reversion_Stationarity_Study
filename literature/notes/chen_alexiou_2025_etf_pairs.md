# Paper: CHEN2025

```yaml
schema_version: v2
review_date: 2026-08-27
claim_count: 25
```

## Admission and source-integrity audit

- Complete full text reviewed: yes - all 25 PDF pages, including Tables 1-9,
  Figures 1-11, footnote, equations, appendix figures, and references.
- Citation: Chen, Kezhong, and Constantinos Alexiou (2025),
  “Cointegration-based pairs trading: identifying and exploiting similar
  exchange-traded funds,” *Journal of Asset Management* 26, 464-488.
- DOI: `10.1057/s41260-025-00416-0`.
- Local file: `literature/papers/Cointegration‑based pairs trading identifying
  and exploiting similar_2025.pdf`.
- SHA-256:
  `a971feaa8aab596bdcb452101a1f8eba0bed1249165e0c784b418949d400289e`.
- Publication status: peer reviewed; open-access full text.
- Admission meaning: source and claim audit complete; individual claims retain
  separate use statuses.

## Paper-level design reconstruction

### Initial 30-pair experiment

- Sample: 30 economically similar ETF pairs listed in Table 1, across multiple
  asset classes/sectors, nominally 2000-2024. A complete source ETF universe,
  exhaustive candidate set, point-in-time availability rule, inception handling,
  and algorithmic selection protocol are not reported.
- Formation: first 12 months.
- Eligibility: price-ratio ADF stationarity, re-tested monthly on the most recent
  12 months; trading continues while the relationship passes and ends when it
  fails. Exact next-day activation/deactivation timing is not stated.
- Spread: raw price ratio `P1/P2`; equivalently in logs,
  `log(P1)-log(P2)`, imposing a unit hedge coefficient.
- Signal: rolling price-ratio mean/standard deviation and Z-score. Baseline entry
  is outside +/-2. Exits are described asymmetrically around +0.75 and -0.5, but
  directional wording is internally awkward.
- Allocation: equal shares using `$1,000,000/(P1+P2)` versus equal capital with
  $500,000 in each leg. Equal-share dollar exposure and net exposure vary with
  prices; it is not dollar neutral.
- Costs: headline Figures 4-6 explicitly exclude transaction costs.

### Later refined dynamic experiment

- Universe: 20 listed U.S. equity ETFs, 2012-2024.06; all 190 pairs screened at
  each month start using the prior 200 trading days.
- Selection: price-ratio ADF p-value below 0.05; choose the five lowest p-values
  or fewer if unavailable.
- Trading: following month; equal one-share legs; entry `|Z|>1.65`; exit
  `|Z|<0.75`; variable capital usage.
- Regime overlay: five-day VIX SMA and expanding-window Z-score; reverse from
  mean reversion to momentum when VIX Z exceeds 2.
- Benchmark: SPY return applied to average strategy capital, plus a monthly
  rebalanced 50/50 blend.
- This is a materially different, post-analysis strategy package. It tests
  automated pair selection and a VIX direction switch, not an adaptive hedge
  ratio, dynamic risk scaling, or independently validated adaptive threshold.

## Logic graph

```text
A Similar-ETF motivation (C01)
  -> B manually/economically selected 30-pair sample (C02)
     -> C correlation is not stationarity (C03)
        -> D restricted price-ratio equilibrium (C04)
           versus E general beta cointegration (C05)
              -> example visual similarity (C06)
                 -/-> general substitutability (C07)
              -> terminology/implementation uncertainty (C08)

Initial 12M formation -> monthly trailing-12M ADF revalidation (C11)
  -> eligibility and exposure duration (C12)
     -> observed stability/outcome association (C13)
        -/-> causal profitability claim (C14)
           -/-> adaptive-strategy necessity (C15)

Rolling ratio Z (C16)
  -> threshold sensitivity: frequency (C17) versus transferable PnL (C18)
  -> asymmetric exit wording/precedent (C19)
  -> unequal exposure across allocation rules (C20)
  -> omitted costs/statistical dependence (C21)
  -> table/prose inconsistencies (C22)

Post-analysis 20-ETF/VIX strategy (C23)
  -> reported source-sample performance (C24)
     -/-> broad adaptive/generalization claim (C25)
```

Branches A-L are intentionally not treated as equally supported. In particular,
evidence of time variation does not identify the optimal intervention.

## Claim records

IECS is 0-100. Empirical components are Evidence Directness (D),
Identification (I), Statistical Support (S), Robustness (R), and Temporal
Integrity (T). Theoretical components are Assumption Clarity (A), Logical
Validity (L), Mathematical Completeness (M), Parameter/Estimation Bridge (B),
and Scope Discipline (Sc). PTS components are Market, Asset, Frequency, Method,
and Trading, each out of 20.

### Claim CHEN2025-C01 - similar ETFs can motivate relative-value pairing

- claim_evidence_mode: theoretical
- Claim: ETFs tracking economically related exposures may have a restricted
  relative-price relationship worth testing.
- Evidence/scope: ETF creation/redemption and shared exposures provide a
  plausible motivation, not proof of stationarity or profitability.
- Dependencies: none; C01 -> C02-C04 (`contextual`).
- IECS: A15 + L13 + M10 + B8 + Sc14 = **60/100**.
- PTS: 7 + 8 + 17 + 10 + 7 = **49/100**.
- Status/direct-use boundary: usable as motivation only; not evidence for
  A-share individual-stock equilibrium.
- missing_link: direct economic-link and stationarity validation.
- validation_test: ex-ante similarity features versus future persistence.
- project_testability: partial, only by separate decision.
- relevant_project_stage: possible Stage VIII-C feature research.

### Claim CHEN2025-C02 - the initial evidence concerns 30 preselected pairs

- claim_evidence_mode: empirical
- Claim: The initial results apply to 30 economically/manual selected similar ETF
  pairs, not to an exhaustively defined ETF universe.
- unit_of_analysis: listed ETF pair.
- denominator: 30 pairs; full candidate-universe denominator not reported.
- comparison_set: selected similar pairs only.
- Observation-level leakage: inception/point-in-time availability handling is
  not documented.
- Researcher-level adaptation / holdout reuse: pair-selection timing relative to
  outcome inspection is not reported.
- Dependencies: C01 -> C02 (`contextual`); C02 -> C09-C22 (`contextual`).
- IECS: D20 + I19 + S18 + R16 + T16 = **89/100**.
- PTS: 6 + 7 + 17 + 7 + 6 = **43/100**.
- Status/direct-use boundary: established sample boundary; prohibits ETF-wide
  prevalence/generalization claims.
- missing_link: full point-in-time ETF universe and deterministic selection.
- validation_test: preregister and screen all eligible ETF pairs.
- project_testability: not for ETFs; analogous control exists in Stage VIII.
- relevant_project_stage: Stage VIII universe governance.

### Claim CHEN2025-C03 - correlation does not establish stationarity

- claim_evidence_mode: empirical
- Claim: Similar long-run price trends/correlation can coexist with a
  nonstationary price ratio, as illustrated by QQQ/XLK.
- unit_of_analysis: selected ETF-pair price history.
- denominator: 30 selected pairs overall; detailed evidence is example-based.
- comparison_set: SPY/IVV and QQQ/XLK examples plus monthly ADF outcomes.
- Observation-level leakage: full-sample figures are descriptive, not causal
  selection evidence.
- Researcher-level adaptation / holdout reuse: examples may be selected after
  inspection; selection basis is not stated.
- Dependencies: C02 (`contextual`); C03 -> C09-C10 (`corroborative`).
- IECS: D17 + I14 + S13 + R11 + T12 = **67/100**.
- PTS: 9 + 17 + 18 + 16 + 8 = **68/100**.
- Status/direct-use boundary: usable as an example and general diagnostic
  distinction, not a prevalence estimate.
- missing_link: all-pair correlation/stationarity contingency table.
- validation_test: preregister both measures for every candidate pair.
- project_testability: yes with existing formation data, but new analysis is not
  authorized here.
- relevant_project_stage: possible Stage VIII-B.

### Claim CHEN2025-C04 - ratio stationarity is a restricted equilibrium

- claim_evidence_mode: theoretical
- Claim: Stationarity of `log(P1/P2)` identifies a restricted relative-price
  equilibrium with unit hedge coefficient.
- Evidence/scope: equation (1)/(2); valid conditional algebra, assuming logged
  prices for the cointegration statement.
- Dependencies: C01 (`contextual`); C04 -> C06-C07, C16 (`necessary`).
- IECS: A19 + L19 + M17 + B14 + Sc18 = **87/100**.
- PTS: 8 + 17 + 18 + 12 + 8 = **63/100**.
- Status/direct-use boundary: established conditional result; it is a special
  case, not general Engle-Granger equivalence.
- missing_link: evidence that beta equals one for each pair/window.
- validation_test: formation-only restriction test against unrestricted beta.
- project_testability: technically possible only after a separate decision.
- relevant_project_stage: future model-specification robustness.

### Claim CHEN2025-C05 - general cointegration permits beta other than one

- claim_evidence_mode: theoretical
- Claim: In `log(P1)=alpha+beta*log(P2)+epsilon`, general Engle-Granger
  cointegration permits `beta != 1`; a ratio spread is nested but not equivalent.
- Evidence/scope: standard definition and the paper's own linear-combination
  discussion; this is a methodological distinction.
- Dependencies: none; C05 -> C07-C08 (`necessary`).
- IECS: A20 + L20 + M19 + B18 + Sc20 = **97/100**.
- PTS: 15 + 20 + 20 + 20 + 15 = **90/100**.
- Status/direct-use boundary: established and directly relevant to the frozen
  OLS-residual project spread.
- missing_link: none for the distinction; empirical beta restriction remains.
- validation_test: not required for the theoretical nesting claim.
- project_testability: not applicable.
- relevant_project_stage: methodology interpretation only.

### Claim CHEN2025-C06 - example ratio and Engle-Granger spreads look similar

- claim_evidence_mode: empirical
- Claim: In the selected visual example(s), ratio/simple and Engle-Granger
  spreads show similar qualitative movements.
- unit_of_analysis: plotted pair episode.
- denominator: principally XLE/VDE over 2010-2012; no full-sample distance metric.
- comparison_set: ratio, simple difference, and Engle-Granger spread plots.
- Observation-level leakage: full-period visual comparison.
- Researcher-level adaptation / holdout reuse: example choice is not preregistered.
- Dependencies: C04-C05 (`necessary`); C06 -> C07 (`corroborative`).
- IECS: D16 + I9 + S8 + R7 + T10 = **50/100**.
- PTS: 7 + 14 + 17 + 13 + 8 = **59/100**.
- Status/direct-use boundary: usable as example-level visual evidence only.
- missing_link: all-pair quantitative equivalence/error tests.
- validation_test: compare spread correlation, signals, and stationarity on a
  frozen common sample.
- project_testability: yes only as future robustness.
- relevant_project_stage: future Stage VIII robustness decision.

### Claim CHEN2025-C07 - ratio can generally substitute for Engle-Granger

- claim_evidence_mode: empirical
- Claim: The restricted ratio method is generally as effective as unrestricted
  Engle-Granger for pair identification and trading.
- unit_of_analysis: potential pair/window and strategy outcome.
- denominator: no comprehensive matched comparison reported.
- comparison_set: visual examples, not a systematic ratio-versus-EG experiment.
- Observation-level leakage: examples use evaluation-period paths.
- Researcher-level adaptation / holdout reuse: no independent validation.
- Dependencies: C04-C05 (`necessary`), C06 (`corroborative`).
- IECS: D8 + I5 + S6 + R4 + T7 = **30/100**.
- PTS: 8 + 16 + 18 + 15 + 10 = **67/100**.
- Status/direct-use boundary: **not supported**; do not substitute the method in
  the frozen project.
- missing_link: systematic common-sample comparison with beta restrictions.
- validation_test: preregister ratio and unrestricted EG arms.
- project_testability: possible only after separate approval.
- relevant_project_stage: future Stage VIII robustness.

### Claim CHEN2025-C08 - cointegration-test terminology is internally unclear

- claim_evidence_mode: empirical
- Claim: The phrase “Johansen cointegration test as defined by the Engle-Granger
  2-Step method” conflates distinct procedures; operational code cannot be
  inferred.
- unit_of_analysis: methodological description.
- denominator: relevant passages/equations/figure captions.
- comparison_set: Johansen, Engle-Granger, ADF ratio implementation.
- Observation-level leakage: not a leakage claim, but it obscures eligibility.
- Researcher-level adaptation / holdout reuse: implementation unavailable.
- Dependencies: C05 (`necessary`); C08 -> C09-C14 (`contextual`).
- IECS: D20 + I20 + S20 + R18 + T20 = **98/100**.
- PTS: 14 + 18 + 18 + 19 + 12 = **81/100**.
- Status/direct-use boundary: established description problem; do not infer
  whether code used Johansen, EG residual ADF, or price-ratio ADF beyond passages
  that explicitly specify ratio ADF.
- missing_link: code/test statistic/null/lag/deterministic specification.
- validation_test: author clarification or executable code.
- project_testability: no.
- relevant_project_stage: source limitation only.

### Claim CHEN2025-C09 - many selected pairs lack full-sample stationarity

- claim_evidence_mode: empirical
- Claim: Many of the 30 similar ETF pairs do not maintain price-ratio
  stationarity throughout 2000-2024.
- unit_of_analysis: selected ETF pair over time.
- denominator: 30 selected pairs; full monthly pass matrix is not reported.
- comparison_set: persistent and transient selected examples.
- Observation-level leakage: full-sample statement is descriptive.
- Researcher-level adaptation / holdout reuse: examples and sample are not held out.
- Dependencies: C02, C08 (`contextual`); C03 (`corroborative`).
- IECS: D15 + I13 + S10 + R9 + T12 = **59/100**.
- PTS: 7 + 14 + 18 + 12 + 8 = **59/100**.
- Status/direct-use boundary: usable with limitation; no ETF-universe prevalence.
- missing_link: monthly pass/fail panel and common observation history.
- validation_test: publish all tests with fixed specifications.
- project_testability: analogous persistence is already measured in pharma.
- relevant_project_stage: Stage VIII-A outcome replication.

### Claim CHEN2025-C10 - stationarity appears time varying in examples

- claim_evidence_mode: empirical
- Claim: Selected ETF examples exhibit periods in which ratio stationarity holds
  and later fails.
- unit_of_analysis: pair-month/illustrated pair path.
- denominator: not fully reported; selected examples and narrative.
- comparison_set: stable SPY/IVV versus transient QQQ/XLK and other pairs.
- Observation-level leakage: retrospective descriptive classification.
- Researcher-level adaptation / holdout reuse: no external holdout.
- Dependencies: C03, C09 (`corroborative`); C08 (`contextual`).
- IECS: D16 + I13 + S10 + R9 + T11 = **59/100**.
- PTS: 8 + 15 + 18 + 13 + 8 = **62/100**.
- Status/direct-use boundary: usable as source-sample time-variation evidence.
- missing_link: complete pair-month transition matrix.
- validation_test: preregister rolling tests and transition statistics.
- project_testability: yes via Stage VIII-A persistence outcomes.
- relevant_project_stage: Stage VIII-A/B.

### Claim CHEN2025-C11 - monthly revalidation is sequential in principle

- claim_evidence_mode: empirical
- Claim: The initial design re-tests each pair monthly using the trailing 12
  months and gates the following trading period; the refined design uses a
  trailing 200-day window at month start for the following month.
- unit_of_analysis: pair-month eligibility decision.
- denominator: 30 initial pairs; later 190 candidates from 20 ETFs.
- comparison_set: pass versus fail at each monthly decision.
- Observation-level leakage: trailing-window design is causal in principle;
  exact execution date is not stated.
- Researcher-level adaptation / holdout reuse: rules and later refinement are
  assessed on the same historical research sample.
- Dependencies: C08 (`contextual`); C11 -> C12 (`necessary`).
- IECS: D19 + I16 + S15 + R13 + T17 = **80/100**.
- PTS: 7 + 13 + 16 + 8 + 7 = **51/100**.
- Status/direct-use boundary: established procedure with timing caveat; it is not
  the pharma M0 protocol.
- missing_link: exact activation/deactivation execution timestamp.
- validation_test: executable event-time specification.
- project_testability: not without changing M0.
- relevant_project_stage: only by separate researcher decision.

### Claim CHEN2025-C12 - stability directly gates exposure duration

- claim_evidence_mode: empirical
- Claim: A pair remains tradable only while monthly stationarity passes, so
  measured stability directly determines eligibility, exposure duration, and
  trade-opportunity count.
- unit_of_analysis: pair-month and resulting exposure day/trade.
- denominator: eligible months/trades by pair; not fully reported.
- comparison_set: longer-passing versus earlier-failing selected pairs.
- Observation-level leakage: gate is causal if executed after the test.
- Researcher-level adaptation / holdout reuse: the gate itself is part of the
  evaluated strategy, not an independent explanatory-variable design.
- Dependencies: C11 (`necessary`); C12 -> C13-C15 (`necessary`).
- IECS: D20 + I20 + S17 + R16 + T17 = **90/100**.
- PTS: 7 + 14 + 17 + 10 + 8 = **56/100**.
- Status/direct-use boundary: established design implication; it creates
  endogeneity for profitability claims.
- missing_link: common fixed exposure horizon.
- validation_test: evaluate stability as an outcome with equal OOS opportunity.
- project_testability: yes; pharma Stage II already follows this separation.
- relevant_project_stage: Stage VIII-A.

### Claim CHEN2025-C13 - longer-lasting pairs show different observed outcomes

- claim_evidence_mode: empirical
- Claim: Pairs that remain eligible longer display different cumulative PnL,
  risk, and trading opportunity counts in the selected sample.
- unit_of_analysis: selected pair strategy over its endogenous eligible duration.
- denominator: 30 pair histories; exact eligible months/trades not tabulated.
- comparison_set: stable/longer-lived versus transient/shorter-lived pairs.
- Observation-level leakage: causal gate changes exposure opportunity.
- Researcher-level adaptation / holdout reuse: retrospective comparison.
- Dependencies: C12 (`necessary`); C09-C10 (`corroborative`).
- IECS: D14 + I8 + S9 + R7 + T10 = **48/100**.
- PTS: 6 + 13 + 17 + 9 + 8 = **53/100**.
- Status/direct-use boundary: descriptive only; outcomes do not share a common
  exposure denominator.
- missing_link: exposure-normalized common-horizon comparison.
- validation_test: freeze pairs and measure persistence/outcomes separately.
- project_testability: yes under existing pharma/Stage VIII-A design.
- relevant_project_stage: Stage VIII-A/B.

### Claim CHEN2025-C14 - stability causes higher profitability

- claim_evidence_mode: empirical
- Claim: Relationship stability independently causes higher profitability or
  lower risk.
- unit_of_analysis: pair/window economic outcome.
- denominator: no common-horizon causal comparison.
- comparison_set: endogenously gated pair histories.
- Observation-level leakage: not necessarily future-looking, but eligibility is
  endogenous to stability.
- Researcher-level adaptation / holdout reuse: same sample supports hypothesis,
  rules, and evaluation.
- Dependencies: C12-C13 (`necessary`); C09-C10 (`corroborative`).
- IECS: D10 + I4 + S7 + R5 + T7 = **33/100**.
- PTS: 7 + 15 + 18 + 11 + 9 = **60/100**.
- Status/direct-use boundary: **not identified**; stable pairs remain eligible
  longer, which itself changes cumulative PnL/risk.
- missing_link: ex-ante stability variable under equal opportunity horizons.
- validation_test: fixed eligibility with stability measured as OOS outcome.
- project_testability: yes in Stage VIII-A, without intervention.
- relevant_project_stage: Stage VIII-A/B.

### Claim CHEN2025-C15 - adaptive intervention is necessary

- claim_evidence_mode: empirical
- Claim: Observed instability establishes that adaptive thresholds, selection,
  or risk management are necessary for sustained profitability.
- unit_of_analysis: proposed intervention strategy.
- denominator: no common prospective intervention experiment for these distinct
  recommendations.
- comparison_set: largely untested recommendations versus static initial design.
- Observation-level leakage: recommendations follow observed outcomes.
- Researcher-level adaptation / holdout reuse: high; no independent validation.
- Dependencies: C10, C12-C14 (`necessary`); C23-C24 (`corroborative`, not
  sufficient because the refined package changes several components).
- IECS: D10 + I5 + S7 + R5 + T5 = **32/100**.
- PTS: 6 + 13 + 16 + 8 + 9 = **52/100**.
- Status/direct-use boundary: hypothesis-generating only. Detection does not
  establish the economically optimal response.
- missing_link: isolated, frozen interventions on untouched data.
- validation_test: factorial intervention study with common pairs/horizons.
- project_testability: possible only after separate researcher decision.
- relevant_project_stage: VIII-D, deferred.

### Claim CHEN2025-C16 - rolling ratio Z-score operationalizes deviations

- claim_evidence_mode: empirical
- Claim: A trailing ratio mean and standard deviation produce a mechanical
  Z-score used for entry/exit signals.
- unit_of_analysis: pair-day.
- denominator: observed eligible pair-days; counts not fully reported.
- comparison_set: Z-score states relative to thresholds.
- Observation-level leakage: rolling window is causal in principle; same-close
  signal/execution timing is not specified.
- Researcher-level adaptation / holdout reuse: parameters are evaluated in sample.
- Dependencies: C04 (`necessary`); C16 -> C17-C21 (`necessary`).
- IECS: D19 + I16 + S14 + R12 + T14 = **75/100**.
- PTS: 8 + 15 + 18 + 15 + 12 = **68/100**.
- Status/direct-use boundary: usable procedural precedent, not validation of the
  project's rolling residual normalization.
- missing_link: exact lookback length in all initial-strategy calculations and
  next-observation execution.
- validation_test: executable signal timeline.
- project_testability: conceptually related to Stage IV, method differs.
- relevant_project_stage: no change to frozen core.

### Claim CHEN2025-C17 - lower entry thresholds increase opportunities

- claim_evidence_mode: empirical
- Claim: In the source backtest, lowering entry thresholds increases trading
  frequency/opportunity.
- unit_of_analysis: pair-day signal/trade and daily portfolio return.
- denominator: same 30 selected pairs; trade counts by threshold not fully shown.
- comparison_set: thresholds 2.0, 1.8, 1.6, 1.4, 1.2 in Table 2; detailed 2.0
  versus 1.5 portfolios.
- Observation-level leakage: threshold is mechanical; evaluation sample reused.
- Researcher-level adaptation / holdout reuse: no prespecification or independent
  validation documented.
- Dependencies: C16 (`necessary`).
- IECS: D18 + I17 + S15 + R13 + T12 = **75/100**.
- PTS: 7 + 14 + 17 + 12 + 10 = **60/100**.
- Status/direct-use boundary: usable descriptive frequency result only.
- missing_link: exact trade counts and independent threshold protocol.
- validation_test: preregister threshold grid and report opportunity counts.
- project_testability: only as separate robustness.
- relevant_project_stage: future robustness decision.

### Claim CHEN2025-C18 - lower thresholds improve transferable profitability

- claim_evidence_mode: empirical
- Claim: Lower thresholds produce a transferable improvement in profitability
  and Sharpe.
- unit_of_analysis: daily 30-pair portfolio return.
- denominator: one reused 2000-2024 evaluation sample.
- comparison_set: multiple thresholds and two allocation methods.
- Observation-level leakage: no direct future use identified.
- Researcher-level adaptation / holdout reuse: threshold search reuses the same
  data; no untouched validation or multiple-testing correction.
- Dependencies: C16-C17 (`necessary`); C20-C22 (`contextual`).
- IECS: D16 + I9 + S11 + R8 + T7 = **51/100**.
- PTS: 6 + 13 + 16 + 9 + 9 = **53/100**.
- Status/direct-use boundary: source-sample sensitivity only; not a preferred
  project parameter.
- missing_link: independent parameter validation with costs.
- validation_test: development/held-out threshold selection.
- project_testability: possible only after separate robustness decision.
- relevant_project_stage: not frozen VIII-A.

### Claim CHEN2025-C19 - exit rules are heuristic and ambiguously worded

- claim_evidence_mode: empirical
- Claim: The initial +0.75/-0.5 asymmetric exits are attributed to Avellaneda
  and Lee, but their ETF-specific justification and directional wording are not
  established; the later refined strategy instead uses symmetric `|Z|<0.75`.
- unit_of_analysis: trade exit rule.
- denominator: all eligible trades, counts not reported by exit condition.
- comparison_set: asymmetric initial rule versus symmetric refined rule.
- Observation-level leakage: exact close/execution timing is missing.
- Researcher-level adaptation / holdout reuse: refined rule follows earlier results.
- Dependencies: C16 (`necessary`); C19 -> C21 (`contextual`).
- IECS: D19 + I12 + S9 + R8 + T11 = **59/100**.
- PTS: 7 + 13 + 17 + 10 + 12 = **59/100**.
- Status/direct-use boundary: usable as a documented source uncertainty, not ETF
  validation of either threshold.
- missing_link: exact precedent mapping and executable exit condition.
- validation_test: code/author clarification and prespecified exit comparison.
- project_testability: not relevant to frozen project rules.
- relevant_project_stage: future execution robustness.

### Claim CHEN2025-C20 - allocation comparisons change economic exposure

- claim_evidence_mode: empirical
- Claim: Equal shares and equal capital do not hold gross/net exposure constant;
  their PnL and risk metrics are therefore not pure sizing-method comparisons.
- unit_of_analysis: pair trade and aggregated 30-pair portfolio-day.
- denominator: $1 million nominal target per pair; actual equal-share leg notionals
  differ, and aggregate active capital varies.
- comparison_set: equal share count versus $500,000 per leg.
- Observation-level leakage: no future use issue; fill timing missing.
- Researcher-level adaptation / holdout reuse: both methods assessed on same data.
- Dependencies: C16 (`contextual`); C20 -> C18, C21-C22 (`contextual`).
- IECS: D19 + I17 + S15 + R12 + T13 = **76/100**.
- PTS: 6 + 13 + 17 + 10 + 10 = **56/100**.
- Status/direct-use boundary: established accounting limitation; portfolio and
  pair results must be labeled separately.
- missing_link: executed gross/net exposure and capital-normalized returns.
- validation_test: unit-gross common-exposure comparison.
- project_testability: yes conceptually; frozen core already normalizes exposure.
- relevant_project_stage: no change required.

### Claim CHEN2025-C21 - headline economics do not establish executable net returns

- claim_evidence_mode: empirical
- Claim: Headline 30-pair performance excludes transaction costs and does not
  comprehensively model bid-ask, borrow/short availability, slippage, market
  impact, rebalancing, or ETF-liquidity heterogeneity.
- unit_of_analysis: simulated trade/portfolio-day.
- denominator: all simulated trades, trade counts incompletely reported.
- comparison_set: gross simulated results; no net executable comparator.
- Observation-level leakage: same-close fills are unspecified.
- Researcher-level adaptation / holdout reuse: thresholds repeatedly evaluated.
- Dependencies: C16, C19-C20 (`contextual`); C21 -> C18, C24-C25 (`contextual`).
- IECS: D20 + I19 + S17 + R15 + T16 = **87/100** for the omission finding.
- PTS: 8 + 14 + 18 + 13 + 14 = **67/100**.
- Status/direct-use boundary: established limitation. Qualitative friction
  discussion is not empirical cost control.
- missing_link: executable delayed fills and full trading frictions.
- validation_test: quote/borrow-aware net simulation.
- project_testability: no with current datasets.
- relevant_project_stage: future execution research.

### Claim CHEN2025-C22 - key performance reporting is internally inconsistent

- claim_evidence_mode: empirical
- Claim: Table 4 has shifted/impossible columns; surrounding prose often quotes
  Table 3 equal-share numbers; equal-capital maximum recovery is inconsistently
  stated as 11.01 versus 7.23 years.
- unit_of_analysis: table cell/prose metric attribution.
- denominator: Tables 3-4 and surrounding portfolio summaries.
- comparison_set: equal-share versus equal-capital metrics.
- Observation-level leakage: not applicable; numerical traceability is impaired.
- Researcher-level adaptation / holdout reuse: not applicable.
- Dependencies: none; C22 -> C18, C20-C21 (`contextual`).
- IECS: D20 + I20 + S20 + R19 + T20 = **99/100**.
- PTS: 8 + 12 + 14 + 10 + 8 = **52/100**.
- Status/direct-use boundary: established inconsistency; do not silently repair
  Table 4 or rely on affected pair-level equal-capital values.
- missing_link: corrected authoritative table and metric labels.
- validation_test: publisher/author correction or reproducible code.
- project_testability: no.
- relevant_project_stage: source limitation only.

### Claim CHEN2025-C23 - the refined design tests a bundled adaptive package

- claim_evidence_mode: empirical
- Claim: The later design jointly changes universe, automated monthly selection,
  lookback, Top-5 rule, thresholds, allocation, and VIX direction, so it tests a
  bundled package rather than an isolated adaptive mechanism.
- unit_of_analysis: month/pair and portfolio-day, 2012-2024.06.
- denominator: 190 candidates monthly, up to five selected; Table 8 reports
  55.4% in-position time, while capital employed varies through time.
- comparison_set: dynamic package versus capital-scaled SPY, not an ablated static
  pairs strategy.
- Observation-level leakage: trailing 200-day/expanding VIX rules appear causal;
  exact fills/costs remain missing and Fig. 9 has a 2026 caption inconsistency.
- Researcher-level adaptation / holdout reuse: explicitly refined “based on the
  analysis of results”; no independent holdout.
- Dependencies: C11, C16 (`contextual`); C23 -> C24-C25 (`necessary`).
- IECS: D20 + I13 + S15 + R9 + T10 = **67/100**.
- PTS: 5 + 10 + 16 + 7 + 8 = **46/100**.
- Status/direct-use boundary: usable description of a source-sample package, not
  causal evidence for any single component.
- missing_link: static-pairs, selection, VIX, and threshold ablations.
- validation_test: frozen factorial design on untouched data.
- project_testability: only through separately approved VIII-D.
- relevant_project_stage: VIII-D, deferred.

### Claim CHEN2025-C24 - refined package reports strong source-sample diversification

- claim_evidence_mode: empirical
- Claim: The refined package reports Sharpe 0.81, negative SPY beta/correlation,
  and a 1.22 Sharpe for a 50/50 blend on 2012-2024.06.
- unit_of_analysis: daily strategy/benchmark return and monthly rebalanced blend.
- denominator: source backtest 2012-2024.06; exact daily N not stated.
- comparison_set: dynamic package, average-capital-scaled SPY, and 50/50 blend.
- Observation-level leakage: causal indicator construction is plausible, but
  costs/fills and caption horizon inconsistency remain.
- Researcher-level adaptation / holdout reuse: package follows observed analysis;
  no untouched validation.
- Dependencies: C23 (`necessary`); C21 (`contextual`).
- IECS: D18 + I9 + S13 + R7 + T8 = **55/100**.
- PTS: 5 + 10 + 16 + 7 + 9 = **47/100**.
- Status/direct-use boundary: usable with strong source-sample/bundling caveats;
  not production or A-share evidence.
- missing_link: independent validation, cost model, and component ablations.
- validation_test: locked later-period replication.
- project_testability: not under frozen VIII-A-C.
- relevant_project_stage: optional VIII-D after separate decision.

### Claim CHEN2025-C25 - adaptive package/general recommendations transfer broadly

- claim_evidence_mode: empirical
- Claim: The source establishes that adaptive selection, thresholds, risk
  scaling, or regime switching are generally necessary and profitable.
- unit_of_analysis: external strategy/market.
- denominator: no independent external sample.
- comparison_set: source's selected ETF designs only.
- Observation-level leakage: some filters are sequential, but execution remains
  incomplete.
- Researcher-level adaptation / holdout reuse: recommendations and refined
  package arise after source-sample analysis.
- Dependencies: C15, C23-C24 (`necessary`); C21 (`contextual`).
- IECS: D9 + I4 + S7 + R4 + T4 = **28/100**.
- PTS: 4 + 8 + 14 + 6 + 7 = **39/100**.
- Status/direct-use boundary: **hypothesis-generating only**; no transfer to
  A-share individual stocks or Stage VIII without a separate decision.
- missing_link: preregistered external validation and isolated interventions.
- validation_test: held-out market/industry factorial replication.
- project_testability: only after VIII-A-C and explicit authorization.
- relevant_project_stage: optional VIII-D.

## Performance-statistics and threshold audit

- Table 2 compares 2.0, 1.8, 1.6, 1.4, and 1.2; detailed portfolio tables use
  2.0 and 1.5; the refined package uses 1.65. No independent threshold-validation
  sample or multiple-testing adjustment is reported.
- Daily t-statistics do not address serial dependence from overlapping/ongoing
  positions; the paper does not document HAC adjustment.
- JB p-values of zero and high kurtosis diagnose non-normality, further limiting
  simple t-stat interpretation.
- Sharpe assumes risk-free rate zero. Over the long 2000-2024 sample this can
  materially affect interpretation.
- Pair-level results, 30-pair portfolio results, and the later dynamic portfolio
  use different denominators and must not be interchanged.

## Contradiction Ledger

| Contradiction ID | Type | Source locations | Conflicting statements | Affected Claim IDs | Resolution status | Impact on interpretation |
|---|---|---|---|---|---|---|
| CHEN2025-X01 | methodological terminology | p. 471 and methodology pp. 468-469 | “Johansen cointegration test as defined by the Engle-Granger 2-Step method” conflicts with distinct Johansen/EG procedures and explicit ratio-ADF operations | C08-C14 | author/code clarification required | eligibility implementation cannot be inferred beyond explicit ratio-ADF passages |
| CHEN2025-X02 | table layout/numerical attribution | Table 4 pp. 473-475 versus Table 3 and surrounding prose | Table 4 columns are shifted (e.g., Sharpe repeated as drawdown; negative drawdowns placed under recovery columns), while prose in the equal-capital section often repeats equal-share Table 3 values | C20-C22 | authoritative correction required | pair-level equal-capital metrics are not reliably traceable |
| CHEN2025-X03 | numerical denominator/label | p. 475 portfolio discussion | baseline equal-capital maximum recovery is stated as 11.01 years, then threshold comparison describes a change from 7.23 to 11.01 | C18, C20, C22 | unresolved | maximum-recovery comparison cannot be cited reliably |
| CHEN2025-X04 | temporal caption | Fig. 9 caption/axis p. 485 versus 2012-2024.06 dynamic sample and 2025 publication | VIX regime is labeled 2012-2026 although reported backtest ends 2024.06 | C23-C24 | likely caption/axis error; authoritative correction required | does not by itself invalidate the reported period, but prevents assuming post-2024 data were legitimately evaluated |
| CHEN2025-X05 | rule wording | initial closing rules p. 468 | “close short when Z falls to above 0.75” and “close long when Z rises to below -0.5” use direction/inequality wording that is not operationally unambiguous | C16, C19 | code/author clarification required | exact initial exit execution cannot be reproduced |

## Dependency propagation

| Major conclusion | Necessary dependencies | Corroborative dependencies | Weakest material dependency | Propagates? | Independent rescue? |
|---|---|---|---|---|---|
| Ratio can replace general EG | C04-C05 | C06 | no systematic comparison | yes | no |
| Relationships are time varying | C09-C10 | C03 | incomplete monthly matrix/test ambiguity | moderate | pharma independently supports time variation, not ETF estimates |
| Stability changes exposure | C11-C12 | none | exact execution timestamp | limited | mechanical gate establishes direction |
| Stability causes profitability | C12-C13 | C09-C10 | endogenous exposure duration | decisive | no common-horizon source evidence |
| Lower thresholds improve transferable economics | C16-C18 | none | reused parameter-search sample and costs | decisive | no |
| Allocation changes risk-adjusted results | C20 | none | Table 4 corruption | decisive for pair-level values | aggregate prose provides only limited support |
| Adaptive strategies are necessary | C12-C15, C23-C24 | none | no isolated prospective intervention | decisive | pharma VI-C cautions rather than rescues |
| Refined package generalizes | C23-C25 | none | post-analysis bundling/no holdout | decisive | no |

## Relation to Ti, Brunetti, and frozen pharma evidence

- Ti and Chen both distinguish model/statistical diagnostics from trading, but
  Ti's convergence filter and Chen's monthly stationarity gate are different
  interventions. Neither proves a transferable optimal response to instability.
- Brunetti freezes downstream screening while comparing rankings; Chen's initial
  30-pair selection is manual/economic and incompletely defined. Chen's later
  20-ETF design is algorithmic but changes many components simultaneously.
- Pharma and Chen both observe limited/time-varying persistence. Pharma Stage II
  keeps pairs fixed during OOS, so persistence is an outcome rather than a gate.
- Pharma Stage IV shows positive economics can coexist with low full-window
  survival. This weakens any automatic stability-equals-profit interpretation.
- Pharma Stage VI-C found permanent deactivation worsened economics. It does not
  directly refute Chen's monthly revalidation because the interventions differ;
  it independently establishes the missing logical bridge from detection to
  optimal action.

## Stage VIII relevance and direct-use boundaries

- Legitimate motivation: persistence may vary over time; measure statistical
  persistence and economic usefulness separately.
- External validation should not automatically gate trading on the outcome being
  explained, otherwise exposure-duration endogeneity follows.
- Cross-asset ETF examples do not establish cross-industry individual-equity
  generalization.
- Monthly revalidation, ratio spreads, threshold searches, VIX switching, or
  adaptive interventions are not imported into frozen VIII-A-C. Every such
  suggestion **requires a separate researcher decision**.

## Paper synthesis

### Strongest usable claims

- C05: ratio stationarity is nested within, not equivalent to, unrestricted
  cointegration.
- C08: source terminology/implementation is unclear.
- C12: monthly stationarity directly gates opportunity duration.
- C21-C22: headline costs and equal-capital table reporting are incomplete.

### Usable with limitations

- C02-C04, C06, C09-C13, C16-C17, C19-C20, and C23-C24 within their explicitly
  selected sample, endogenous horizon, and source-reporting boundaries.

### Hypothesis-generating / requiring validation

- C15, C18, and C25; alternative thresholds, adaptive responses, and external
  transfer require independent validation.

### Unsupported

- C07 as general ratio/Engle-Granger substitutability.
- C14 as an independently identified causal stability-profitability effect.
- Any direct claim that the selected 30 pairs represent ETFs generally.

### Methods worth borrowing

- Causal trailing-window eligibility construction; explicit reporting of pair
  survival duration; separate allocation accounting; capital-scaled benchmarking;
  and explicit instability diagnostics.

### Methods not justified for transfer

- Unit-beta ratio substitution, manual outcome-unclear pair selection,
  endogenous eligibility for causal persistence claims, same-sample threshold
  choice, uncosted headline returns, or bundled post-analysis adaptation.

### Stage VIII evidence gaps

- Fixed ex-ante industry/pair selection; common exposure horizons; unrestricted
  hedge ratios; independent parameter validation; costs; point-in-time universe;
  portfolio accounting; and held-out cross-industry individual-equity evidence.

## Validation checklist

- 25 unique Claim IDs.
- All typed dependency references resolve.
- IECS arithmetic checked; range 28-99.
- PTS arithmetic checked; range 39-90.
- Five unique contradiction IDs.
- Major conclusions and Stage VIII direct-use boundaries traceable.
- Source SHA-256 matches bibliography.
