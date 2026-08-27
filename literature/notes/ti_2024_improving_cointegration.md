# Paper: TI2024

```yaml
schema_version: v2
migration_origin: v1
migration_type: structural_only
assessment_changed: false
migration_date: 2026-08-27
```

The original claim wording, Claim IDs, IECS/PTS scores, statuses, use
boundaries, evidence conclusions, and substantive dependency graph below are
preserved. Schema-v2 fields are supplied in the migration overlay; this is not
a reassessment. The pre-migration canonical assessment checksum was
`03ced453e43984fd62532764585de7e5f79dcec069a654aac465520ccdecae4c`.

## Admission audit

- Complete full text reviewed: Yes - all 29 PDF pages, including the appendix,
  footnotes, eight figures, five tables, declarations, and references.
- Stable full-text source: DOI `10.1007/s10614-023-10539-4`; local authorized
  copy at the path recorded in `bibliography.yaml`.
- Date full text accessed: 2026-08-26
- Reviewer: Codex, for researcher review
- Full-text availability status: open full text / authorized local copy
- Admission notes: title, ordered authors, venue, DOI, page range, and SHA-256
  match the bibliography record. PDF SHA-256:
  `ac3dfe35c81d451e02effb2bc21ab76814ab9424ef23b3ed632c3d34b7d81087`.

## Paper-level metadata

### Bibliographic information

- Evidence Register ID: `TI2024`
- Full citation: Ti, Y.-W., Dai, T.-S., Wang, K.-L., Chang, H.-H., and Sun,
  Y.-J. (2024). "Improving Cointegration-Based Pairs Trading Strategy with
  Asymptotic Analyses and Convergence Rate Filters." *Computational Economics*,
  64, 2717-2745.
- Authors: Yen-Wu Ti; Tian-Shyr Dai; Kuan-Lun Wang; Hao-Han Chang; You-Jia Sun
- Year: 2024
- Journal / working-paper series: *Computational Economics*
- Volume / issue / pages: Volume 64, pages 2717-2745
- DOI: `10.1007/s10614-023-10539-4`
- Stable full-text source: <https://link.springer.com/article/10.1007/s10614-023-10539-4>
- Date full text accessed: 2026-08-26
- Full-text availability status: open full text / local copy
- Publication status: peer reviewed

### Research context

- Central research question: Whether VECM specification selection,
  model-implied asymptotic spread moments, convergence filtering, residual
  diagnostics, and integer trading ratios improve an intraday cointegration PTS.
- Market(s): Taiwan Stock Exchange.
- Country / region: Taiwan.
- Asset class: listed equities.
- Security universe: constituents of the 0050 and 0051 ETFs; the paper does not
  supply a point-in-time constituent-history audit.
- Industry scope: broad large- and mid-cap ETF constituents, not industry
  restricted.
- Sample period: 2015-2018.
- Data frequency: transaction ticks aggregated to one-minute VWAPs; a two-minute
  sensitivity is reported.
- Data source: Taiwan Stock Exchange raw transaction data.
- Approximate sample size: the paper states about 3,000 trading opportunities
  per year and about 30,000 over four years, but reported trade totals vary by
  specification. Table 1 reports an anomalous 28,845 asymptotic-mean trades in
  2018 while Table 2 reports 2,884 for the apparently corresponding setup.
- Formation-period design: first 150 minutes of each trading day (100-minute
  sensitivity); one-minute log-VWAP series.
- OOS / trading-period design: remaining 120 minutes of the same day; positions
  force-closed before day end.
- Pair-selection procedure: stock-level integration screen, BIC lag selection,
  residual diagnostics, Johansen trace tests over deterministic specifications,
  LRT model choice, determinant/stability screen, convergence filter, and
  integer-ratio adjustment.
- Spread / relationship definition: Johansen/VECM cointegrating combination of
  two intraday log-price processes.
- Stationarity / cointegration method: Johansen rank tests; a described
  stock-level "ADF" screen is citation- and null-inconsistent (Claim TI2024-C20).
- Trading signal: open at model-implied mean plus/minus 1.5 asymptotic standard
  deviations; close at the mean; force-close at day end.
- Execution convention: the paper describes tick-data execution after the
  intraday formation interval but does not give a complete quote/latency/fill
  protocol.
- Transaction-cost treatment: 0.15% intraday cost, described as a 50% discount
  from 0.3%; worked example includes securities transaction tax. Slippage and
  market impact are motivated but not comprehensively modeled.
- Main econometric/statistical methods: VAR/VECM, BIC, Johansen trace test,
  likelihood-ratio tests, Jarque-Bera and portmanteau diagnostics, asymptotic
  moment derivation, deterministic convergence-time calculation, and backtests.
- Robustness procedures: annual reporting, monthly Sharpe plot, simulated-price
  illustration, 100- versus 150-minute formation, one- versus two-minute
  sampling, and multiple model-selection comparisons.
- Multiple-testing treatment: none reported for the many stock pairs,
  specifications, annual comparisons, or threshold inspection.

## Logic-Chain Overview

```text
TI2024-C01 VECM/I(1)/cointegration premises
    -> TI2024-C02 stable companion dynamics
       -> TI2024-C03 asymptotic conditional mean
       -> TI2024-C04 asymptotic conditional variance
       -> TI2024-C08 sample and asymptotic levels are distinct objects
          -> TI2024-C09 asymptotic level better tracks the studied spreads
             -> TI2024-C10 asymptotic thresholds improve studied backtests
       -> TI2024-C11 convergence time is constructible
          -> TI2024-C12 faster model convergence may indicate easier closure
             -> TI2024-C13 cutoff 6 defines the implemented filter
                -> TI2024-C14 filter improves studied performance

TI2024-C05 two-step deterministic-specification procedure
    -> TI2024-C06 selected specification is claimed to fit better
       -> TI2024-C07 two-step selection improves studied performance

TI2024-C15 residual diagnostics remove poorly specified calibrations
    -> TI2024-C18 combined design is claimed superior
TI2024-C16 integer-ratio approximation improves implementability
    -> TI2024-C17 integer adjustment preserves/improves economic performance
       -> TI2024-C18
TI2024-C19 duration/frequency comparisons
    -> TI2024-C18 (limited support for design sensitivity)

TI2024-C20 unit-root-screen description is internally inconsistent
    -| weakens empirical identification for C06, C07, C09, C10, C14, C15, C18
```

### Logic-chain notes

- Branches: (A) VECM premises and stability; (B) deterministic-model selection;
  (C) asymptotic mean/variance; (D) sample versus asymptotic moments; (E)
  convergence construction; (F) performance-selected filtering; (G) integer
  ratios; (H) diagnostics; (I) economic outcomes; and (J) external claims.
- Explicit assumptions: I(1) log prices, finite-order VAR/VECM, positive
  cointegration rank, specified deterministic term and lag order, iid Gaussian
  innovations with positive-definite covariance, and eigenvalue/determinant
  stability (`C01-C04`).
- Unstated but necessary assumptions: estimated matrices adequately represent
  population dynamics during the trading interval; estimation error does not
  materially change moments, convergence time, or rank; constituent/data
  selection is temporally valid; and described fills/costs are attainable.
- Apparent unsupported transitions: better likelihood fit (`C06`) does not by
  itself imply better trading (`C07`); model-implied level difference (`C08`)
  does not establish statistical sample-mean bias (`C09`); deterministic
  convergence time (`C11`) does not itself identify realized profitability
  (`C12-C14`); and integer feasibility (`C16`) does not establish incremental
  profitability (`C17`).

## Claim records

## Schema-v2 structural migration overlay

This overlay is part of every claim record below. It normalizes fields without
changing the historical assessment. The legacy IECS components remain the
authoritative numerical components. For theoretical and mixed claims,
`v2 component mapping = not rescored`; no theoretical-component numbers were
fabricated. For empirical claims, the legacy Directness, Identification,
Statistical Support, Robustness, and Temporal Integrity components are already
compatible with the v2 empirical framework and remain unchanged.

### Evidence mode and IECS-framework mapping

