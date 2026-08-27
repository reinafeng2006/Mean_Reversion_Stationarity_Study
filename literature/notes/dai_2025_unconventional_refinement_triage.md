# Paper: Dai et al. (2025) - triage review

## Source

- Citation: Dai, T.-S., Kuo, H.-S., Chang, H.-H., Huang, T.-C., & Kao,
  C.-L. M. (2025). "Unconventional Refinement for VECM-Based Pairs Trading
  Strategy through Asymptotic Properties." *Computational Economics*.
- DOI: `10.1007/s10614-025-11227-1`
- Local file:
  `literature/papers/Unconventional Refinement for VECM-Based Pairs Trading Strategy through Asymptotic Properties_2025.pdf`
- SHA-256:
  `73098317eddb0b1e0d7a25dd283fcc05fb5d08c6ebe0cea72b1c8ead36b1f44a`
- Full-text verified: Yes; all 25 pages, including Appendix A, were read and
  visually inspected.
- Review depth: Triage only. No IECS or PTS was calculated.

## Evidence questions addressed

- **EQ6 - Detection:** directly relevant, because the paper proposes an online
  indicator of possible VECM/asymptotic-property violation. It does not validate
  that indicator against independently labeled structural breaks.
- **EQ7 - Intervention:** directly relevant, because it compares an intraday
  pair-removal/early-exit rule with the same pairs-trading strategy without that
  refinement. The comparison is more direct than a bundled adaptive package,
  but it is not an untouched or fully friction-adjusted intervention test.

## Research question

Can a model-based pairs-trading strategy be improved by monitoring a statistic
that should converge while the fitted VECM remains stable, and by removing or
closing a pair when the observed statistic violates a simple convergence
condition?

## Data / sample / setting

- Taiwan: constituents of the Yuanta/P-shares Taiwan Top 50 and Mid-cap 100
  ETFs, 2015-2018, 979 trading days. Each day uses minute VWAP from 09:16 to
  11:45 for formation and tick data from 11:46 to close for trading.
- United States: S&P 500 stocks, 2018-2023. The paper says preprocessing is
  similar to Taiwan but does not provide equally complete universe,
  point-in-time membership, or execution details.
- Five Johansen/VECM deterministic specifications are considered. The baseline
  strategy is inherited from Dai et al. (2024), including stationary and
  trend-stationary variants.

## Core methodology and exact diagnostic

For each pair and observation `t`, the paper re-estimates the VECM parameter
covariance object `Sigma_co_hat` using observations available through `t` and
computes its reported Frobenius norm. It compares the current norm with the
arithmetic mean of the previous `M=30` observed norms:

```text
warning_t = 1[
    norm(Sigma_co_hat_t)
    > mean(norm(Sigma_co_hat_{t-1}), ..., norm(Sigma_co_hat_{t-30}))
]
```

Theorem 3 supplies a sufficient convergence condition for a generic
non-negative sequence: if every current value is no greater than the mean of
its previous `M` values, the sequence converges. A violation of this sufficient
condition is therefore only a **potential convergence violation**. It is not a
hypothesis test and does not establish that a structural break occurred. The
authors explicitly acknowledge this distinction in Section 6.1.

The printed Equation (18) appears to define the alleged Frobenius norm using a
sum of squared diagonal elements rather than all matrix elements. In addition,
the prose alternates among cointegration matrix, cointegration estimator, and
covariance-matrix terminology, while Equations (13)-(17) construct an
asymptotic covariance estimator for VECM parameter estimates. These are obvious
material reproducibility ambiguities encountered during triage; they require
deep checking before the diagnostic object is used.

## Required assumptions

The convergence argument is conditional on the fitted log-price process
remaining a correctly specified VECM with fixed parameters, an existing
cointegration rank/representation, iid Gaussian white-noise innovations with a
positive-definite covariance matrix, the nonsingularity condition in Equation
(12), consistency of the least-squares estimators, and enough sequential
observations for the asymptotic approximation. Corollary 2 is written for no
deterministic term; the paper says non-zero-trend cases are handled by the cited
detrending transformation. The empirical bridge from these assumptions to all
five fitted VECM specifications is not fully demonstrated.

## Threshold source

- Trigger inequality: **theoretical inspiration**, because it is the converse
  use of a sufficient convergence condition, but the violation does not imply
  non-convergence.
- `M=30`: **researcher selected / unclear calibration**. The paper states the
  value but gives no formation-only, external, or sensitivity-based derivation.
- Practical rule choice: **partly performance informed**. Section 3.2 rejects a
  stricter non-decreasing criterion because it would remove too many pairs and
  reduce profitability, and says the selected rule balances simplicity and
  retaining enough pairs to ensure profitability.
- Later hybrid crossing-rate thresholds: explicitly varied after observing the
  2020 weakness; these are not evidence of an independently frozen threshold.

## Causal timing and intervention

The diagnostic is causal in construction: the state at `t` uses observations
through `t`, and the comparator uses the preceding 30 observations. No future
price is required to generate the warning. The legally available time is after
the date-`t`/minute-`t` observation has been processed.

Algorithm 1 says that when a warning occurs, the strategy "early execute[s] the
spread" and removes the pair from the PTS:

- if a position is open: early exit/stop-loss;
- if no position is open: suppress later entry by removing the pair;
- no hedge-ratio update is described;
- the removal appears to last for the remainder of that intraday strategy
  instance; the daily strategy is reconstructed on later days, so future-day
  re-entry appears possible;
- the intervention is therefore temporary intraday pair removal, not permanent
  sample-horizon deactivation.

The paper does not specify whether a warning calculated using minute `t` is
filled after that observation, at the next tick/minute, or at the same recorded
price. "Early execute" suggests same-observation action, but the executable
information/fill ordering is unresolved. This prevents a clean no-look-ahead
conclusion for realized fills even though indicator construction itself is
causal.

