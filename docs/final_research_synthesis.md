# Final Research Synthesis

## 1. Research question and evidence boundary

This study asks: **How stable are formation-selected within-industry
mean-reverting relationships out of sample, how does that instability relate to
economic usefulness, and which aspects of the observed stability structure
generalize across A-share industries?**

The evidence has three boundaries. The Pharma chemical-preparations sample is
the discovery/reference study (Stages I–VII). Eighteen non-Pharma industries
are an external development sample used for prespecified replication,
heterogeneity description, and one strict leave-one-industry-out (LOIO)
predictive test (Stages VIII-A–C). Seven additional industries were reserved ex
ante for final validation and remain outcome-uninspected. Descriptive
generalization in the 18-industry pool is not held-out validation, and it is not
predictive generalization.

Detailed frozen accounts remain in [Pharma Results](04_results.md), [Pharma
Discussion](05_discussion.md), [Pharma Conclusion](06_conclusion.md),
[Stage VIII Results](extension_cross_industry_results.md), and [Stage VIII
Discussion](extension_cross_industry_discussion.md). Frozen numerical artifacts,
not this synthesis, are the numerical source of truth.

## 2. Research design and evidence hierarchy

The design separates formation selection, complete-year OOS evaluation,
development-industry replication, and protected validation. The same M0 rules
were held fixed across the development industries. Headline cross-industry
summaries reduce pair-windows to industry-years, then to industry medians, and
finally weight industries equally.

```text
formation stationarity
  -> OOS persistence
  -> instability decomposition
  -> economic usefulness
  -> adaptive experiments
  -> prespecified robustness
  -> 18-industry replication
  -> descriptive heterogeneity
  -> strict LOIO predictive test
  -> development gate failed; seven-industry holdout remains sealed
```

The chain deliberately keeps six objects distinct: statistical stationarity,
persistence speed, economic usefulness, diagnostic information, actionability,
and predictability.

## 3. Master evidence chain

| Link | Frozen evidence and conclusion | Limitation | External replication / prediction / action |
|---|---|---|---|
| Formation stationarity -> OOS persistence | Only 61 of 331 Pharma complete-year selected pair-windows survived (18.43%). | ADF survival is protocol-specific and does not identify a latent “true pair.” | EQ3 replicated directionally in 18 development industries; not a predictive model. |
| OOS persistence -> instability decomposition | Pharma non-survivors showed more volatility and beta drift, while survivors showed more level and phi drift. | Descriptive, dependent pair-windows; no causal attribution. | EQ5 beta-drift association replicated; the full decomposition was not a held-out causal test. |
| Instability -> economic usefulness | Pharma survival was low while M0 median gross return was 4.23%, 10-bps net return 3.53%, and gross Sharpe 0.363. Survivors nevertheless performed better. | Pair-window distributions, not an allocated portfolio; ex-post survival was not a trading filter. | EQ4 replicated: 13/18 industries had positive median 10-bps net return despite universally low median survival. |
| Distributional change -> rolling normalization | Fixed versus rolling extreme-Z frequency was 35.33% versus 14.14%. | Rolling normalization changes local location/scale, not the formation relationship or cointegration status. | Positive absorption occurred in 18/18 development industries. |
| Diagnostic mechanism -> adaptation | Beta drift was negatively associated with Pharma economics, but M1 underperformed M0. Persistence warnings were informative, but permanent deactivation also underperformed M0. | Two frozen implementations cannot characterize all adaptive models. | No intervention was replicated in Stage VIII; actionability remains unresolved. |
| Baseline finding -> robustness | Stage VII broadly preserved low survival, rolling absorption, positive median M0 economics, and negative beta-drift association; BH/FDR weakened survival magnitude to 36.4%. | One-factor-at-a-time sensitivity is not specification selection. | The frozen M0 protocol was then replicated without optimization. |
| Pharma discovery -> cross-industry replication | EQ3, EQ4, and EQ5 were classified `REPLICATED`; overall VIII-A was `BROADLY REPLICATED`. | Eighteen industries were development evidence, not the final holdout. | Descriptive external-development replication only. |
| Replication -> heterogeneity | Survival medians ranged 0–20.71%; net-return medians ranged -6.69% to 5.63%; beta-drift associations varied in magnitude but were negative in 18/18. | Exploratory ranks and Spearman summaries cannot define samples or predictors. | Supports structured heterogeneity, not causal industry effects. |
| Heterogeneity -> predictive generalization | The frozen `phi_IS -> phi_OOS` LOIO model had median industry Delta-MAE -0.000156; 8 industries improved and 10 deteriorated. | One parsimonious model and target; no alternatives were searched. | Failed its prespecified acceptance rule; no held-out inspection followed. |

## 4. Audited final claims

