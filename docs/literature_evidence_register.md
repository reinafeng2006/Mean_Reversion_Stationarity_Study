# Literature Evidence Register

## Purpose and scope

This is the formal, auditable literature evidence register for the
cross-industry extension and later research in this repository. It is not a
conventional bibliography. Its fundamental unit is:

```text
claim + supporting logic chain
```

A paper may contain strong empirical observations alongside weak mechanism
claims or unsupported external generalizations. Review effort therefore adapts
to the expected research impact of each paper and claim. The frozen default is:

> **Triage first, deep audit by exception.**

> **Structured evidence first; prose synthesis only once.**

Evidence-review effort should be proportional to a claim's expected impact on
research decisions. The pipeline optimizes **research credibility per unit of
review effort**, not the number of claims scored. A paper should stop progressing
when additional review is unlikely to change a research decision, central claim,
missing-link assessment, or cross-paper evidence-map conclusion.

Future notes should function primarily as structured evidence databases, not
literature-review essays. Record a fact, limitation, dependency, or
contradiction once under a stable ID and reference that ID elsewhere. Concentrate
integrated prose interpretation in one final paper-level synthesis.

Formal admission reviews are complete for `TI2024`, `BRUNETTI2023`, and
`CHEN2025`.
Admission records a completed claim-level audit; it does not endorse every
claim. The Discovery Queue remains empty.

## Current Evidence Questions

Literature search and review begin from unresolved research questions rather
than generic topical relevance. These questions may evolve as evidence
accumulates, but every change must be documented prospectively.

- **EQ1 — Pair-selection portability:** Does pair-selection or pre-selection
  materially alter cross-industry conclusions, and how much can be held fixed
  for external validation?
- **EQ2 — Stationarity versus mean-reversion speed:** Should stationarity
  persistence and convergence or persistence speed be treated as separate
  stability dimensions?
- **EQ3 — Cross-industry persistence:** Do formation-selected relationships
  exhibit similar OOS persistence behavior across industries?
- **EQ4 — Statistical versus economic stability:** How general is the
  divergence between strict stationarity persistence and economic
  mean-reversion usefulness?
- **EQ5 — Relationship drift:** Is hedge-ratio or relationship drift
  consistently associated with weaker economic outcomes outside pharma?
- **EQ6 — Detection:** Does persistence deterioration contain reproducible
  early-warning information outside the pharma sample?
- **EQ7 — Intervention:** Under what conditions, if any, does acting on detected
  deterioration improve economic outcomes?
- **EQ8 — Formation-time prediction:** Can formation-only information predict
  future persistence in a genuinely out-of-industry setting?

## Adaptive review-depth policy

Every newly reviewed paper first passes a triage gate: **Which Current Evidence
Question does this paper address?** If none, archive it or retain it as
background only. Recency, citation count, and methodological complexity do not
by themselves justify a deep audit.

### Triage

Purpose: determine whether the paper merits further evidence work. Triage
requires verified full text, whole-paper reading at a reasonable review level,
the research question, data/sample/design, core logic skeleton, approximately
3–10 major claims, major red flags, project relevance, evidence-gap mapping,
and an `ARCHIVE`, `LIGHT`, or `DEEP` recommendation.

Triage does not require IECS, PTS, a full dependency graph, exhaustive
table-by-table checking, or a complete contradiction audit. Record obvious
material contradictions encountered during reading.

### Light

Purpose: admit useful supporting evidence that does not materially determine a
core research decision. A light review records a compact logic chain, usable
claims and exact source locations, key limitations, direct-use boundaries,
relevant missing links, and relationships to current evidence. Ordinary claims
receive one qualitative status: `supported`, `qualified`, `weak`, or
`unsupported`.

Record major dependencies only where needed to understand the inference, and
check contradictions relevant to claims intended for use. Numerical IECS or
PTS is not required unless a specific claim is escalated.

### Deep

Purpose: preserve the existing schema-v2 forensic audit for claims that
materially affect methodology, research decisions, central empirical
interpretation, unresolved evidence gaps, apparent conflicts with project
evidence, or likely Results/Discussion/Conclusion statements. Deep claims retain
the detailed claim graph, typed dependencies, evidence-mode-specific IECS, PTS
where transferability matters, missing-link and temporal-integrity audits,
Contradiction Ledger, dependency propagation, empirical denominator fields, and
direct-use boundaries.

Deep review is no longer the default for every admitted paper. Review depth may
apply at claim level: a claim in a light paper may later receive a deep audit
without upgrading every claim in that paper, and minor observations in a deep
paper need not receive numerical scores.

### Scoring, contradictions, and dependencies by depth

- **IECS:** none at triage; normally qualitative status at light; mandatory for
  deep claims using schema v2.
- **PTS:** calculate only when a claim is relevant to this project and
  transferability materially affects whether the claim can be used.
- **Contradictions:** obvious material issues at triage; use-relevant checks at
  light; full audit at deep.
- **Dependencies:** logic skeleton at triage; material dependencies as needed at
  light; complete typed graph and vulnerability propagation at deep.

Existing IECS and PTS values remain unchanged.

### Review budgets and compact-record rule

Target total note lengths are:

- **Triage:** 800-1,500 words;
- **Light:** 1,500-2,500 words;
- **Selective deep:** 2,000-3,500 words; and
- **Full deep:** 4,000-6,000 words and exceptional only.

These are guidance, not reasons to omit evidence required to audit a material
claim. A future deep claim record should normally be a compact structured record
of roughly **150-250 words maximum**. Do not repeat source context,
methodological background, dependency explanations, or contradiction text across
claims. Use references such as `Dependencies: necessary C01/C02; corroborative
T05` and `Contradictions: X01/X03`.

IECS and PTS component justification should normally use one concise sentence
per component in a compact table. Missing-link analysis uses only:
`missing_link`, `validation_test`, `project_testability`, and `relevant_stage`.

### Stopping rule

Stop reviewing a paper when additional review is unlikely to change any of:

- a research decision;
- an answer to a Current Evidence Question;
- a missing-link assessment; or
- a claim's permitted-use boundary.

The stopping rule governs effort allocation; it never authorizes omission of
known material contrary evidence or retroactive alteration of an assessment.

Existing Ti, Brunetti, Chen, and Dai notes are historical records under their
original templates. Do not compress, rewrite, re-score, or reinterpret them to
match the compact template.

### Prospective adaptation only

The adaptive element is resource allocation and research direction. New
evidence may change the next question, missing link tested, or paper/claim sent
to deeper review. It may not retroactively alter frozen empirical results,
historical research decisions, previously observed outcomes, or existing
evidence assessments.

### Workflow statuses

`literature/metadata/bibliography.yaml` uses these administrative states:

- `discovery` — bibliographic lead not yet verified as complete full text;
- `full_text_available` — identity and complete local source verified, but not
  yet triaged;
- `triaged` — full-text triage complete, with routing decision recorded;
- `admitted_light` — bounded light evidence admitted;
- `admitted_deep` — deep schema-v2 evidence admitted;
- `archived` — triaged source retained without current evidence work; and
- `rejected_as_evidence` — reviewed source is not admissible evidence.

Status migrations are administrative only. Preserve prior statuses in
`evidence_status_history`; never infer a changed claim assessment from a
workflow label.

## Source, note, and synthesis architecture

The register is the cross-paper control layer, not the primary storage location
for every detailed paper review:

```text
SOURCE
    literature/papers/<paper>.pdf
        ↓
PAPER-LEVEL EVIDENCE RECORD
    literature/notes/<paper>.md
        ↓
CROSS-PAPER EVIDENCE SYNTHESIS
    docs/literature_evidence_register.md
```

Full texts are local, normally untracked research inputs. Detailed claim-level
logic chains and evaluations live in tracked paper notes. This register retains
evidence-governance rules, the cross-paper evidence map, admitted-paper and
Claim-ID indices, unresolved evidence gaps, the Discovery Queue, and project
claim-traceability controls. It links to detailed notes rather than duplicating
them in full. The reusable schema below remains the authoritative template for
paper notes.

Full-text availability does not imply evidence admission. Evidence admission
means only that formal claim-level review is complete; it does not imply that
every claim in the paper is accepted.

## Project claim traceability rule

Any external literature claim that materially enters future research must be
traceable at the depth appropriate to its use. A decision-relevant or central
claim must be escalated to deep review and traceable through the complete chain
below:

```text
Project statement
    ↓
Evidence-register Claim ID
    ↓
Source paper
    ↓
Exact supporting evidence
    ↓
Logic-chain dependencies
    ↓
IECS assessment
    ↓
Missing-link analysis
    ↓
Transferability assessment
    ↓
Direct-use boundary
```

A citation alone is not sufficient evidence documentation. A claim must not
materially determine methodology, parameter justification, central empirical
interpretation, Results, Discussion, or Conclusion unless its deep traceability
chain is recorded here. Light evidence may support bounded background statements
when its source, status, limitations, and direct-use boundary are recorded.

## Admission rule: complete full text only

A source may enter the formal evidence register only when its complete full
text is actually obtainable and has been reviewed. Review at any depth requires:

- a stable or archived full-text source;
- an access date;
- enough bibliographic information to identify the work unambiguously;
- review of the complete methods, evidence, limitations, and conclusions; and
- page, section, table, or figure references sufficient to audit claim records.

The following are not sufficient for admission:

- abstract;
- search-engine snippet;
- publisher preview;
- secondary summary;
- news article;
- citation in another paper;
- AI-generated description; or
- inaccessible paywalled page without full text.

Such works may appear only in **Discovery Queue — Full Text Not Yet Verified**.
The queue is not evidence. Queue entries receive no claims, credibility scores,
usable conclusions, or methodological recommendations. Once full text is
obtained, a work enters triage before any light or deep admission decision.

## Register governance

### Evidence-register identifiers

Each admitted paper receives a stable Evidence Register ID, preferably based on
first author and year, with a disambiguating suffix when needed. Each
substantive claim receives a unique ID:

```text
[AUTHOR][YEAR]-C01
[AUTHOR][YEAR]-C02
...
```

IDs must never be reused after a claim is removed or superseded. A revised
claim receives a new ID and cross-reference.

### Claim types

Use one or more of:

- assumption;
- institutional fact;
- methodological premise;
- empirical observation;
- statistical finding;
- intermediate conclusion;
- mechanism claim;
- economic interpretation;
- final conclusion; and
- external/generalized conclusion.

### Claim evidence modes

Every claim must declare exactly one `claim_evidence_mode`:

- **theoretical** — support is primarily a definition, proposition, theorem,
  proof, or assumption-based mathematical deduction;
- **empirical** — support is primarily observed, estimated, simulated, tested,
  or backtested evidence; or
- **mixed** — the claim materially combines a theoretical result with an
  empirical bridge or observed conclusion.

Decompose a mixed claim into separate theoretical and empirical subclaims
whenever the logic remains intelligible after decomposition. Use `mixed` only
when the combined statement is itself substantively necessary and cannot be
represented faithfully by linked subclaims. A mixed claim must identify which
dependencies and evidence support each mode and must apply both applicable IECS
frameworks explicitly; do not average incompatible component labels silently.

### Research-use statuses

Each claim receives one status based on its logic-chain assessment, not an
automatic numerical threshold:

- **Established for citation within source scope** — sufficient for careful
  citation inside the source's actual population, period, method, and claim.
- **Usable with explicit limitation** — useful evidence, but every use must
  carry the recorded caveat.
- **Hypothesis-generating only** — motivates a test but cannot support a
  substantive research claim.
- **Requires additional validation before use** — an important logical or
  evidentiary link is missing.
- **Not supported** — the paper's own evidence does not adequately establish
  the claim.

### Dependency propagation

Weakness propagates through material dependencies unless a downstream claim has
independent evidence. If `C04` depends on `C02` and `C03`, a serious weakness in
`C03` constrains `C04`. This does not invalidate an independently strong `C02`.
Conversely, strong upstream observations do not automatically validate a weak
downstream mechanism or generalization.

For every final conclusion, record the weakest material dependency in its
supporting chain and explain how it limits the conclusion.

Every dependency edge must also declare one `dependency_type`:

- **necessary** — the downstream claim cannot stand if this dependency fails;
- **sufficient** — this dependency, if valid, is enough to establish the stated
  downstream claim within its recorded scope;
- **corroborative** — the dependency strengthens but is not required for the
  downstream claim; or
- **contextual** — the dependency supplies interpretation or background without
  directly establishing the downstream claim.

These labels apply to edges, not whole claims. A dependency may be necessary
without being sufficient. Dependency propagation follows necessary weaknesses
unless independent evidence supplies another valid path.

### IECS frameworks by evidence mode

IECS remains a 0-100 claim-level audit score with five components worth 0-20
each. It measures internal support for the exact claim and remains separate from
the 0-100 Project Transferability Score (PTS).

For a **theoretical** claim, score:

1. **Assumption clarity** — required assumptions, domains, and regularity
   conditions are explicit and internally consistent.
2. **Logical validity** — the stated result follows from its premises without an
   unsupported inferential jump.
3. **Mathematical completeness** — definitions, proof steps, boundary cases,
   and cited results are sufficient to audit the derivation.
4. **Parameter / estimation bridge** — the distinction between population
   quantities and estimated inputs is explicit, and any empirical plug-in bridge
   is justified to the degree required by the claim.
5. **Scope discipline** — the conclusion remains within the theorem's actual
   assumptions and does not silently become an empirical or trading claim.

For an **empirical** claim, score:

1. **Evidence directness**;
2. **Identification**;
3. **Statistical support**;
4. **Robustness**; and
5. **Temporal integrity**.

Each component requires a written justification. Do not penalize a purely
theoretical claim for lacking trading evidence; instead score whether its
parameter/estimation bridge and scope are adequate for the exact theoretical
claim. For a mixed claim that cannot be decomposed, report a theoretical
subscore and an empirical subscore separately, identify the weaker material
mode, and assign the final 0-100 IECS with an explicit non-mechanical rationale.
Do not calculate a simple average by default.

### Schema version and backward compatibility

This is evidence-note schema **v2**, adopted on 2026-08-26 after the first formal
admission case. Existing v1 claim records remain auditable historical records.
Do not silently translate, reclassify, or re-score them. Until an authorized
migration adds the new fields, mark the paper `legacy schema pending migration`.
Structural migration does not authorize changing an IECS, PTS, claim status, or
evidence status; re-scoring requires a separate researcher decision.

## Cross-Paper Evidence Map

This living map is organized by research question rather than by paper. Add
only admitted Claim IDs. Conflicts and unresolved gaps must remain visible; do
not manufacture consensus.

