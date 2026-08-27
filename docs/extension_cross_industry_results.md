# Stage VIII Development-Sample Results

## Scope

This document consolidates Stages VIII-A through VIII-C for the 18 external
development industries. It does not include the seven sealed held-out
industries, the pharmaceutical discovery/reference industry, or any Stage
VIII-D intervention. All complete-year results use 2018–2025, the frozen
industry-year to industry-median reducer, and equal industry weighting.

## Evidence chain

```text
Frozen M0 replication (VIII-A)
        ↓
Descriptive industry heterogeneity (VIII-B)
        ↓
Prespecified out-of-industry prediction test (VIII-C)
        ↓
Primary prediction rule fails; model development stops
```

### Stage VIII-A — replication

The unchanged M0 pipeline produced 9,416 Stage-I candidate pair-windows and
1,708 formation-selected pair-windows across all 18 development industries.
Pair identifiers and formation alpha/beta reconcile through the persistence,
instability, and strategy stages.

- **EQ3:** replicated. Every comparable industry had median annual OOS
  stationarity survival below 50%; the equal-industry median was 10.68%.
- **EQ4:** replicated. Low survival coexisted with positive median M0 10-bps net
  return in 13 of 18 industries.
- **EQ5:** replicated. The industry-level beta-drift/net-return Spearman
  association was negative in all 18 industries, with median -0.311.
- **Overall development classification:** `BROADLY REPLICATED`.

These labels are directional development-pool replication results. They are not
inferential claims or final held-out validation.

### Stage VIII-B — heterogeneity

Stage VIII-B retained all 144 industry-years and all 18 industry identities.
No cluster, subgroup, composite score, threshold, regression, or inferential
test was introduced.

- Industry median survival ranged from 0.00% to 20.71%.
- Rolling-normalization absorption was positive in 18/18 industries and ranged
  from 0.016 to 0.335.
- Median M0 net cumulative return at 10 bps was positive in 13/18 industries,
  ranging from -6.69% to 5.63%.
- Median absolute beta drift ranged from 0.300 to 0.705.
- The beta-drift/performance association was negative in 18/18 industries.
- Formation and OOS persistence-speed ordering appeared coherent: descriptive
  Spearman rho was 0.606 for formation phi versus OOS phi and 0.746 for
  formation versus OOS half-life; cross-measure values were 0.750 and 0.610.

The last pattern motivated one narrow, prespecified Stage VIII-C hypothesis. It
did not justify selecting from the wider descriptor matrix.

### Stage VIII-C — failed LOIO prediction

Stage VIII-C used 18 strict leave-one-industry-out folds and 144 valid
industry-years. The sole model was intercept OLS of `phi_OOS` on `phi_IS`; each
fold benchmark was the training-fold mean `phi_OOS`.

The frozen primary result was:

- median industry `Delta_MAE`: -0.000156;
- mean industry `Delta_MAE`: 0.000682;
- positive / negative / zero industries: 8 / 10 / 0; and
- classification: `NO GENERALIZABLE PREDICTIVE INFORMATION UNDER FROZEN RULE`.

Secondary diagnostics were directionally positive—OOF Spearman 0.274, Pearson
0.328, all 18 fold betas positive, and model pooled RMSE 0.015451 versus
0.016449 for the baseline—but they cannot override the equal-industry primary
failure. The descriptive cross-industry association did not translate into
sufficiently broad out-of-industry MAE improvement.

## Reconciliation and protection

- Stage VIII-A artifacts: 134/134 hashes unchanged.
- Stage VIII-B artifacts: 19/19 hashes reproduced.
- Stage VIII-C artifacts: 15/15 hashes reproduced.
- LOIO folds: 18; unique industry-years: 144.
- Training-only coefficients, baselines, and predictions: reconciled.
- Held-out industries inspected in Stages VIII-A–C: 0.

The seven held-out industries remain technically defined but outcome-sealed.
The failed Stage VIII-C rule provides no authorization to inspect them.
