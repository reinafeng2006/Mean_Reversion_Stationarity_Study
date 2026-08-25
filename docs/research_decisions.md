# Research decision log

This log distinguishes fixed design commitments, prototype/baseline choices,
and parameters that remain open to robustness analysis. “Fixed” means fixed for
the current study design unless the researcher explicitly revises the protocol;
it does not imply universal methodological optimality.

## Chronological decisions

| Date | Decision | Status | Notes |
|---|---|---|---|
| 2026-08-20 | Study spread mean reversion as the core research object. | Fixed core decision | Trading performance is downstream evidence, not a substitute definition of mean reversion. |
| 2026-08-20 | Use China A-share daily data. | Fixed scope decision | Intraday and non-A-share markets are outside the current scope. |
| 2026-08-20 | Focus the prototype research area on pharmaceutical/healthcare stocks. | Fixed prototype scope | The taxonomy path below operationalizes the main sample. |
| 2026-08-20 | Use `医药生物 / 化学制药 / 医药化学制剂` as the main prototype sample. | Fixed prototype-universe rule | Exact static-snapshot taxonomy equality; not selected using price outcomes. |
| 2026-08-20 | Keep the static economic universe at 63 stocks. | Fixed prototype universe | Provider failure or future window ineligibility does not delete an economic-universe member. |
| 2026-08-21 | Use Sina through AKShare with `qfq` as the uniform prototype historical-price source. | Provisional provider/convention | Not a production-quality or point-in-time-adjustment claim; no automatic cross-provider fallback. |
| 2026-08-21 | Record 59 stocks as Sina-available and four as unavailable under the current provider. | Verified data state | Availability is distinct from economic-universe membership and walk-forward eligibility. |
| 2026-08-21 | Use 36 calendar months of formation followed by 12 calendar months of trading. | Fixed baseline design | Parameters must be re-estimated independently within each formation window. |
| 2026-08-21 | Roll walk-forward windows annually. | Fixed baseline design | Complete annual trading windows currently extend through 2025. |
| 2026-08-21 | Require at least 95% formation-period price coverage. | Provisional baseline threshold | Retained after eligibility diagnostics; later sensitivity analysis is required. |
| 2026-08-21 | Treat 2026 YTD as incomplete/pseudo-live and separate from complete annual OOS windows. | Fixed reporting decision | Do not pool or compare it as if it were a full 12-month trading window. |
| 2026-08-21 | Keep adaptive/nonlinear extensions separate from core research. | Fixed architecture decision | Extension results cannot redefine or silently replace the baseline spread model. |
| 2026-08-24 | Restrict each formation-window pair universe to stocks with `eligible_basic=True` in that window. | Fixed Stage I rule | Economic-universe and price-panel membership remain separate from window-specific eligibility. |
| 2026-08-24 | Align each pair's formation returns on dates where both stocks have observed non-missing `log_return`; do not fill. | Fixed Stage I rule | Pearson correlations use pair-specific overlapping formation observations only. |
| 2026-08-24 | Retain each eligible stock's Top `K=5` return-correlation neighbors, then use the deduplicated undirected union. | Provisional baseline parameter and fixed set-construction rule | Ranking is directed at stock level; no baseline minimum-correlation threshold. Vary K in robustness tests. |
| 2026-08-24 | Orient every candidate regression mechanically by ticker order. | Fixed Stage I rule | Lexicographically smaller ticker is Y and larger ticker is X; statistical results cannot choose direction. |
| 2026-08-24 | Estimate formation-period log-price OLS with an intercept and define spread as its residual. | Fixed Stage I model definition | Use overlapping observed log-price dates only. |
| 2026-08-24 | Use Engle-Granger cointegration `p<0.05` as the primary baseline stationarity/relationship screen. | Provisional baseline threshold and fixed primary test | All selection information is formation-only; preserve the test statistic and raw p-value. |
| 2026-08-24 | Run residual ADF with `regression="c"` and `autolag="AIC"` as a diagnostic. | Fixed Stage I diagnostic | Preserve statistic, p-value, and lag; plain residual ADF is not the sole primary decision. |
| 2026-08-24 | Use raw Engle-Granger p-values in the baseline and defer Benjamini-Hochberg FDR filtering to robustness analysis. | Provisional baseline multiple-testing choice | Preserve all raw p-values; do not apply FDR filtering in baseline results. |
| 2026-08-24 | Prohibit OOS observations from pair formation and stationarity screening. | Fixed leakage-control rule | Candidate ranking, regression, and tests must be refit using formation-period data only. |
| 2026-08-24 | Break exact return-correlation ties by neighbor ticker ascending. | Fixed deterministic Stage I rule | Rank neighbors by `(-correlation, neighbor_ticker)`; random tie breaking is prohibited. |
| 2026-08-25 | Decompose OOS instability into equilibrium-level, spread-volatility, mean-reversion-speed, and hedge-ratio drift. | Fixed Stage III diagnostic design | Diagnose what changes before choosing whether or how to adapt the model. |
| 2026-08-25 | Reconstruct the IS spread with stored `alpha_IS` and `beta_IS`, then estimate IS moments and the same intercept AR(1) used OOS. | Fixed Stage III comparability rule | Use overlapping observed formation log prices only; do not refit the IS relationship. |
| 2026-08-25 | Use standardized level drift, log volatility ratio, phi drift, and absolute beta drift as the primary channel measures. | Fixed Stage III measurement rule | Preserve raw/supplementary measures and explicitly flag unusable denominators. |
| 2026-08-25 | Retain both binary OOS ADF survival and continuous OOS persistence diagnostics. | Fixed Stage III outcome rule | Do not treat observations immediately around p=0.05 as fundamentally different solely because of the cutoff. |
| 2026-08-25 | Make the initial Stage III survivor/non-survivor comparison descriptive only. | Fixed initial-analysis scope | Report distributions, medians, and relevant quantiles; no predictive models, hypothesis tests, arbitrary thresholds, or adaptive-model selection. |
| 2026-08-25 | Use complete OOS years 2018–2025 as the primary Stage III sample and report 2026 YTD separately. | Fixed temporal rule | The incomplete pseudo-live window must not be mechanically pooled with complete years. |
| 2026-08-25 | Require adaptive models to follow instability decomposition and an assessment of what rolling Z-score already absorbs. | Fixed research-sequence rule | Adaptive methods must be motivated by observed instability rather than selected ex ante using backtest performance. |
| 2026-08-25 | Use all Stage I-selected pair-windows as the Stage IV tradable sample. | Fixed Stage IV sample rule | OOS survival is unavailable ex ante and may be used only for later diagnostic comparison. |
| 2026-08-25 | Keep `alpha_IS` and `beta_IS` fixed throughout the Stage IV baseline. | Fixed Stage IV relationship rule | Rolling normalization adapts location and scale only; it does not adapt the long-run hedge relationship. |
| 2026-08-25 | Use a strictly lagged 60-common-observation rolling Z-score. | Provisional Stage IV baseline parameter | Statistics for date t use only `S_(t-60)` through `S_(t-1)`; later robustness may consider 20, 40, 60, and 120. |
| 2026-08-25 | Use entry at absolute Z=2 and exit when absolute Z is below 0.5. | Provisional Stage IV baseline parameters | Enter only while flat, exit before any reversal, and do not optimize thresholds in the baseline. |
| 2026-08-25 | Apply signal decisions formed at close t beginning at the next common pair observation. | Fixed Stage IV execution rule | Positions cannot receive returns that predate the information used to form them. |
| 2026-08-25 | Normalize fixed-beta pair exposures to unit gross notional. | Fixed Stage IV portfolio convention | `abs(w_Y)+abs(w_X)=1`; do not call the portfolio strictly dollar-neutral unless beta implies it. |
| 2026-08-25 | Define turnover from absolute changes in normalized leg weights and apply costs per unit traded notional. | Fixed Stage IV accounting rule | Preserve gross turnover and later report 5, 10, and 20 bps scenarios without optimizing the cost level. |
| 2026-08-25 | Compare fixed and rolling normalization without constructing a composite absorption score. | Fixed Stage IV diagnostic scope | Diagnose accommodation of level/volatility drift; do not claim adaptation to beta drift. |
| 2026-08-25 | Require pair- and window-level performance outputs before pooled summaries. | Fixed Stage IV reporting rule | Preserve gross/net returns, risk, drawdown, trade, holding, turnover, and exposure diagnostics. |
| 2026-08-25 | Defer all targeted adaptive models until after the conventional Stage IV baseline. | Fixed Stage V sequencing rule | No EWMA, Kalman/DLM, adaptive AR, or extension model is selected yet. |
| 2026-08-25 | Use Stage V-A only for descriptive attribution of residual instability after the frozen rolling-Z baseline. | Fixed Stage V-A scope | Do not interpret association causally or use survival status, quartiles, or correlations as ex-ante trading filters. |
| 2026-08-25 | Classify the Stage V-A complete-year evidence as relationship-drift dominant under the prespecified descriptive rule. | Verified diagnostic result, not a model-selection rule | Beta drift was the most consistent adverse residual association; this does not establish causality or pre-authorize M1 as superior. |
| 2026-08-25 | Freeze Stage V-B as a controlled M0-versus-M1 dynamic hedge-ratio experiment. | Fixed Stage V-B research design | M0 is the unchanged formation-fixed Stage IV baseline; M1 is one interpretable dynamic linear alpha/beta relationship. |
| 2026-08-25 | Initialize every OOS M1 state from its Stage I `alpha_IS` and `beta_IS`. | Fixed Stage V-B initialization rule | No later OOS observation may enter initialization; the numerical initial-covariance convention must be frozen before execution. |
| 2026-08-25 | Require strictly sequential filtered state estimates in Stage V-B. | Fixed Stage V-B leakage-control rule | Full-sample smoothing and any revision of past state estimates using future data are prohibited. |
| 2026-08-25 | Keep all Stage IV normalization, signals, execution, exposure, accounting, and 5/10/20-bps cost conventions unchanged for M1. | Fixed controlled-comparison rule | The primary difference is fixed `alpha_IS`/`beta_IS` versus dynamic `alpha_t`/`beta_t`; Stage IV rules cannot be retuned. |
| 2026-08-25 | Determine M1 noise conventions without OOS performance optimization. | Fixed hyperparameter-discipline rule | Prefer formation-only calibration; otherwise pre-specify a simple interpretable convention. Sharpe grid search is prohibited. |
| 2026-08-25 | Evaluate M1 relationship-stability mechanisms before strategy performance. | Fixed Stage V-B evaluation sequence | Compare spread persistence, drift, volatility, extreme Z, dynamic-beta movement, and state stability before economic outcomes. |
| 2026-08-25 | Use Stage III beta-drift quartiles only for ex-post M1-minus-M0 heterogeneity diagnostics. | Fixed Stage V-B reporting rule | All Stage I-selected pair-windows receive M1; Q1/Q4 cannot determine ex-ante model assignment. |
| 2026-08-25 | Limit Stage V-B to one new primary adaptive linear relationship model. | Fixed complexity boundary | Do not add EWMA, half-life or adaptive-AR filters, multiple Kalman variants, nonlinear DLMs, machine learning, or price-state extensions. |
| 2026-08-25 | Define the M1 dynamic spread from the date-t filtered alpha and beta. | Fixed Stage V-B spread convention | `spread_dynamic_t = Y_t - alpha_(t|t) - beta_(t|t) X_t`; its signal can change weights only at the next common observation. Smoothing is prohibited. |
| 2026-08-25 | Set OOS `m_0` to Stage I alpha/beta and `P_0` to their formation OLS covariance. | Fixed Stage V-B numerical initialization | Preserve or reconstruct `P_0 = R(D'D)^(-1)` from formation data only; identity initialization and silent covariance substitution are prohibited. |
| 2026-08-25 | Set M1 observation variance to the formation OLS residual variance. | Fixed Stage V-B observation-noise rule | `R = SSE_IS/(n_IS-2)`, consistent with Stage I; no OOS observation may estimate R. |
| 2026-08-25 | Restrict M1 process noise to `Q = lambda P_0`. | Fixed Stage V-B process-noise rule | One scalar controls adaptation strength; do not tune alpha and beta process variances separately. |
| 2026-08-25 | Calibrate lambda using an early/late split entirely inside each formation window. | Fixed Stage V-B calibration design | First 24 months estimate the initial state, covariance, and R; final 12 months provide sequential one-step-ahead validation. OOS outcomes are prohibited. |
| 2026-08-25 | Use the fixed lambda grid `{0, 1e-5, 1e-4, 1e-3, 1e-2}` and Gaussian one-step-ahead predictive log-likelihood. | Fixed Stage V-B calibration criterion | Score each late-formation observation before its filtered update; never use returns, Sharpe, survival, beta drift, or trading outcomes. |
| 2026-08-25 | Select one global `lambda_star` by the highest median pair-window mean predictive log-likelihood. | Fixed Stage V-B aggregation rule | Average valid log-likelihood contributions within each pair-window, then take the cross-pair median; exact ties choose the smaller lambda. Freeze the winner for all primary OOS M1 cases. |
| 2026-08-25 | Reserve non-selected lambda grid values for separately labelled later robustness only. | Fixed Stage V-B primary/robustness separation | Do not run robustness yet and do not replace the single primary global `lambda_star` with pair-specific choices. |
| 2026-08-25 | Dynamically rebalance every active M1 position using the latest legally available filtered beta. | Fixed Stage V-B active-position convention | Date-t filtered beta forms unit-gross target weights after close; their change executes at the next common observation and cannot receive the return ending at t. |
| 2026-08-25 | Charge actual dynamic-rehedging turnover under the frozen 5/10/20-bps cost scenarios. | Fixed Stage V-B accounting rule | Beta changes can create turnover without a state change; exit-to-flat takes priority over same-date rehedging and direct reversal remains prohibited. |