### Pair selection

- Supporting Claim IDs: `TI2024-C05` (methodological precedent only),
  `TI2024-C07` (limited Taiwan-intraday comparison), `BRUNETTI2023-C02`,
  `BRUNETTI2023-C05-C06`, and `BRUNETTI2023-C09` (S&P 500 ranking evidence).
  `CHEN2025-C02` establishes a manually/economically selected 30-pair boundary;
  `CHEN2025-C23` documents a later automated but bundled selection design.
  `SUN2025-C01-C02` provide a light-review taxonomy and corpus-description map
  for primary-source discovery only.
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: better likelihood fit is not separately identified
  from altered pair/trade composition or shown to cause better trading. The
  Brunetti fixed-20 design identifies composition, not prevalence
  (`BRUNETTI2023-C04`).
- Existing pharma evidence: Frozen Stage I provides internal project evidence,
  not external literature evidence.
- Stage VIII opportunity: Cross-industry replication can test external validity
  after the eligible-industry split is frozen.

### Cointegration / stationarity persistence

- Supporting Claim IDs: `TI2024-C01`, `TI2024-C02` (conditional VECM results),
  and `BRUNETTI2023-C14` (ranking heterogeneity under alternative tests).
  `CHEN2025-C03`, `CHEN2025-C09-C12` provide selected-ETF evidence that
  stationarity can be time varying and can gate trading duration.
  `SUN2025-C01` classifies cointegration as one major literature family but adds
  no primary persistence evidence.
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: empirical satisfaction of the theoretical assumptions
  and the actual stock-level unit-root screen remain uncertain (`TI2024-C20`).
- Existing pharma evidence: Frozen Stages I–II.
- Stage VIII opportunity: Frozen M0 replication across held-out industries.

### Relationship / hedge-ratio stability

- Supporting Claim IDs: `TI2024-C02` (conditional stability premise),
  `TI2024-C03`, `TI2024-C04` (conditional asymptotic moments).
  `CHEN2025-C10-C12` support time-varying relationship eligibility within a
  selected ETF sample, while `CHEN2025-C14` does not identify a causal
  stability-profitability effect.
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: estimated-parameter uncertainty and structural change
  are not propagated into the paper's moment or convergence calculations.
- Existing pharma evidence: Frozen Stages III and V-B.
- Stage VIII opportunity: Replication and heterogeneity analysis without
  revising the pharma study.

### Residual-distribution stability

- Supporting Claim IDs: None admitted.
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: Not yet assessed.
- Existing pharma evidence: Frozen Stage III.
- Stage VIII opportunity: Descriptive cross-industry heterogeneity.

### Mean-reversion speed / persistence

- Supporting Claim IDs: `TI2024-C11` (model-based convergence-time definition).
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: the bridge from model-implied convergence time to
  realized closure/profit is weak (`TI2024-C12`); cutoff 6 is selected using
  2017 realized performance (`TI2024-C13-C14`).
- Existing pharma evidence: Frozen Stages II, III, and VI-A.
- Stage VIII opportunity: Formation-only generalization tests.

### Rolling normalization / local adaptation

- Supporting Claim IDs: `CHEN2025-C16-C17` (ratio-Z procedure and source-sample
  threshold-frequency sensitivity only).
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: Not yet assessed.
- Existing pharma evidence: Frozen Stage IV.
- Stage VIII opportunity: Frozen rolling-versus-fixed absorption replication.

### Breakdown detection

- Supporting Claim IDs: `TI2024-C11-C12` as hypothesis-generating speed evidence;
  `DAI2025-C01-C02` establish a conditional covariance-object convergence premise
  and a causally computable violation of one sufficient convergence inequality.
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: `DAI2025-C03` finds that the warning is not validated
  against labeled breaks and has no false-positive, false-negative, lead-time, or
  future-harm analysis. No independently validated online breakdown detector
  follows from the admitted literature.
- Existing pharma evidence: Frozen Stage VI-B.
- Background discovery: `SUN2025-C06` identifies adaptive and regime-aware
  primary-study leads but is not evidence that a detector predicts deterioration.
- Stage VIII opportunity: Deferred unless separately frozen for cross-industry
  evaluation.

### Intervention after deterioration

- Supporting Claim IDs: `DAI2025-C04` defines temporary intraday early exit/pair
  removal; `DAI2025-C05` provides qualified source-sample intervention evidence.
- Conflicting Claim IDs: `TI2024-C14` qualifies any general claim that filtering
  slow relationships improves outcomes: the cutoff is performance-selected and
  the M3 results do not uniformly improve. `CHEN2025-C15`, `CHEN2025-C23-C25`
  likewise do not isolate an optimal adaptive intervention.
- Unresolved logical gaps: Dai's exact fill timing, event-level counterfactual,
  matched exposure, complete costs, and prospective calibration remain unresolved.
  Ti's pre-trade intraday filter and Dai's temporary removal are not directly
  comparable to the project's permanent OOS deactivation intervention.
- Existing pharma evidence: Frozen Stage VI-C.
- Background discovery: `SUN2025-C06` is hypothesis-generating only and does not
  isolate the economic effect of adaptation or intervention.
- Stage VIII opportunity: Stage VIII-D only after VIII-A–C are complete.

### Transaction costs / turnover

- Supporting Claim IDs: `TI2024-C16` (Taiwan integer-lot implementability only)
  and `BRUNETTI2023-C11-C13` (narrow cost/rule sensitivities).
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: incremental economic value of the approximation is
  not isolated (`TI2024-C17`); slippage/market impact are incomplete. Brunetti
  does not model all relevant frictions (`BRUNETTI2023-C18`).
  Chen's initial headline results explicitly omit costs and do not model full
  execution frictions (`CHEN2025-C21`).
  Dai applies stated transaction taxes but omits slippage and does not adequately
  model bid-ask, borrow, latency, market impact, or warning-driven turnover
  (`DAI2025-C04-C05`).
- Existing pharma evidence: Frozen Stages IV–VII.
- Stage VIII opportunity: Replication under unchanged 5/10/20-bps conventions.

### Cross-industry generalization

- Supporting Claim IDs: None; `TI2024-C18` and `BRUNETTI2023-C20` are
  hypothesis-generating only.
  `CHEN2025-C25` is also hypothesis-generating: cross-asset ETF examples do not
  establish cross-industry individual-equity validity.
  `SUN2025-C03` documents heterogeneous settings but not a frozen cross-industry
  replication and therefore supplies no external-validation evidence.
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: Independent held-out-industry evidence is pending.
- Existing pharma evidence: Development/discovery evidence only; it is not
  external validation.
- Stage VIII opportunity: Primary purpose of Stages VIII-A–C.

### Cross-market generalization

- Supporting Claim IDs: `DAI2025-C06` permits the bounded description of the U.S.
  study as additional cross-market backtest evidence, not independent validation.
- Conflicting Claim IDs: None admitted.
- Unresolved logical gaps: `TI2024-C18` does not establish transfer from Taiwan
  intraday VECM trading to daily A-share research. `BRUNETTI2023-C17-C20`
  likewise do not establish transfer from a final-date U.S. large-cap universe.
  `DAI2025-C06` documents no protocol-lock chronology and an outcome-responsive
  hybrid analysis after observed U.S. weakness.
  No project cross-market design is currently frozen.
- Existing pharma evidence: A-share evidence only.
- Stage VIII opportunity: None directly; Stage VIII is cross-industry within the
  A-share market.