## Logic skeleton and core claims

The labels below are provisional triage Claim IDs and are not admitted evidence
register Claim IDs.

| Claim ID | Claim | Evidence location | Qualitative status | Major limitation | EQ6/EQ7 relevance |
|---|---|---|---|---|---|
| DAI2025-T01 | Under the stated stable-VECM conditions, the estimated asymptotic covariance object and its reported norm converge in probability. | Sections 2.1 and 3.1; Proposition 1; Corollary 2; Equations (10)-(18) | qualified | Conditional assumptions and trend bridge; the printed norm and object terminology are ambiguous. | Foundation for EQ6 only. |
| DAI2025-T02 | If every term of a non-negative sequence is no greater than the mean of its previous `M` terms, the sequence converges. | Section 3.2, Theorem 3 and Equation (19); Appendix A | supported | It is a sufficient generic sequence condition, not a structural-break theorem. | Supplies the warning heuristic for EQ6. |
| DAI2025-T03 | A current norm above its trailing 30-observation mean identifies a possible violation of the convergence property. | Algorithm 1, Section 3.2; Section 6.1 | qualified | Violating a sufficient condition does not establish non-convergence or a structural break; `M=30` is not independently calibrated. | Directly addresses EQ6 as a candidate warning. |
| DAI2025-T04 | The online warning detects actual relationship/parameter deterioration before it becomes economically harmful. | Figures 1-2 and Sections 5.1, 6.1 | weak | Two illustrations and later strategy outcomes are not validation against labeled breaks, lead-time targets, or a no-warning comparator; the authors explicitly call it potential change, not a test. | Central unresolved EQ6 claim. |
| DAI2025-T05 | On warning, early exit or same-day pair removal is the operative intervention; no dynamic hedge update is used. | Algorithm 1; Sections 3.2 and 5.1 | supported | Exact fill timing and whether removal precedes an entry on the warning observation are unspecified. | Defines the action studied for EQ7. |
| DAI2025-T06 | Relative to "No Frobenius," the refinement generally raises win/normal-close rates and risk-adjusted metrics and reduces drawdown, while sharply reducing trade counts and often total profit. | Taiwan Tables 1-2 and Sections 5.2; U.S. Table 3 and Section 5.3 | qualified | Exposure/trade composition changes drastically; Taiwan significance is not tested; several metrics/years disagree with blanket superiority language; full frictions are absent. | Direct economic evidence for EQ7, not proof of an optimal intervention. |
| DAI2025-T07 | The U.S. sample corroborates some Taiwan findings across another market. | Section 4.1; Table 3; Section 5.3 | qualified | Not shown to be a preregistered or untouched validation; protocol detail is thinner, same researchers/design are used, and 2020 motivates later hybrid analysis. | Cross-market relevance to EQ6/EQ7, but not independent external validation. |
| DAI2025-T08 | The asymptotic-violation framework should improve other model-based strategies. | Introduction; Sections 6.3 and 7 | unsupported | No non-VECM strategy or independently chosen diagnostic/intervention is tested. | Does not close EQ6/EQ7 beyond the studied intraday VECM setting. |

Compact logic:

```text
T01 + T02 -> T03 candidate warning
T03 -/-> T04 validated deterioration/early-warning claim
T03 + T05 -> T06 intervention backtest
T07 corroborates T06 across another market
T01-T07 -/-> T08 broad generalization
```

## Detection, harmful-period association, and intervention benefit

These links must remain separate:

### A. Detection of structural deterioration

Not separately established. The paper derives a statistic that should converge
under conditional model stability and flags violations of one sufficient
convergence condition. It does not compare warnings with independently dated
structural breaks, parameter-change simulations, or a validated change-point
test. Figures 1-2 are illustrative cases rather than a detection study.

### B. Association with economically harmful periods

Only partially and indirectly established. Removed sets show different aggregate
trade outcomes and one losing example is shown, but the paper does not report a
warning-level event study, conditional loss distribution, lead time, false-positive
rate, or common-opportunity comparison. The warning may also identify ordinary
estimation noise or transient movement.

### C. Economic benefit from acting on the diagnostic

More directly examined than A or B. "Frobenius" versus "No Frobenius" is a
substantial intervention contrast within the inherited strategy: the added rule
removes/closes warned pairs. Reported win rate, normal-close rate, pair/daily
Sharpe, average profit per opening trade, and drawdown often improve, but trade
counts collapse and total profit frequently falls. Because the trigger choice is
not independently frozen, execution is underspecified, and full costs are absent,
the comparison does not yet establish a portable causal intervention benefit.

The primary Frobenius-versus-No-Frobenius comparison is less bundled than
Chen's refined package. The later Frobenius-plus-crossing-rate exercise is
explicitly bundled and outcome-responsive and should not be used to isolate the
Frobenius intervention.

## Immediate red flags

- **Observation-level leakage:** no future observation is needed for the warning
  statistic, but same-observation signal/fill ordering is unspecified.
- **Researcher-level tuning:** `M=30` lacks a documented ex-ante calibration;
  criterion choice is justified partly by preserving profitability; hybrid
  thresholds respond to observed 2020 performance.
- **Repeated holdout reuse:** Taiwan and U.S. samples are both used for design
  evaluation and refinement discussion; no untouched final validation is
  documented.
- **Survivorship:** ETF/S&P constituent dates and point-in-time membership are
  not sufficiently specified to rule it out.
- **Selection bias:** daily pair eligibility and model selection are inherited
  from earlier procedures; changing pair/trade counts complicates comparisons.
- **Multiple testing:** many models, filters, years, and metrics are compared
  without multiplicity correction. Jobson-Korkie tests are reported only for
  U.S. daily Sharpe differences.