| Claim ID | claim_evidence_mode | v2 mapping and structural note |
|---|---|---|
| TI2024-C01 | theoretical | Legacy components preserved; v2 theoretical mapping not rescored. Assumption clarity maps to the stated I(1)/VECM premises; logical validity and mathematical completeness to the conditional deduction; parameter/estimation bridge to estimated-rank limitations; scope discipline to the source boundary. |
| TI2024-C02 | theoretical | Legacy components preserved; v2 theoretical mapping not rescored. Assumption clarity and logical validity concern the determinant/eigenvalue condition; completeness concerns the cited lemmas; estimation bridge concerns the undisclosed empirical cutoff; scope discipline remains conditional. |
| TI2024-C03 | theoretical | Legacy components preserved; v2 theoretical mapping not rescored. Assumptions are C01-C02 and a known deterministic term; validity/completeness concern Theorem 1; the estimation bridge is parameter uncertainty; scope is conditional VECM theory. |
| TI2024-C04 | theoretical | Legacy components preserved; v2 theoretical mapping not rescored. Assumptions include iid innovations; validity/completeness concern the variance derivation; the estimation bridge is covariance/parameter uncertainty; scope remains conditional. |
| TI2024-C05 | empirical | Existing empirical components retained. The claim directly records the implemented model-selection procedure rather than deriving a theorem. |
| TI2024-C06 | empirical | Existing empirical components retained. It evaluates the source's statistical-fit interpretation. |
| TI2024-C07 | empirical | Existing empirical components retained. It records annual backtest comparisons. |
| TI2024-C08 | theoretical | Legacy components preserved; v2 theoretical mapping not rescored. Assumption clarity concerns the two estimands; validity is their conceptual distinction; completeness and estimation bridge delimit any bias claim; scope discipline prevents generic extrapolation. |
| TI2024-C09 | empirical | Existing empirical components retained. It relies on plotted and trading summaries. |
| TI2024-C10 | empirical | Existing empirical components retained. It compares reported annual strategy metrics. |
| TI2024-C11 | theoretical | Legacy components preserved; v2 theoretical mapping not rescored. Assumptions are estimated VECM dynamics, initial state, asymptote, and epsilon; validity/completeness concern equation (9); the bridge is plug-in uncertainty; scope excludes realized hitting time. |
| TI2024-C12 | mixed | Legacy components preserved; v2 component mapping not rescored. The claim combines a model-based expected-convergence mechanism with an empirical implication for normal closure/profit. Future optional decomposition could separate those parts; no new Claim ID is created here. |
| TI2024-C13 | empirical | Existing empirical components retained. It records an outcome-selected cutoff from 2017. |
| TI2024-C14 | empirical | Existing empirical components retained. It evaluates the reported filter-performance conclusion. |
| TI2024-C15 | empirical | Existing empirical components retained. It compares filtered and unfiltered calibrations/trades. |
| TI2024-C16 | empirical | Existing empirical components retained. It records the implemented institutional/lot-ratio procedure and worked example. |
| TI2024-C17 | empirical | Existing empirical components retained. It audits an economic claim lacking a direct ablation. |
| TI2024-C18 | mixed | Legacy components preserved; v2 component mapping not rescored. It combines empirical package results with a generalized superiority/transfer inference. Future optional decomposition is flagged. |
| TI2024-C19 | mixed | Legacy components preserved; v2 component mapping not rescored. It combines observed sensitivity results with a causal test-power interpretation. Future optional decomposition is flagged. |
| TI2024-C20 | empirical | Existing empirical components retained. It is a direct textual/internal-consistency audit of the reported stock-level screen. |

Classification totals: 6 theoretical, 11 empirical, and 3 mixed claims.

### Empirical-record fields and split temporal integrity

For theoretical-only claims C01-C04, C08, and C11, `unit_of_analysis`,
`denominator`, and `comparison_set` are not applicable to the conditional
theorem/concept claim. Their theorem-level temporal limits remain in the
historical records.

| Claim ID | unit_of_analysis | denominator | comparison_set | observation-level leakage | researcher-level adaptation / holdout reuse |
|---|---|---|---|---|---|
| TI2024-C05 | daily pair calibration/model-selection procedure | not explicitly recorded in v1 review | Models 1, 2, and 3 under the two-step procedure | Formation-period selection; no within-trade future use identified | repeated specification evaluation; no independent holdout recorded |
| TI2024-C06 | selected VECM specification / reported strategy setup | not explicitly recorded in v1 review | two-step versus narrow-to-broad and fixed Model 3 | formation selection precedes trading | full-sample specification evaluation; better fit inferred partly from economic outcomes |
| TI2024-C07 | reported annual strategy outcome | 2015-2018 annual results; trade counts/composition differ by setup | two-step, narrow-to-broad, and fixed Model 3 | no same-trade look-ahead identified | same four-year sample repeatedly evaluates the procedures; no external holdout |
| TI2024-C09 | spread example and normal-close/trading summary | Table 1 trade totals, including the unresolved 2018 count | asymptotic versus formation-sample level | formation moments precede trading | repeated sample evaluation; no independent validation |
| TI2024-C10 | annual strategy outcome | 2015-2018 annual trade sets, which differ across setups | asymptotic- versus sample-moment thresholds | within-day formation/trading split is present | independent holdout and preregistration absent |
| TI2024-C12 | pair/trading opportunity under a convergence score | not explicitly recorded in v1 review | faster versus slower model-implied convergence | score can be formed without future observations | evaluation shares the design sample and precedes later cutoff inspection |
| TI2024-C13 | 2017 convergence-time bin / cutoff decision | not explicitly recorded in v1 review | performance around `tc=6` | no within-trade look-ahead identified | material realized-2017 outcome tuning and retroactive 2015-2018 use |
| TI2024-C14 | annual model/filter strategy | trade sets by year/model; exact denominator not explicitly recorded in v1 review | filtered versus unfiltered, across model-selection variants | formation/trading separation exists | material outcome-selected cutoff and repeated-sample evaluation |
| TI2024-C15 | calibration/trade admitted by residual diagnostics | filtered and unfiltered trade counts differ drastically; exact values not normalized in v1 | diagnostic-filtered versus unfiltered setups | tests occur in formation according to the flowchart | repeated full-sample evaluation; no independent validation |
| TI2024-C16 | proposed lot-ratio implementation / worked trade | one worked example; full implementation denominator not explicitly recorded in v1 | continuous price-scaled weights versus simple integer approximation | formation/entry prices are used; exact fill timing incomplete | no outcome-selected ratio rule identified in v1 review |
| TI2024-C17 | adjusted trading package / claimed incremental effect | no dedicated paired-ablation denominator | integer-adjusted versus unadjusted implementation | no direct future use identified | no isolated comparator or independent holdout |
| TI2024-C18 | annual combined strategy package | 2015-2018 annual, partially bundled trade sets | combined proposed design versus reported comparators | no within-trade future use identified | same sample used for development and final evaluation; material tuning/reuse |
| TI2024-C19 | annual duration/frequency sensitivity | Table 5 annual results; exact trade denominator not explicitly recorded in v1 | 150 versus 100 minutes; one- versus two-minute sampling | no same-trade leakage identified | same-sample robustness comparison; no external holdout |
| TI2024-C20 | stock-level integration-screen description | not applicable to the narrow consistency finding | ADF wording/citation versus KPSS source and stated screening purpose | not itself leakage, but clouds which stocks enter each daily pair universe | actual implementation cannot be recovered from the v1 evidence/source record |

Empirical denominator fields are substantively populated for 8 of 14 empirical
or mixed claims (C07, C09-C10, C14-C15, C17-C19); 6 retain an explicit
`not explicitly recorded in v1 review` qualification in whole or in part.

### Typed dependency overlay

No edge is newly added to or removed from the legacy graph. “Necessary” means
the downstream claim requires the dependency as framed; “corroborative” means
it strengthens but cannot establish the conclusion; “contextual” constrains
interpretation. No legacy edge was asserted to be sufficient by itself.

| Claim ID | typed dependencies | typed downstream edges |
|---|---|---|
| TI2024-C01 | none | C01 -> C02, C03, C04, C08, C11: contextual premise; C01 -> C15, C19: contextual |
| TI2024-C02 | C01 -> C02: necessary | C02 -> C03, C04, C11: necessary |
| TI2024-C03 | C01, C02 -> C03: necessary | C03 -> C08, C11: necessary; C03 -> C09-C10: contextual |
| TI2024-C04 | C01, C02 -> C04: necessary | C04 -> C10: contextual; C04 -> C18: corroborative |
| TI2024-C05 | C01 -> C05: contextual | C05 -> C06-C07: necessary |
| TI2024-C06 | C05 -> C06: necessary; C15 -> C06: corroborative; C20 -> C06: contextual | C06 -> C07: necessary |
| TI2024-C07 | C05-C06 -> C07: necessary; C15 -> C07: corroborative; C20 -> C07: contextual | C07 -> C18: corroborative |
| TI2024-C08 | C03 -> C08: necessary | C08 -> C09-C10: necessary |
| TI2024-C09 | C03, C08 -> C09: necessary; C15 -> C09: corroborative; C20 -> C09: contextual | C09 -> C10: necessary |
| TI2024-C10 | C03-C04, C08-C09 -> C10: necessary; C15 -> C10: corroborative; C20 -> C10: contextual | C10 -> C18: corroborative |
| TI2024-C11 | C02-C03 -> C11: necessary | C11 -> C12-C14: necessary |
| TI2024-C12 | C11 -> C12: necessary | C12 -> C13-C14: necessary |
| TI2024-C13 | C11-C12 -> C13: necessary | C13 -> C14: necessary |
| TI2024-C14 | C11-C13 -> C14: necessary; C15 -> C14: corroborative; C20 -> C14: contextual | C14 -> C18: corroborative |
| TI2024-C15 | C01 -> C15: contextual; C20 -> C15: contextual | C15 -> C06-C07, C09-C10, C14, C18: corroborative |
| TI2024-C16 | none | C16 -> C17: necessary; C16 -> C18: corroborative |
| TI2024-C17 | C16 -> C17: necessary | C17 -> C18: corroborative |
| TI2024-C18 | C07, C10, C14-C17, C19 -> C18: corroborative; C20 -> C18: contextual | none |
| TI2024-C19 | C01 -> C19: contextual | C19 -> C18: corroborative |
| TI2024-C20 | none | C20 -> C06-C07, C09-C10, C14-C15, C18: contextual |

