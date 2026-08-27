# 2026-08-27 — Stage VIII-C EQ2 protocol freeze

- **Authority:** explicit researcher decision choosing Option A.
- **Outcome state at freeze:** Stage VIII-C predictions, losses, coefficients,
  and acceptance classification were not inspected.
- **Scope:** 18 development industries only; seven held-out industries sealed.
- **Hypothesis:** formation `phi_IS` contains out-of-industry predictive
  information about OOS `phi_OOS`.
- **Model:** one intercept OLS, no transformation or additional predictor.
- **Validation:** strict leave-one-industry-out with every valid year of the
  omitted industry excluded from fitting.
- **Benchmark:** training-fold mean `phi_OOS`; identity prediction supplementary.
- **Primary rule:** equal-industry median `Delta_MAE > 0` and positive industries
  outnumber negative industries.
- **Failure boundary:** stop this hypothesis without adding predictors, changing
  targets, tuning, or switching model class.
- **Held-out boundary:** passing development LOIO cannot authorize held-out
  inspection; a separate frozen pre-held-out protocol and milestone are required.
- **Next action:** deterministic development-only implementation and execution
  are GREEN under the frozen contract.