- **Denominator/comparator ambiguity:** trade counts and exposure differ sharply;
  Taiwan refined and unrefined daily return series can have unequal lengths.
- **Transaction costs and execution:** Taiwan 0.15% and U.S. 0.00207% transaction
  tax rates are applied. Slippage is omitted. Bid-ask spread, commissions beyond
  the reported tax, borrow availability/cost, short-sale constraints, latency,
  market impact, and exact fill convention are not adequately modeled. The
  paper's trade-count-versus-market-count argument is not a notional/depth test.
- **Obvious reporting ambiguities:** Equation (18)'s norm formula, covariance
  versus cointegration terminology, Figure 2's "Converging" caption for an
  alleged violation, and Table 2's "Non-Trend Models 4-5" caption require deeper
  source/code reconciliation.

## U.S. / Taiwan validation structure

The markets and periods are separate, so the U.S. results provide useful
cross-market corroboration. They are not demonstrated to be a genuinely
independent, protocol-locked external validation sample. The same paper and
research team specify, evaluate, and interpret both samples; U.S. preprocessing
is described only as similar; there is no chronology showing that the diagnostic,
`M=30`, and reporting plan were frozen before U.S. outcomes were inspected. The
post-2020 hybrid analysis is explicitly motivated by observed U.S. weakness.

## Cross-paper triage

### TI2024

TI2024 uses formation-period model-implied convergence speed to filter pairs,
with an outcome-selected cutoff of six in the admitted audit. Dai instead uses
an online trading-period violation of a covariance-estimator convergence
condition and responds through intraday exit/removal. The objects, timing, and
interventions are different. Dai is more directly about online deterioration,
but it does not independently validate that its warning represents a true break.

### CHEN2025

Chen's monthly trailing-window revalidation is causal in principle, but its
economic evidence is bundled with changing eligibility/exposure and a later
multi-component adaptive package. Dai offers a cleaner primary
Frobenius-versus-No-Frobenius intervention contrast and therefore appears to
provide genuinely stronger, though still qualified, evidence for:

```text
online diagnostic -> act on diagnostic -> changed economic outcomes
```

It does **not** close the full chain because diagnostic accuracy, harmful-period
prediction, ex-ante calibration, execution, and full-cost portability remain
unresolved.

### Frozen Pharma VI-B and VI-C

The studies are not directly comparable enough to infer a contradiction:

| Dimension | Dai | Pharma VI-B / VI-C |
|---|---|---|
| Diagnostic object | Intraday VECM parameter-covariance norm violation | Daily rolling persistence deterioration relative to formation |
| Time scale | Within-day formation/trading | 36-month formation, 12-month OOS |
| Intervention | Early close/remove for the day's PTS | Permanent deactivation for the remainder of the OOS pair-window |
| Reactivation | Appears possible after daily reconstruction | No reactivation within the window |
| Execution | Same-observation language; exact ordering unclear | Prespecified next-common-observation execution |
| Market | Taiwan and U.S. equities | China A-share pharma equities |
| Evaluation | Multi-model/filter intraday backtests; tuning and frictions incomplete | Frozen detector followed by a separately prespecified controlled M2-vs-M0 experiment |

Pharma VI-B supplies stronger project-specific evidence that one persistence
channel contains early-warning information. Pharma VI-C shows that the tested
permanent response deteriorates economics. Dai may coexist with that result
because it tests a softer, temporary, much faster intervention using a different
diagnostic and market design. Dai motivates a question about intervention form;
it does not overturn the frozen pharma evidence or authorize a Stage VIII change.

## Missing link addressed

Dai partially addresses **EQ7** by providing a comparatively direct acted-versus-
unacted backtest for an online warning rule. It also supplies a concrete candidate
for **EQ6**, but does not validate detection accuracy or reproducible early-warning
performance separately from strategy outcomes.

## Remaining missing link

The major unresolved chain is:

```text
causally computed warning
-> independently verified relationship deterioration
-> prospectively verified harmful-period prediction
-> protocol-locked temporary intervention
-> net economic improvement under matched exposure and realistic execution
-> untouched external validation
```

## Triage decision

**DEEP**

Deep audit should be limited to these specific claims:

1. `DAI2025-T03/T04`: what exact object and norm are implemented, whether the
   warning validly identifies relationship deterioration, and whether it has
   measurable warning lead time rather than merely contemporaneous noise;
2. `DAI2025-T05/T06`: exact signal-to-fill/removal timing and whether the
   Frobenius-versus-No-Frobenius comparison isolates a beneficial intervention
   under consistent exposure, costs, and denominators; and
3. `DAI2025-T07`: whether the U.S. evidence is protocol-comparable and genuinely
   independent validation rather than cross-market corroboration.

No deep review is recommended for every theoretical or procedural observation.
The escalation is restricted to the diagnostic-to-intervention chain that could
materially inform EQ6/EQ7 and the interpretation of why Dai and Pharma VI-C can
produce different intervention outcomes.

## Reason for decision

The paper directly studies the open evidence gap between an online instability
warning and an economic response, and its primary comparator is more isolated
than Chen's bundled adaptive package. Those claims could influence how a future
optional intervention experiment is framed. The obvious mathematical-object,
timing, tuning, denominator, and validation ambiguities are too consequential for
light admission, but they do not justify a forensic audit of the entire paper.

## Selective Deep Audit

### Scope and admission boundary

This section escalates only the three chains authorized after triage:

```text
Chain A: T03/T04 -> diagnostic validity
Chain B: T05/T06 -> intervention actionability
Chain C: T07     -> external-validation status
```

Six claims, `DAI2025-C01` through `DAI2025-C06`, are deep-audited and admitted
below. The rest of the paper remains triaged. No score or admission attaches to
the remaining triage claims.

### Selective logic graph

