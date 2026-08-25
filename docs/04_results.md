# Results

## Stage VII robustness results

The one-factor-at-a-time robustness analysis broadly preserves the core conclusions. Across K=3/5/10 and coverage thresholds 90%/95%/98%, complete-year OOS survival remains approximately 18–19%, rolling extreme-Z frequency remains near 14% versus fixed frequencies above 32%, median gross and 10-bps net returns remain positive, and beta-drift correlations with performance remain negative.

Within-window BH/FDR is the main magnitude sensitivity. It reduces the complete-year sample to 44 pair-windows and raises survival to 36.4%, still a minority. R1 is therefore weakened, not reversed. Raw Engle-Granger alpha .01/.05/.10 yields survival 23.0%/18.4%/16.2% and preserves the other conclusions.

Rolling lookbacks 20/40/60/120 and all six entry/exit cells retain positive median gross and 10-bps net returns. Cost sensitivity is smooth: median net return falls from 3.90% at 5 bps to 2.82% at 20 bps while remaining positive. No isolated sign-reversing specification appears.

Accordingly, R1 is broadly preserved but weakened under FDR; R2, R3, and R4 are preserved wherever applicable. R5 and R6 were not re-estimated and remain frozen secondary findings. These results do not replace or optimize the baseline.

## Preliminary Stage VI-C results

All 369 Stage I-selected pair-windows produced valid formation-only Type-7 95th-percentile thresholds. The persistence rule executed deactivation in 234 windows overall and 214 complete-year windows; one final-observation confirmation was non-executable. It removed 12,526 active M0 observations, prevented 550 later entries, added 222 forced-close turnover units, and avoided 807 subsequent M0 turnover units.

The rule targeted eventual non-survivors more often: complete-year deactivation rates were 70.7% for non-survivors and 37.7% for survivors. Nevertheless, the economic comparison was adverse. In the full matched complete-year sample, mean M2-minus-M0 gross return was -0.0172 and mean 10-bps net-return difference was -0.0154. Among executed deactivations, median differences were -0.0379 gross return, -0.0349 net return, and -0.521 gross Sharpe. Frozen M0 earned a median +0.0393 gross return after the dates when M2 deactivated, showing that the detector often removed profitable exposure.

Annual median differences were zero or negative, and no year had a majority of pair-windows improve. Stage VI-C is therefore classified as **deterioration**: the causal mechanism is active and persistence-targeted, but its permanent-stop translation weakens economic outcomes. No alternative parameter or model was tested.

## Preliminary Stage VI-B results

Stage VI-B constructed 63,680 strictly causal diagnostic rows for all 369 Stage I-selected pair-windows: 331 complete 2018–2025 cases and 38 separate 2026 YTD cases. Every row used exactly 60 prior common observations, excluded its current observation, and passed the source-date audit. No primary-channel rolling estimate or formation denominator was invalid; supplementary half-life was unavailable on 1,859 dates under its frozen convention.

Rolling persistence change provided the clearest early-warning evidence. Survivor-minus-non-survivor median `D_phi` differences were negative in Q1 (-0.048), Q2 (-0.027), the first half (-0.017), every normalized-time bin, and all eight complete years. Median `D_phi` also had Spearman correlations of 0.526 with final OOS phi and 0.299 with final OOS ADF p-value.

Level displacement separated early, but survivors had greater displacement: Q1, Q2, and first-half differences were +0.716, +0.646, and +0.732. This was not a coherent failure-warning direction and was positive in five of eight years. Formation-SE-scaled beta deviation changed direction across quarters, halves, trajectory bins, and years and was almost unrelated to final OOS ADF p-value.

The channel classifications are **mixed / unstable** for level displacement, **strong early-warning information** for persistence deterioration, and **mixed / unstable** for scaled beta deviation. Overall Stage VI-B evidence is **moderate early-warning information** because one channel is strong and consistent while the other two are not. No threshold, deactivation rule, trading filter, or Stage VI-C procedure is implied.

## Preliminary Stage VI-A results

Stage VI-A reconstructed the frozen 13 formation-only predictors for all 369 Stage I-selected pair-windows. The primary sample contains 331 complete-year observations from 2018–2025, including 61 frozen Stage II OOS stationarity survivors; 38 cases from 2026 YTD, including one survivor, remain separate. Reconstructed alpha, beta, and OLS residual variance agreed with the frozen Stage I values for every pair-window.

The seven-variable collinearity audit passed (maximum absolute pairwise correlation 0.624, rank 8 with intercept, condition number 4.41), so the prespecified multivariate logit was fitted unchanged. In univariate diagnostics, formation residual standard deviation, absolute beta, beta standard error, and formation OLS R-squared had the strongest raw negative associations with survival. No one of the 13 univariate tests survived BH/FDR at 5% (minimum adjusted q=0.103).