## Triage Register

Triage records are routing decisions, not admitted evidence. Do not add their
provisional claims to the Cross-Paper Evidence Map or Claim-ID index.

| Paper | Status | Evidence questions | Triage decision | Unresolved evidence gap | Triage note |
|---|---|---|---|---|---|
| Dai et al. (2025), *Unconventional Refinement for VECM-Based Pairs Trading Strategy through Asymptotic Properties* | `triaged`; selective deep claims `C01-C06` admitted | EQ6, EQ7 | Selective deep audit completed; remainder remains triaged | The paper does not separately establish verified structural deterioration, prospective harmful-period prediction, and portable net benefit from a protocol-locked intervention; exact statistic implementation, threshold calibration, execution timing, realistic frictions, and independent validation remain unresolved. | [Triage and selective-deep note](../literature/notes/dai_2025_unconventional_refinement_triage.md) |
| Sun (2025), *A survey of statistical arbitrage pairs trading strategies with non-machine learning methods, 2016–2023* | `admitted_light` | Background/discovery across EQ1–EQ8 | LIGHT | The review maps methods and sources but lacks a reproducible screening protocol, study-quality appraisal, publication-bias analysis, and comparable effect synthesis; primary-source review remains mandatory for decision-relevant claims. | [Light note](../literature/notes/sun_2025_survey_non_ml.md) |

## Formal Evidence Register

Add admitted papers using the complete template at the end of this document.
Do not create claim records from memory or partial access.

### Admitted-paper index

| Evidence Register ID | Citation | Paper note | Full-text hash verified | Admission date | Review depth | Schema status |
|---|---|---|---|---|---|---|
| TI2024 | Ti et al. (2024), *Improving Cointegration-Based Pairs Trading Strategy with Asymptotic Analyses and Convergence Rate Filters* | [Paper note](../literature/notes/ti_2024_improving_cointegration.md) | Yes: `ac3dfe35...81087` | 2026-08-26 | Deep | v2; structurally migrated from v1 on 2026-08-27; assessment unchanged |
| BRUNETTI2023 | Brunetti & De Luca (2023), *Pre-selection in cointegration-based pairs trading* | [Paper note](../literature/notes/brunetti_2023_preselection.md) | Yes: `3487aa39...649ab` | 2026-08-26 | Deep | v2 |
| CHEN2025 | Chen & Alexiou (2025), *Cointegration-based pairs trading: identifying and exploiting similar exchange-traded funds* | [Paper note](../literature/notes/chen_alexiou_2025_etf_pairs.md) | Yes: `a971feaa...289e` | 2026-08-27 | Deep | v2 |
| DAI2025 | Dai et al. (2025), *Unconventional Refinement for VECM-Based Pairs Trading Strategy through Asymptotic Properties* | [Triage and selective-deep note](../literature/notes/dai_2025_unconventional_refinement_triage.md) | Yes: `73098317...1f44a` | 2026-08-27 | Selective deep: `C01-C06`; paper remainder triaged | v2 claim-level partial admission |
| SUN2025 | Sun (2025), *A survey of statistical arbitrage pairs trading strategies with non-machine learning methods, 2016–2023* | [Light note](../literature/notes/sun_2025_survey_non_ml.md) | Yes: `9eaac833...58e3e` | 2026-08-27 | Light | Adaptive light-review schema; no IECS or PTS |

### Claim-ID index