```text
DAI2025-C01 conditional convergence of estimated covariance object
    -> DAI2025-C02 warning violates one sufficient convergence condition
       -/-> DAI2025-C03 verified instability, break, deterioration, or harm
       -> DAI2025-C04 early-exit/removal action, with fill timing unresolved
          -> DAI2025-C05 reported intervention-outcome comparison
             -> DAI2025-C06 U.S. additional backtest, not independent validation
```

The `-/->` edge is the central break in the paper's logic. The warning can be
computed and the sufficient inequality can be violated without establishing a
parameter break, covariance instability, future spread failure, or future loss.

### Selective Contradiction Ledger

Only contradictions material to `C01-C06` were audited.

| Contradiction ID | Type | Source locations | Conflicting statements | Affected Claim IDs | Resolution status | Impact on interpretation |
|---|---|---|---|---|---|---|
| DAI2025-X01 | mathematical definition | Equation (18), p. 7, versus repeated “Frobenius norm” labels | Equation (18) visibly sums squared diagonal elements `a_ii^2`; the standard Frobenius norm sums all elements `a_ij^2`. The paper does not disclose which expression the code uses. | C01-C05 | Unresolved; code or author clarification required | The implemented diagnostic cannot be reproduced or linked confidently to the stated norm. |
| DAI2025-X02 | object terminology | Abstract, introduction, Sections 3.1-3.2, Equations (13)-(17) | Prose alternates among cointegration matrix, cointegration estimator, covariance matrix, and estimated covariance matrix; Equations (13)-(17) construct an estimated asymptotic covariance object for VECM parameter estimators. | C01-C05 | Unresolved | Prevents a precise claim that the warning directly monitors the cointegration matrix or hedge relationship. |
| DAI2025-X03 | figure label and interpretation | Figure 2 caption and Sections 5.1, 6.1 | Figure 2 is captioned “Converging Frobenius Norm,” while the text describes the example as a sharp violation/potential regime shift; Section 6.1 says the method does not test for structural change. | C03-C04 | Likely caption error, but no authoritative correction | The example may illustrate a warning, but cannot validate a labeled structural break. |
| DAI2025-X04 | model-family caption | Table 2 caption versus Section 4.2 | Table 2 calls Models 4-5 “Non-Trend,” while Section 4.2 defines both as trend models. | C05 | Likely caption error | Weakens exact model-family attribution of the Taiwan results. |
| DAI2025-X05 | duplicated/possibly misassigned results | Tables 1 and 2 | Many No-Frobenius and Frobenius win-rate, normal-close, Sharpe, MDD, and Frobenius trade-count entries are exactly repeated across purportedly different model families, while profit and comparator entries differ. | C05 | Unresolved; code/table correction required | Prevents confident metric-by-model reconstruction and limits the claimed robustness across stationary and trend-stationary specifications. |

### Chain A - Diagnostic validity

#### Claim DAI2025-C01 - conditional convergence of the estimated covariance object

**Claim.** Under the paper's stated stable-VECM conditions, the estimated
asymptotic covariance object in Equation (17) converges in probability, and a
continuous norm of that object converges to the corresponding population norm.

- `claim_evidence_mode`: theoretical
- Claim type / role: methodological premise; minimum necessary upstream claim.
- Source evidence: Proposition 1, Equations (10)-(17), and Corollary 2,
  Sections 3.1, pp. 6-7. The source invokes Lütkepohl (2013), consistency of the
  least-squares estimators, nonsingularity of Equation (12), and the continuous
  mapping theorem.
- Dependencies: none admitted; the VECM assumptions listed in the triage note
  are explicit premises.
- Downstream: `C01 -> C02` (`necessary`).
- Inference: assumption-based asymptotic deduction.
- Estimated/population bridge: `Sigma_co_hat` is a plug-in estimate of the
  population asymptotic covariance `Sigma_co`; convergence is asymptotic and
  does not provide a finite-sample distribution or guarantee for a 30-minute
  window.
- Major vulnerabilities: Equation (18)'s apparent diagonal-only norm; inconsistent
  object terminology; the no-trend corollary is extended to trend models through
  a cited transformation rather than an empirical implementation audit.
- `unit_of_analysis`: Not applicable - theoretical claim.
- `denominator`: Not applicable.
- `comparison_set`: Not applicable.
- Observation-level leakage: none at theorem level.
- Researcher-level adaptation / holdout reuse: not applicable to the theorem;
  empirical implementation remains separate.

**IECS - theoretical framework**

| Component | Score | Written justification |
|---|---:|---|
| Assumption clarity | 17/20 | Core VECM, innovation, consistency, and nonsingularity conditions are stated, but the trend implementation is only referenced. |
| Logical validity | 17/20 | The continuous-mapping step is coherent conditional on the cited estimator result. |
| Mathematical completeness | 13/20 | Equation (18) is visibly inconsistent with the standard Frobenius norm and the object is named inconsistently. |
| Parameter / estimation bridge | 14/20 | The plug-in estimator is explicit, but no finite-sample bridge supports the 30-observation monitoring use. |
| Scope discipline | 16/20 | Corollary 2 is appropriately conditional, but later prose overstates it as direct structural-change detection. |
| **IECS** | **77/100** | **Strong conditional asymptotic premise with material definition and implementation gaps.** |

- PTS: not calculated; this narrow theoretical premise is not itself an
  actionable project claim.
- `missing_link`: verified norm definition/code and finite-sample behavior under
  the actual fitted trend specifications.
- `validation_test`: reconcile Equation (18) with code, simulate stable and
  breaking VECMs under the implemented sampling length, and report the statistic's
  finite-sample distribution.
- `project_testability`: Partially; the project could simulate the statistic but
  cannot reconstruct source code from the paper.
- `relevant_project_stage`: Future optional detection-method research; no Stage
  VIII change authorized.
- Direct-use boundary: may support the bounded statement that a plug-in
  covariance-object norm converges under stated stable-VECM assumptions. It may
  not establish structural-break detection or trading value.