## Current baseline choices requiring robustness checks

- Formation-period return-correlation screening.
- Top `K = 5` candidate-pair baseline.
- Log-price OLS residual as the spread.
- Raw Engle-Granger cointegration screen at `p < 0.05`.
- No baseline minimum-correlation threshold.
- No baseline FDR filter; Benjamini-Hochberg is reserved for robustness.
- Strictly lagged 60-observation rolling residual-spread Z-score baseline.
- Entry at `|Z| = 2` and exit at `|Z| < 0.5`, with no direct reversal.
- Next-common-observation execution and unit-gross fixed-beta weights.
- Transaction-cost scenarios of 5, 10, and 20 bps per unit traded notional.
- Formation coverage threshold of 95%.
- Sina/AKShare `qfq` provider and adjustment convention.

These choices specify the intended baseline but should not be described as
empirically validated before the core analysis and sensitivity checks.

## Parameters and decisions still open

- Additional holding constraints, capital allocation across simultaneous pairs,
  and portfolio aggregation rules beyond the pair-level unit-gross convention.
- Slippage assumptions beyond the frozen turnover-based 5/10/20 bps scenarios.
- Benjamini-Hochberg implementation details and the full stability-reporting
  specification for robustness analysis.
- Any later inferential test for instability-channel differences.
- Numerical tolerances and failure-handling thresholds for singular or
  ill-conditioned formation covariance cases; these must be specified before
  implementation and may not silently substitute an identity covariance.
- Minimum valid early-formation and late-formation observation counts required
  for a Stage V-B calibration case; this must be specified before execution and
  reported as a data-quality rule rather than tuned from OOS results.
- Any instability threshold, predictive model, or ex-ante adaptive-model
  assignment rule; none is approved.
- Final production-quality and point-in-time data-source strategy.
- Extension hyperparameters and acceptance criteria.
