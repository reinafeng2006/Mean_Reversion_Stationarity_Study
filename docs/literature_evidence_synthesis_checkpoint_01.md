# Literature Evidence Synthesis Checkpoint 01

Date: 2026-08-27

## Scope and evidence boundary

This checkpoint synthesizes only the admitted evidence from Ti et al. (2024),
Brunetti and De Luca (2023), Chen and Alexiou (2025), the selectively admitted
Dai et al. (2025) claims, the admitted-light Sun (2025) claims, and the frozen
Pharma Stages I–VII. It does not alter any source assessment, frozen result, or
Stage VIII methodology. External studies differ materially in market, asset,
frequency, selection, execution, and validation design; shared vocabulary is not
treated as proof of comparability.

## Research Gap Matrix

| EQ | Current external evidence (admitted Claim IDs) | Current internal evidence | Supported now | Not supported now | Main missing link | Stage VIII testability | Priority | Conflict status |
|---|---|---|---|---|---|---|---|---|
| **EQ1 — Pair-selection portability** | `TI2024-C05-C07`, `TI2024-C15`; `BRUNETTI2023-C01-C09`, `BRUNETTI2023-C12`, `BRUNETTI2023-C14`; `CHEN2025-C01-C03`; `SUN2025-C01-C02`, `SUN2025-C07` | Stage I used directed return-correlation Top K=5 followed by an undirected union and formation-only Engle–Granger screening; Stage VII found similar survival classifications at K=3/5/10. | Preselection is substantive: alternative rankings can change candidate composition, search burden, downstream cointegrated samples, and conditional economics. | No universally superior ranking metric; no evidence that optimizing selection on pharma or new-industry outcomes would improve external validity. | Hold one selection rule fixed while industries change, so selection effects are not confused with industry effects. | **Directly**, as a design control; not as a metric competition. | **Secondary Stage VIII / design control** | **Consistent** |
| **EQ2 — Stationarity versus speed** | `TI2024-C01-C04`, `TI2024-C11-C12`, `TI2024-C19-C20`; `BRUNETTI2023-C04`, `BRUNETTI2023-C14`; `CHEN2025-C03-C10`; `SUN2025-C01-C02` | Stage II: 61/331 complete-year pairs survived the OOS ADF rule (18.43%), with median OOS phi 0.9676 and valid median half-life 21 common observations. Stage III separated phi drift from beta, level, and volatility drift. Stage V-A found phi drift near zero in pooled economic associations. Stage VII raised survival to 36.4% under formation BH/FDR. | Stationarity, persistence coefficient, and model-implied speed are conceptually distinct; a stationary relationship can still differ in speed, and stationarity can vary over time. | Faster modeled convergence has not been independently shown to imply OOS survival or superior economics under the project design. | Common-sample, formation-only speed diagnostics linked separately to later statistical persistence and economics across industries. | **Partially** under frozen replication; direct prediction would require a separately frozen analysis. | **Secondary Stage VIII** | **Partially consistent** |
| **EQ3 — Cross-industry persistence** | `TI2024-C18`; `BRUNETTI2023-C17`, `BRUNETTI2023-C20`; `CHEN2025-C25`; `SUN2025-C03`. All are bounded or hypothesis-generating rather than cross-industry validation. | Stage II found low pharma OOS survival; Stage VII broadly preserved this finding but BH/FDR materially raised the level. Pharma is a single static-snapshot sub-industry and cannot supply external validation. | Relationship persistence is sample- and protocol-sensitive, and transfer beyond the development industry is unresolved. | No admitted source establishes that the pharma survival pattern generalizes across A-share industries. | Outcome-blind, protocol-locked replication in non-pharma development industries and genuinely held-out industries. | **Directly** through Stage VIII-A and the held-out design. | **Primary Stage VIII** | **Insufficient evidence** |
| **EQ4 — Statistical versus economic stability** | `CHEN2025-C09-C14`, `CHEN2025-C16-C18`, `CHEN2025-C21-C24`; `TI2024-C09-C10`, `TI2024-C12-C14`; `SUN2025-C04-C06`. External economic claims are qualified by selection, tuning, costs, or bundled designs. | Stages II and IV: only 18.43% survived, yet median gross and 10-bps net pair-window returns were 4.23% and 3.53%; survivors performed better than non-survivors, but survival was ex post. Rolling normalization reduced extreme-Z frequency from 35.33% to 14.14%. Stage VII broadly preserved positive median economics and absorption. | Full-window statistical persistence and local economic usefulness are distinct outcomes; weak survival need not imply no local tradable behavior in pharma. | This divergence is not established across industries, nor is stationarity shown to cause profitability. | Apply identical statistical and economic definitions to each industry without conditioning the trading sample on ex-post survival. | **Directly** through frozen M0 replication and descriptive heterogeneity. | **Primary Stage VIII** | **Partially consistent** |
| **EQ5 — Relationship drift** | `TI2024-C02-C04`; `CHEN2025-C09-C14`; `BRUNETTI2023-C15`; `SUN2025-C06`. These support conditional/time-varying relationships but not a portable drift-performance law. | Stage III separated beta drift from level, volatility, and phi drift. Stage V-A classified residual instability as relationship-drift dominant: beta-drift/gross-return Spearman was -0.344, with all 24 year-by-outcome correlations negative. Stage V-B then found M1 worse than M0 and higher-turnover, despite some mechanism improvement. Stage VII preserved the negative beta-drift association where tested. | In pharma, realized beta drift is a strong descriptive marker of weaker economics; association does not imply that dynamic rehedging helps. | No evidence establishes the same association across industries or a causal mechanism; one adverse M1 result does not reject dynamic-beta models generally. | Common-protocol cross-industry drift/performance association, separated from any adaptive intervention. | **Directly** for association replication; **no** for causal adaptation without a later frozen experiment. | **Primary Stage VIII** | **Partially consistent** |
| **EQ6 — Detection** | `DAI2025-C01-C03`; `TI2024-C11-C12`; `SUN2025-C06` | Stage VI-B found the causal rolling persistence channel `D_phi` directionally coherent in every normalized-time bin and all eight complete years; overall evidence was moderate early-warning information. | A causal diagnostic can contain information about later statistical outcomes in pharma; Dai establishes only that its warning violates a sufficient convergence condition. | Neither literature nor pharma establishes an externally reproducible detector of economically harmful periods; Dai does not validate false-positive, false-negative, lead-time, or future-harm performance. | Protocol-locked detector replication against independently defined statistical and economic outcomes in unseen industries. | **Partially**, but not required for first M0 replication and would need a separate frozen detector protocol. | **Defer** | **Apparently conflicting but non-comparable** |
| **EQ7 — Intervention** | `TI2024-C13-C14`; `CHEN2025-C15`, `CHEN2025-C19`, `CHEN2025-C23-C24`; `DAI2025-C04-C05`; `SUN2025-C06` | Stage VI-C targeted non-survivors more frequently, but permanent deactivation deteriorated economics: 214/331 complete-year executions, median executed gross difference -3.79 percentage points, and median subsequent frozen-M0 gross return +3.93%. Stage V-B also deteriorated relative to M0. | Detection and action are separate problems; an informative diagnostic does not determine a beneficial response. Dai supplies qualified source-sample evidence for a materially different temporary intervention. | No portable intervention rule is established; neither permanent deactivation nor dynamic beta should be generalized beyond their frozen specifications. | A common, causal, cost-complete counterfactual separating diagnostic, timing, exposure, and intervention, validated on untouched industries. | **No** in VIII-A–C; only optional VIII-D after a new decision. | **Defer** | **Apparently conflicting but non-comparable** |
| **EQ8 — Formation-time prediction** | `TI2024-C06-C07`, `TI2024-C12`, `TI2024-C15`; `BRUNETTI2023-C01-C09`; `CHEN2025-C13-C15`; `SUN2025-C06-C07` | Stage VI-A: none of 13 formation-only univariate predictors survived BH/FDR; the seven-variable logit had descriptive AUC 0.659, but annual directions were unstable and the evidence was classified mixed/unstable. | Formation characteristics can describe selected samples, but current pharma predictors provide only mixed in-sample separation. | No externally validated, out-of-industry persistence predictor or deployable formation-time filter exists. | Pre-specified model development confined to development industries, followed by untouched leave-one-industry-out or final held-out validation with dependence-aware inference. | **Partially** in VIII-C after VIII-A–B; not in the first replication. | **Defer** | **Partially consistent** |