- Claim status: **Usable with explicit limitation**.

#### Claim DAI2025-C02 - warning is a violation of a sufficient condition only

**Claim.** When the current estimated norm exceeds the mean of its preceding
`M=30` values, the observation violates the paper's sufficient sequence-
convergence condition; that violation does not logically imply non-convergence,
parameter instability, or structural change.

- `claim_evidence_mode`: theoretical
- Claim type / role: methodological conclusion and boundary on inference.
- Source evidence: Theorem 3 and Equation (19), Algorithm 1, Sections 3.2 and
  6.1, pp. 8-9 and 20-21. Section 6.1 explicitly says the method does not test
  whether structural change occurred and asks only whether change is possible.
- Dependencies: `C01 -> C02` (`contextual`) because `C01` motivates which
  sequence is monitored; Theorem 3 is incorporated directly in this claim.
- Downstream: `C02 -> C03` (`necessary`), `C02 -> C04` (`necessary`).
- Inference: direct logical implication plus explicit source qualification.
- Calibrated null/distribution: none. No critical value, type-I error, power,
  false-positive rate, or false-negative rate is derived.
- `M=30`: fixed in Section 4.2 without a theoretical, formation-only, external,
  or sensitivity-based calibration. Section 3.2 says the chosen criterion balances
  simplicity and retaining enough pairs “to ensure profitability,” making rule
  design partly performance informed.
- `unit_of_analysis`: pair-minute warning rule.
- `denominator`: every eligible pair-minute after at least 30 norm observations;
  exact count is not reported.
- `comparison_set`: current norm versus its own previous-30-observation mean.
- Observation-level leakage: none in the mathematical signal; it uses data
  through `t` and lagged norms.
- Researcher-level adaptation / holdout reuse: `M=30` and the chosen inequality
  are not shown to have been frozen before outcome inspection.

**IECS - theoretical framework**

| Component | Score | Written justification |
|---|---:|---|
| Assumption clarity | 18/20 | The non-negative sequence condition and inequality are explicit. |
| Logical validity | 19/20 | The one-way implication is clear; the audit does not reverse it. |
| Mathematical completeness | 17/20 | A proof is supplied in Appendix A, though its application inherits the norm ambiguity. |
| Parameter / estimation bridge | 13/20 | The rule operates on an estimated statistic, but estimation noise and finite-sample error are not modeled. |
| Scope discipline | 19/20 | Section 6.1 explicitly limits the rule to potential change rather than a hypothesis test. |
| **IECS** | **86/100** | **Well-supported as a one-way warning-rule statement, not as break detection.** |

- PTS: not calculated; the claim defines the logical boundary rather than a
  transferable empirical effect.
- `missing_link`: calibrated finite-sample behavior of the warning under stable
  and unstable VECMs.
- `validation_test`: prespecify `M`, simulate/reference labeled stable and break
  cases, and estimate false-positive, false-negative, and detection-delay curves.
- `project_testability`: Yes, but only in a separately approved methods study.
- `relevant_project_stage`: Future optional detection-method research.
- Direct-use boundary: may define a causal heuristic and explain why it is not a
  structural-break test. Do not cite it as verified deterioration detection.
- Claim status: **Established for citation within source scope**.

#### Claim DAI2025-C03 - warning identifies instability, deterioration, or future harm

**Claim.** The warning identifies parameter/covariance instability or structural
change early enough to predict later spread deterioration and economic harm.

- `claim_evidence_mode`: empirical
- Claim type / role: mechanism claim joining diagnostic to future outcome.
- Source evidence: two Taiwan illustrations in Figures 1-2 and Sections 5.1;
  aggregate strategy comparisons in Tables 1-3; interpretive prose in Sections
  5-7. No independently labeled break sample, parameter-change benchmark, event
  study, lead-time distribution, or warning-level harm regression is reported.
- Dependencies: `C02 -> C03` (`necessary`). `C03 -> C05` is `contextual`, not
  necessary: a heuristic intervention could alter outcomes even if the warning
  is not a valid structural-break classifier.
- Proposition separation:
  1. violation of the sufficient inequality: established by `C02`;
  2. parameter/covariance instability: not established;
  3. structural change: not established;
  4. future spread deterioration: not separately established;
  5. future economic harm: not separately established.
- `unit_of_analysis`: pair-minute warning/event, but empirical reporting is
  mainly annual strategy/model aggregate.
- `denominator`: warning count, warned-pair count, false positives, false
  negatives, and lead times are not reported.
- `comparison_set`: no labeled-break or matched warning/no-warning sample;
  aggregate Frobenius versus No-Frobenius strategies use different trade sets.
- Alternative explanations: estimator noise, ordinary transient volatility,
  initialization behavior, incorrect statistic implementation, altered exposure,
  or a generic stop-loss effect unrelated to structural change.
- Observation-level leakage: warning inputs are causal; same-observation fill
  ambiguity affects the economic bridge rather than the warning value itself.
- Researcher-level adaptation / holdout reuse: no preregistered detection study;
  threshold/rule choice and both market evaluations occur in the same research
  program.

**IECS - empirical framework**

| Component | Score | Written justification |
|---|---:|---|
| Evidence directness | 8/20 | Illustrations and aggregate strategy outcomes do not directly validate diagnostic accuracy or future harm. |
| Identification | 3/20 | No independent break labels, matched event design, or separation from noise/exposure exists. |
| Statistical support | 4/20 | False-positive, false-negative, lead-time, and warning-level uncertainty are absent. |
| Robustness | 3/20 | No alternative `M`, norm, calibrated detector, or simulated-break audit is reported. |
| Temporal integrity | 10/20 | Signal inputs are causal, but prospective locking and execution alignment are incomplete. |
| **IECS** | **28/100** | **The proposed warning is concrete, but the claimed deterioration/harm interpretation is not identified.** |

