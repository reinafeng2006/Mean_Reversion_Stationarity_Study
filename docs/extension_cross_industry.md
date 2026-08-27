# Extension: Cross-Industry Generalization

## Status and separation from the core study

This document defines a design-only extension to the completed pharmaceutical
spread mean-reversion study. Stage VIII-1B has frozen a technically eligible C3
list using taxonomy, listing, provider availability, date bounds, and calendar
coverage only. No development/held-out assignment has been executed, no
cross-industry price panel has been saved, and no cross-industry empirical
outcome has been inspected.

The completed chemical-pharmaceutical-preparations study is the development
and discovery industry. Its results may motivate prespecified replication
hypotheses, but they cannot constitute external validation. The frozen pharma
methodology, artifacts, Results, Discussion, and Conclusion remain unchanged.
Cross-industry evidence must be stored and reported separately and must not be
used to revise the historical pharma analysis.

## Extension objective

The extension asks whether the principal stability patterns observed in the
development industry generalize across independently selected A-share
industries. It separates four questions:

1. Do the frozen M0 findings replicate outside pharma?
2. How much genuine descriptive heterogeneity exists across industries?
3. Can formation-only information generalize to an industry not used for model
   development?
4. Only after those questions are answered, can a prespecified adaptive
   intervention improve on M0 outside the development setting?

The extension is not a search for the industry, model, or parameter combination
with the strongest observed performance.

## Existing taxonomy-source audit

The existing taxonomy inventory supports protocol design but not final industry
selection:

- `data/raw/metadata/taxonomy/company(2).parquet` contains 2,483 rows and 2,483
  unique security codes, with no duplicate codes or missing `c1_name`,
  `c2_name`, or `c3_name` values in the existing audit.
- `company(2)` has broader standalone coverage than `company(1)` (2,483 versus
  1,172 unique codes) and was therefore appropriate for the pharma taxonomy
  inventory.
- The sources must not be merged blindly. Existing overlap diagnostics record
  689 shared codes/full rows and 483 codes present only in `company(1)`, so
  `company(2)` is not a superset.
- The snapshot does not establish its taxonomy provider, version, or effective
  date. It cannot reconstruct point-in-time industry membership, historical
  status, or survivorship-free universes.
- Security codes carry `.SH` or `.SZ` suffixes, but listing dates and historical
  status require separate verified metadata.

Accordingly, the first implementation task would be a provenance and taxonomy
audit, not a price or outcome analysis. Until source provenance is resolved,
every proposed industry universe must be labelled a static-snapshot prototype.

### Stage VIII-1 factual audit (2026-08-26)

The outcome-blind repository audit confirms that `company(2).parquet` exposes
three name-based hierarchy levels but no industry-code fields: 30 distinct C1
labels, 133 distinct `(C1, C2)` paths, and 319 distinct `(C1, C2, C3)` paths
covering 2,483 unique securities. The six source fields are `codenum`, `name`,
`Prov`, `c1_name`, `c2_name`, and `c3_name`. All security codes and hierarchy
labels are complete and security membership is unique in this snapshot.

The audit did not resolve the taxonomy provider, version, or effective date.
The data therefore remain a current/static membership snapshot rather than a
point-in-time industry history. `company(1)(1).parquet` remains a separate,
unexplained 1,172-security snapshot and was not merged. Embedded Parquet
metadata identifies only the serialization software (`pyarrow` 24.0.0 / pandas
3.0.2), not the economic taxonomy source or observation date.

The machine-readable inventory covers all three levels, with the C3 paths as
the proposed common comparison unit. It records static membership, SH/SZ
composition, verified local Sina availability, verified listing-date
distributions, and date-only formation-coverage feasibility for 2018–2025.
No return or relationship outcome was calculated. The artifacts are:

- `data/intermediate/cross_industry/taxonomy_candidate_ledger.parquet`;
- `data/intermediate/cross_industry/industry_inventory.parquet`;
- `outputs/diagnostics/cross_industry/industry_inventory.csv`; and
- `outputs/diagnostics/cross_industry/universe_audit_report.md`.

Only the 63-stock pharma C3 path has a complete repository-local listing and
provider assessment: 59 stocks have verified Sina histories. Its potential
eligible-stock counts for the complete 2018–2025 windows are respectively 23,
31, 38, 45, 52, 53, 56, and 58, implying 253, 465, 703, 990, 1,326, 1,378,
1,540, and 1,653 possible unordered pairs. These are technical upper bounds
before Stage-I selection, not Stage VIII outcomes, and pharma remains development
evidence only.

