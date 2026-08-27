# 2026-08-27 — Stage VIII-C EQ2 LOIO result

- **Scope:** 18 development industries, 18 strict LOIO folds, and 144 valid
  complete industry-years. Seven held-out industries remained sealed.
- **Model:** frozen intercept OLS of `phi_OOS` on `phi_IS`; no other predictor,
  transformation, target, or tuning.
- **Benchmark:** training-fold mean `phi_OOS` constructed separately in every
  fold.
- **Primary result:** median equal-industry `Delta_MAE` was -0.000156; mean was
  0.000682; positive/negative/zero industries were 8/10/0.
- **Classification:** `NO GENERALIZABLE PREDICTIVE INFORMATION UNDER FROZEN
  RULE`. Both primary conditions did not hold.
- **Secondary diagnostics:** OOF Spearman was 0.274, Pearson 0.328, and model /
  baseline / identity RMSE were 0.015451 / 0.016449 / 0.015680. Median fold beta
  was 0.901 and all 18 fold betas were positive. These diagnostics cannot
  override the primary failure.
- **Reconciliation:** one test industry per fold; unique industry-years;
  training-only baselines and coefficients; predictions and errors all
  reconciled. Held-out industries inspected: 0.
- **Determinism:** all 15 Stage VIII-C hashes reproduced exactly; all Stage
  VIII-B and frozen Stage VIII-A hashes remained unchanged.
- **Validation:** 126 tests passed; Ruff lint and format checks passed.
- **Stopping rule:** model development for this hypothesis stops. No automatic
  half-life target, added predictor, nonlinear model, transformation, survival
  or economic target, or held-out evaluation is permitted.