All 49 unique legacy dependency/downstream edges are structurally typed; zero
edges remain `unresolved legacy mapping`.

### Missing-link normalization

This table normalizes, without extending, each historical “Missing link /
confidence test” record.

| Claim ID | missing_link | validation_test | project_testability | relevant_project_stage |
|---|---|---|---|---|
| TI2024-C01 | integration/rank error rates and assumption sensitivity | simulation calibrated to the observed sample | partial | VIII-A/C formation-only diagnostics |
| TI2024-C02 | determinant threshold and finite-sample error | disclose threshold and evaluate estimation error | only after a separate decision | future daily analogue |
| TI2024-C03 | uncertainty bands for the asymptotic level | propagate model and parameter uncertainty | distinct analogue only | future Stage VIII decision |
| TI2024-C04 | dependent/heteroskedastic innovations and estimation error | covariance/parameter sensitivity | not under frozen VIII-A | future methodology decision |
| TI2024-C05 | executable procedure, critical values, rank frequencies | code-level reproduction and finite-sample simulation | only by separate decision | future specification comparison |
| TI2024-C06 | formation-only fit comparison on fixed pairs | likelihood/residual/predictive comparison | partial, not the same VECM claim | VIII-C only if separately frozen |
| TI2024-C07 | later locked Taiwan validation and common-universe attribution | paired validation on untouched period | not directly under current design | external validation |
| TI2024-C08 | estimand definition and finite-sample bias/MSE | direct bias/MSE analysis | partial conceptual comparison | future normalization decision |
| TI2024-C09 | paired level forecast errors and reconciled counts | common-opportunity confidence intervals | only after separate decision | future daily level comparison |
| TI2024-C10 | untouched period, reconciled trades, costs/fills, parameter uncertainty | locked paired strategy evaluation | distinct normalization test only | future Stage VIII decision |
| TI2024-C11 | epsilon and plug-in uncertainty | disclose epsilon and construct uncertainty interval | future comparison possible | future speed-measure work |
| TI2024-C12 | speed versus untouched closure/profit | formation-only calibration plot on unseen outcomes | requires new decision | potential VIII-C |
| TI2024-C13 | non-outcome-selected cutoff | development-only calibration then frozen holdout | conditional on explicit split/rule freeze | potential VIII-C |
| TI2024-C14 | frozen cutoff, later sample, full economics, paired common set | untouched validation and sensitivity | only after separate frozen decision | VIII-C; VIII-A unchanged |
| TI2024-C15 | locked diagnostics and common-pair/later sample | paired diagnostic-filter validation | only if separately frozen | potential VIII-C |
| TI2024-C16 | approximation error, participation, fill/impact model | execution-level implementation audit | low transferability | not current priority |
| TI2024-C17 | paired integer-ratio ablation | same-signal realistic-fill comparison | not current priority | none currently |
| TI2024-C18 | locked factorial ablation and external validation | independent market/frequency replication | hypotheses only | Stage VIII cannot be changed automatically |
| TI2024-C19 | known-rank test power and independent evaluation | simulation plus untouched trading sample | only as separately frozen robustness | later than VIII-A |
| TI2024-C20 | actual test statistic, null, rejection rule, code | author/code clarification | project cannot resolve source implementation | none |

### Contradiction Ledger

| Contradiction ID | Type | Source locations | Conflicting statements | Affected Claim IDs | Resolution status | Impact on interpretation |
|---|---|---|---|---|---|---|
| TI2024-X01 | numerical | Table 1 p. 2735 versus Table 2 pp. 2735-2736 | Table 1 reports 28,845 asymptotic-mean trades for 2018, while Table 2 reports 2,884 for the apparently corresponding setup | TI2024-C09, TI2024-C10 | unresolved; source clarification required | trade-level denominator and 2018 magnitude cannot be reconciled; source-scope directional comparison remains but must disclose the anomaly |
| TI2024-X02 | textual versus tabular | Table 3 and Fig. 8, pp. 2737-2740, versus the general textual claim | Fixed Model 3 Sharpe falls in every reported year after filtering, contradicting the claim that convergence filtering improves Sharpe regardless of model-selection method | TI2024-C14, TI2024-C18 | unresolved; source clarification required | prevents a model-invariant filtering conclusion; improvements are interaction-dependent and remain hypothesis-generating |

No additional contradiction was created during migration.

### Claim TI2024-C01 - Conditional VECM premise

**Claim.** If the two log-price processes are I(1), admit the stated finite-order
VECM with rank `r>0`, and satisfy its innovation and deterministic-term
assumptions, a cointegrating linear combination is I(0).

- **Claim type / role:** assumption; methodological premise; foundational.
- **Dependencies / downstream:** none; supports C02-C04, C08, C11.
- **Authors' evidence:** Sections 2.2-2.3, equations (1)-(2), pp. 2723-2725,
  drawing on Johansen (1995).
- **Inference:** assumption-based deduction, not empirical verification.
- **Alternatives / vulnerability:** misspecified integration order, structural
  change, wrong lag/deterministic specification, or non-Gaussian/dependent
  innovations can break the empirical bridge. Estimated rank is not population
  rank.
- **Empirical / temporal limits:** short 150-observation daily calibrations;
  no parameter-uncertainty propagation or multiple-testing correction. The
  theorem itself has no OOS leakage issue.
- **IECS:** Directness 16; Identification 17; Statistical Support 14;
  Robustness 15; Temporal Integrity 18; **total 80/100**. Strong conditional
  econometric premise, but empirical satisfaction is separate.
- **Missing link / confidence test:** report integration/rank error rates and
  sensitivity with simulation calibrated to the observed sample; our project
  can test partially with formation-only daily diagnostics (Stages VIII-A/C).
- **PTS:** 9+14+5+10+4 = **42/100**.
  Daily A-shares use Engle-Granger residual spreads, not intraday Johansen VECMs.
- **Use boundary:** Allowed as background that cointegration is conditional on
  specification. Caveat assumptions and estimation. Not allowed as evidence
  that our A-share pairs satisfy a VECM.
- **Pharma relationship:** partially supports the conceptual distinction;
  frozen Stages I-II empirically show limited OOS persistence.
- **Status:** Established for citation within source scope.

### Claim TI2024-C02 - Stable companion dynamics decay

**Claim.** Under the determinant/eigenvalue condition, powers of the relevant
companion matrix decay exponentially.

- **Type / role:** intermediate mathematical conclusion.
- **Dependencies / downstream:** C01; supports C03, C04, C11.
- **Evidence:** Lemmas 2-3, pp. 2725-2727, attributed to Hansen (2000).
- **Inference:** conditional deduction.
- **Vulnerability:** the empirical paper enforces the condition through an
  estimated determinant cutoff described only as "sufficiently small"; cutoff
  and estimation uncertainty are not reported.
- **Temporal audit:** no theorem-level leakage; estimated-screen implementation
  is underspecified.
- **IECS:** 19+19+16+16+19 = **89/100**.
- **Missing link:** disclose the determinant threshold and finite-sample error;
  our project could test a daily analogue only after a separate design decision.
- **PTS:** 8+12+4+12+3 = **39/100**.
- **Use boundary:** Allowed for the conditional mathematical result. Do not
  claim observed exponential decay or transfer to Engle-Granger spreads.
- **Pharma relationship:** not directly tested; phi/half-life are simpler
  persistence summaries, not the same companion-system quantity.
- **Status:** Established for citation within source scope.

### Claim TI2024-C03 - Asymptotic spread mean

**Claim.** Under C01-C02 and a time-invariant known deterministic term, the
conditional spread mean converges to the constant given in Theorem 1.

- **Type / role:** intermediate theoretical conclusion.
- **Dependencies / downstream:** C01-C02; supports C08-C11.
- **Evidence:** Theorem 1, equations (3)-(7), pp. 2727-2729.
- **Inference:** conditional deduction using population-form dynamics.
- **Vulnerability:** estimated coefficients are treated as the model inputs;
  uncertainty and structural instability are not propagated.
- **Temporal audit:** formation quantities precede intraday trading; theorem
  has no look-ahead, but stability into the trading interval is assumed.
- **IECS:** 18+18+16+15+19 = **86/100**.
- **Missing link:** finite-sample confidence bands for the level under model and
  parameter uncertainty; Stage VIII could only test a distinct daily analogue.
- **PTS:** 8+12+4+13+3 = **40/100**.
- **Use boundary:** Allowed as a conditional VECM result. Not allowed to call it
  the true equilibrium level for daily A-share residual spreads.