| Claim ID | Paper ID | Short claim label | Research-use status | Evidence-map category | Note anchor |
|---|---|---|---|---|---|
| TI2024-C01 | TI2024 | Conditional VECM premise | Established for citation within source scope | Cointegration / stationarity | [C01](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c01---conditional-vecm-premise) |
| TI2024-C02 | TI2024 | Stable companion dynamics decay | Established for citation within source scope | Relationship stability | [C02](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c02---stable-companion-dynamics-decay) |
| TI2024-C03 | TI2024 | Asymptotic spread mean | Established for citation within source scope | Relationship stability | [C03](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c03---asymptotic-spread-mean) |
| TI2024-C04 | TI2024 | Asymptotic spread variance | Established for citation within source scope | Relationship stability | [C04](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c04---asymptotic-spread-variance) |
| TI2024-C05 | TI2024 | Two-step deterministic-model selection | Established for citation within source scope | Pair selection | [C05](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c05---two-step-deterministic-model-selection) |
| TI2024-C06 | TI2024 | Better statistical fit claim | Usable with explicit limitation | Pair selection | [C06](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c06---better-statistical-fit-from-two-step-selection) |
| TI2024-C07 | TI2024 | Two-step trading comparison | Usable with explicit limitation | Pair selection | [C07](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c07---two-step-selection-improves-trading) |
| TI2024-C08 | TI2024 | Sample and asymptotic means differ | Established for citation within source scope | Rolling normalization | [C08](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c08---sample-and-asymptotic-means-differ-conceptually) |
| TI2024-C09 | TI2024 | Asymptotic level better represents studied spreads | Usable with explicit limitation | Rolling normalization | [C09](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c09---asymptotic-mean-better-represents-studied-intraday-level) |
| TI2024-C10 | TI2024 | Asymptotic threshold trading comparison | Usable with explicit limitation | Rolling normalization | [C10](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c10---asymptotic-thresholds-improve-studied-trading) |
| TI2024-C11 | TI2024 | Model-based convergence time | Established for citation within source scope | Mean-reversion speed | [C11](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c11---convergence-time-is-constructible) |
| TI2024-C12 | TI2024 | Speed predicts closure/profit | Hypothesis-generating only | Mean-reversion speed | [C12](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c12---faster-convergence-implies-easier-profitable-closure) |
| TI2024-C13 | TI2024 | Outcome-selected cutoff six | Requires additional validation before use | Intervention | [C13](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c13---implemented-cutoff-of-six) |
| TI2024-C14 | TI2024 | Convergence filter improves performance | Requires additional validation before use | Intervention | [C14](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c14---convergence-filter-improves-performance) |
| TI2024-C15 | TI2024 | Residual diagnostics improve trading quality | Usable with explicit limitation | Pair selection | [C15](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c15---residual-diagnostics-improve-trading-quality) |
| TI2024-C16 | TI2024 | Integer-ratio implementability | Usable with explicit limitation | Transaction costs / turnover | [C16](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c16---integer-ratio-approximation-improves-feasibility) |
| TI2024-C17 | TI2024 | Integer adjustment preserves profitability | Not supported | Transaction costs / turnover | [C17](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c17---integer-adjustment-preserves-profitability) |
| TI2024-C18 | TI2024 | Combined design superiority/generalization | Hypothesis-generating only | Cross-market generalization | [C18](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c18---combined-design-is-superiorgeneralizable) |
| TI2024-C19 | TI2024 | Formation length and sampling frequency matter | Hypothesis-generating only | Mean-reversion speed | [C19](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c19---formation-length-and-sampling-frequency-matter) |
| TI2024-C20 | TI2024 | Unit-root-test description inconsistent | Established for citation within source scope | Cointegration / stationarity | [C20](../literature/notes/ti_2024_improving_cointegration.md#claim-ti2024-c20---unit-root-test-description-is-inconsistent) |
| BRUNETTI2023-C01 | BRUNETTI2023 | Metrics define different rankings | Usable with explicit limitation | Pair selection | [C01](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c01--metrics-define-materially-different-rankings) |
| BRUNETTI2023-C02 | BRUNETTI2023 | Selected-pair overlap is limited | Established within source scope | Pair selection | [C02](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c02--selected-pair-overlap-is-limited) |
| BRUNETTI2023-C03 | BRUNETTI2023 | Ranking changes search burden | Usable with explicit limitation | Pair selection | [C03](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c03--rankings-change-search-burden) |
| BRUNETTI2023-C04 | BRUNETTI2023 | Fixed count is not prevalence | Established within source scope | Cointegration / stationarity | [C04](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c04--fixed-20-estimates-composition-not-prevalence) |
| BRUNETTI2023-C05 | BRUNETTI2023 | Common downstream screening | Usable with explicit limitation | Pair selection | [C05](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c05--downstream-cointegration-steps-are-substantially-common) |
| BRUNETTI2023-C06 | BRUNETTI2023 | Rankings change selected samples | Established within source scope | Pair selection | [C06](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c06--rankings-produce-different-cointegrated-samples) |
| BRUNETTI2023-C07 | BRUNETTI2023 | Trading composition changes | Usable with explicit limitation | Pair selection | [C07](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c07--selected-samples-change-trading-opportunity-composition) |
| BRUNETTI2023-C08 | BRUNETTI2023 | Economic outcomes differ | Usable with explicit limitation | Pair selection | [C08](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c08--economic-outcomes-differ-by-ranking-conditioned-sample) |
| BRUNETTI2023-C09 | BRUNETTI2023 | Pre-selection is substantive | Established within source scope | Pair selection | [C09](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c09--pre-selection-is-a-substantive-design-component) |
| BRUNETTI2023-C10 | BRUNETTI2023 | Universal metric superiority | Not supported | Pair selection | [C10](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c10--one-metric-is-universally-superior) |
| BRUNETTI2023-C11 | BRUNETTI2023 | Costs/cut-rule heterogeneity | Usable with explicit limitation | Transaction costs / turnover | [C11](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c11--heterogeneity-persists-with-commissions-and-cut-rules) |
| BRUNETTI2023-C12 | BRUNETTI2023 | Zero-exit heterogeneity | Usable with explicit limitation | Pair selection | [C12](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c12--heterogeneity-persists-with-zero-spread-exit) |
| BRUNETTI2023-C13 | BRUNETTI2023 | Market-impact attenuation | Usable with explicit limitation | Transaction costs / turnover | [C13](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c13--flat-market-impact-adjustment-preserves-only-limited-profitability) |
| BRUNETTI2023-C14 | BRUNETTI2023 | Engle-Granger robustness | Usable with explicit limitation | Cointegration / stationarity | [C14](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c14--heterogeneity-persists-under-englegranger-robustness) |
| BRUNETTI2023-C15 | BRUNETTI2023 | Factor exposures differ | Usable with explicit limitation | Relationship stability | [C15](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c15--factor-exposures-differ-by-selected-portfolio) |
| BRUNETTI2023-C16 | BRUNETTI2023 | Price Ratio alpha table result | Usable only with contradiction disclosed | Pair selection | [C16](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c16--price-ratio-alone-has-significant-reported-alpha) |
| BRUNETTI2023-C17 | BRUNETTI2023 | End-date constituent universe | Established source limitation | Cross-market generalization | [C17](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c17--universe-uses-end-of-sample-constituents) |
| BRUNETTI2023-C18 | BRUNETTI2023 | Comprehensive cost coverage | Not supported | Transaction costs / turnover | [C18](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c18--all-economically-relevant-costs-are-modeled) |
| BRUNETTI2023-C19 | BRUNETTI2023 | Unreported broad robustness | Hypothesis-generating only | Pair selection | [C19](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c19--unreported-checks-establish-broad-robustness) |
| BRUNETTI2023-C20 | BRUNETTI2023 | Broad external generalization | Requires independent validation | Cross-market generalization | [C20](../literature/notes/brunetti_2023_preselection.md#claim-brunetti2023-c20--findings-generalize-to-pairs-trading-broadly) |
| CHEN2025-C01 | CHEN2025 | Similar-ETF pairing motivation | Motivation only | Pair selection | [C01](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c01---similar-etfs-can-motivate-relative-value-pairing) |
| CHEN2025-C02 | CHEN2025 | Thirty-pair selected-sample boundary | Established source boundary | Pair selection | [C02](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c02---the-initial-evidence-concerns-30-preselected-pairs) |
| CHEN2025-C03 | CHEN2025 | Correlation is not stationarity | Usable with explicit limitation | Cointegration / stationarity | [C03](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c03---correlation-does-not-establish-stationarity) |
| CHEN2025-C04 | CHEN2025 | Ratio is unit-beta equilibrium | Established conditional result | Cointegration / stationarity | [C04](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c04---ratio-stationarity-is-a-restricted-equilibrium) |
| CHEN2025-C05 | CHEN2025 | General cointegration permits beta not one | Established methodological distinction | Cointegration / stationarity | [C05](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c05---general-cointegration-permits-beta-other-than-one) |
| CHEN2025-C06 | CHEN2025 | Example spreads visually similar | Usable only as example evidence | Cointegration / stationarity | [C06](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c06---example-ratio-and-engle-granger-spreads-look-similar) |
| CHEN2025-C07 | CHEN2025 | Ratio substitutes generally for EG | Not supported | Cointegration / stationarity | [C07](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c07---ratio-can-generally-substitute-for-engle-granger) |
| CHEN2025-C08 | CHEN2025 | Cointegration terminology unclear | Established source limitation | Cointegration / stationarity | [C08](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c08---cointegration-test-terminology-is-internally-unclear) |
| CHEN2025-C09 | CHEN2025 | Many selected pairs lack full-sample stationarity | Usable with explicit limitation | Relationship stability | [C09](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c09---many-selected-pairs-lack-full-sample-stationarity) |
| CHEN2025-C10 | CHEN2025 | Stationarity time varies in examples | Usable with explicit limitation | Relationship stability | [C10](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c10---stationarity-appears-time-varying-in-examples) |
| CHEN2025-C11 | CHEN2025 | Monthly revalidation sequential in principle | Established procedure with caveat | Relationship stability | [C11](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c11---monthly-revalidation-is-sequential-in-principle) |
| CHEN2025-C12 | CHEN2025 | Stability gates exposure duration | Established design implication | Relationship stability | [C12](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c12---stability-directly-gates-exposure-duration) |
| CHEN2025-C13 | CHEN2025 | Longer eligibility and outcomes differ | Descriptive only | Relationship stability | [C13](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c13---longer-lasting-pairs-show-different-observed-outcomes) |
| CHEN2025-C14 | CHEN2025 | Stability causes profitability | Not identified | Relationship stability | [C14](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c14---stability-causes-higher-profitability) |
| CHEN2025-C15 | CHEN2025 | Adaptive intervention is necessary | Hypothesis-generating only | Intervention | [C15](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c15---adaptive-intervention-is-necessary) |
| CHEN2025-C16 | CHEN2025 | Rolling ratio Z-score | Procedural precedent only | Rolling normalization | [C16](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c16---rolling-ratio-z-score-operationalizes-deviations) |
| CHEN2025-C17 | CHEN2025 | Lower thresholds increase opportunities | Source-sample descriptive evidence | Rolling normalization | [C17](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c17---lower-entry-thresholds-increase-opportunities) |
| CHEN2025-C18 | CHEN2025 | Lower thresholds improve transferable economics | Requires independent validation | Rolling normalization | [C18](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c18---lower-thresholds-improve-transferable-profitability) |
| CHEN2025-C19 | CHEN2025 | Exit rules heuristic/ambiguous | Established source limitation | Intervention | [C19](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c19---exit-rules-are-heuristic-and-ambiguously-worded) |
| CHEN2025-C20 | CHEN2025 | Allocation changes exposure | Established accounting limitation | Transaction costs / turnover | [C20](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c20---allocation-comparisons-change-economic-exposure) |
| CHEN2025-C21 | CHEN2025 | Headline economics omit costs | Established source limitation | Transaction costs / turnover | [C21](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c21---headline-economics-do-not-establish-executable-net-returns) |
| CHEN2025-C22 | CHEN2025 | Performance reporting inconsistent | Established source inconsistency | Transaction costs / turnover | [C22](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c22---key-performance-reporting-is-internally-inconsistent) |
| CHEN2025-C23 | CHEN2025 | Refined design is bundled | Usable with explicit limitation | Intervention | [C23](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c23---the-refined-design-tests-a-bundled-adaptive-package) |
| CHEN2025-C24 | CHEN2025 | Refined package source performance | Usable with strong limitation | Intervention | [C24](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c24---refined-package-reports-strong-source-sample-diversification) |
| CHEN2025-C25 | CHEN2025 | Broad adaptive transfer | Hypothesis-generating only | Cross-market generalization | [C25](../literature/notes/chen_alexiou_2025_etf_pairs.md#claim-chen2025-c25---adaptive-packagegeneral-recommendations-transfer-broadly) |
| DAI2025-C01 | DAI2025 | Conditional covariance-object convergence | Usable with explicit limitation | Breakdown detection | [C01](../literature/notes/dai_2025_unconventional_refinement_triage.md#claim-dai2025-c01---conditional-convergence-of-the-estimated-covariance-object) |
| DAI2025-C02 | DAI2025 | Warning violates a sufficient convergence condition only | Established for citation within source scope | Breakdown detection | [C02](../literature/notes/dai_2025_unconventional_refinement_triage.md#claim-dai2025-c02---warning-is-a-violation-of-a-sufficient-condition-only) |
| DAI2025-C03 | DAI2025 | Warning identifies deterioration/future harm | Not supported | Breakdown detection | [C03](../literature/notes/dai_2025_unconventional_refinement_triage.md#claim-dai2025-c03---warning-identifies-instability-deterioration-or-future-harm) |
| DAI2025-C04 | DAI2025 | Temporary early-exit/removal procedure | Usable with explicit limitation | Intervention | [C04](../literature/notes/dai_2025_unconventional_refinement_triage.md#claim-dai2025-c04---intervention-definition-and-executable-timing) |
| DAI2025-C05 | DAI2025 | Warning-based intervention changes source-sample economics | Usable with explicit limitation | Intervention | [C05](../literature/notes/dai_2025_unconventional_refinement_triage.md#claim-dai2025-c05---acting-on-the-warning-improves-economic-outcomes) |
| DAI2025-C06 | DAI2025 | U.S. experiment is independent external validation | Not supported | Cross-market generalization | [C06](../literature/notes/dai_2025_unconventional_refinement_triage.md#claim-dai2025-c06---us-evidence-is-independent-external-validation) |
| SUN2025-C01 | SUN2025 | Five-family non-ML taxonomy | Established as an organizing taxonomy only | Pair selection / methods taxonomy | [C01](../literature/notes/sun_2025_survey_non_ml.md#key-claim-sun2025-c01--five-family-taxonomy) |
| SUN2025-C02 | SUN2025 | Method-use composition of assembled corpus | Usable with explicit count/protocol limitation | Pair selection / methods taxonomy | [C02](../literature/notes/sun_2025_survey_non_ml.md#key-claim-sun2025-c02--corpus-composition) |
| SUN2025-C03 | SUN2025 | Heterogeneous markets, assets, and frequencies | Established as descriptive mapping only | Cross-market generalization | [C03](../literature/notes/sun_2025_survey_non_ml.md#key-claim-sun2025-c03--heterogeneous-research-settings) |
| SUN2025-C04 | SUN2025 | Positive backtests commonly reported in sampled sources | Usable only as a statement about reported results | Economic interpretation | [C04](../literature/notes/sun_2025_survey_non_ml.md#key-claim-sun2025-c04--reported-profitability-is-common-in-the-summaries) |
| SUN2025-C05 | SUN2025 | General profitability and robustness | Not supported at stated generality | Economic interpretation | [C05](../literature/notes/sun_2025_survey_non_ml.md#key-claim-sun2025-c05--general-profitability-and-robustness) |
| SUN2025-C06 | SUN2025 | Adaptive/complex methods improve performance | Hypothesis-generating only | Breakdown detection / intervention | [C06](../literature/notes/sun_2025_survey_non_ml.md#key-claim-sun2025-c06--adaptivecomplex-methods-improve-performance) |
| SUN2025-C07 | SUN2025 | Reference-discovery value | Established with bibliographic-verification boundary | Evidence discovery | [C07](../literature/notes/sun_2025_survey_non_ml.md#key-claim-sun2025-c07--reference-discovery-value) |

### Unresolved evidence gaps

| Gap ID | Research question | Material missing link | Relevant Claim IDs | Project test opportunity | Status |
|---|---|---|---|---|---|
| GAP-001 | Mean-reversion speed | Independently validated link from formation-only speed to OOS persistence/economics | TI2024-C11-C14 | Possible only after a separate Stage VIII decision | Open |
| GAP-002 | Convergence filtering | Cutoff calibrated without realized evaluation performance and validated on unseen data | TI2024-C13-C14 | Development/held-out industry design could test after pre-freezing | Open |
| GAP-003 | Model specification | Formation-only fit versus economic performance under a common pair/trade sample | TI2024-C05-C07, C15 | Stage VIII-C could test a daily analogue only after decision | Open |
| GAP-004 | Source reproducibility | Actual stock-level unit-root test, null, rejection rule, and implementation | TI2024-C20 | Project cannot resolve source implementation | Open |
| GAP-005 | Cross-market transfer | Daily A-share replication of asymptotic/convergence concepts | TI2024-C09-C14, C18-C19 | Not part of frozen VIII-A; future decision required | Open |
| GAP-006 | Economic implementation | Incremental effect of integer ratio and realistic slippage/market impact | TI2024-C16-C17 | Not currently planned | Open |
| GAP-007 | Universe integrity | Brunetti results under point-in-time constituents, delistings, and inactive securities | BRUNETTI2023-C17 | Requires independent constituent-history source | Open |
| GAP-008 | Selection robustness | Alternative ranking metrics under exactly identical Engle-Granger downstream rules | BRUNETTI2023-C01-C10, C14 | Possible only after a separate Stage VIII decision | Open |
| GAP-009 | Execution realism | Bid-ask, borrow, slippage, delayed execution, and dynamic impact | BRUNETTI2023-C08, C11-C13, C18 | Current artifacts are insufficient | Open |
| GAP-010 | External validation | Pre-registered replication across A-share industries and final held-out industries | BRUNETTI2023-C09-C10, C20 | Stage VIII can test without altering frozen VIII-A | Open |
| GAP-011 | Source robustness | Reported results for 50/100 pairs and fixed EWMA decay | BRUNETTI2023-C19 | Cannot resolve without supplementary results/code | Open |
| GAP-012 | Ratio versus general cointegration | Systematic common-sample test of unit-beta ratio versus unrestricted EG | CHEN2025-C04-C08 | Possible only after a separate robustness decision | Open |
| GAP-013 | ETF sample selection | Full point-in-time ETF universe, inception handling, and deterministic pair selection | CHEN2025-C02, C09-C10 | Project cannot resolve source ETF history | Open |
| GAP-014 | Stability endogeneity | Common-horizon economics with persistence measured as an outcome rather than eligibility gate | CHEN2025-C11-C15 | Stage VIII-A can preserve this separation | Open |
| GAP-015 | Threshold validation | Prespecified threshold grid on an untouched sample | CHEN2025-C16-C18 | Requires a separate future robustness decision | Open |
| GAP-016 | ETF execution | Costs, borrow, slippage, impact, delayed fills, and corrected allocation accounting | CHEN2025-C19-C24 | Current data cannot reproduce | Open |
| GAP-017 | Source correction | Johansen/EG implementation, Table 4, recovery time, Fig. 9 horizon, and exit inequalities | CHEN2025-C08, C19, C22-C24 | Author/code clarification required | Open |
| GAP-018 | Adaptive intervention | Isolated and externally validated response to detected deterioration | CHEN2025-C15, C23-C25 | Optional VIII-D only after VIII-A-C and a researcher decision | Open |
| GAP-019 | Diagnostic implementation | Reconciled norm definition, covariance/cointegration object, and source code | DAI2025-C01-C03 | Cannot resolve from project data; author/code clarification required | Open |
| GAP-020 | Detection validity | Prespecified false-positive, false-negative, and lead-time evidence against independently labeled deterioration | DAI2025-C02-C03 | Possible only in a separately approved methods study | Open |
| GAP-021 | Intervention actionability | Legal next-observation fills, event-level counterfactuals, matched exposure, and complete costs under a frozen rule | DAI2025-C04-C05 | Optional future intervention work; not frozen Stage VIII | Open |
| GAP-022 | External validation | Untouched, protocol-locked market/sample replication without outcome-responsive redesign | DAI2025-C06 | Requires a new external sample and prospective protocol | Open |
| GAP-023 | Literature synthesis | Reproducible screening, corrected unique-study counts, quality/risk-of-bias assessment, publication-bias analysis, and standardized outcomes for the non-ML pairs-trading literature | SUN2025-C02-C06 | Not an empirical Stage VIII task; verify decision-relevant claims in primary sources | Open |

## Discovery Queue — Full Text Not Yet Verified

Discovery Queue entries are leads only and must not be treated as evidence.

| Citation / provisional citation | Year | Title | Discovery source | Why potentially relevant | Full-text search status | Date checked | Action needed |
|---|---:|---|---|---|---|---|---|
| None | — | — | — | No unverified paper was supplied or found during initialization. | — | — | Add leads only when discovered; verify full text before promotion. |

Do not add credibility scores, usable conclusions, claim records, or
methodological recommendations to this table.

## Reusable triage-note template

Use this template first for every newly reviewed full-text paper. Keep the
logic skeleton to roughly 3–10 major claims unless the paper genuinely requires
more. Triage claims are provisional note labels and do not enter the admitted
Claim-ID index unless the paper proceeds to light or deep admission.

```markdown
# Paper: [local/source label]

## Source
- Citation: [verified citation]
- Local file: [actual path]
- SHA-256: [hash]
- Full-text verified: [Yes — required]

## Evidence questions addressed
[EQ IDs, or None]

## Research question
[question]

## Data / sample / setting
[compact factual description]

## Core methodology
[compact factual description]

## Logic skeleton
[C1 -> C2 -> C3; approximately 3–10 core claims]

## Main empirical/theoretical results
[bounded summary]

## Immediate red flags
- Look-ahead: [brief check]
- Researcher-level tuning: [brief check]
- Survivorship: [brief check]
- Selection bias: [brief check]
- Multiple testing: [brief check]
- Denominator/comparator ambiguity: [brief check]
- Transaction-cost omission: [brief check]
- Unsupported generalization: [brief check]
- Obvious material contradictions encountered: [brief check]

## Relevance to current project
[relationship]

## Missing link addressed
[gap or None]

## Remaining missing link
[gap]

## Triage decision
[ARCHIVE / LIGHT / DEEP]

## Reason for decision
[expected impact on current evidence questions and research decisions]
```

## Reusable light-note template

Use this template for useful supporting evidence that does not determine a core
decision. Numerical IECS and PTS are omitted unless a named claim is escalated
to deep review.

```markdown
# Paper: [EVIDENCE_REGISTER_ID]

## Metadata
[citation, local file, SHA-256, full-text verification, publication status]

## Evidence questions addressed
[EQ IDs]

## Compact logic chain
[Claim IDs and major dependencies]

## Key claim [CLAIM_ID]
- Claim: [precise bounded paraphrase]
- Source location and exact supporting evidence: [page/section/table/figure]
- Evidence status: [supported / qualified / weak / unsupported]
- Major dependencies: [only those required to understand the inference]
- Major limitations: [limitations]
- Direct-use boundary: [permitted and prohibited use]
- Missing link: [gap]
- Relationship to current evidence: [support/conflict/non-comparability]
- Escalate this claim to DEEP: [Yes/No and reason]

## Paper-level direct-use boundary
[boundary]

## Remaining evidence gaps
[gaps]

## Escalation decision
[No escalation / named claims for DEEP]
```

## Reusable deep-note template

This is the existing schema-v2 forensic template. Use it for deep claims, not as
the default for every admitted paper. Copy this entire section when a paper or
claim qualifies for deep review. Replace all bracketed instructions. Delete no
required field; use `Not applicable`, `Not reported`, or `Unknown after
full-text review` where appropriate.

---

# Paper: [EVIDENCE_REGISTER_ID]

## Admission audit

- Evidence-note schema version: [v2]
- Review depth: [deep; identify claim-level scope if only selected claims are deep]
- Complete full text reviewed: [Yes — required]
- Stable full-text source: [URL, DOI landing page with accessible full text, or
  repository path]
- Date full text accessed: [YYYY-MM-DD]
- Reviewer: [name/identifier]
- Full-text availability status: [open full text / authorized local copy /
  archived full text]
- Admission notes: [identity/version verification]

## Paper-level metadata

### Bibliographic information

- Evidence Register ID: [ID]
- Full citation: [citation]
- Authors: [authors]
- Year: [year]
- Title: [title]
- Journal / working-paper series: [venue]
- Volume / issue / pages: [details or Not applicable]
- DOI: [DOI or Not reported]
- Stable full-text source: [source]
- Date full text accessed: [date]
- Full-text availability status: [status]
- Publication status: [peer reviewed / working paper / preprint / thesis /
  other]

### Research context

- Central research question: [question]
- Market(s): [markets]
- Country / region: [location]
- Asset class: [asset]
- Security universe: [universe]
- Industry scope: [scope]
- Sample period: [period]
- Data frequency: [frequency]
- Data source: [source]
- Approximate sample size: [size and unit]
- Formation-period design: [design]
- OOS / trading-period design: [design]
- Pair-selection procedure: [procedure]
- Spread / relationship definition: [definition]
- Stationarity / cointegration method: [method]
- Trading signal: [signal]
- Execution convention: [convention]
- Transaction-cost treatment: [treatment]
- Main econometric/statistical methods: [methods]
- Robustness procedures: [procedures]
- Multiple-testing treatment: [treatment or none]

Do not put credibility judgments in the objective metadata section.

## Logic-Chain Overview

Reconstruct the argument as a graph. Preserve branches and gaps. Do not repair
missing links on the authors' behalf.

```text
[ID]-C01: [claim]
    ├──→ [ID]-C03: [claim]
[ID]-C02: [claim]
    ┘
[ID]-C04: [independent branch]
    └──→ [ID]-C05: [final conclusion]
```

### Logic-chain notes

- Branches: [description]
- Explicit assumptions: [IDs]
- Unstated but necessary assumptions: [description; do not create one unless
  actually necessary]
- Apparent unsupported transitions: [from ID to ID and why]

## Contradiction Ledger

Record every material source-internal numerical, textual, methodological, or
bibliographic contradiction. Do not silently resolve a conflict by choosing the
more plausible statement. Use `None identified after full-text review` only when
the complete source was checked.

| Contradiction ID | Type | Source locations | Conflicting statements | Affected Claim IDs | Resolution status | Impact on interpretation |
|---|---|---|---|---|---|---|
| [ID]-X01 | [numerical / textual / methodological / bibliographic / other] | [page, section, table, figure, footnote] | [statement A versus statement B] | [Claim IDs] | [unresolved / clarified by source / author clarification required / resolved with authoritative correction] | [bounded effect on claims and use] |

Contradiction IDs are stable and must not be reused. Resolution status describes
what is known; it does not authorize rewriting the source. If a contradiction is
immaterial, explain why.

## Claim records

Future deep claim records should normally remain within 150-250 words. Put
paper-wide context in metadata, the logic graph, temporal audit, contradiction
ledger, or final synthesis once. Reference those stable records rather than
restating them.

### Claim [CLAIM_ID]

| Field | Compact record |
|---|---|
| Claim | [Precise bounded paraphrase.] |
| Type / mode / role | [claim type]; [theoretical / empirical / mixed]; [logic role] |
| Source | [Exact page/section/table/figure and supporting result.] |
| Dependencies | [e.g., `necessary C01/C02; corroborative T05`; `None` if direct.] |
| Contradictions | [e.g., `X01/X03`; `None identified` if applicable.] |
| Empirical record | `unit_of_analysis`: [...]; `denominator`: [...]; `comparison_set`: [...] |
| Inference / vulnerability | [Required inference and only the material alternative or limitation.] |
| Temporal integrity | `observation_level`: [...]; `researcher_level`: [...] |
| Status / direct-use boundary | [Research-use status]; permitted role and scope; prohibited stronger use. |

For a theoretical claim, use `Not applicable` for empirical-record fields.
Decompose mixed claims when feasible. Put shared leakage findings, source
background, and alternative explanations in paper-level tables and reference
them by ID instead of repeating them here.

**Compact IECS**

Use the component set matching `claim_evidence_mode`. Each justification should
normally be one concise sentence or phrase.

| Component scores | Total | Compact rationale |
|---|---:|---|
| [theoretical: AC/20, LV/20, MC/20, PE/20, SD/20; or empirical: ED/20, ID/20, SS/20, RB/20, TI/20] | **[IECS]/100** | [One compact sentence identifying the decisive strength and weakness.] |

For a non-decomposable mixed claim, record theoretical and empirical component
sets compactly and explain the non-mechanical final IECS in one sentence.

**Compact PTS - only when materially required**

| Component scores | Total | Compact rationale |
|---|---:|---|
| MI/20, AI/20, DH/20, MS/20, TI/20 | **[PTS]/100** | [One sentence identifying decisive transfer similarities/differences.] |

If PTS is not decision-relevant, write `PTS: not calculated - [reason]`.

**Missing-link record**

- `missing_link`: [specific missing evidence]
- `validation_test`: [concrete test]
- `project_testability`: [Yes / Partially / No / Not currently, with brief reason]
- `relevant_stage`: [project stage or Not applicable]

## Dependency audit

Record each material edge once. Claim records should reference the edge/Claim ID
rather than repeat its explanation.

| Downstream claim | Typed dependency edge | Weakest material dependency | Independent path | Propagated limitation |
|---|---|---|---|---|
| [Claim ID] | [upstream -> downstream; necessary / sufficient / corroborative / contextual] | [ID] | [ID or None] | [bounded effect] |

Document strong upstream claims separately from weak downstream conclusions.

## Paper-level synthesis

This is the note's single location for integrated prose interpretation. Elsewhere,
prefer structured records and ID references. Do not assign the paper one overall
credibility grade or restate every claim.

### Strongest usable claims

- [Claim ID]: [why useful and its source-scope boundary]

### Claims requiring caution

- [Claim ID]: [missing link and required caveat]

### Claims not currently usable

- [Claim ID]: [why]

### Methods worth borrowing

For each method:

- Method: [name]
- What it does: [function]
- Why useful: [reason]
- Required assumptions: [assumptions]
- Directly transferable: [Yes/No/Partially]
- Required project changes: [changes, or none]

Borrowing a method does not imply accepting the paper's substantive conclusion.

### Research-design implications

[What the paper may motivate or test in Stage VIII. Do not change Stage VIII
methodology here. Any methodological change requires a separate explicit
research decision.]

### Cross-Paper Evidence Map updates

- Categories updated: [categories]
- Supporting IDs added: [IDs]
- Conflicting IDs added: [IDs]
- New unresolved gaps: [gaps]

---

## Register maintenance checklist

Before saving an admitted paper record, confirm:

- [ ] Complete full text was reviewed.
- [ ] Bibliographic identity and version are unambiguous.
- [ ] Every substantive claim has a unique Claim ID.
- [ ] Every claim has exactly one `claim_evidence_mode`.
- [ ] Mixed claims were decomposed where feasible; any retained mixed claim has
      separate theoretical and empirical subscores.
- [ ] The logic map preserves branches and unsupported transitions.
- [ ] Every dependency edge has a `dependency_type`.
- [ ] Evidence references point to exact pages/sections/tables/figures.
- [ ] IECS uses the evidence-mode-specific framework and every component has a
      concise written justification.
- [ ] PTS is independent of IECS.
- [ ] Empirical/mixed claims record `unit_of_analysis`, `denominator`, and
      `comparison_set`; theoretical claims explicitly mark them not applicable.
- [ ] Missing links use the four required fields and specify concrete tests.
- [ ] Direct-use and prohibited-use boundaries are explicit.
- [ ] Observation-level leakage and researcher-level adaptation/holdout reuse
      were assessed separately.
- [ ] The Contradiction Ledger is complete or explicitly records none found.
- [ ] Dependency weaknesses propagate to downstream conclusions.
- [ ] Connections to frozen pharma evidence do not alter that evidence.
- [ ] Stage VIII relevance does not silently change frozen methodology.
- [ ] Cross-Paper Evidence Map entries use admitted Claim IDs only.
- [ ] Deep claim records normally remain within 150-250 words; any necessary
      exception is explained.
- [ ] Shared context, dependencies, and contradictions are recorded once and
      referenced by stable IDs.
- [ ] Integrated prose appears only in the final paper-level synthesis.
- [ ] The stopping rule was applied and further review would plausibly change a
      decision, evidence-question answer, missing-link assessment, or use boundary.
