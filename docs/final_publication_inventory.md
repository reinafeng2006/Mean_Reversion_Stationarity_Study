# Final Publication Inventory

## Selection rule

This is the minimum narrative set, not a list of every generated diagnostic.
It uses existing frozen artifacts and avoids regenerating empirical quantities.
Detailed source tables remain available for audit.

## Tables (10)

| # | Existing frozen artifact | Narrative role |
|---:|---|---|
| 1 | `outputs/tables/core/final_report/table_01_sample_construction.csv` | Pharma sample and walk-forward accounting |
| 2 | `outputs/tables/core/final_report/table_02_oos_persistence_by_year.csv` | OOS persistence |
| 3 | `outputs/tables/core/final_report/table_04_baseline_strategy_performance.csv` | M0 pair-window economics |
| 4 | `outputs/tables/core/final_report/table_05_instability_performance_attribution.csv` | Drift/economic associations |
| 5 | `outputs/tables/core/final_report/table_06_dynamic_beta_experiment.csv` | M1 negative experiment |
| 6 | `outputs/tables/core/final_report/table_07_prediction_detection_evidence.csv` | Ex-ante and online diagnostics |
| 7 | `outputs/tables/core/final_report/table_08_deactivation_experiment.csv` | VI-C negative experiment |
| 8 | `outputs/tables/core/final_report/table_09_robustness_summary.csv` | Prespecified sensitivity classifications |
| 9 | `outputs/tables/cross_industry/stage_viii_a/primary_industry_metrics.csv` | EQ3–EQ5 external-development replication |
| 10 | `outputs/tables/cross_industry/stage_viii_c/industry_mae_comparison.csv` | LOIO predictive result and stopping gate |

Stage VIII-B's detailed heterogeneity tables are supporting diagnostics rather
than an additional headline table; its distributions are carried by Figure 8
and the Stage VIII Results document. Paths under `cross_industry` are generated
frozen artifacts and may remain ignored under repository policy; this inventory
does not change tracking rules.

## Figures (9)

| # | Existing frozen artifact | Narrative role |
|---:|---|---|
| 1 | `outputs/figures/core/final_report/figure_01_instability_decomposition.png` | Instability channels |
| 2 | `outputs/figures/core/final_report/figure_02_rolling_vs_fixed_normalization.png` | Rolling absorption |
| 3 | `outputs/figures/core/final_report/figure_03_instability_vs_economic_outcome.png` | Drift and economics |
| 4 | `outputs/figures/core/final_report/figure_04_dynamic_beta_comparison.png` | M0 versus M1 |
| 5 | `outputs/figures/core/final_report/figure_05_online_persistence_trajectory.png` | Causal warning trajectory |
| 6 | `outputs/figures/core/final_report/figure_06_robustness_survival.png` | Robustness of persistence |
| 7 | `outputs/figures/cross_industry/stage_viii_a/stage_viii_a_stationarity_survival.png` | EQ3 replication |
| 8 | `outputs/figures/cross_industry/stage_viii_b/equal_industry_outcome_distributions.png` | Development-industry heterogeneity |
| 9 | `outputs/figures/cross_industry/stage_viii_c/industry_delta_mae.png` | LOIO industry-level improvement/failure |

The evidence-flow diagram is maintained as text in
`docs/final_research_synthesis.md`, where it can be audited without introducing
a new numerical artifact.