At C3, 167 paths have fewer than six static members and are mechanically
insufficient for the frozen K=5 design. The other 151 non-pharma paths have at
least six static members but lack complete repository-local listing/provider
assessment, so they are ambiguous rather than failed. No external industry is
yet confirmed technically eligible; this reflects missing technical metadata,
not inspected mean-reversion quality.

### Stage VIII-1B technical metadata completion (2026-08-26)

For this extension, `company(2).parquet` is the provisional authoritative
static taxonomy snapshot. The audit records `taxonomy_point_in_time = False`,
`taxonomy_effective_date = unknown`, and `taxonomy_provider = unknown`.
Membership was not changed and no alternate taxonomy was substituted.

Exchange-backed current/delisted rosters verified listing dates for 2,482 of
2,483 taxonomy securities. The sole roster gap, `300114.SZ`, was verified as
listed on 2010-08-27 using the official SZSE 2010 events record. Thus listing
coverage is 2,483/2,483. Exchange interfaces supplied 84 termination-date
records among taxonomy members, but these are not a complete historical status
panel; notably, the SSE interface labels its termination-list field as a
suspension date.

Sina assessment was required for 1,993 securities: all members of C3 paths with
at least six static stocks plus the pharma reference. All 1,993 were assessed
sequentially through `ak.stock_zh_a_daily` with `adjust="qfq"`; 1,919 were
available and 74 were unavailable after retries. The remaining 490 securities
belong to C3 paths already mechanically insufficient for K=5 and were labelled
assessment-not-required, not unavailable. Only dates and date counts were
retained; price values and research outcomes were not analyzed.

Applying the frozen technical rule produces 25 `ELIGIBLE_EXTERNAL` C3 paths,
293 `TECHNICALLY_INSUFFICIENT` paths, one
`PHARMA_DEVELOPMENT_REFERENCE`, and zero `UNRESOLVED_METADATA` paths. Eligible
external economic-universe sizes range from 8 to 82 stocks. Because 25 is above
the frozen minimum of eight, the granularity stop rule passes and C3 remains
the primary extension granularity. No C2 redesign is triggered.

Stage VIII-1B artifacts are kept under the `cross_industry` namespace:

- `data/intermediate/cross_industry/security_technical_metadata.parquet`;
- `data/intermediate/cross_industry/completed_industry_inventory.parquet`;
- `data/intermediate/cross_industry/eligibility_by_window.parquet`;
- `outputs/diagnostics/cross_industry/metadata_acquisition_report.md`;
- `outputs/diagnostics/cross_industry/taxonomy_provenance_report.md`; and
- `outputs/diagnostics/cross_industry/final_technical_eligibility_report.md`.

## Ex-ante industry-selection protocol

No industry is selected in this document. Candidate industries must be screened
without using returns, correlations, cointegration results, stationarity
survival, beta drift, Z-scores, strategy performance, or any other outcome from
the proposed industry.

### Taxonomy unit

Before selection, freeze one common taxonomy depth for all replication
industries. A C3 path offers greater economic homogeneity but may produce small
samples; a C2 path offers larger samples but can combine economically distinct
activities. Mixing C2 and C3 definitions across industries is prohibited unless
a deterministic aggregation rule is approved before outcome inspection.

Each candidate must have:

- an exact `c1_name / c2_name / c3_name` path or an explicitly frozen higher-
  level aggregation;
- one documented source snapshot and deduplication rule;
- internally consistent labels with no missing classification;
- mechanically valid SH/SZ security codes; and
- a documented treatment of codes present in only one company snapshot.

### Size and data feasibility

For each candidate taxonomy unit, calculate only ex-ante feasibility measures:

- static unique-stock count;
- verified listing-date availability;
- provider availability count and rate;
- formation-window eligible-stock counts under the frozen 95% coverage rule;
- number of complete annual windows that can be constructed;
- the theoretical maximum number of unordered pairs by window; and
- whether Top K=5 is mechanically meaningful in every intended window.

The minimum static stock count, minimum eligible stocks per window, minimum
number of complete windows, and minimum resulting pair-window sample size must
be frozen before any candidate-industry price relationship or outcome is
examined. Candidates that fail a threshold are excluded for feasibility, not
for weak empirical results. Liquidity may be summarized ex ante but no new
liquidity exclusion may be introduced without a separately frozen rule.

Stage VIII-1 freezes the feasibility rule as an exact C3 path with
complete listing-date and Sina-provider assessment, at least 80% verified Sina
availability, at least six potentially eligible stocks under the existing 95%
formation-coverage rule in every complete 2018–2025 window, and at least 15
possible unordered pairs in every window. Six is the mechanical minimum needed
to rank five other stocks and `C(6,2) = 15`. The all-eight-window requirement
keeps the replication horizon comparable. These thresholds were specified
without inspecting any new-industry return or relationship outcome.

