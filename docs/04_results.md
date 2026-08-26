# 4. Results

This section reports the frozen empirical results through Stage VII at commit `a0084e1b3022ce6e28af90ad6b54b6bd017718e7`. Unless stated otherwise, results refer to complete 12-month OOS trading windows from 2018–2025. The incomplete 2026 YTD window is reported separately.

## 4.1 Formation-stage pair identification

The 95% formation-coverage rule produced 415 eligible stock-windows across the annual walk-forward design. With directed Top K=5 return-correlation screening converted to an undirected union, Stage I evaluated 1,777 candidate pair-windows. The formation-period Engle–Granger rule (`p < 0.05`) selected 369 pair-windows: 331 with complete OOS years and 38 assigned to 2026 YTD. Annual candidate and selected counts are reported in Table 1. All screening and stationarity testing used formation data only.

## 4.2 Out-of-sample persistence

Among the 331 complete-year Stage I-selected pair-windows, 61 satisfied the prespecified OOS residual-ADF criterion and 270 did not, giving stationarity survival of 18.43%. Annual survival ranged from 4.35% in 2018 to 31.58% in 2020. Across the complete-year sample, the median OOS ADF p-value was 0.2852, median OOS AR(1) persistence was 0.9676, and median mathematically valid half-life was 21.00 common observations.

The separate 2026 YTD sample contained 38 pair-windows, of which one satisfied the OOS stationarity criterion. Because this window is incomplete, it is not pooled with the 2018–2025 estimates.

## 4.3 Decomposition of instability

Stage III decomposed OOS spread change into standardized level drift, log-volatility drift, AR(1) phi drift, and beta drift. Complete-year non-survivors had median absolute standardized level drift of 1.1428, absolute log-volatility drift of 0.4036, absolute phi drift of 0.0153, and absolute beta drift of 0.4629. Corresponding survivor medians were 1.8140, 0.3031, 0.0285, and 0.2142.

Thus, non-survivors showed higher median volatility and beta drift, whereas survivors showed higher median level and phi drift. These are descriptive comparisons and do not assign causal effects.

## 4.4 Rolling normalization and baseline economic behavior

The fixed formation normalization produced an absolute-Z extreme frequency of 35.33%, compared with 14.14% under the frozen rolling normalization. Stage IV generated 1,301 entries and 1,173 completed trades across all 369 pair-windows; 128 positions remained open at an OOS boundary.

For the 331 complete-year pair-windows, median gross cumulative return was 4.23%, median 10-bps net cumulative return was 3.53%, and median gross Sharpe was 0.363. Median net returns declined monotonically with costs, from 3.90% at 5 bps to 2.82% at 20 bps. Annual median gross returns were positive in every complete year; the 10-bps annual median was negative only in 2022.

OOS stationarity survivors had median gross return of 11.69% and gross Sharpe of 0.665, compared with 2.25% and 0.231 for non-survivors. Survival was measured ex post and was not used to generate signals or filter trading. Statistical persistence and economic performance therefore remain distinct empirical outcomes.

## 4.5 Residual instability attribution

Stage V-A found that absolute beta drift had the strongest and most consistent descriptive negative association with the primary economic outcomes. Its complete-year Spearman correlations were -0.344 with gross cumulative return, -0.392 with gross Sharpe, and -0.345 with 10-bps net cumulative return. Q4-minus-Q1 median contrasts were -0.143, -1.003, and -0.146, respectively, and all 24 year-by-outcome beta-drift correlations were negative.

Absolute level drift had weaker negative pooled associations (Spearman -0.173 to -0.236), and absolute log-volatility drift ranged from -0.091 to -0.144. Absolute phi drift was near zero in pooled rank correlations (-0.026 to 0.003). Under the frozen descriptive rule, the evidence was classified as **relationship-drift dominant**. This classification describes association, not causation.

## 4.6 Dynamic-beta experiment

The Stage V-B adaptation strength was calibrated using formation data only. Median pair-window one-step-ahead predictive log-likelihood increased from 0.9274 at `lambda=0` to 0.9979 at `lambda=0.01`; the deterministic rule therefore selected one global `lambda_star=0.01` before OOS execution.

For complete-year pair-windows, M1 reduced median spread standard deviation from 0.1012 to 0.0946 and median AR phi from 0.9676 to 0.9647, but its ADF pass share was 16.9%, below M0's 18.4%. Median gross return was 3.02% under M1 versus 4.23% under M0; the median M1-minus-M0 gross-return difference was -0.99 percentage points. Median gross-Sharpe difference was -0.051, only 42.9% of pair-windows improved in gross return, and median turnover increased by 0.086 unit-gross notional.

Gross-return differences were negative in all four beta-drift quartiles. The median turnover increase rose from 0.041 in Q1 to 0.257 in Q4. Under the prespecified evidence categories, Stage V-B was classified as **deterioration**. M1 was a controlled secondary experiment and did not replace the M0 baseline.

## 4.7 Ex-ante persistence prediction