- **Pharma relationship:** not tested; Stage IV rolling location is empirical
  trailing normalization, not this model-implied asymptote.
- **Status:** Established for citation within source scope.

### Claim TI2024-C04 - Asymptotic spread variance

**Claim.** Under C01-C02 and iid innovations, the conditional spread variance
converges to the matrix expression in Theorem 1.

- **Type / role:** intermediate theoretical conclusion.
- **Dependencies / downstream:** C01-C02; supports C10 and C18.
- **Evidence:** Theorem 1 variance derivation, pp. 2728-2729.
- **Inference:** conditional deduction.
- **Vulnerability:** depends directly on iid covariance and known/adequately
  estimated parameters; no finite-sample uncertainty is incorporated.
- **Temporal audit:** no theorem-level leakage; OOS covariance stability is
  assumed, not established.
- **IECS:** 18+18+15+14+19 = **84/100**.
- **Missing link:** heteroskedastic/dependent-innovation and estimation-error
  sensitivity; not directly testable by frozen Stage VIII-A.
- **PTS:** 8+12+4+13+3 = **40/100**.
- **Use boundary:** Allowed only as conditional theory; not as evidence that its
  thresholds are calibrated in our market.
- **Pharma relationship:** not comparable to rolling sample scale in Stage IV.
- **Status:** Established for citation within source scope.

### Claim TI2024-C05 - Two-step deterministic-model selection

**Claim.** The proposed procedure tests Model 3 (unrestricted constant), then
Model 2 (restricted constant), then Model 1 (no constant) for positive rank and
uses nested LRTs at 5% among surviving specifications.

- **Type / role:** methodological premise / procedure.
- **Dependencies / downstream:** C01; supports C06-C07.
- **Evidence:** Section 3.3, Fig. 3, pp. 2729-2731; Appendix A, pp. 2741-2742.
  Model 3 rank zero drops the pair; Model 2 rank zero selects Model 3; Model 1
  rank zero triggers Model 2-vs-3 LRT; otherwise sequential LRTs select among all.
- **Inference:** direct procedural description.
- **Vulnerability:** repeated rank/LRT uncertainty, short samples, and omitted
  multiplicity; "fittest" means nested likelihood choice, not economic optimality.
- **Temporal audit:** selection is described within each day's formation period;
  no within-trade look-ahead identified.
- **IECS:** 18+17+15+14+17 = **81/100**.
- **Missing link:** complete executable specification, critical values, rank
  frequencies, and finite-sample simulation. Our project does not use these
  models; future Stage VIII work could compare specifications only by decision.
- **PTS:** 8+12+4+9+3 = **36/100**.
- **Use boundary:** Allowed as methodological precedent for separating
  deterministic specifications. Not allowed as justification to replace the
  frozen Engle-Granger model.
- **Pharma relationship:** not comparable to the frozen ticker-oriented OLS.
- **Status:** Established for citation within source scope.

### Claim TI2024-C06 - Better statistical fit from two-step selection

**Claim.** The authors interpret the two-step procedure as selecting a better
fitting VECM than Johansen's narrow-to-broad procedure or fixed Model 3.

- **Type / role:** intermediate empirical/statistical conclusion.
- **Dependencies / downstream:** C05, C15, C20; supports C07.
- **Evidence:** narrative around Table 2, pp. 2735-2736; no direct likelihood,
  residual, or forecast-fit comparison table is reported by selected method.
- **Inference:** statistical fit inferred largely from trading outcomes.
- **Alternatives / vulnerability:** differential pair counts, selection severity,
  unit-root-screen ambiguity, and other filters can explain outcome differences;
  circular use of economic performance to describe model fit.
- **Temporal audit:** daily formation selection is causal, but repeated full-sample
  comparisons are research-level specification evaluation.
- **IECS:** 14+10+10+8+13 = **55/100**.
- **Missing link:** formation-only likelihood/residual/predictive comparison with
  fixed pair sample and uncertainty. Our project can partially test whether model
  specification predicts persistence, but not this VECM claim.
- **PTS:** 8+12+4+9+3 = **36/100**.
- **Use boundary:** Allowed to say the paper proposes a likelihood-based selection
  procedure. Caveat that better empirical fit is not separately demonstrated.
- **Pharma relationship:** not tested.
- **Status:** Usable with explicit limitation.

### Claim TI2024-C07 - Two-step selection improves trading

**Claim.** Within the studied Taiwan intraday backtests, the two-step setup has
higher reported average PNL, win rate, normal-close rate, and Sharpe than the two
comparators in each year.

- **Type / role:** empirical observation / economic conclusion.
- **Dependencies / downstream:** C05-C06, C15, C20; supports C18.
- **Evidence:** Table 2, pp. 2735-2736; 2015-2018 annual descriptive metrics.
- **Inference:** association across bundled pair sets, not isolated causality.
- **Vulnerability:** different numbers/compositions of trades, no paired
  uncertainty tests, possible constituent survivorship, multiplicity, and unclear
  unit-root implementation. Better fit does not logically guarantee better PNL.
- **Temporal audit:** no same-trade look-ahead identified; the method was assessed
  repeatedly on the same four-year research sample.
- **IECS:** 16+12+13+12+14 = **67/100**.
- **Missing link:** locked specification on a later Taiwan period and paired
  common-universe attribution. Stage VIII cannot directly replicate intraday VECM.
- **PTS:** 8+12+4+8+4 = **36/100**.
- **Use boundary:** Allowed as source-scope descriptive evidence, with market,
  frequency, bundled-filter, and non-independent-validation caveats. Not allowed
  to predict A-share daily improvement.
- **Pharma relationship:** not comparable; frozen core uses one deterministic
  Engle-Granger orientation and does not compare VECM specifications.
- **Status:** Usable with explicit limitation.

### Claim TI2024-C08 - Sample and asymptotic means differ conceptually

**Claim.** A finite formation-sample mean and the VECM-implied long-run
conditional mean are different estimands and need not coincide.

- **Type / role:** methodological premise / intermediate conclusion.
- **Dependencies / downstream:** C03; supports C09-C10.
- **Evidence:** equations (7)-(8), Fig. 1, and Section 3.2, pp. 2719, 2727-2729.
- **Inference:** direct conceptual/mathematical distinction.
- **Vulnerability:** none material for the distinction; it does not by itself
  prove that the sample mean is statistically biased for a clearly defined target.
- **Temporal audit:** no leakage issue.
- **IECS:** 18+18+15+14+19 = **84/100**.
- **Missing link:** define the estimand and establish finite-sample bias/MSE if
  "bias" is claimed. Our project can compare formation-fixed and trailing centers,
  but not infer Ti's population asymptote.
- **PTS:** 8+12+4+13+3 = **40/100**.
- **Use boundary:** Allowed to distinguish estimands. Required caveat: the paper
  does not establish generic statistical bias of the sample mean.
- **Pharma relationship:** supports the broad distinction between fixed and local
  centers; Stage IV does not validate the VECM formula.
- **Status:** Established for citation within source scope.

### Claim TI2024-C09 - Asymptotic mean better represents studied intraday level

**Claim.** In the studied sample, plotted and trading summaries are consistent
with spreads closing around the model-implied asymptotic level more often than
around the formation-sample mean.

- **Type / role:** empirical observation / intermediate conclusion.
- **Dependencies / downstream:** C03, C08, C15, C20; supports C10.
- **Evidence:** Figs. 1 and 5; Table 1 normal-close rates, pp. 2719, 2732-2735.
- **Inference:** association; figures are examples and Table 1 bundles pair selection.
- **Vulnerability:** "sample mean is biased" is stronger than shown; level target
  is model-dependent, comparisons have different trade counts, and the Table 1
  2018 asymptotic trade total (28,845) conflicts with Table 2's 2,884.
- **Temporal audit:** formation moments precede trading; repeated sample evaluation
  and possible data-quality anomaly remain.
- **IECS:** 15+10+11+10+14 = **60/100**.
- **Missing link:** paired same-opportunity level forecast errors with confidence
  intervals and reconciled trade counts. Stage VIII could test a pre-frozen daily
  level comparison only after a separate decision.
- **PTS:** 8+12+4+7+4 = **35/100**.
- **Use boundary:** Allowed as limited intraday evidence. Not allowed to state a
  universally biased sample mean or superior A-share daily equilibrium estimate.
- **Pharma relationship:** partially supports the idea that location choice matters;
  rolling normalization absorbed extremes, but used a different estimator.
- **Status:** Usable with explicit limitation.

### Claim TI2024-C10 - Asymptotic thresholds improve studied trading

**Claim.** Reported 2015-2018 annual metrics favor asymptotic over sample-moment
thresholds for average PNL, win rate, normal closure, and Sharpe.

- **Type / role:** empirical observation / economic conclusion.
- **Dependencies / downstream:** C03-C04, C08-C09, C15, C20; supports C18.
- **Evidence:** Table 1 and Fig. 8 upper panel, pp. 2735, 2739-2740.
- **Inference:** comparative backtest association.
- **Vulnerability:** no paired inference, unresolved 2018 trade-count inconsistency,
  different opportunity sets, four-year single-market sample, and bundled filters.