**PTS**

| Component | Score | Written justification |
|---|---:|---|
| Market / institutional similarity | 6/20 | Taiwan/U.S. intraday settings differ materially from daily A-share research. |
| Asset / industry similarity | 14/20 | Listed equity pairs are relevant, but not within-industry A-share validation. |
| Data frequency / horizon similarity | 2/20 | Minute/tick intraday monitoring is far from annual OOS windows. |
| Methodological similarity | 8/20 | Both concern relationship deterioration, but the VECM covariance object differs from rolling residual persistence. |
| Trading / implementation similarity | 4/20 | Temporary intraday removal differs from next-observation permanent deactivation. |
| **PTS** | **34/100** | **Low transferability to the project's daily persistence diagnostic.** |

- `missing_link`: independently verified, prospective warning accuracy and lead
  time for actual relationship deterioration and subsequent harm.
- `validation_test`: freeze statistic and `M`, label breaks independently or
  simulate known breaks, then estimate event-time detection and future spread/
  loss outcomes on untouched data.
- `project_testability`: Not within frozen Stage VIII; partially testable only
  through a new approved diagnostic study.
- `relevant_project_stage`: Future optional methods work.
- Direct-use boundary: hypothesis-generating candidate for EQ6. It cannot support
  “Dai detects structural breaks” or “the warning predicts losses.”
- Claim status: **Not supported** for the stated strong diagnostic/harm claim.

**Chain A stopping point.** The source establishes a causally computable
violation of one sufficient convergence inequality. The chain stops before
parameter/covariance instability. Every stronger step - structural change,
future spread deterioration, and future economic harm - lacks independent
identification.

### Chain B - Intervention actionability

#### Claim DAI2025-C04 - intervention definition and executable timing

**Claim.** Algorithm 1 responds to a warning by early-closing an open spread or
removing the pair from the current PTS so that a new position is suppressed;
the exact warning-to-fill convention and later re-entry rule are not fully
specified.

- `claim_evidence_mode`: empirical
- Claim type / role: procedural claim and intervention definition.
- Source evidence: Algorithm 1, Section 3.2, p. 8; Figures 1-2 and Sections
  5.1, pp. 12-14; discussion of “early execution” throughout.
- Dependencies: `C02 -> C04` (`necessary`).
- Downstream: `C04 -> C05` (`necessary`).
- Information chain recoverable from the paper:

```text
prices through minute t
-> re-estimate Sigma_co_hat_t and compare with preceding 30 norms
-> warning at t
-> “early execute” open spread or remove pair from current PTS
-> subsequent exposure differs
```

- Open position: the prose specifies early execution/stop-loss.
- No open position: removal prevents later entry; Figure 2 appears to show a
  deletion before the illustrated unrefined trade opens.
- Duration: “remove this pair from our PTS” supports removal for the current
  intraday PTS. Daily reconstruction is described, so later-day reconsideration
  appears possible, but re-entry is not stated explicitly.
- Hedge update: none.
- Same versus subsequent observation: unresolved. Step 2 uses data “up to time
  n”; Step 3 immediately says early execute, but no next-tick/minute rule, bid/
  ask timestamp, or after-close convention is given.
- Turnover: closing/removal changes trades, but incremental turnover from forced
  exits is not separately reported.
- `unit_of_analysis`: pair-minute decision and pair trade.
- `denominator`: exact warnings, early exits, suppressed entries, and re-entry
  counts are not reported.
- `comparison_set`: Frobenius policy versus inherited No-Frobenius PTS.
- Observation-level leakage: indicator calculation is causal; realized-fill
  legality cannot be verified because execution ordering is absent.
- Researcher-level adaptation / holdout reuse: intervention form and `M=30` are
  evaluated on the same research datasets without a documented protocol lock.

**IECS - empirical framework**

| Component | Score | Written justification |
|---|---:|---|
| Evidence directness | 20/20 | Algorithm 1 directly states early execution and pair removal. |
| Identification | 18/20 | The action is clear, although open-versus-not-open branching is not fully formalized. |
| Statistical support | 17/20 | Statistical inference is not central to a procedural claim; examples corroborate operation. |
| Robustness | 14/20 | Duration/re-entry and event counts are not documented. |
| Temporal integrity | 11/20 | Inputs are causal, but same-observation versus subsequent-observation execution is unresolved. |
| **IECS** | **80/100** | **The intervention is identifiable at a high level; executable timing is not.** |

- PTS: not calculated; this record establishes source procedure rather than
  transferability of its economic effect.
- `missing_link`: exact signal timestamp, fill timestamp/price, priority rules,
  event counts, removal duration, and re-entry convention.
- `validation_test`: publish event-level logs and require fills strictly after
  the observation that completes the warning statistic.
- `project_testability`: No; source event data/code are needed.
- `relevant_project_stage`: Comparison with frozen Pharma VI-C only; no design
  change.
- Direct-use boundary: may describe Dai's intervention as temporary intraday
  early exit/removal with ambiguous fill timing. Do not claim next-observation
  execution or permanent removal.
- Claim status: **Usable with explicit limitation**.

#### Claim DAI2025-C05 - acting on the warning improves economic outcomes

**Claim.** Adding the Frobenius warning-based early-exit/removal rule to the
inherited VECM PTS improves economic performance relative to No Frobenius.

- `claim_evidence_mode`: empirical
- Claim type / role: economic intervention conclusion for EQ7.
- Source evidence: Frobenius versus No-Frobenius rows in Taiwan Tables 1-2 and
  U.S. Table 3, Sections 5.2-5.3. Taiwan generally shows higher winning and
  normal-close rates, higher risk-adjusted metrics, and lower reported MDD, but
  trade counts collapse and total profit often declines. U.S. differences are
  mixed: daily Sharpe improves each year, pair Sharpe is negative in 2020 and
  2023, average profit per opening trade is negative in 2020, and total-profit
  differences are positive only in 2019, 2021, and 2022.