Artifact locators in this table are exact: core `table_*.csv` files are under
`outputs/tables/core/final_report/`; named Pharma reports are under
`outputs/diagnostics/`; Stage VIII JSON/reports are under
`outputs/diagnostics/cross_industry/`; and Stage VIII tables are under
`outputs/tables/cross_industry/`.

| ID | Retained claim | Exact support | Literature trace | Required caveat | Prohibited stronger wording |
|---|---|---|---|---|---|
| F1 | Formation-selected relationships exhibited substantial OOS stationarity instability. | `table_02_oos_persistence_by_year.csv`; Stage VII robustness report | `CHEN2025-C25`; `BRUNETTI2023-C17`, `BRUNETTI2023-C20`; `SUN2025-C03` | The rate is conditional on this universe, screen, window, and ADF definition. | “Most true cointegrating relationships break.” |
| F2 | Strict full-window persistence was not necessary for positive median local M0 economics. | `table_02_oos_persistence_by_year.csv`; `table_04_baseline_strategy_performance.csv` | `CHEN2025-C09-C14`, `CHEN2025-C16-C18`; `TI2024-C09-C10` | This is coexistence, not causality; survivors performed better and results are pair-window distributions. | “Stationarity is irrelevant” or “non-stationary pairs are profitable.” |
| F3 | Rolling normalization absorbed substantial local distributional change relative to fixed normalization. | `rolling_zscore_absorption_report.md`; Stage VII robustness | `CHEN2025-C09-C10`; `SUN2025-C06` | Absorption concerns Z-score location/scale, not restored cointegration. | “Rolling Z-scores repair the relationship.” |
| F4 | Pharma beta drift was more consistently associated with weaker economics than phi drift. | `table_05_instability_performance_attribution.csv`; Stage VII robustness | `TI2024-C02-C04`; `BRUNETTI2023-C15`; `CHEN2025-C09-C14` | Descriptive association with dependent observations. | “Beta drift causes losses.” |
| F5 | A descriptive mechanism did not imply that directly adapting it improved performance in the tested experiments. | `table_06_dynamic_beta_experiment.csv`; `table_08_deactivation_experiment.csv` | `DAI2025-C02-C05`; `CHEN2025-C15`, `CHEN2025-C19`, `CHEN2025-C23-C24` | Applies to M1 and VI-C specifications, not every adaptive response. | “Adaptation never works.” |
| F6 | The frozen dynamic-beta M1 did not improve M0. | `table_06_dynamic_beta_experiment.csv`; dynamic-beta calibration report | `TI2024-C02-C04`; `SUN2025-C06` | One formation-calibrated Kalman specification with explicit rehedging costs. | “Dynamic hedge ratios are inferior in general.” |
| F7 | The frozen permanent persistence-warning deactivation rule did not improve M0. | `table_08_deactivation_experiment.csv`; persistence-deactivation report | `DAI2025-C04-C05`; `CHEN2025-C15`, `CHEN2025-C19` | Dai's temporary intervention is materially non-comparable; VI-C tested one permanent rule. | “Persistence warnings have no information” or “all deactivation is harmful.” |
| F8 | Pharma EQ3–EQ5 regularities broadly replicated in 18 external development industries under prespecified rules. | `stage_viii_a_classification.json`; Stage VIII-A report | Checkpoint 02 mappings for EQ3–EQ5 | Development replication is not the sealed final validation. | “Validated across all A-share industries.” |
| F9 | Economic usefulness was broad but heterogeneous: 13/18 industries had positive median 10-bps M0 return. | Stage VIII-A classification; Stage VIII-B report | `CHEN2025-C16-C18`, `CHEN2025-C21-C24`; `SUN2025-C04-C06` | No universal profitability, portfolio return, or significance claim. | “All industries are profitable.” |
| F10 | Formation and OOS persistence-speed measures showed descriptive cross-industry continuity. | Stage VIII-B report and descriptor-outcome table | `TI2024-C01-C04`, `TI2024-C11-C12`, `TI2024-C19-C20` | Exploratory ordering in the 18-industry development sample. | “Formation speed predicts OOS speed.” |
| F11 | That continuity did not yield accepted out-of-industry predictive improvement under the frozen LOIO model. | `stage_viii_c_validation_summary.json`; Stage VIII-C report | `TI2024-C06-C07`; `BRUNETTI2023-C01-C09`; `CHEN2025-C13-C15` | Failure is model- and target-specific; secondary OOF statistics cannot override the primary rule. | “Persistence speed is inherently unpredictable.” |
| F12 | Descriptive replication, predictive generalization, and intervention value are separate evidentiary questions. | Combined Stages V-B, VI-B/C, VIII-A–C | `DAI2025-C01-C05`; Checkpoints 01–02 | A disciplined inference from this evidence chain, not a universal theorem. | “Description can never inform prediction or action.” |

All twelve candidate claims are retained only at these bounded levels. F2, F5,
F8, F10, and F11 are materially narrower than their tempting stronger
interpretations; none authorizes a new model or intervention.