- **Temporal audit:** within-day formation/trading split is present; independent
  research holdout and protocol pre-registration are absent.
- **IECS:** 17+13+14+13+14 = **71/100**.
- **Missing link:** later untouched period, reconciled common trades, costs/fills,
  and parameter-uncertainty sensitivity. Stage VIII can test only a distinct
  pre-frozen daily normalization question.
- **PTS:** 8+12+4+7+5 = **36/100**.
- **Use boundary:** Allowed as careful Taiwan-intraday comparative evidence; not
  allowed as a design change or expected A-share benefit.
- **Pharma relationship:** partially supports non-equivalence of normalization
  choices; frozen Stage IV found rolling normalization useful but not this method.
- **Status:** Usable with explicit limitation.

### Claim TI2024-C11 - Convergence time is constructible

**Claim.** Given estimated VECM dynamics, initial state, asymptotic mean, and
tolerance epsilon, equation (9) defines the first model time at which the expected
spread lies within epsilon of the asymptote.

- **Type / role:** methodological premise / intermediate theoretical conclusion.
- **Dependencies / downstream:** C02-C03; supports C12-C14.
- **Evidence:** Section 3.4, equations (8)-(9), p. 2731.
- **Inference:** direct definition conditional on the model.
- **Vulnerability:** epsilon is not clearly reported; convergence time is a
  plug-in quantity with no parameter-uncertainty interval.
- **Temporal audit:** can be formed from formation estimates and current initial
  state without future observations; no intrinsic look-ahead.
- **IECS:** 18+18+15+14+19 = **84/100**.
- **Missing link:** disclose epsilon and validate plug-in uncertainty; our project
  could compare this concept with AR phi/half-life only in future work.
- **PTS:** 8+12+4+11+3 = **38/100**.
- **Use boundary:** Allowed as a model-based convergence-speed definition. Do not
  equate it with realized hitting time or our AR half-life.
- **Pharma relationship:** conceptually related but not identical to `phi_IS` and
  half-life used diagnostically in Stages II/III/VI-A.
- **Status:** Established for citation within source scope.

### Claim TI2024-C12 - Faster convergence implies easier profitable closure

**Claim.** The authors posit that lower model-implied convergence time indicates
a greater chance of normal closure and profit before intraday force-close.

- **Type / role:** mechanism claim / economic interpretation.
- **Dependencies / downstream:** C11; supports C13-C14.
- **Evidence:** Section 3.4 and narrative before Table 3, pp. 2731, 2737.
- **Inference:** economic interpretation of deterministic expected dynamics.
- **Alternatives / vulnerability:** realized innovations, threshold distance,
  costs, liquidity, parameter error, and changing dynamics can dominate expected
  convergence; association is not reported independently of the cutoff/filter.
- **Temporal audit:** concept can be causal, but its evaluation shares the design
  sample and later threshold inspection.
- **IECS:** 12+9+9+7+12 = **49/100**.
- **Missing link:** formation-only convergence score versus untouched realized
  hitting time/profit with calibration plots; Stage VIII could compare pre-frozen
  speed measures to OOS outcomes, requiring a new decision.
- **PTS:** 8+12+4+7+4 = **35/100**.
- **Use boundary:** Allowed for hypothesis generation that speed is distinct from
  stationarity. Not allowed to assert profitable filtering.
- **Pharma relationship:** frozen phi/half-life evidence measures persistence;
  Stage VI-C shows an informative deterioration measure need not yield a beneficial
  intervention, so it cautions against the C12-to-C14 jump without refuting C11.
- **Status:** Hypothesis-generating only.

### Claim TI2024-C13 - Implemented cutoff of six

**Claim.** The paper implements `tc <= 6` because 2017 average PNL and normal-close
metrics decline around six in Fig. 7.

- **Type / role:** methodological decision / evidence node.
- **Dependencies / downstream:** C11-C12; supports C14.
- **Evidence:** Fig. 7 and explicit text, pp. 2737-2739.
- **Inference:** direct observation of the authors' selection rule.
- **Vulnerability:** the cutoff is chosen from realized performance in 2017, one
  of the years used to claim performance, rather than theory or formation-only
  calibration; epsilon remains unspecified.
- **Temporal audit:** no within-trade look-ahead is shown, but there is material
  researcher-level OOS/backtest tuning and retroactive use for 2015-2018.
- **IECS:** 18+5+8+4+3 = **38/100** for the cutoff as a justified general choice.
- **Missing link:** pre-specify/calibrate only on development formation data and
  freeze before a held-out period/industry. Stage VIII-C could evaluate such a
  rule only after an explicit methodology decision and split freeze.
- **PTS:** 8+12+4+7+5 = **36/100**.
- **Use boundary:** Allowed to report how the cutoff was chosen. Required caveat:
  performance-selected. Not allowed as a default project threshold.
- **Pharma relationship:** not comparable to Stage VI-C's formation-only 95th
  percentile; our adverse deactivation result does not refute this filter.
- **Status:** Requires additional validation before use.

### Claim TI2024-C14 - Convergence filter improves performance

**Claim.** The paper concludes that excluding slow-convergence pairs improves
win rate and Sharpe.

- **Type / role:** statistical finding / economic final inference.
- **Dependencies / downstream:** C11-C13, C15, C20; supports C18.
- **Evidence:** Table 3 and Fig. 8, pp. 2737-2740.
- **Inference:** tuned backtest comparison.
- **Alternatives / vulnerability:** cutoff is selected on 2017 outcomes; Table 3
  contradicts the text's "regardless of model selection" wording. Under M3,
  Sharpe falls in every year after filtering (0.18->0.11, 0.33->0.14,
  0.33->0.20, 0.21->0.15), and win rate falls in 2016 and 2017. Improvements are
  more consistent for the multi-model variants, so attribution is interaction-
  dependent rather than uniform.
- **Temporal audit:** formation/trading separation exists at trade level; material
  researcher-level OOS tuning and repeated-sample evaluation remain.
- **IECS:** 16+7+10+8+3 = **44/100**.
- **Missing link:** frozen cutoff on later years/markets, full PNL/turnover/cost
  metrics, paired common-set analysis, and sensitivity selected without outcome
  inspection. Stage VIII can test convergence information only after a separate
  frozen decision; current VIII-A must remain unchanged.
- **PTS:** 8+12+4+7+5 = **36/100**.
- **Use boundary:** Allowed only as hypothesis-generating source-sample evidence
  with explicit tuning and interaction caveats. Not allowed: "a convergence-rate
  filter improves A-share daily pairs trading."
- **Pharma relationship:** not directly comparable. Stage VI-C found a different
  persistence-based permanent deactivation deteriorated outcomes; this supports
  caution that diagnostics do not imply intervention value, but does not refute
  Ti's intraday pre-trade filter.
- **Status:** Requires additional validation before use.

### Claim TI2024-C15 - Residual diagnostics improve trading quality

**Claim.** Removing calibrations that fail Jarque-Bera normality and portmanteau
autocorrelation tests is associated with higher average PNL, win rate, Sharpe and
lower MDD in each reported year.

- **Type / role:** empirical/statistical finding.
- **Dependencies / downstream:** C01 and C20; supports C06-C07, C09-C10, C14, C18.
- **Evidence:** Table 4 and discussion, pp. 2737-2739.
- **Inference:** comparative association with drastically reduced trade counts.
- **Vulnerability:** filtered and unfiltered sets differ; no paired attribution,
  multiplicity control, rejection-rate detail, or independent validation.
- **Temporal audit:** tests are formation-period in the flowchart; no within-trade
  leakage found, but research-level repeated evaluation remains.
- **IECS:** 16+12+12+9+13 = **62/100**.
- **Missing link:** locked diagnostic thresholds, common-pair comparisons, and
  later sample; project can test formation-only diagnostics in Stage VIII-C only
  if separately frozen.
- **PTS:** 8+12+4+7+4 = **35/100**.
- **Use boundary:** Allowed as limited evidence that model diagnostics may matter;
  not as causal proof or direct filter justification.
- **Pharma relationship:** conceptually supports specification auditing; frozen
  core does not use identical residual-normality selection.
- **Status:** Usable with explicit limitation.

### Claim TI2024-C16 - Integer-ratio approximation improves feasibility

**Claim.** Mapping the price-scaled cointegrating weights to a nearby simple
integer lot ratio addresses indivisible-share and no-odd-lot constraints while
limiting position size to five lots.

- **Type / role:** institutional fact / methodological premise.
- **Dependencies / downstream:** none; supports C17-C18.
- **Evidence:** Sections 3.5-3.6, pp. 2731-2732, plus worked trade pp. 2733-2734.
- **Inference:** direct implementability argument.
- **Vulnerability:** arctangent closeness does not establish optimal economic
  approximation; market impact is asserted rather than estimated.
- **Temporal audit:** ratios use formation/entry prices; exact fill timing is
  incomplete, but no future information is specified.