- Dependencies: `C02 -> C05` (`contextual`), `C04 -> C05` (`necessary`), and
  `C03 -> C05` (`contextual`). The economic comparison can exist without proving
  structural-break detection, but the mechanism interpretation cannot.
- Downstream: `C05 -> C06` (`necessary`).
- Isolation assessment: the primary Frobenius/No-Frobenius comparison appears
  intended to hold the inherited VECM PTS fixed and add only warning-based
  removal/early exit. It is more isolated than Chen's later bundled package.
  Nevertheless, the intervention changes trade counts and exposure drastically;
  no matched common-opportunity return, capital normalization audit, warning-
  event counterfactual, or exact event accounting is reported. Table duplication
  and timing ambiguity further prevent a clean incremental causal estimate.
- Other simultaneous changes: none are described in the primary contrast. The
  later crossing-rate hybrid is bundled and explicitly excluded from this claim.
- Costs/frictions: reported returns apply 0.15% Taiwan and 0.00207% U.S.
  transaction taxes. Slippage is omitted; bid-ask, borrow/short constraints and
  costs, commissions beyond stated taxes, latency, and market impact are not
  adequately represented.
- `unit_of_analysis`: annual strategy/model aggregates and pair trades.
- `denominator`: trade counts are reported in Taiwan tables and changes in U.S.
  Table 3, but warning/forced-exit/suppressed-entry denominators and equal-exposure
  capital bases are absent.
- `comparison_set`: Frobenius versus No Frobenius; trade sets and active days
  differ substantially. Taiwan daily series can have unequal lengths, preventing
  the paper's Jobson-Korkie test there.
- Observation-level leakage: warning inputs are causal, but fill timing remains
  ambiguous.
- Researcher-level adaptation / holdout reuse: `M=30` is unexplained; rule choice
  is partly justified by profitability retention; Taiwan and U.S. samples are
  repeatedly inspected; hybrid thresholds respond to 2020 underperformance.

**IECS - empirical framework**

| Component | Score | Written justification |
|---|---:|---|
| Evidence directness | 16/20 | The primary comparator directly adds the intervention, but event-level counterfactuals are absent. |
| Identification | 10/20 | Exposure and trade composition change sharply; matched capital/opportunity effects are not isolated. |
| Statistical support | 10/20 | U.S. daily-Sharpe tests are reported, but Taiwan inference, dependence, and multiplicity remain unresolved. |
| Robustness | 8/20 | Two markets and model groups are shown, but table contradictions, tuning, and mixed metrics limit robustness. |
| Temporal integrity | 8/20 | Causal inputs are plausible; execution ordering and prospective protocol locking are not demonstrated. |
| **IECS** | **52/100** | **Direct but qualified intervention evidence; not a clean portable causal estimate.** |

**PTS**

| Component | Score | Written justification |
|---|---:|---|
| Market / institutional similarity | 7/20 | One Asian equity market is included, but Taiwan/U.S. intraday rules differ from A-shares. |
| Asset / industry similarity | 15/20 | Listed equity pairs are relevant; samples are broad-market, not matched industries. |
| Data frequency / horizon similarity | 2/20 | Intraday daily reconstruction is far from 12-month daily OOS evaluation. |
| Methodological similarity | 8/20 | Both act on relationship deterioration, but diagnostic and spread models differ. |
| Trading / implementation similarity | 6/20 | Temporary removal/early exit differs from permanent next-observation deactivation and frozen cost conventions. |
| **PTS** | **38/100** | **Low-to-moderate conceptual relevance, low direct transferability.** |

- `missing_link`: protocol-locked, next-observation, event-level intervention
  comparison under matched capital/exposure and complete implementable costs.
- `validation_test`: freeze `M` and rule before an untouched sample; report each
  warning, legal next fill, counterfactual No-Frobenius path, forced exits,
  suppressed entries, turnover, and net return under full costs.
- `project_testability`: Not under frozen Stage VIII; conceptually testable only
  through a separately approved optional intervention experiment.
- `relevant_project_stage`: Future optional intervention research; interpretive
  comparison with Pharma VI-C.
- Direct-use boundary: Dai supplies source-sample evidence that this specific
  temporary intraday intervention changes economic outcomes and often improves
  risk/quality metrics. It does not establish universally higher profit, optimal
  intervention, or transfer to daily A-share deactivation.
- Claim status: **Usable with explicit limitation**.

**Intervention conclusion.** The primary contrast is comparatively isolated at
the strategy-rule level, but not fully isolated economically. It supports a
qualified association between adding the rule and changed source-sample outcomes;
it does not prove that a correctly detected structural break caused harm or that
acting on such a break produces a portable net benefit.

### Chain C - External validation

#### Claim DAI2025-C06 - U.S. evidence is independent external validation

**Claim.** The 2018-2023 S&P 500 experiment constitutes genuinely independent
external validation of the warning-based intervention.

- `claim_evidence_mode`: empirical
- Claim type / role: cross-market external-validation conclusion.
- Source evidence: Section 4.1 describes S&P 500 data and says preprocessing is
  “similar” to Taiwan; Section 4.2 carries `M=30` into both datasets; Table 3 and
  Section 5.3 report U.S. Frobenius-minus-No-Frobenius results.
- Dependencies: `C05 -> C06` (`necessary`).
- Chronology: publication prose presents Taiwan first and U.S. as a replication,
  but does not document when models, `M=30`, hypotheses, metrics, or analysis
  code were frozen relative to inspecting either market.
- Identical rules: the same Frobenius concept and `M=30` are stated; U.S.
  preprocessing is only described as similar, not fully enumerated.