## Priority interpretation for the first cross-industry replication

The first replication should primarily target **EQ3, EQ4, and EQ5**. They are
direct continuations of the central frozen Pharma findings and can be evaluated
without changing M0: whether OOS persistence generalizes, whether statistical
failure remains distinct from economic usefulness, and whether beta drift retains
its negative performance association. Together they test the portability of the
core result rather than the attractiveness of a new model.

**EQ2** is a useful supplementary descriptive target. Formation and OOS
persistence/speed measures can remain separately reported, but the checkpoint
does not authorize a new speed filter or prediction rule. **EQ1** should operate
as a control: use the same selection logic across industries. Comparing or
optimizing preselection metrics would change the question and contaminate
external validation.

**EQ6–EQ8 are deferred.** EQ6 requires a separately frozen detector and outcome
definition outside pharma. EQ7 belongs, if pursued, to optional Stage VIII-D and
must distinguish temporary versus permanent action, reactivation, timing, and
costs. EQ8 belongs to formation-only modeling with development/held-out
separation after replication evidence exists; the pharma Stage VI-A result is not
an externally validated classifier.

## Literature statements safe for later direct use

These statements may be considered for a future update to
`docs/extension_cross_industry.md`; none is inserted by this checkpoint.

| Claim IDs | Permitted wording | Required caveat |
|---|---|---|
| `BRUNETTI2023-C01-C02`, `BRUNETTI2023-C05-C09` | “Preselection is a substantive design component: alternative rankings can produce materially different candidate and downstream selected samples.” | Evidence comes from a particular U.S. equity design and does not identify a universally superior metric (`BRUNETTI2023-C10`). For Stage VIII, this supports freezing the metric, not optimizing it. |
| `CHEN2025-C03-C05` | “Return correlation does not establish price-spread stationarity, and unrestricted cointegration permits a hedge coefficient different from one.” | The ratio formulation is a restricted unit-beta equilibrium and cannot generally substitute for Engle–Granger (`CHEN2025-C07`). |
| `CHEN2025-C09-C10` | “Stationarity can appear time-varying in selected relative-value relationships.” | This is qualified selected-ETF evidence, partly example-based; it is not an A-share cross-industry persistence estimate. |
| `TI2024-C01-C04` | “Under stable VECM assumptions, relationship dynamics imply conditional long-run behavior and asymptotic spread moments.” | These are conditional theoretical results; empirical satisfaction, estimation uncertainty, structural breaks, and daily A-share transfer remain unresolved. |
| `TI2024-C11-C12` | “Model-based convergence time can be defined, but its link to profitable closure is only hypothesis-generating.” | Do not use convergence speed as a filter or economic proxy without independent validation; Ti's implemented cutoff was outcome-selected (`TI2024-C13-C14`). |
| `SUN2025-C01`, `SUN2025-C03`, `SUN2025-C07` | “The non-machine-learning pairs-trading literature spans several methodological families and heterogeneous markets, assets, and frequencies.” | Sun is admitted light for taxonomy and discovery only; it does not establish general profitability, robustness, or method superiority (`SUN2025-C04-C06`). |
| `DAI2025-C02-C05` | “A causally computable warning and an intervention following it are logically distinct; Dai reports qualified source-sample economics for a temporary early-exit/removal procedure.” | The warning is a violation of one sufficient condition, not a validated deterioration label; execution, full costs, prospective calibration, and external validation remain unresolved. It is not directly comparable to Pharma's permanent deactivation. |

## Conflict and search assessment

There is **no genuinely conflicting evidence** at this checkpoint. The apparent
intervention tension—qualified improvement in Dai versus deterioration under
Pharma VI-C—is non-comparable because the diagnostic, frequency, market,
intervention duration, re-entry behavior, timing, and evaluation design differ.
Likewise, positive narratives in Sun and selected primary studies do not conflict
with pharma fragility because statistical survival and economic outcomes are not
the same object and the underlying samples are heterogeneous.

Additional literature search is **not necessary before the first frozen M0
cross-industry replication**. The current evidence is sufficient to justify the
design controls and the EQ3–EQ5 replication questions. Targeted search becomes
appropriate only if the researcher elects to freeze a new speed analysis (EQ2),
detector (EQ6), intervention (EQ7), or ex-ante model (EQ8), or if a primary source
is needed to support a decision-relevant statement beyond the permitted wording
above.