- **IECS:** 17+15+10+8+17 = **67/100**.
- **Missing link:** report approximation error, liquidity participation, fill and
  impact model. Our stylized unit-gross project does not share Taiwan lot rules.
- **PTS:** 7+13+3+4+3 = **30/100**.
- **Use boundary:** Allowed as Taiwan implementation precedent; not as A-share
  daily portfolio-construction evidence.
- **Pharma relationship:** not comparable.
- **Status:** Usable with explicit limitation.

### Claim TI2024-C17 - Integer adjustment preserves profitability

**Claim.** The conclusion suggests the simple integer adjustment enhances real-
trading applicability without materially sacrificing profitability.

- **Type / role:** economic interpretation / final inference.
- **Dependencies / downstream:** C16; supports C18.
- **Evidence:** narrative in introduction/conclusion and isolated worked example;
  no dedicated unadjusted-versus-adjusted ablation table.
- **Inference:** unsupported incremental attribution.
- **Vulnerability:** combined backtests cannot identify the adjustment's effect;
  no slippage/impact evidence or comparator.
- **Temporal audit:** no direct leakage identified; evidence is insufficient.
- **IECS:** 8+4+5+2+10 = **29/100**.
- **Missing link:** paired ablation under identical signals and realistic fills;
  not a current project test priority.
- **PTS:** 7+13+3+4+3 = **30/100**.
- **Use boundary:** May motivate implementation checks only. Not allowed as an
  evidence-backed profitability claim.
- **Pharma relationship:** not tested.
- **Status:** Not supported.

### Claim TI2024-C18 - Combined design is superior/generalizable

**Claim.** The paper concludes that its collection of asymptotic moments,
two-step selection, filtering, diagnostics, and ratio adjustment is a superior,
practically improved PTS design.

- **Type / role:** final conclusion / external generalized conclusion.
- **Dependencies / downstream:** C07, C10, C14-C17, C19-C20; none.
- **Evidence:** annual Tables 1-4, Fig. 8, and conclusion pp. 2741-2742.
- **Inference:** synthesis across partially bundled, non-independent components.
- **Vulnerability:** weakest dependencies are tuned filter C14 and unsupported
  incremental ratio claim C17; no independent external sample and no full factorial
  attribution. Stronger C07/C10 evidence does not rescue universal superiority.
- **Temporal audit:** same four-year sample supports design development and final
  evaluation; no evidence of within-trade future use, but researcher-level tuning
  and repeated holdout use are material.
- **IECS:** 14+7+11+10+5 = **47/100**.
- **Missing link:** locked ablation protocol and external Taiwan/market validation,
  daily-frequency replication, and uncertainty-aware estimation. Stage VIII may
  investigate generalization dimensions but must not change its frozen design.
- **PTS:** 8+12+4+7+5 = **36/100**.
- **Use boundary:** Allowed to describe the paper's tested package and motivate
  hypotheses. Not allowed as evidence of production superiority or A-share transfer.
- **Pharma relationship:** mixed/non-comparable. Our core confirms that statistical
  diagnostics and economic value can diverge; dynamic beta and deactivation did not
  improve economics, reinforcing the need for separate economic validation.
- **Status:** Hypothesis-generating only.

### Claim TI2024-C19 - Formation length and sampling frequency matter

**Claim.** Relative to the 150-minute/one-minute benchmark, reported performance
generally deteriorates with a 100-minute formation or two-minute sampling,
consistent with lower cointegration-test power.

- **Type / role:** empirical observation / mechanism interpretation.
- **Dependencies / downstream:** C01; supports C18 weakly.
- **Evidence:** Table 5 and discussion, pp. 2738-2740.
- **Inference:** performance differences are used as a proxy for test power; test
  power itself is not directly measured.
- **Vulnerability:** changing formation length also changes trading length, and
  frequency changes information/noise; causal attribution to test power is not
  isolated. No inferential uncertainty.
- **Temporal audit:** comparisons are repeated on the same sample; no same-trade
  leakage identified.
- **IECS:** 14+9+7+5+13 = **48/100**.
- **Missing link:** simulation with known rank/power plus independent trading
  evaluation. Stage VIII can test window sensitivity only as separately frozen
  robustness work, not under VIII-A baseline.
- **PTS:** 8+12+6+7+4 = **37/100**.
- **Use boundary:** Allowed to motivate sensitivity to information horizon; not
  to assert that shorter formation causally lowers daily A-share test power.
- **Pharma relationship:** not tested by the fixed 36-month formation baseline.
- **Status:** Hypothesis-generating only.

### Claim TI2024-C20 - Unit-root-test description is inconsistent

**Claim.** The paper's stock-level integration-screen description cannot be
unambiguously reconciled: it calls the procedure an ADF test "proposed in
Kwiatkowski et al. (1992)," although that citation is the KPSS stationarity-null
test, and its wording about filtering series "without unit roots" while ensuring
non-stationarity is grammatically ambiguous.

- **Type / role:** methodological vulnerability / empirical identification issue.
- **Dependencies / downstream:** none; constrains C06-C07, C09-C10, C14-C15, C18.
- **Evidence:** Section 3.1 p. 2726; reference p. 2743. Separately, p. 2720
  correctly describes an ADF unit-root null for adjusted spreads, which does not
  resolve what was actually coded for the stock-level screen.
- **Inference:** direct internal-consistency audit; implementation is unknown.
- **Alternatives / vulnerability:** this may be a citation/terminology error with
  correct ADF code, or the authors may have used KPSS; full text and data-availability
  statement do not supply code, so choosing either would be inference.
- **Temporal audit:** not a leakage issue, but it clouds which series entered each
  daily pair universe and therefore all downstream empirical results.
- **IECS:** 20+20+20+18+20 = **98/100** for the narrow claim that the description
  is internally inconsistent, not for any claim about actual implementation.
- **Missing link:** authors' code or explicit clarification of test statistic,
  null, rejection rule, and library. Our project cannot resolve their implementation.
- **PTS:** 10+10+10+15+5 = **50/100**, because transparent integration screens
  are directly relevant despite method differences.
- **Use boundary:** Allowed to flag uncertainty. Not allowed to assert which test
  was actually run or that empirical results are necessarily invalid.
- **Pharma relationship:** our Stage I implementation is explicit and does not
  resolve the source-paper ambiguity.
- **Status:** Established for citation within source scope.

## Dependency audit

| Final/intermediate claim | Material dependencies | Weakest material dependency | Independent supporting evidence? | Propagated limitation |
|---|---|---|---|---|
| C03/C04 asymptotic moments | C01-C02 | empirical satisfaction of C01 | theorem supports conditional result only | do not infer observed validity |
| C06 better fit | C05, C15, C20 | C20 implementation ambiguity | no direct fit table | fit claim remains limited |
| C07 selection improves trading | C05-C06, C15, C20 | C06 fit not separately identified | Table 2 supports outcome association | cannot attribute causally to fit |
| C09 asymptotic level better represents spreads | C03, C08, C15, C20 | unpaired empirical bridge and trade-count anomaly | Figs. 1/5 and normal-close rates | avoid generic bias claim |
| C10 asymptotic thresholds improve trading | C03-C04, C08-C09, C15, C20 | C09 and unreconciled 2018 count | annual metrics favor asymptotic setup | source-scope association only |
| C12 convergence predicts closure/profit | C11 | deterministic expectation-to-realized-profit bridge | no independent calibration analysis | hypothesis only |
| C14 convergence filtering improves | C11-C13, C15, C20 | C13 outcome-selected cutoff | MM rows partly favorable; M3 contradicts uniform claim | tuning and interaction limitations propagate |
| C17 integer ratio preserves economics | C16 | no ablation | worked example only | incremental effect unsupported |
| C18 combined superiority | C07, C10, C14-C17, C19-C20 | C14 and C17 | C07/C10 independently support narrower components | not rescued as general conclusion |

### Schema-v2 dependency propagation normalization

| Major conclusion | Necessary dependencies | Corroborative dependencies | Weakest material dependency | Vulnerability propagates? | Independent evidence supports conclusion? |
|---|---|---|---|---|---|
| C03/C04 asymptotic moments | C01-C02 | none | empirical satisfaction of C01 | yes, to observed validity but not the conditional theorem | theorem supports conditional result only |
| C06 better fit | C05 | C15; C20 is contextual | C20 implementation ambiguity and absent direct fit table | yes | no direct fit comparison rescues it |
| C07 selection improves trading | C05-C06 | C15; C20 is contextual | C06 is not separately identified | yes, to causal attribution | Table 2 independently supports only outcome association |
| C09 asymptotic level represents spreads better | C03, C08 | C15; C20 is contextual | unpaired bridge and TI2024-X01 | yes | figures and closure summaries support a narrower association |
| C10 asymptotic thresholds improve trading | C03-C04, C08-C09 | C15; C20 is contextual | C09 and TI2024-X01 | yes | annual metrics support source-scope association only |
| C12 convergence predicts closure/profit | C11 | none | deterministic expectation-to-realized-profit bridge | yes | no independent calibration analysis |
| C14 convergence filtering improves | C11-C13 | C15; C20 is contextual | outcome-selected C13 and TI2024-X02 | yes | multi-model rows partially support, but fixed Model 3 prevents uniformity |
| C17 integer ratio preserves economics | C16 | none | no ablation | yes | worked example is insufficient |
| C18 combined superiority | none of C07/C10/C14-C17/C19 is individually sufficient; the package inference depends on their bundle | C07, C10, C14-C17, C19; C20 is contextual | C14 and C17 | yes | C07/C10 rescue only narrower component findings, not general superiority |