- Universe differences: Taiwan ETF constituents, 2015-2018, versus S&P 500
  stocks, 2018-2023. Point-in-time membership and survivorship treatment are not
  specified adequately for either universe.
- Iterative development: the paper uses U.S. 2020 weakness to motivate and
  explore crossing-rate hybrid thresholds, demonstrating outcome-responsive
  reuse after the primary U.S. comparison.
- `unit_of_analysis`: annual U.S. strategy/model aggregate.
- `denominator`: six years, 2018-2023; underlying pair/trade universe counts are
  not fully reported, though changes in opening trades are shown.
- `comparison_set`: U.S. Frobenius minus No Frobenius across five models; protocol
  comparability to Taiwan is incompletely documented.
- Observation-level leakage: no direct future use in the warning is shown;
  execution ambiguity persists.
- Researcher-level adaptation / holdout reuse: no preregistration/lock chronology;
  U.S. outcomes inform later hybrid analysis.

**IECS - empirical framework**

| Component | Score | Written justification |
|---|---:|---|
| Evidence directness | 10/20 | A second-market backtest exists, but independence is not documented. |
| Identification | 4/20 | Protocol differences, survivorship, and research chronology are unresolved. |
| Statistical support | 8/20 | Six annual comparisons and daily-Sharpe tests are reported, with dependence/multiplicity limits. |
| Robustness | 5/20 | Cross-market breadth helps, but 2020 failure and outcome-responsive hybrid exploration weaken validation status. |
| Temporal integrity | 4/20 | No proof the U.S. sample was untouched before rule/parameter decisions. |
| **IECS** | **31/100** | **The independent-validation claim is not supported.** |

**PTS**

| Component | Score | Written justification |
|---|---:|---|
| Market / institutional similarity | 4/20 | U.S. market rules and price-limit structure differ materially from A-shares. |
| Asset / industry similarity | 14/20 | Listed equities are relevant, but the broad S&P universe is not within-industry A-share evidence. |
| Data frequency / horizon similarity | 2/20 | Intraday design is unlike the daily walk-forward project. |
| Methodological similarity | 8/20 | Relationship-warning intervention is conceptually related, but diagnostic/model differ. |
| Trading / implementation similarity | 5/20 | Taxes, shorting, execution, and temporary removal differ materially. |
| **PTS** | **33/100** | **Low transferability as external validation for the project.** |

- Precise classification: **additional backtest evidence**. It is stronger than
  same-market robustness, but the paper does not establish protocol-preserving
  independence or a locked external-validation sequence.
- `missing_link`: dated protocol freeze, identical preprocessing specification,
  point-in-time universes, and untouched execution of the U.S. test.
- `validation_test`: archive a protocol and code hash before opening a third
  market/sample, then execute the identical rule once with full event logs.
- `project_testability`: No; source development chronology cannot be recreated.
- `relevant_project_stage`: Literature interpretation only.
- Direct-use boundary: may cite the U.S. sample as additional cross-market
  backtest evidence. Do not call it independent external validation.
- Claim status: **Not supported** for the independent-validation claim.

### Selective dependency audit

| Downstream claim | Dependency edge and type | Weakest material dependency | Independent evidence path | Propagated limitation |
|---|---|---|---|---|
| C02 | C01 -> C02, contextual | C01's norm/implementation ambiguity | Theorem 3 independently establishes the generic inequality result | C02 remains valid only as a generic warning-rule boundary. |
| C03 | C02 -> C03, necessary | No bridge from condition violation to actual instability | None | Structural-change and future-harm interpretation is unsupported. |
| C04 | C02 -> C04, necessary | Exact executable timing absent | Algorithm 1 directly defines the high-level action | Procedure is usable only with timing caveat. |
| C05 | C04 -> C05, necessary; C02/C03 -> C05, contextual | Execution/exposure identification and C03 mechanism gap | Aggregate Taiwan/U.S. comparisons | Economic association is qualified; structural-change mechanism is not established. |
| C06 | C05 -> C06, necessary | No protocol-lock chronology | Separate U.S. market/sample | Classify as additional backtest evidence, not independent validation. |

### Cross-paper selective synthesis

Dai adds more than Chen to the narrow chain

```text
online warning -> explicit action -> source-sample economic comparison
```

because its primary Frobenius-versus-No-Frobenius comparator is intended to add
one removal/early-exit rule to the inherited strategy. Chen's monthly stability
gate and later adaptive results change eligibility, exposure duration, allocation,
pair selection, and a VIX direction switch in more bundled ways. Dai therefore
provides **stronger but still qualified intervention evidence**, not stronger
validated deterioration detection. Its diagnostic accuracy, lead time, parameter
calibration, exact execution, full costs, and independent external validation
remain open.

The Dai and Pharma findings do not form a contradiction. Pharma VI-B's daily
rolling persistence channel was evaluated explicitly as early-warning information;
VI-C then froze a formation-calibrated, three-warning, next-common-observation,
permanent remainder-of-window deactivation rule and found economic deterioration.
Dai monitors a different VECM covariance-estimator object intraday and uses a
single-warning temporary early-exit/removal rule with apparent later-day
reactivation and ambiguous execution. Different warning objects, frequencies,
calibration, permanence, reactivation, execution, markets, and evaluation designs
can yield different intervention results. Dai narrows the hypothesis toward
temporary/soft intervention form; it neither overturns Pharma VI-C nor changes
Stage VIII.

### Remaining EQ6/EQ7 gaps after selective admission

- **EQ6:** a calibrated, prospectively locked diagnostic with known false-positive,
  false-negative, and lead-time behavior against independently verified
  relationship deterioration outside pharma.
- **EQ7:** a matched, causally executable, full-cost experiment showing that the
  warning itself identifies opportunities where a prespecified intervention adds
  net value, followed by untouched external validation.