Quartile ordering was most apparent for formation residual standard deviation, whose survival rate declined from 34.9% in Q1 to roughly 12% in Q3–Q4, but the ordering was not strictly monotonic. Year-by-year directions were generally unstable. In the frozen multivariate model, formation OLS R-squared retained a negative association (OR 0.635, p=0.0099); the in-sample descriptive AUC was 0.659. Because FDR robustness and annual consistency are weak and the R-squared direction is not a simple relationship-quality result, the joint evidence is classified as **mixed / unstable ex-ante information**. This does not define a pair filter, trading threshold, or Stage VI-B procedure.

## Preliminary Stage IV results

The frozen rolling-Z baseline was executed for all 369 Stage I-selected
pair-windows. The primary complete-year sample contains 331 pair-windows from
2018-2025; 38 pair-windows from 2026 YTD are reported separately. Every
pair-window had at least one valid rolling Z-score. The implementation recorded
1,301 entries, 1,173 completed trades, and 128 positions still open at an OOS
boundary. No invalid formation sigma, execution-timing, unit-gross weight, or
row-level PnL reconciliation failure was detected.

Across complete-year pair-windows, median gross cumulative return was positive,
and transaction costs reduced the distribution monotonically as designed.
Ex-post OOS stationarity survivors had higher median gross cumulative return
(0.1169) and gross Sharpe (0.6646) than non-survivors (0.0225 and 0.2309,
respectively). This comparison is descriptive: survival status was not used in
signal generation or as a tradability filter.

Annual median gross cumulative returns were positive in each complete year,
ranging from 0.0044 in 2022 to 0.0865 in 2019. At 10 bps, the annual median was
negative in 2022 (-0.0065) and positive in the other complete years. The
separately labelled 2026 YTD sample had median gross cumulative return of
-0.0305 and median gross Sharpe of -0.3089. It is incomplete/pseudo-live and is
not pooled with the full-year sample.

These are preliminary pair-window distributional results. No aggregate fund
portfolio, capital-allocation rule, causal claim, or adaptive-model choice is
implied.

## Preliminary Stage V-A results

Stage V-A joined the frozen Stage III and Stage IV artifacts exactly for all
369 pair-windows, with 331 complete-year observations and 38 separately
labelled 2026 YTD observations. There were no duplicate or unmatched
pair-window identifiers and no frozen input value was recomputed.

In the complete-year sample, absolute beta drift had the strongest and most
consistent negative association with the three primary performance outcomes.
Its Spearman correlations were -0.344 with gross cumulative return, -0.392
with gross Sharpe, and -0.345 with 10-bps net cumulative return. The Q4-minus-
Q1 differences were -0.143, -1.003, and -0.146 respectively. Beta-drift
Spearman correlations were negative in all 24 year/outcome combinations from
2018-2025. Its stationarity survival rate declined from 34.9% in Q1 to 9.8% in
Q4, while the median rolling-Z extreme frequency increased from 0.126 to
0.153.

Absolute level drift retained modest negative pooled relationships: Spearman
correlations ranged from -0.173 to -0.236 across the primary outcomes.
Absolute log-volatility drift was weaker, from -0.091 to -0.144. Absolute phi
drift had near-zero pooled Spearman correlations, from -0.026 to 0.003, despite
negative Q4-minus-Q1 median contrasts. These patterns are consistent with, but
do not prove, partial rolling-normalization absorption of level and volatility
instability. They do not support treating phi drift as the dominant residual
channel in this sample.

The instability channels are not independent. The largest cross-channel
Spearman association was 0.458 between absolute volatility drift and absolute
phi drift; level and beta drift had a correlation of 0.272. Other pairwise
cross-correlations were small.

Under the prespecified transparent classification rule, the complete-year
evidence is labelled **relationship-drift dominant**. This is a descriptive,
non-causal classification and does not select or authorize a dynamic-beta
model. The 2026 YTD sample contains only 38 pair-windows and one Stage II
survivor and is not pooled with complete years.

## Preliminary Stage V-B results

The frozen two-phase Stage V-B experiment calibrated adaptation strength using
formation data only, persisted that selection, and then applied one global M1
procedure to all 369 Stage I-selected pair-windows. All 369 pair-windows were
valid for every candidate lambda. Median pair-window mean predictive log-
likelihood increased from 0.9274 at lambda 0 to 0.9979 at lambda 0.01, so the
prespecified rule selected `lambda_star = 0.01`. No OOS outcome entered this
selection.

Filtering completed for all 369 pair-windows and 85,820 common-date state rows
without a mechanism failure, duplicate pair-window, or materially negative
filtered-covariance eigenvalue. The M1 strategy generated 1,319 entries and
1,180 completed trades; 139 positions remained explicitly open at an OOS
boundary.

### Statistical mechanism comparison

For the 331 complete-year pair-windows, the median dynamic-spread ADF p-value
was 0.2285 under M1 versus 0.2852 for the frozen M0 spread. Median AR phi was
0.9647 versus 0.9676, and median spread standard deviation was 0.0946 versus
0.1012. However, the share with ADF p-value below 0.05 was 16.9% for M1 versus
the existing 18.4% M0 survival rate. These mixed diagnostics suggest modest
changes in the intended statistical mechanism, not a clear uniform stability
improvement.