## Paper-level synthesis

### Strongest usable claims

- `TI2024-C02-C04`: conditional VECM stability and asymptotic-moment results,
  explicitly bounded by their assumptions.
- `TI2024-C08`: finite-sample and model-implied asymptotic means are distinct
  estimands; this does not establish generic sample-mean bias.
- `TI2024-C11`: convergence time is a definable model-based speed quantity.
- `TI2024-C20`: the stock-level test description is objectively inconsistent,
  leaving implementation uncertain.

### Useful but limited claims

- `TI2024-C07`, `C09`, `C10`, and `C15`: source-sample comparative evidence,
  requiring Taiwan/intraday, bundled-filter, trade-set, and validation caveats.
- `TI2024-C16`: practical integer-lot motivation, without proven incremental PNL.

### Hypothesis-generating claims

- `TI2024-C12`: speed may add information beyond stationarity.
- `TI2024-C18-C19`: combined design and horizon sensitivity may motivate tests.

### Claims requiring validation or not supported

- `TI2024-C13-C14`: cutoff and filter performance require untouched validation.
- `TI2024-C17`: incremental economic benefit of integer approximation is not
  identified.
- General transfer to daily A-share or cross-industry research is not supported.

### Methods worth borrowing

- **Separate stationarity from convergence speed.** Useful conceptual dimension;
  requires formation-only definition and untouched validation. Partially
  transferable, but no Stage VIII change is authorized.
- **Explicit deterministic-specification audit.** Useful for model-risk analysis;
  not directly transferable to frozen Engle-Granger Stage VIII-A.
- **Model diagnostics before economic interpretation.** Useful principle;
  thresholds and consequences require separate pre-freezing.
- **Component ablations.** The paper attempts several comparisons, but a future
  project should use common samples and locked protocols.

### Methods not yet justified for transfer

- The cutoff of six, the intraday asymptotic thresholds, the Taiwan integer-lot
  rule, and the two-step VECM as replacements for frozen Stage VIII-A.
- Any claim that filtering slow/deteriorating daily A-share pairs improves PNL.

### Research-design implications

- Potential future research implication requiring separate decision: add a
  formation-only mean-reversion-speed dimension to later cross-industry
  heterogeneity/generalization work.
- Potential future research implication requiring separate decision: distinguish
  stationarity selection from convergence/hitting-speed calibration.
- Potential future research implication requiring separate decision: validate any
  convergence cutoff on industries/time periods unseen during calibration.
- Current Stage VIII design remains unchanged.

### Cross-Paper Evidence Map updates

- Categories updated: cointegration/stationarity persistence; mean-reversion speed;
  breakdown/intervention; transaction costs/implementation; cross-market
  generalization.
- Supporting IDs: C01-C05, C08, C11, C16 (within bounded scope).
- Conflicting/qualifying IDs: C13-C14, C17-C20.
- New unresolved gaps: formation-only speed versus OOS persistence; independent
  cutoff validation; daily A-share transfer; specification uncertainty; actual
  unit-root-screen implementation; statistical versus economic improvement.

## Claim-level score and schema audit

The compact claim records above retain the complete schema content. The tables
below make the component-level justifications, temporal fields, project-stage
links, and transfer differences explicit so that no score is supported only by a
single overall impression.

### IECS component justifications

| Claim | Directness /20 | Identification /20 | Statistical support /20 | Robustness /20 | Temporal integrity /20 | Total |
|---|---|---|---|---|---|---:|
| C01 | 16 - standard result directly states premise | 17 - deduction follows if assumptions hold | 14 - empirical satisfaction is not proven | 15 - established framework, narrow assumptions | 18 - theorem has no future-data use | **80** |
| C02 | 19 - lemma directly establishes decay | 19 - eigenvalue implication is explicit | 16 - plug-in uncertainty separate | 16 - source theorem supports result | 19 - no temporal estimation claim | **89** |
| C03 | 18 - theorem directly derives mean | 18 - follows from stable recursion | 16 - finite-sample estimation omitted | 15 - no alternative innovation sensitivity | 19 - formation-conditioned theorem | **86** |
| C04 | 18 - theorem directly derives variance | 18 - follows under iid covariance | 15 - covariance estimation uncertainty omitted | 14 - heteroskedastic alternatives absent | 19 - no look-ahead in theorem | **84** |
| C05 | 18 - procedure fully described | 17 - tests map to nested models | 15 - short-sample test error unresolved | 14 - no critical-value/model-frequency sensitivity | 17 - formation-only sequence described | **81** |
| C06 | 14 - fit is asserted, not directly tabulated | 10 - trading outcomes do not identify fit | 10 - no fit uncertainty/common sample | 8 - few direct fit checks | 13 - causal daily selection but repeated research sample | **55** |
| C07 | 16 - Table 2 directly compares outcomes | 12 - pair sets differ | 13 - annual metrics lack paired inference | 12 - yearly consistency but no external holdout | 14 - formation/trading split, repeated holdout | **67** |
| C08 | 18 - equations define distinct estimands | 18 - conceptual distinction follows | 15 - no generic bias estimate | 14 - limited finite-sample analysis | 19 - timeless definition | **84** |
| C09 | 15 - figures/rates address closure level | 10 - examples and different trade sets | 11 - no paired errors; count anomaly | 10 - one market and four years | 14 - causal moments, repeated evaluation | **60** |
| C10 | 17 - Table 1 directly compares trading metrics | 13 - bundled selection limits attribution | 14 - consistent annual direction, no inference | 13 - Fig. 8/months help, no external sample | 14 - formation/trading split, no locked holdout | **71** |
| C11 | 18 - equation directly defines time | 18 - construction follows from dynamics | 15 - epsilon/parameter uncertainty incomplete | 14 - no alternative specification sensitivity | 19 - computable without future observations | **84** |
| C12 | 12 - mechanism stated, not calibrated directly | 9 - realized shocks/costs are alternatives | 9 - no score-outcome model | 7 - no independent validation | 12 - causal score possible, evaluated on design sample | **49** |
| C13 | 18 - selection reason explicitly stated | 5 - realized outcome selects cutoff | 8 - one year's visual curve | 4 - no independent/sensitivity selection rule | 3 - material research-level OOS tuning | **38** |
| C14 | 16 - Table 3 tests filter | 7 - tuned cutoff and interactions | 10 - no PNL/common-set inference | 8 - M3 results contradict uniform wording | 3 - same outcome sample chose threshold | **44** |
| C15 | 16 - Table 4 directly compares diagnostics | 12 - selection/composition alternatives remain | 12 - large counts but no paired inference | 9 - annual consistency only | 13 - formation tests, repeated sample | **62** |
| C16 | 17 - method directly handles lot discreteness | 15 - feasibility logic is clear | 10 - approximation/impact not quantified | 8 - one worked example | 17 - entry information only | **67** |
| C17 | 8 - no direct ablation | 4 - incremental effect unidentified | 5 - worked example is insufficient | 2 - no robustness comparison | 10 - no clear leakage, but evidence absent | **29** |
| C18 | 14 - several component comparisons | 7 - bundled design prevents unique attribution | 11 - descriptive multi-year metrics | 10 - some sensitivities, no external validation | 5 - design and evaluation share sample | **47** |
| C19 | 14 - Table 5 directly reports differences | 9 - duration/frequency alter multiple mechanisms | 7 - power itself unmeasured | 5 - only one-factor comparisons | 13 - causal inputs, reused research sample | **48** |
| C20 | 20 - exact text/citation are observable | 20 - inconsistency is logically direct | 20 - no sampling inference needed | 18 - two passages/references inspected | 20 - no temporal issue for textual audit | **98** |

### PTS component justifications

Common differences are Taiwan versus mainland China; broad ETF constituents
versus within-industry A-shares; one-minute within-day horizons versus daily
36/12-month windows; Johansen/VECM versus ticker-oriented Engle-Granger OLS;
and integer lots/0.15% intraday costs versus unit-gross stylized 5/10/20 bps.