### Selection and assignment

The selection process must proceed in this order:

1. Freeze taxonomy depth, provenance treatment, feasibility variables, and
   numerical thresholds.
2. Construct a taxonomy-only candidate ledger.
3. Join listing and provider-availability metadata, without computing price
   relationships or outcomes.
4. Apply the frozen feasibility rules mechanically.
5. Freeze the eligible industry list and assign each industry to either the
   development pool or the final held-out pool.
6. Record the assignment and hashes of the universe inputs before any new
   industry outcome is computed.

Pharma is always part of the development/discovery pool. Final held-out
industries must not be used to choose predictors, transformations, thresholds,
hyperparameters, evidence classifications, or stopping rules. Once outcomes
from a held-out industry are inspected, that industry can never be reclassified
as development data within the same confirmatory exercise.

The number and composition of development and held-out industries, and whether
assignment is deterministic or seeded random, remain unresolved. The assignment
rule must prevent discretionary allocation based on perceived economic
similarity after outcome inspection.

The future split policy is frozen, but no assignment is executed here. Pharma
remains development/discovery evidence and can never be held out. Approximately
25% of the frozen eligible external list must be reserved for final validation,
with a minimum of four held-out industries when sufficient industries exist.
Assignment must be deterministic and C1-stratified, and no Stage VIII-A/B/C
outcome may enter it.

With 25 eligible external paths, exact 25% allocation equals 6.25 industries.
Most C1 strata contain only one or two eligible paths; a simple every-third
within-stratum rule would reserve only the three paths arising from the three
strata of size three and would miss the four-industry minimum. A deterministic
rounding, global rebalancing, and tie-break rule must therefore be frozen by the
researcher before outcomes. The split remains unexecuted.

## Stage VIII-A: frozen cross-industry M0 replication

### Purpose

Stage VIII-A applies the existing M0 pipeline independently to each selected
industry. It is a replication stage, not a pooled re-estimation or parameter
search.

### Inherited baseline

Unless a difference is explicitly approved before data inspection, every
industry inherits:

- 36 calendar months of formation;
- the following 12 calendar months as OOS;
- annual rolling windows;
- window-specific `eligible_basic=True` membership;
- 95% formation coverage against the independent A-share calendar;
- directed Top K=5 return-correlation screening and its undirected union;
- raw Engle-Granger `p < 0.05` formation selection;
- mechanically ordered Y/X orientation;
- formation-fixed OLS alpha and beta for the OOS M0 spread;
- no price or return filling;
- strictly lagged rolling-Z lookback `L=60`;
- entry at `|Z| >= 2.0` and exit at `|Z| < 0.5`;
- next-common-observation execution with no direct reversal;
- unit-gross fixed-beta weights;
- 5, 10, and 20 bps per unit traded notional; and
- complete annual OOS windows as primary, with incomplete YTD evidence separate.

No pharma result may be used to relax these rules for another industry.

### Primary replication targets

Stage VIII-A has exactly four primary targets:

1. **OOS stationarity survival:** the share of Stage-I-selected complete-year
   pair-windows satisfying the frozen OOS residual-ADF criterion.
2. **Rolling-normalization absorption:** fixed versus rolling `|Z| >= 2`
   frequency using valid observations under the existing denominator rules.
3. **Baseline pair-window economic performance:** gross, 5/10/20-bps net,
   Sharpe, turnover, trades, and exposure summaries under M0. These remain
   pair-window outcomes, not portfolio returns.
4. **Beta-drift/performance association:** the frozen descriptive Stage V-A
   relationships, with particular attention to gross return, gross Sharpe, and
   10-bps net return.

Report industry-level estimates and uncertainty/descriptive sample size before
any pooled summary. A pooled result must not hide a direction reversal or an
industry with too few valid pair-windows.

### Replication classification

Before execution, freeze qualitative criteria for `replicated`,
`partially replicated`, `not replicated`, and `not comparable`. Classification
must consider the full prespecified evidence for each target and may not be
based on a single favorable metric. No industry is removed after seeing a
non-replication.

## Stage VIII-B: descriptive cross-industry heterogeneity

Stage VIII-B begins only after VIII-A outputs are frozen. Its purpose is to
describe variation, not explain it causally or identify a preferred industry.

At minimum, summarize by industry and year:

- eligible stocks, candidate pairs, selected pair-windows, and complete OOS
  sample size;
- stationarity survival and continuous OOS persistence measures;
- level, volatility, phi, and beta drift;
- fixed and rolling extreme-Z frequency;
- M0 gross/net outcomes, Sharpe, turnover, and exposure; and
- beta-drift/performance rank associations.

Use industry-level distributions, ranks, and directional consistency. Pooled
pair-window regressions must account for shared stocks, repeated windows, and
industry clustering if inferential claims are proposed. Stage VIII-B remains
descriptive unless an inferential protocol is frozen in advance. It must not
turn observed industry differences into taxonomy, parameter, or sample
selection rules for VIII-A.

## Stage VIII-C: formation-only generalizable stability modeling

### Objective

Stage VIII-C asks whether information available by formation end can generalize
to a completely omitted industry. The primary validation design is
leave-one-industry-out (LOIO), not random pair-window cross-validation.

### Development and held-out discipline

Model design begins only in the development pool, which includes pharma. Final
held-out industries remain sealed while predictor definitions, transformations,
loss functions, regularization, hyperparameter grids, missing-data rules, and
decision metrics are frozen.

Within the development pool, each LOIO fold must:

1. omit one entire development industry;
2. fit every standardization and model parameter on the remaining industries;
3. evaluate once on the omitted industry; and
4. preserve industry-level and pooled-out-of-fold results.

No pair-window from the omitted industry may influence preprocessing, feature
selection, calibration, or threshold choice. Repeated pairs and shared stocks
within an industry must remain grouped; random row-level splitting is
prohibited.

Only after the formula and acceptance criteria are frozen from development
LOIO evidence may the final model be fit on all development industries and
evaluated once on the sealed held-out industries. Held-out outcomes cannot be
used for model revision within the confirmatory analysis. Any subsequent model
change starts a new, explicitly exploratory protocol with new held-out data.

### Predictor boundary

Candidate predictors must be formation-only and interpretable. The existing
Stage VI-A definitions may be considered because they were developed in pharma,
but their inclusion is not automatically justified. No OOS drift, survival,
strategy outcome, industry result, or learned feature derived from an OOS
window may enter. Industry identifiers may be used only under a prespecified
generalization model that remains identifiable for an unseen industry; fixed
industry dummies cannot predict a new held-out industry.

The target definition, primary metric, calibration rule, predictor set, model
class, and minimum industry count remain unresolved and must be frozen before
LOIO execution. Descriptive in-sample AUC is not an acceptable generalization
claim.

## Stage VIII-D: optional adaptive intervention experiments

Stage VIII-D is deferred until VIII-A, VIII-B, and VIII-C are complete and
frozen. It is not authorized by this design note.

An intervention experiment may proceed only if prior stages provide a
prespecified combination of:

- cross-industry replication of the relevant instability channel;
- temporally valid information available before action;
- stable direction across development industries and LOIO folds;
- an externally frozen intervention rule; and
- a held-out evaluation plan that compares against unchanged M0 under identical
  execution and cost conventions.

Pharma's M1 and permanent-deactivation results motivate caution, not a choice of
new intervention. VIII-D must not reuse held-out outcomes to select an adaptive
model, threshold, warning streak, exposure rule, or cost assumption. A decision
not to proceed is a valid stopping outcome.

## Leakage controls

All stages inherit the core temporal controls and add industry-level controls:

- select taxonomy units and development/held-out assignment before inspecting
  new-industry price outcomes;
- calculate eligibility without return, pair, stationarity, or performance
  information;
- use formation-only pair selection, EG testing, coefficients, predictors, and
  calibration;
- keep M0 alpha and beta fixed throughout each OOS window;
- lag rolling normalization and online information exactly as documented;
- execute signals or interventions only at the next common observation;
- fit preprocessing within each LOIO training fold, never on all industries;
- prohibit held-out-industry feedback into model or protocol design; and
- preserve complete-year/YTD separation within every industry.

Every artifact must carry taxonomy path, industry role, formation/trading
window, source snapshot identifier, provider, adjustment, and a formation-only
or held-out audit flag where applicable.

## Stopping rules

Stop before outcome analysis if:

- taxonomy provenance or the common classification unit cannot be documented;
- an industry assignment was influenced by price or outcome inspection;
- minimum ex-ante feasibility thresholds were not frozen;
- provider or adjustment conventions cannot be applied uniformly;
- development and held-out industries cannot be separated cleanly;
- required point-in-time inputs would be silently inferred or filled; or
- a proposed change would overwrite or reinterpret frozen pharma artifacts.