### Economic comparison

Across complete-year pair-windows, median M1-minus-M0 gross cumulative return
was -0.0099 and median gross-Sharpe difference was -0.0512. Median net-return
differences were -0.0100 at 5 bps, -0.0099 at 10 bps, and -0.0098 at 20 bps;
the median 10-bps net-Sharpe difference was -0.0481. Only 42.9% of pair-windows
improved in gross or 10-bps net cumulative return. Median turnover increased by
0.0859 unit-gross notional, reflecting the required dynamic rehedging.

The gross-return difference was negative in beta-drift quartiles Q1 through Q4
and was not more favorable in Q4: median Q1 and Q4 differences were -0.0048 and
-0.0099. Median turnover increases were 0.0407 in Q1 and 0.2569 in Q4. Thus the
targeted high-beta-drift heterogeneity prediction was not supported by the
initial economic comparison.

Annual median gross-return differences were positive only in 2023 and 2025 and
negative in the other six complete years. The separately reported 2026 YTD
median gross-return difference was -0.0098 and its median 10-bps net-return
difference was -0.0097.

Under the frozen interpretation categories, the initial evidence is classified
as **deterioration**: M1 shows some favorable statistical-mechanism medians but
does not improve the broader stationarity pass rate and weakens median gross and
net economic outcomes while increasing turnover. This is a preliminary
controlled-experiment result, not a final conclusion or authorization for a
next-stage model.

The results below are preliminary descriptive diagnostics. They are not final
research conclusions and do not select a trading or adaptive model.

## Preliminary Methodology Stage III results

### Sample and calculation quality

Stage III contains 369 selected pair-windows already evaluated in Stage II.
The primary complete-year sample contains 331 pair-windows from 2018–2025:
61 OOS stationarity survivors and 270 non-survivors under the frozen raw
ADF-p-value rule. The separate incomplete 2026 YTD sample contains 38
pair-windows.

All formation spreads were reconstructed successfully with their stored Stage
I coefficients. There were no invalid IS standard deviations, IS AR(1)
estimates, primary drift metrics, or relative-beta denominators. One Stage II
OOS half-life remained invalid under the existing mathematical validity rule.

### Complete-year survivor and non-survivor medians

| Primary drift metric | Non-survivors | Survivors |
|---|---:|---:|
| Absolute standardized level drift | 1.1428 | 1.8140 |
| Absolute log volatility ratio | 0.4036 | 0.3031 |
| Absolute AR(1) phi drift | 0.0153 | 0.0285 |
| Absolute beta drift | 0.4629 | 0.2142 |

Descriptively, complete-year non-survivors have a higher median absolute beta
drift and absolute log-volatility drift, while survivors have higher median
absolute standardized level drift and absolute phi drift. These comparisons do
not control for year, repeated pairs, or other dependencies and are not causal
claims.

### Year-by-year median instability

| OOS year | All-pair level drift | All-pair log-volatility drift | All-pair phi drift | All-pair beta drift |
|---|---:|---:|---:|---:|
| 2018 | 1.417 | 0.296 | 0.0149 | 0.341 |
| 2019 | 0.927 | 0.341 | 0.0179 | 0.341 |
| 2020 | 0.950 | 0.232 | 0.0250 | 0.625 |
| 2021 | 0.905 | 0.504 | 0.0212 | 0.374 |
| 2022 | 1.861 | 0.380 | 0.0185 | 0.370 |
| 2023 | 0.566 | 0.703 | 0.0226 | 0.340 |
| 2024 | 1.786 | 0.274 | 0.0093 | 0.566 |
| 2025 | 1.210 | 0.467 | 0.0181 | 0.311 |

These are medians across all Stage III pair-windows in each complete OOS year,
regardless of binary survival status.

### Continuous persistence relationships

The strongest absolute descriptive relationship in the prespecified
correlation table is between absolute phi drift and OOS AR(1) phi
(Pearson `-0.476`; Spearman `-0.048`). The next strongest rank relationship is
between absolute beta drift and OOS AR(1) phi (Pearson `0.344`; Spearman
`0.367`). Absolute beta drift also has positive descriptive correlations with
OOS ADF p-value (Pearson `0.212`; Spearman `0.261`).

These correlations are descriptive and non-causal. They are not used to pick
thresholds, predictive models, or adaptive methods.

### Separate 2026 YTD diagnostics

The incomplete 2026 YTD sample contains one survivor and 37 non-survivors. The
single survivor's four primary drift values are not a stable group estimate.
Median values are reported separately in the Stage III diagnostic report and
are not pooled with complete years.

Detailed distributions, year-by-survival summaries, continuous correlations,
and limitations are preserved in
`outputs/diagnostics/instability_decomposition_report.md`.