## 5. Numerical consistency audit

| Quantity | Reconciled frozen value |
|---|---:|
| Pharma economic universe / Sina histories | 63 / 59 |
| Pharma complete-year selected pair-windows / survivors | 331 / 61 |
| Pharma survival | 18.43% |
| Fixed / rolling extreme-Z frequency | 35.33% / 14.14% |
| M0 median gross / 10-bps net return / gross Sharpe | 4.23% / 3.53% / 0.363 |
| Beta-drift Spearman with gross return / gross Sharpe / 10-bps net return | -0.344 / -0.392 / -0.345 |
| Formation-only global `lambda_star` | 0.01 |
| M1 median gross return / M1-minus-M0 median gross-return difference | 3.02% / -0.99 pp |
| VI-A seven-variable descriptive in-sample AUC | 0.659 |
| VI-B persistence-warning direction | survivors had lower `D_phi`; coherent in every ten-bin segment and all eight years |
| VI-C complete-year executed deactivation | 214/331 = 64.65% |
| VI-C full sample including 2026 YTD | 234/369 = 63.41% |
| Executed VI-C median M2-minus-M0 gross return / subsequent M0 gross return | -3.79 pp / +3.93% |
| Technically eligible external industries / development / held-out | 25 / 18 / 7 |
| Development securities / candidate / selected pair-windows | 396 / 9,416 / 1,708 |
| VIII-A EQ3 / EQ4 / EQ5 / overall | replicated / replicated / replicated / broadly replicated |
| Positive median 10-bps net-return industries | 13/18 |
| VIII-B Spearman: formation phi -> OOS phi | 0.605779 |
| VIII-B Spearman: formation half-life -> OOS half-life | 0.746130 |
| VIII-C median / mean Delta-MAE | -0.000156406 / +0.000681648 |
| VIII-C positive / negative / zero industries | 8 / 10 / 0 |
| VIII-C OOF Spearman | 0.273921 |
| VIII-C frozen classification | no generalizable predictive information under frozen rule |

Stage VII classified R1–R4 as broadly preserved where applicable, with R1
weakened—not reversed—under BH/FDR. R5 and R6 were not re-estimated. No material
numerical contradiction was found.

## 6. Integrated interpretation and contributions

The core empirical pattern is not a binary verdict on pairs trading. Formation
stationarity was fragile over full OOS years, while local rolling normalization
and median pair-window economics often remained useful. Relationship drift,
especially beta drift, described economic weakness more consistently than phi
drift, but neither a dynamic hedge ratio nor permanent warning-based shutdown
improved the frozen baseline. Diagnosis and action therefore require separate
validation.

The development-industry evidence broadens the descriptive scope of the main
regularities: low survival, rolling-normalization absorption, coexistence of
weak persistence and positive median economics, and a negative beta-drift
association were not unique to Pharma. Yet the same evidence was heterogeneous,
and the one prespecified LOIO model failed. The project therefore contributes a
careful separation of formation stationarity, OOS persistence, local economics,
diagnostic information, intervention value, descriptive portability, and
predictive portability. It also demonstrates a leakage-controlled and
evidence-traceable workflow. It does not claim methodological novelty for the
underlying statistical tools.

## 7. Limitations

- Industry membership is a static/current taxonomy snapshot, not point-in-time
  membership; survivorship and historical reclassification remain possible.
- Historical termination/status metadata are incomplete, and Sina `qfq` data
  are provider-dependent rather than demonstrated point-in-time adjustments.
- Securities and relationships recur across pair-windows and years; within-pair
  and cross-pair dependence limits simple inferential interpretations.
- Daily next-common-observation execution and 5/10/20-bps costs omit detailed
  shorting constraints, slippage, market impact, and portfolio capital
  competition.
- Economic summaries are pair-window or industry-year distributions, not a
  capital-allocated portfolio backtest.
- Beta-drift attribution is descriptive. M1 and VI-C failures apply only to
  their frozen specifications.
- Stage VIII-B structure was identified in the development industries. Stage
  VIII-C tested only one parsimonious `phi_IS -> phi_OOS` model.
- The evidence does not support universal industry profitability or final
  predictive generalization.

## 8. Held-out enforcement and final conclusion

Seven external industries were reserved ex ante for final predictive
validation. Because the prespecified Stage VIII-C development-stage LOIO model
failed its acceptance criterion, held-out outcomes were not inspected. This is
enforcement of the validation gate, not unfinished empirical work.

The most defensible conclusion is that formation-selected A-share
mean-reverting relationships are often statistically unstable across a full
OOS year, while useful local behavior can persist under rolling normalization.
These patterns generalized descriptively across the 18 development industries,
but a coherent descriptive persistence-speed relationship did not generalize
predictively under the frozen LOIO test. The study therefore supports disciplined
separation of description, prediction, and intervention—and preserves negative
results and untouched validation data rather than searching for a favorable
specification.