| Claim group | Market /20 | Asset /20 | Frequency /20 | Method /20 | Trading /20 | Claims and total |
|---|---|---|---|---|---|---|
| Conditional VECM theory | 8-9 - different jurisdiction | 12-14 - equities but different universe | 4-5 - intraday versus daily | 10-13 - cointegration related, different estimator | 3-4 - implementation differs | C01 **42**, C02 **39**, C03 **40**, C04 **40**, C08 **40** |
| Model selection/performance | 8 - different rules | 12 - equities, broad universe | 4 - radically shorter horizon | 8-9 - VECM selection absent in project | 3-4 - intraday fills/costs | C05 **36**, C06 **36**, C07 **36** |
| Level/threshold comparisons | 8 - different market | 12 - equity pairs | 4 - intraday level behavior | 7 - model asymptote differs from rolling/sample center | 4-5 - execution differs | C09 **35**, C10 **36** |
| Convergence/filtering | 8 - different market | 12 - equity pairs | 4 - intraday convergence | 7-11 - related speed concept, distinct estimator | 3-5 - pre-trade filter versus annual OOS strategy | C11 **38**, C12 **35**, C13 **36**, C14 **36** |
| Diagnostics | 8 - different market | 12 - equity pairs | 4 - short formation | 7 - diagnostic principle only | 4 - different consequences | C15 **35** |
| Integer implementation | 7 - different lot/cost regime | 13 - listed equities | 3 - tick execution | 4 - portfolio ratio differs | 3 - Taiwan-specific lots | C16 **30**, C17 **30** |
| General/sensitivity claims | 8 - cross-market gap | 12 - same broad asset class | 4-6 - limited horizon similarity | 7 - methodological overlap only | 4-5 - costs/execution differ | C18 **36**, C19 **37** |
| Method-description vulnerability | 10 - transparent tests relevant everywhere | 10 - integration screen relevant to equities | 10 - ambiguity is frequency-neutral | 15 - direct methodological relevance | 5 - not a trading rule | C20 **50** |

### Temporal-integrity fields by claim

| Claims | Look-ahead bias | Formation/OOS separation | OOS tuning | Repeated holdout testing | Survivorship / point-in-time universe | Data-snooping finding |
|---|---|---|---|---|---|---|
| C01-C04, C08, C11 | None intrinsic to conditional mathematics | Formation-conditioned statements are explicit | Not applicable to theorem | Not applicable to theorem | Does not affect theorem, affects application | Empirical bridge remains untested |
| C05-C07 | No within-trade future use identified | first 150 minutes then 120 minutes | no pair-specific OOS tuning described | all four years support method assessment | constituent history not audited | multiple rank/specification/trading comparisons |
| C09-C10 | no same-trade future use identified | moments estimated in formation | no daily OOS parameter update described | same 2015-2018 sample supports conclusions | unclear point-in-time ETF membership | threshold method assessed repeatedly |
| C12 | mechanism can be computed causally | score is formation/model based | relationship to outcome not independently calibrated | source sample used for interpretation | unclear | mechanism inferred rather than independently validated |
| C13-C14 | no observation-level look-ahead shown | daily formation/trading boundary retained | cutoff chosen from 2017 realized PNL/closure | cutoff then evaluated across overlapping 2015-2018 research sample | unclear | **material researcher-level OOS tuning** |
| C15 | formation residual tests precede trading | yes | diagnostic cutoffs appear standard, not performance-tuned | same years used for final assessment | unclear | trade-set selection and multiplicity remain |
| C16-C17 | ratios use contemporaneously available prices as described | yes | none described | economic effect not independently tested | not central | no ablation rather than direct snooping evidence |
| C18-C19 | no clear within-trade future use | daily separation exists | C13 propagates into package | design and final evidence share four years | unclear | component search and sensitivity reuse limit generalization |
| C20 | not applicable | ambiguity affects formation screen | unknown implementation | unknown | could alter daily stock universe | implementation cannot be inferred |

### Missing-link, project-test, and stage crosswalk

| Claims | Exact missing link | Concrete confidence-raising test | Can project test? | Relevant stage / frozen evidence | Stage VIII boundary |
|---|---|---|---|---|---|
| C01-C04 | empirical assumptions and parameter uncertainty | formation-only simulation/bootstrap of rank, moments, and stability | Partially | Core Stages I-III; possible future work | no change to VIII-A |
| C05-C07 | fit versus PNL on common pairs | freeze models, compare formation predictive fit, then untouched OOS PNL | Partially | Stage VIII-C only after decision | potential future implication |
| C08-C10 | bias estimand and paired level errors | same opportunities, formation-only levels, untouched forecast/closure errors | Partially | Core Stage IV is related but different | separate decision required |
| C11-C12 | speed-to-outcome calibration | score formed without OOS, evaluated on held-out windows/industries | Yes, conceptually | Core phi/half-life in II/III/VI-A | candidate future VIII-C dimension |
| C13-C14 | independent cutoff and filter validation | development-only cutoff frozen before held-out industries | Yes, if separately authorized | Stage VIII-C/D, not VIII-A | currently prohibited as design change |
| C15 | diagnostic incremental value | common-pair, formation-only diagnostics and locked OOS comparison | Partially | possible VIII-C | separate decision required |
| C16-C17 | approximation error and incremental economics | identical signals with/without integer mapping and realistic impact | No, not under current unit-gross design | future implementation extension | not Stage VIII-A-C priority |
| C18-C19 | external replication and mechanism isolation | full factorial/ablation on later market/time sample | Partially | VIII-A replicates only frozen M0 | paper cannot revise VIII-A |
| C20 | actual test/null/code | author code or clarification | No | core implementation is explicit but cannot resolve paper | record only as source limitation |

Every Stage VIII-relevant claim (`C05-C15`, `C18-C20`) has an explicit direct-use
boundary in its claim record and in this crosswalk. No empirical Stage VIII outcome
was inspected.

## Historical schema feedback from the first admission case (preserved)

1. **Ambiguous:** the template requests one temporal audit per claim but supplies
   a long six-item checklist; repeating identical paper-level facts can obscure the
   claim-specific issue. Retain both levels, but consider a paper-level timeline plus
   claim-level deviations.
2. **Insufficient for theory:** IECS labels "Statistical / Empirical Support" and
   "Temporal Integrity" are awkward for pure conditional theorems. A documented
   `not applicable with reallocated/no reallocated points` rule is needed; this note
   scored proof adequacy and absence of future-information dependence without
   penalizing theory for lacking PNL evidence.
3. **Ambiguous:** PTS for a logical-error claim (C20) measures relevance of the
   audit issue rather than transferability of a substantive result. The schema could
   explicitly define handling of vulnerability claims.
4. **Insufficient for dependency propagation:** the claim template asks for parent
   and downstream IDs, but not whether a dependency is necessary, sufficient, or
   merely corroborative. That distinction would make propagation more consistent.
5. **Potential redundancy:** `Missing logical/evidentiary link`, `What would raise
   confidence?`, and `Can our project test the missing link?` are useful but overlap;
   a structured single table could reduce repetition without losing content.
6. **Insufficient for empirical papers:** no dedicated field records denominator,
   unit of analysis, comparator sample identity, or whether comparison arms contain
   the same observations. These were material for Tables 1-4.
7. **Insufficient for tuning:** temporal integrity should explicitly separate
   observation-level look-ahead, parameter calibration leakage, and researcher-level
   holdout reuse. The current free-text field permits this but does not enforce it.
8. **Ambiguous:** there is no explicit field for source-internal numerical or textual
   contradictions such as Table 1's 2018 trade count or Table 3's mismatch with the
   narrative. A contradiction ledger would improve auditability.

No schema change was made automatically.

## Register maintenance checklist

- [x] Complete full text reviewed.
- [x] Bibliographic identity and version are unambiguous.
- [x] Every substantive claim has a unique Claim ID.
- [x] Logic map preserves branches and unsupported transitions.
- [x] Evidence references point to exact pages/sections/tables/figures.
- [x] IECS components have written justifications.
- [x] PTS is independent of IECS.
- [x] Missing links specify concrete tests.
- [x] Direct-use and prohibited-use boundaries are explicit.
- [x] Temporal integrity and multiple testing were assessed.
- [x] Dependency weaknesses propagate to downstream conclusions.
- [x] Connections to frozen pharma evidence do not alter that evidence.
- [x] Stage VIII relevance does not silently change frozen methodology.
- [x] Cross-Paper Evidence Map entries use admitted Claim IDs only.

## Structural-migration validation

- Stable Claim IDs before/after: 20 / 20; `TI2024-C01` through `TI2024-C20`.
- Canonical assessment checksum before:
  `03ced453e43984fd62532764585de7e5f79dcec069a654aac465520ccdecae4c`.
- Canonical assessment checksum after:
  `03ced453e43984fd62532764585de7e5f79dcec069a654aac465520ccdecae4c`.
- Canonical fields hashed: Claim ID, normalized historical claim wording, IECS
  total, PTS total, and research-use status, in Claim-ID order.
- IECS totals unchanged: yes.
- PTS totals unchanged: yes.
- Research-use statuses unchanged: yes.
- Evidence status remains `admitted`: yes.
- Source SHA-256 remains
  `ac3dfe35c81d451e02effb2bc21ab76814ab9424ef23b3ed632c3d34b7d81087`.
- Typed dependencies resolve: yes; 49 unique edges, zero unresolved mappings.
- Contradiction IDs unique: `TI2024-X01`, `TI2024-X02`.
- Assessment or interpretation changed: no.