Stop VIII-A for a candidate industry and report `not comparable` if the frozen
minimum eligible-stock, window, or pair-window requirements are not met. Do not
replace the industry after seeing outcomes.

Stop VIII-C before final held-out evaluation if LOIO preprocessing or model
fitting leaks omitted-industry information, the design is numerically
unidentified, or the prespecified minimum number of development industries is
not met. Stop VIII-D unless VIII-A–C satisfy their frozen evidence gates.

## Required implementation architecture

The extension must not modify `src/core` or overwrite core artifacts. Proposed
new modules are:

```text
src/cross_industry/
    taxonomy_protocol.py
    build_universes.py
    replicate_m0.py
    heterogeneity.py
    loio_stability.py
    intervention.py          # deferred; create only if VIII-D is authorized

tests/cross_industry/
    test_taxonomy_protocol.py
    test_build_universes.py
    test_replicate_m0.py
    test_heterogeneity.py
    test_loio_stability.py
```

The implementation may call stable core functions through documented
interfaces, but it must not patch core constants or write into frozen pharma
paths.

### Proposed data artifacts

```text
data/intermediate/cross_industry/
    taxonomy_candidate_ledger.parquet
    industry_assignment.parquet
    universe_by_industry.parquet
    eligibility_by_industry_window.parquet

data/processed/cross_industry/
    stage_viii_a_replication.parquet
    stage_viii_b_heterogeneity.parquet
    stage_viii_c_loio_predictions.parquet
    stage_viii_d_intervention.parquet       # only if authorized
```

Raw price storage, if later approved, must remain provider-explicit and
industry-neutral; a security appearing in multiple taxonomy units should have
one canonical raw history rather than duplicated provider downloads.

### Proposed diagnostics and reports

```text
outputs/diagnostics/cross_industry/
    taxonomy_source_audit.md
    industry_selection_protocol.md
    industry_feasibility.csv
    leakage_audit.md
    stage_viii_a_report.md
    stage_viii_b_report.md
    stage_viii_c_report.md
    stage_viii_d_report.md                  # only if authorized
```

### Proposed final tables

1. Taxonomy, assignment, and ex-ante feasibility by industry.
2. Sample construction by industry and walk-forward window.
3. OOS stationarity survival by industry and year.
4. Fixed-versus-rolling normalization absorption by industry.
5. M0 pair-window economics by industry and cost level.
6. Beta-drift/performance associations by industry.
7. Cross-industry heterogeneity summary.
8. Development-pool LOIO performance by omitted industry.
9. Final held-out evaluation, reported once and separately.

### Proposed final figures

- stationarity survival by industry and year;
- fixed-versus-rolling extreme-Z frequency by industry;
- M0 economic distributions by industry;
- beta-drift/performance association intervals or rank summaries;
- four-target replication map; and
- LOIO development results and final held-out results in separate panels.

Figures must show sample sizes and must not rank industries as investment
opportunities.

## Unresolved methodological decisions

Stage VIII-1 resolves the common taxonomy unit and technical thresholds: use
exact C3 paths, require complete listing/provider assessment, require at least
80% verified Sina availability, and require at least six eligible stocks and 15
possible pairs in every complete 2018–2025 window. A path with fewer than six
static stocks is technically insufficient; a larger path with incomplete
technical assessment is ambiguous, not failed.

The following remain unresolved and must be frozen before their relevant stage:

1. taxonomy provider/version and effective-date treatment;
2. continued use of `company(2)` alone versus a documented reconciliation of
   both company snapshots;
3. deterministic C1-stratified rounding, global rebalancing, and tie-break rule
   for the already frozen approximately-25%/minimum-four held-out policy;
4. LOIO predictor set, preprocessing, model class, regularization, primary
   metric, and acceptance criterion;
5. dependence-aware uncertainty or inference method;
6. treatment of securities mapped to multiple candidate taxonomy units;
7. provider and point-in-time data strategy beyond the current prototype; and
8. the evidence gate required to authorize Stage VIII-D.

Decision 3 must be resolved and the split executed before any Stage VIII-A
outcome is inspected. Taxonomy limitations in decisions 1–2 must remain explicit.

None of these decisions may be chosen from new-industry replication,
stationarity, or performance outcomes.

## Current status

Stage VIII-1B outcome-blind technical metadata completion is complete. Twenty-
five external C3 paths are technically eligible, the C3 breadth stop rule
passes, and no technically feasible path remains unresolved. Pharma remains the
development/discovery industry. The development/held-out assignment has not
been executed, no model has been implemented, and no Stage VIII-A–D empirical
result exists.
