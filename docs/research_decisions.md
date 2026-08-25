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
| 2026-08-25 | Freeze Stage VI-A as a formation-only diagnostic of subsequent OOS relationship persistence. | Fixed Stage VI-A research design | Use frozen Stage I-selected pairs; Stage II survival is the ex-post outcome only, and Stage VI-A creates no trading filter. |
| 2026-08-25 | Use the 331 complete 2018-2025 pair-windows as the primary Stage VI-A sample and keep 2026 YTD separate. | Fixed Stage VI-A temporal rule | YTD cannot define quartiles, transformations, model specification, or FDR conclusions; do not fit a standalone YTD multivariate model. |
| 2026-08-25 | Freeze 13 interpretable formation predictors spanning stationarity, speed, beta uncertainty, similarity, and fit. | Fixed Stage VI-A predictor scope | No OOS drift, performance, learned feature, blanket transformation, interaction, regime, fundamental, or technical feature may enter. |
| 2026-08-25 | Define relative beta uncertainty as `SE(beta_IS)/max(abs(beta_IS), 1e-12)`. | Fixed Stage VI-A numerical convention | The guard prevents division by zero and may not be tuned to persistence results. |
| 2026-08-25 | Define formation residual scale as `sqrt(SSE/(n-2))` and formation OLS fit as `1-SSE/SST_Y`. | Fixed Stage VI-A fit conventions | Reconstruct only from overlapping formation log prices; flag undefined cases instead of filling them. |
| 2026-08-25 | Define `mutual_top_k` from both frozen Stage I directed-selection flags. | Fixed Stage VI-A formation-similarity rule | True only when each member selected the other among its Top K; introduce no correlation threshold. |
| 2026-08-25 | Use standardized univariate logistic diagnostics with HC1 robust errors and preserve point-biserial associations. | Fixed Stage VI-A diagnostic rule | Keep mutual Top-K on its binary 0/1 scale; report odds ratios, 95% intervals, raw p-values, sample size, and numerical failures. |
| 2026-08-25 | Use deterministic pooled complete-year rank quartiles for continuous Stage VI-A predictors. | Fixed Stage VI-A ordering rule | Sort by value then pair-window identifier; report Q1-Q4 survival rates without optimizing cutoffs. Binary mutual Top-K remains categorical. |
| 2026-08-25 | Apply Benjamini-Hochberg FDR at q=0.05 across the 13 prespecified univariate tests as robustness only. | Fixed Stage VI-A multiple-testing rule | Preserve raw and adjusted p-values; FDR does not revise Stage I or mechanically determine economic relevance. |
| 2026-08-25 | Permit one simple multivariate logistic regression as a secondary diagnostic only. | Fixed Stage VI-A model-complexity boundary | Use frozen formation predictors only; prohibit stepwise selection, ML, accuracy tuning, and any production-classifier claim. |
| 2026-08-25 | Prohibit Stage VI-A from creating an ex-ante trading threshold or pair filter. | Fixed Stage VI-A no-strategy rule | Any filter requires a separately frozen Stage VI-B controlled experiment, even if a diagnostic predictor appears strong. |
| 2026-08-25 | Freeze the seven-variable Stage VI-A multivariate logit formula. | Fixed Stage VI-A secondary-model specification | Include EG statistic, `phi_IS`, relative beta SE, return correlation, mutual Top-K, residual standard deviation, and OLS R²; standardize only the six continuous predictors on complete 2018-2025 observations. |
| 2026-08-25 | Retain six redundant or alternative representations outside only the primary multivariate formula. | Fixed Stage VI-A analysis-scope rule | EG p-value, residual ADF p-value/statistic, half-life, absolute beta, and raw beta SE remain in all applicable univariate, survivor, ordering, FDR, and yearly analyses. |
| 2026-08-25 | Audit multivariate collinearity without using survival or any OOS outcome. | Fixed Stage VI-A identification rule | Stop without automatic variable removal if design rank is below eight, condition number exceeds `1e12`, or absolute pairwise Pearson correlation exceeds 0.95; prohibit VIF or outcome-driven selection. |
| 2026-08-25 | Freeze Stage VI-B as online monitoring of the original Stage I relationship rather than continuous adaptation. | Fixed Stage VI-B research design | Monitor all Stage I-selected pair-windows; rolling estimates diagnose deterioration but never redefine the frozen spread or hedge ratio. |
| 2026-08-25 | Use exactly three interpretable Stage VI-B channels. | Fixed Stage VI-B detector scope | Monitor formation-scaled frozen-spread level displacement, rolling persistence deterioration, and formation-SE-scaled rolling-beta deviation; do not create a broad feature library or use ML. |
| 2026-08-25 | Use a strictly lagged `W=60` common-observation diagnostic window. | Provisional Stage VI-B baseline parameter and fixed timing rule | The diagnostic labelled at date `t` uses observations `t-60` through `t-1`; 60 prior common observations are required and the current observation is excluded. Later robustness may consider 40 and 120 only under a separate protocol. |
| 2026-08-25 | Keep the Stage I residual spread fixed throughout Stage VI-B. | Fixed Stage VI-B relationship rule | `S_t = Y_t-alpha_IS-beta_IS X_t`; `beta_roll_t` is diagnostic only and may not alter the spread, weights, signals, or returns. |
| 2026-08-25 | Define level displacement as `abs(mu_roll_t-mu_IS)/sigma_IS`. | Fixed Stage VI-B channel-A definition | The lagged rolling mean monitors equilibrium displacement relative to formation scale and is distinct from the Stage IV rolling-Z trading normalization. |
| 2026-08-25 | Define persistence deterioration primarily as `phi_roll_t-phi_IS`. | Fixed Stage VI-B channel-B definition | Preserve signed and absolute changes plus `abs(phi_roll_t)>=1`; half-life is supplementary at most and not a primary detector. |
| 2026-08-25 | Define relationship deviation primarily as `abs(beta_roll_t-beta_IS)/SE(beta_IS)`. | Fixed Stage VI-B channel-C definition | Reuse the formation-only Stage VI-A beta SE; preserve unscaled beta deviation, and do not use the rolling beta for dynamic hedging. |
| 2026-08-25 | Construct complete causal paths before joining any ex-post label or outcome. | Fixed Stage VI-B leakage-control rule | Stage II survival, final OOS ADF/phi, Stage III beta drift, and Stage IV performance may evaluate completed paths only and cannot construct or revise diagnostics. |
| 2026-08-25 | Analyze Stage VI-B as continuous detection evidence without a breakdown threshold or deactivation. | Fixed Stage VI-B no-intervention rule | Preserve trajectories and descriptive pair-window summaries; prohibit ROC/Youden cutoffs, threshold grids, trading stops, and performance optimization. |
| 2026-08-25 | Evaluate early versus late deterioration and normalized causal trajectories. | Fixed Stage VI-B temporal-analysis design | Summarize halves, observation-count quarters, and relative OOS progress only after paths are computed; report each complete year 2018-2025 separately and keep 2026 YTD outside primary conclusions. |
| 2026-08-25 | Defer any breakdown-deactivation experiment to a separately frozen Stage VI-C. | Fixed research-sequence rule | Stage VI-C is permitted only if VI-B shows strong, early, and consistent information; no deactivation rule is defined or authorized now. |
| 2026-08-25 | Use `EPS=1e-12` only to identify invalid Stage VI-B formation denominators. | Fixed Stage VI-B numerical rule | Non-finite or no-larger-than-EPS `sigma_IS` invalidates level displacement; the analogous beta SE invalidates scaled beta deviation. Preserve flags and never replace denominators, fill, or winsorize. |
| 2026-08-25 | Require exactly 60 finite prior common observations and explicit validity checks for every rolling estimate. | Fixed Stage VI-B rolling-validity rule | Rolling OLS requires full rank, `variance(X)>EPS`, and finite coefficients; rolling AR uses 59 transitions and requires full rank, `variance(lagged S)>EPS`, and finite phi. Preserve failure flags and do not substitute specifications. |
| 2026-08-25 | Define diagnostic trend slope on normalized valid-observation rank. | Fixed Stage VI-B summary rule | For `n>1`, use `u_k=(k-1)/(n-1)` and persist the intercept-inclusive OLS slope in `D_k=a+b*u_k+error`; fewer than two valid observations is invalid, and slope is not a detector. |
| 2026-08-25 | Use exactly ten deterministic normalized-progress bins. | Fixed Stage VI-B trajectory rule | Assign `min(10,floor(10*u_k)+1)`; interior boundaries enter the higher bin, the first observation is bin 1, the last is bin 10, and a sole valid observation is bin 1. Do not interpolate. |
| 2026-08-25 | Allocate valid diagnostic observations to temporal halves and quarters by rank. | Fixed Stage VI-B temporal-partition rule | Use `floor(2*(k-1)/n)+1` and `floor(4*(k-1)/n)+1`, capped at 2 and 4 only for numerical protection; partitions are ex-post summaries of causal paths. |
| 2026-08-25 | Persist rolling half-life only as a supplementary Stage VI-B diagnostic. | Fixed Stage VI-B supplementary rule | Compute `-ln(2)/ln(phi_roll_t)` only for `0<phi_roll_t<1`; otherwise leave missing and flag invalid. It is not a fourth primary channel or threshold input. |
| 2026-08-25 | Prohibit every Stage VI-B rolling estimate from adapting the research or trading system. | Fixed Stage VI-B non-adaptation rule | Rolling beta, phi, and other diagnostics cannot modify formation coefficients, the frozen spread, Stage IV Z-score, weights, signals, positions, or PnL. |
| 2026-08-25 | Freeze Stage VI-C as a single persistence-based causal-deactivation experiment. | Fixed Stage VI-C research design | M2 differs from frozen Stage IV M0 only by a `D_phi` deactivation rule; exclude level displacement, beta deviation, composite detectors, and all ex-post outcomes from decisions. |
| 2026-08-25 | Calibrate one pair-window-specific persistence threshold entirely within formation. | Fixed Stage VI-C calibration boundary | Reconstruct pseudo-online `D_phi_form` with the same 60-prior-observation rule and frozen `phi_IS`; OOS information, survival, drift, and performance are prohibited. |
| 2026-08-25 | Define `T_phi` as the Type-7 empirical 95th percentile of valid formation `D_phi_form`. | Fixed Stage VI-C threshold rule | Sort values and use `h=(n-1)*0.95` with linear interpolation between adjacent zero-based order statistics. Do not optimize the percentile. |
| 2026-08-25 | Require at least 120 valid formation pseudo-diagnostics for Stage VI-C. | Fixed Stage VI-C detector-availability rule | If unavailable, retain the pair-window in M0 but exclude it from the primary matched M0-versus-M2 comparison; never substitute a pooled threshold or shorter lookback. |
| 2026-08-25 | Define an OOS warning by strict `D_phi_t>T_phi`. | Fixed Stage VI-C warning rule | Equality does not warn; diagnostics remain strictly lagged and invalid diagnostic dates cannot produce warnings. |
| 2026-08-25 | Require three consecutive true warnings in the ordered valid-diagnostic sequence. | Fixed Stage VI-C confirmation rule | Confirm on the third consecutive valid warning; do not optimize streak length or substitute calendar-day continuity. |
| 2026-08-25 | Execute confirmed deactivation at the next common observation. | Fixed Stage VI-C execution rule | Confirmation at t uses information through t-1; preserve trigger/schedule/execution dates and prohibit same-observation action. |
| 2026-08-25 | Force an open M2 position fully flat when deactivation executes. | Fixed Stage VI-C forced-close rule | Deactivation has priority, normal turnover and 5/10/20-bps costs apply, and a flat pair remains flat with future entries prohibited. |
| 2026-08-25 | Make Stage VI-C deactivation permanent within each OOS window. | Fixed Stage VI-C state rule | No reactivation, cooldown, or second chance; M2 must reconcile exactly to M0 before execution. |
| 2026-08-25 | Evaluate Stage VI-C through matched M2-minus-M0 pair-window outcomes and mechanism diagnostics. | Fixed Stage VI-C evaluation design | Use complete 2018-2025 windows primarily, keep 2026 YTD separate, join Stage II survival only after decisions, and report every complete year separately. |
| 2026-08-25 | Prohibit Stage VI-C parameter or model search. | Fixed Stage VI-C complexity boundary | Do not test other percentiles, streaks, windows, reactivation rules, channel combinations, classifiers, ML, or performance-optimized variants. |
| 2026-08-25 | Record a final-observation confirmation without a same-date or cross-window execution. | Fixed Stage VI-C boundary rule | Mark breakdown confirmed but deactivation unexecutable, leave deactivation date missing, retain M2=M0 through the window, and report separately. |
| 2026-08-25 | Define exposure removed from frozen M0 state after executed deactivation. | Fixed Stage VI-C exposure diagnostic | Sum `abs(position_M0)` from execution date through the boundary and divide by the corresponding common-observation count for the fraction; use zero when no execution occurs. |
| 2026-08-25 | Separate entries suppressed at execution from later prevented M0 entries. | Fixed Stage VI-C entry audit | Count frozen-M0 entry executions strictly after deactivation separately; use a Boolean when deactivation priority suppresses an M0 entry on the execution observation. |
| 2026-08-25 | Preserve forced-close turnover separately from subsequent M0 turnover avoided. | Fixed Stage VI-C turnover audit | Forced close uses the frozen Stage IV weight-change convention at execution; avoided turnover sums M0 turnover strictly afterward. Do not net them in primary diagnostics. |
| 2026-08-25 | Define secondary net turnover only from complete pair-window totals. | Fixed Stage VI-C accounting convention | `net_turnover_change=total_turnover_M2-total_turnover_M0`; all counterfactual diagnostics are zero when no executable deactivation occurs. |
| 2026-08-25 | Freeze Stage VII as one-factor-at-a-time robustness analysis rather than model selection. | Fixed Stage VII purpose | Test R1-R6 under prespecified perturbations; optimization, best-cell reporting, baseline replacement, and new models are prohibited. |
| 2026-08-25 | Preserve the complete Stage I-VI-C baseline in Stage VII. | Fixed Stage VII baseline rule | K=5, EG p<0.05, 36/12-month windows, fixed spread, L=60, entry 2, exit 0.5, 5/10/20 bps, and 95% coverage remain authoritative. |
| 2026-08-25 | Freeze Family A Top-K values `{3,5,10}`. | Fixed Stage VII grid | Rebuild candidate samples consistently and report size changes without selecting K. |
| 2026-08-25 | Freeze Family B within-window BH q=0.05 and raw alpha `{0.01,0.05,0.10}`. | Fixed Stage VII grid | Preserve raw Engle-Granger p-values; FDR is a robustness screen only. |
| 2026-08-25 | Freeze Family C lookbacks `{20,40,60,120}`. | Fixed Stage VII grid | Hold all other Stage IV rules fixed and do not select L. |
| 2026-08-25 | Freeze Family D entry `{1.5,2.0,2.5}` by exit `{0.0,0.5}`. | Fixed Stage VII surface | Report all six cells; zero-exit semantics must be resolved before execution. |
| 2026-08-25 | Freeze Family E costs at `{5,10,20}` bps. | Fixed Stage VII grid | Reuse existing artifacts and add no cost levels. |
| 2026-08-25 | Freeze Family F coverage `{0.90,0.95,0.98}`. | Fixed Stage VII grid | Keep calendar, listing, economic universe, and no-fill rules unchanged. |
| 2026-08-25 | Prohibit combinatorial Stage VII grids and baseline replacement. | Fixed Stage VII isolation rule | Change one family at a time; only the entry/exit surface varies linked signal parameters. |
| 2026-08-25 | Keep 2018-2025 primary and 2026 YTD separate in Stage VII. | Fixed Stage VII temporal rule | YTD cannot enter primary robustness conclusions. |
| 2026-08-25 | Isolate future Stage VII artifacts from frozen baseline outputs. | Fixed Stage VII architecture rule | Use robustness subdirectories and never overwrite Stage I-VI-C artifacts. |
| 2026-08-25 | Define Family D zero exit as directional zero crossing. | Fixed Stage VII exit convention | Long exits at `Z>=0`, short exits at `Z<=0`; positive exits retain `abs(Z)<z_exit`, next-observation execution, and no direct reversal. |
| 2026-08-25 | Freeze perturbation-specific minimum downstream recomputation. | Fixed Stage VII execution boundary | A/F rerun through V-A; B reuses Stage I candidate statistics then reruns II-V-A; C/D rerun only required Stage IV components; E recalculates cost outcomes only. |
| 2026-08-25 | Map Stage VII targets by family. | Fixed Stage VII applicability rule | A/B/F assess R1-R4; C assesses R2-R3; D/E assess R3. Unaffected targets are not redundantly recomputed. |
| 2026-08-25 | Keep R5 and R6 as frozen secondary findings outside Stage VII reruns. | Fixed Stage VII scope boundary | Report “not re-estimated under Stage VII perturbations; retained as frozen secondary experimental findings.” Do not classify them preserved or reversed. |
| 2026-08-25 | Prohibit recalibration of every adaptive quantity in Stage VII. | Fixed Stage VII anti-optimization rule | Do not recalibrate lambda, state noise, VI-C thresholds/streaks, detector rules, or other adaptive quantities. |
| 2026-08-25 | Use equal valid-pair-window weighting and median-first summaries. | Fixed Stage VII aggregation rule | Report median and valid count primarily, mean secondarily, and yearly median/count; do not reweight changed samples or pool YTD. |
| 2026-08-25 | Define the Family B BH universe as valid finite tests within each formation window. | Fixed Stage VII FDR rule | Failed/non-finite tests remain audited but leave the denominator, get no artificial p-value, are never selected, and are counted separately; no cross-window pooling. |
| 2026-08-25 | Freeze qualitative Stage VII conclusion categories without numeric change cutoffs. | Fixed Stage VII interpretation rule | Use preserved, weakened, reversed, or not comparable from the complete prespecified set; never rank cells or optimize from classifications. |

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
- Any later Benjamini-Hochberg application to the historical Stage I selection
  robustness exercise; Stage VI-A's 13-test FDR family is already fixed.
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