Stage VI-A reconstructed 13 formation-only predictors for all 369 selected pair-windows. In the 331 complete-year observations, no univariate association survived BH/FDR at 5% (minimum adjusted `q=0.103`). The frozen seven-variable logit passed its formation-only collinearity audit and was fitted without modification.

Within that model, formation OLS R-squared had an odds ratio of 0.635 (`p=0.0099`); formation residual standard deviation had an odds ratio of 0.579 (`p=0.0628`). The other five prespecified coefficients were not individually significant at 5%. The model's in-sample descriptive AUC was 0.659. This is not an out-of-sample validated classifier. Considering the univariate, quartile, annual, FDR, and multivariate evidence together, Stage VI-A was classified as **mixed / unstable ex-ante information**.

## 4.8 Online breakdown diagnostics

Stage VI-B evaluated three strictly causal rolling channels: level displacement (`D_mu`), persistence change (`D_phi`), and formation-SE-scaled beta deviation. Rolling persistence change supplied the clearest early-warning pattern. Survivor-minus-non-survivor median `D_phi` differences were negative in Q1, Q2, the first half, every normalized-time bin, and all eight complete years. Pair-window median `D_phi` correlated 0.526 with final OOS phi and 0.299 with final OOS ADF p-value.

Level displacement separated early in the opposite direction to a coherent failure-warning interpretation, while scaled beta deviation changed direction across time partitions and years. The channel classifications were **mixed / unstable** for level displacement, **strong early-warning information** for persistence deterioration, and **mixed / unstable** for scaled beta deviation. Overall Stage VI-B evidence was **moderate early-warning information**. No threshold was selected at this stage.

## 4.9 Persistence-based deactivation experiment

Stage VI-C applied the frozen formation-only persistence threshold and confirmation rule. Among complete-year pair-windows, 287 produced at least one warning, 215 met the confirmation condition, and 214 executed deactivation, an executed rate of 64.65%. The rule removed 12,012 active observations, added 203 forced-close turnover units, avoided 765 subsequent M0 turnover units, and prevented 513 later M0 entries.

Deactivation was more frequent among eventual non-survivors (70.7%) than survivors (37.7%), but the economic comparison deteriorated. Across the matched complete-year sample, mean M2-minus-M0 gross return was -1.72 percentage points and mean 10-bps net-return difference was -1.54 percentage points. Among executed deactivations, median gross-return difference was -3.79 percentage points and median gross-Sharpe difference was -0.521. Frozen M0 earned a median +3.93% gross return after the dates on which M2 deactivated.

Stage VI-C was classified as **deterioration**. The detector's targeting and early-warning information are therefore reported separately from the trading usefulness of the prespecified permanent-deactivation rule.

## 4.10 Robustness and sensitivity

Stage VII varied only the prespecified robustness dimensions. Top-K alternatives produced complete-year survival of 17.74% (`K=3`), 18.43% (`K=5`), and 18.83% (`K=10`). BH/FDR selection produced 44 complete-year pair-windows with 36.4% survival, weakening but not reversing R1. Raw Engle–Granger alpha values of 0.01, 0.05, and 0.10 produced survival rates of 23.02%, 18.43%, and 16.22%, respectively.

Rolling lookback, entry/exit surface, transaction-cost, and coverage-threshold checks preserved the applicable baseline classifications. Across coverage thresholds of 90%, 95%, and 98%, survival ranged from 18.18% to 18.99%, median gross return from 3.99% to 4.15%, and beta-drift/gross-return Spearman from -0.331 to -0.347. Transaction-cost sensitivity was monotonic and did not create an isolated sign reversal.

| Robustness finding | Classification |
|---|---|
| R1: low OOS stationarity survival | Broadly preserved; weakened under BH/FDR |
| R2: rolling normalization reduces extreme-Z incidence | Preserved where applicable |
| R3: baseline median economic outcomes remain positive | Preserved where applicable |
| R4: beta drift retains a negative performance association | Preserved where applicable |
| R5: dynamic-beta experiment | Not re-estimated; frozen Stage V-B finding |
| R6: persistence deactivation experiment | Not re-estimated; frozen Stage VI-C finding |

The robustness specifications were diagnostic rather than optimization exercises and did not replace the baseline.

## 4.11 Empirical findings summary

The frozen analysis selected 331 complete-year pair-windows, of which 61 (18.43%) satisfied the prespecified OOS stationarity criterion. Rolling normalization reduced extreme standardized-spread observations relative to fixed formation normalization, while baseline median gross and cost-adjusted returns were positive. Beta drift showed the strongest and most consistent descriptive negative association with OOS strategy performance. The prespecified dynamic-beta and persistence-deactivation experiments both deteriorated economic outcomes relative to M0. Formation-only predictors supplied mixed ex-ante information, while the online persistence channel supplied consistent early-warning information without, by itself, defining a profitable intervention. Stage VII preserved R2–R4 and broadly preserved R1, with the BH/FDR specification raising survival to 36.4%.
