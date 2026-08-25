# Methodology

This document specifies the prospective baseline. Pair analysis has not yet
been run, and nothing here is a result.

## Walk-forward design

- Formation window: 36 calendar months.
- Trading window: the following 12 calendar months.
- Roll frequency: annual.
- Complete annual OOS trading windows: through 2025.
- 2026 YTD: separate incomplete/pseudo-live evaluation, never pooled as a
  directly comparable full-year result.

Each formation period must use only data available within that period. Pair
selection, parameter estimation, and any standardization must be refit for each
walk-forward window.

## Eligibility gate

Only stocks satisfying the documented baseline eligibility conditions for a
given formation window may enter that window's pair-analysis candidate set.
The economic universe itself remains fixed at 63 members. No liquidity cutoff
has yet been approved.

## Methodology Stage I: pair formation and stationarity screening

Stage I is performed independently for every walk-forward formation window.
All candidate formation, ranking, regression estimation, and stationarity
testing use formation-period observations only. No observation from the
following OOS trading window may enter any Stage I calculation.

### Pair universe

For a given formation window, the pair universe contains exactly the stocks
with `eligible_basic = True` in
`data/intermediate/universe/eligibility_by_window.parquet` for that window.
Eligibility is window-specific; neither the fixed economic universe nor the
master price panel is permanently reduced by this gate.

### Return alignment and candidate screening

For each pair of eligible stocks, calculate the formation-period Pearson
correlation of daily `log_return` using only dates on which both stocks have an
observed, non-missing return. Missing returns are not filled.

For every eligible stock, rank all other eligible stocks by this pairwise
formation-period return correlation and retain the Top `K = 5`. This ranking is
directed at the stock level: stock `i` selecting stock `j` does not imply that
`j` ranks `i` in its own Top 5. The final candidate-pair set is the undirected
union of all directed selections. Canonically deduplicate `(i, j)` and `(j, i)`
so that each unordered relationship is tested once.

The baseline imposes no minimum correlation threshold. `K = 5` is a baseline
choice and must later be varied in robustness analysis. Neighbor ranking uses
the deterministic ordering `(-correlation, neighbor_ticker)`: sort Pearson
correlation descending, then break exact ties by neighbor ticker
lexicographically ascending. Random or discretionary tie breaking is
prohibited.

### Mechanical regression orientation

Assign regression direction mechanically from ticker ordering. The
lexicographically smaller ticker is `ticker_y`; the larger ticker is
`ticker_x`. Statistical outcomes must not be used to choose or reverse the
regression direction.

Using only formation-period dates on which both stocks have observed log
prices, estimate by OLS with an intercept:

```text
Y_t = alpha + beta * X_t + epsilon_t
```

Define the formation-period spread as the fitted OLS residual:

```text
S_t = Y_t - alpha_hat - beta_hat * X_t
```

The residual spread, rather than either individual price series, is the core
mean-reversion object.

### Primary cointegration screen

Apply the Engle-Granger cointegration test to the overlapping formation-period
log-price series in the fixed `ticker_y`/`ticker_x` orientation. The baseline
stationarity/relationship selection rule is:

```text
Engle-Granger cointegration p-value < 0.05
```

The raw Engle-Granger p-value is the primary baseline decision statistic.

### Residual ADF diagnostic

Also apply an Augmented Dickey-Fuller test to the constructed OLS residual
spread using:

- `regression = "c"`;
- `autolag = "AIC"`.

Preserve the ADF statistic, p-value, and selected lag as diagnostics. The plain
residual ADF p-value is not the sole primary cointegration decision and does
not replace the Engle-Granger baseline screen.

### Multiple testing

The baseline uses raw Engle-Granger `p < 0.05` without a multiple-testing
filter. Preserve every raw p-value so that Benjamini-Hochberg false-discovery-
rate correction can be evaluated later as a robustness analysis. Do not apply
FDR filtering to baseline selection.

### Candidate-pair output contract

Preserve at least the following for every undirected candidate pair:

- formation window;
- `ticker_y` and `ticker_x`;
- formation-period return correlation;
- number of overlapping return observations;
- OLS `alpha` and `beta`;
- OLS residual variance;
- Engle-Granger statistic and raw p-value;
- ADF statistic, raw p-value, and selected lag;
- number of overlapping price observations; and
- `selected_stationary_baseline`.

`selected_stationary_baseline` is determined by the raw Engle-Granger
cointegration p-value rule above. All statistics and observation counts must be
formation-period quantities.

## Methodology Stage II: out-of-sample stationarity persistence

Stage II has been implemented and executed. This section records its
methodology; detailed empirical results remain in the Stage II intermediate
artifact and diagnostic report rather than being duplicated here.

### Stage II sample

For each formation window, Stage II begins with the Stage I candidate pairs
for which:

```text
selected_stationary_baseline = True
```

The selected pair set and its `ticker_y`/`ticker_x` orientation are frozen at
the end of formation. No OOS observation may be used to reselect, replace, or
re-rank pairs.

### Fixed formation-period relationship

For every selected pair, preserve the Stage I formation coefficients
`alpha_IS` and `beta_IS`. During the following trading window, align the two
stocks only on dates where both log prices are observed and construct:

```text
S_t_OOS = Y_t - alpha_IS - beta_IS * X_t
```

Prices are not forward-filled and missing observations do not generate
synthetic pair rows. Most importantly, neither alpha nor beta is re-estimated
when constructing this primary OOS spread. Fixing the formation relationship
is intentional: Stage II tests whether the relationship identified during
formation persists, not whether a new relationship can be fitted after OOS
data have been observed.

### OOS stationarity persistence

Apply an Augmented Dickey-Fuller test directly to the fixed-relationship OOS
spread using:

- `regression = "c"`;
- `autolag = "AIC"`.

Preserve:

- `oos_adf_stat`;
- `oos_adf_pvalue`;
- `oos_adf_lag`; and
- `n_oos_price_overlap`.

Define the pair-level baseline persistence outcome as:

```text
stationary_oos_baseline = (oos_adf_pvalue < 0.05)
```

For each trading window, define the baseline stationarity survival rate as:

```text
number of Stage I-selected pairs with stationary_oos_baseline = True
--------------------------------------------------------------------
number of Stage I-selected pairs with usable OOS observations
```

This is an operational baseline persistence measure. It is not an error-free
estimate of the true probability that a cointegrating relationship survives.
Pairs with insufficient or unusable OOS observations remain explicit
diagnostic failures rather than being silently discarded or replaced.

### OOS spread dynamics

Calculate the following descriptive statistics from the fixed-coefficient OOS
spread:

- `oos_spread_mean`;
- `oos_spread_std`; and
- `oos_spread_variance`.

Estimate the intercept AR(1) specification:

```text
S_t = c + phi * S_(t-1) + epsilon_t
```

Preserve `oos_ar_phi`, `oos_ar_intercept`, and `oos_ar_resid_std`. Calculate:

```text
oos_half_life = ln(0.5) / ln(abs(oos_ar_phi))
```

Report a valid half-life only when the AR estimate is finite and
`0 < abs(oos_ar_phi) < 1`, and the resulting half-life is finite and positive.
Half-life is diagnostic only; it is neither a pair-selection rule nor a
trading filter.

### Diagnostic OOS relationship re-estimation

Separately estimate an OOS log-price relationship with an intercept:

```text
Y_t = alpha_OOS + beta_OOS * X_t + epsilon_t
```

This OOS regression is a relationship-drift diagnostic only. Preserve:

- `alpha_OOS` and `beta_OOS`;
- `delta_alpha = alpha_OOS - alpha_IS`;
- `delta_beta = beta_OOS - beta_IS`; and
- `relative_beta_change` when the `beta_IS` denominator is numerically
  meaningful.

`alpha_OOS` and `beta_OOS` are never used to reconstruct the primary Stage II
spread. This separation prevents OOS relationship refitting from being
mistaken for persistence of the formation-period relationship.

### Temporal treatment and connection to Stage III

Complete annual OOS windows run from 2018 through 2025. The 2026 YTD window is
incomplete/pseudo-live, is reported separately, and must not be mechanically
pooled with the complete annual windows.

The methodological sequence is:

```text
Stage I: identify formation-period stationary/cointegrated relationships
-> Stage II: hold each formation relationship fixed and measure OOS persistence
-> Stage III: decompose OOS instability into level, volatility,
              mean-reversion-speed, and relationship drift
```

## Methodology Stage III: instability decomposition

Stage III is an implemented diagnostic stage. Its objective is to decompose
OOS instability of formation-period mean-reverting relationships into four
channels:

1. equilibrium-level drift;
2. spread-volatility drift;
3. mean-reversion-speed drift; and
4. long-run relationship or hedge-ratio drift.

The purpose is to diagnose what changes out of sample before deciding whether
and how an adaptive model is justified.

### Formation-period spread dynamics

For every Stage I-selected pair, reconstruct the formation-period spread with
the original formation-period coefficients and ticker orientation:

```text
S_t_IS = Y_t - alpha_IS - beta_IS * X_t
```

Use only formation-period dates on which both log prices are observed. Do not
refit the relationship. Calculate `mu_IS`, `sigma_IS`, and `variance_IS`.
Standard deviation and variance use the same sample convention as Stage II
(`ddof = 1`).

Estimate the same intercept AR(1) specification used in Stage II:

```text
S_t = c + phi * S_(t-1) + epsilon_t
```

Preserve `phi_IS`, `ar_intercept_IS`, and `ar_resid_std_IS`. Calculate
`half_life_IS` only when mathematically meaningful under the same validity rule
used for OOS half-life.

### Equilibrium-level drift

Use the fixed-relationship OOS spread from Stage II, never a spread rebuilt
with OOS coefficients:

```text
level_drift_raw = mu_OOS - mu_IS
level_drift_std = (mu_OOS - mu_IS) / sigma_IS
abs_level_drift_std = abs(level_drift_std)
```

`level_drift_std` is the primary level-drift measure. Undefined cases, such as
a zero or numerically unusable `sigma_IS`, must be flagged rather than filled
or assigned an arbitrary value. The implementation uses the named constant
`SIGMA_IS_NUMERICAL_GUARD = 1e-12`.

### Spread-volatility drift

Calculate:

```text
volatility_ratio = sigma_OOS / sigma_IS
log_volatility_ratio = log(sigma_OOS / sigma_IS)
abs_log_volatility_ratio = abs(log_volatility_ratio)
```

`log_volatility_ratio` is the primary symmetric volatility-instability
measure. Stage III does not classify volatility regimes or introduce a
volatility threshold.

### Mean-reversion-speed drift

Compare identically specified IS and OOS AR(1) estimates:

```text
phi_drift = phi_OOS - phi_IS
abs_phi_drift = abs(phi_drift)
```

Preserve valid IS and OOS half-lives, but use `phi_drift` as the primary
persistence-change measure because half-life is highly nonlinear near the
unit-root boundary. Half-life must not be used as a trading or selection
filter at this stage.

### Long-run relationship drift

Use the diagnostic OOS beta estimate already defined in Stage II:

```text
beta_drift = beta_OOS - beta_IS
abs_beta_drift = abs(beta_drift)
```

Preserve a supplementary relative beta-drift measure only when the
`beta_IS` denominator is numerically meaningful. Absolute beta drift is the
primary relationship-instability measure. `beta_OOS` must not be used to
reconstruct the primary OOS persistence spread.

The implementation uses the named constant
`RELATIVE_BETA_DENOMINATOR_GUARD = 1e-12`. When the denominator does not exceed
this guard, relative beta drift remains missing and its validity flag is false.

### Persistence outcomes

Retain the existing binary Stage II outcome:

```text
stationary_oos_baseline = (oos_adf_pvalue < 0.05)
```

Stage III must not rely on this binary classification alone. Preserve the
continuous `oos_adf_stat`, `oos_adf_pvalue`, `oos_ar_phi`, and valid
`oos_half_life` diagnostics so that economically similar outcomes immediately
around the p-value cutoff are not treated as fundamentally different solely
because they fall on opposite sides of 0.05.

### Initial descriptive comparison

The initial Stage III analysis compares OOS stationarity survivors and
non-survivors using distributions, medians, and relevant quantiles for at
least:

- `abs_level_drift_std`;
- `abs_log_volatility_ratio`;
- `abs_phi_drift`; and
- `abs_beta_drift`.

This first analysis is descriptive. It must not introduce predictive
regressions, machine learning, arbitrary instability thresholds, Mann-Whitney
or other hypothesis tests, or adaptive-model selection. Statistical inference
may be designed later only if the descriptive evidence justifies it.

### Temporal treatment and research sequence

The primary Stage III sample comprises complete OOS years 2018–2025. The 2026
YTD window remains separately reported as incomplete/pseudo-live and must not
be mechanically pooled with complete years.

The intended research sequence is:

```text
IS stationary relationship
-> OOS persistence measurement
-> instability decomposition
-> identify dominant instability channel(s)
-> evaluate how much rolling Z-score already absorbs
-> only then select targeted adaptive models
```

Adaptive models must be motivated by observed instability channels rather
than selected ex ante from backtest performance.

## Methodology Stage IV: rolling Z-score absorption and baseline strategy

Stage IV is a frozen protocol that has now been implemented and executed. It
answers two sequential questions:

1. how much of the observed OOS level and volatility instability ordinary
   rolling Z-score normalization can accommodate; and
2. what OOS trading behavior results from this conventional adaptive
   normalization while the formation-period long-run relationship remains
   fixed.

Stage IV establishes the conventional baseline against which any later
targeted adaptive model must be compared.

### Tradable sample and temporal treatment

Use every Stage I-selected pair-window entering OOS. Do not restrict trading to
pairs subsequently classified as OOS stationarity survivors: that status is
unavailable at the start of the trading window and may be used only for ex post
diagnostic comparisons.

Complete OOS years 2018–2025 form the primary sample. The incomplete 2026 YTD
window remains separately labelled pseudo-live and must not be mechanically
pooled with complete years.

### Fixed spread relationship

Retain the Stage I ticker orientation and coefficients throughout the trading
window:

```text
S_t = Y_t - alpha_IS - beta_IS * X_t
```

Do not re-estimate alpha or beta in the Stage IV baseline. This isolates the
adaptation supplied by rolling location and scale normalization from adaptation
of the underlying long-run relationship.

### Baseline rolling Z-score

The frozen baseline lookback is `L = 60` common trading observations. For
signal date `t`, compute `mu_roll_(t-1)` and `sigma_roll_(t-1)` exclusively from:

```text
S_(t-L), ..., S_(t-1)
```

Then calculate:

```text
Z_t = (S_t - mu_roll_(t-1)) / sigma_roll_(t-1)
```

The current `S_t` must not enter its own rolling mean or standard deviation,
and no future observation may enter any rolling statistic. Missing pair dates
are not synthesized or filled. `L = 60` is a baseline choice rather than an
optimized value. Later robustness may consider `L` in `{20, 40, 60, 120}`, but
that sensitivity analysis is outside the baseline implementation.

### Fixed-normalization diagnostic

For mechanism comparison, also calculate the diagnostic-only formation-fixed
normalization:

```text
Z_fixed_t = (S_t - mu_IS) / sigma_IS
```

Compare fixed and rolling normalization to describe how rolling location and
scale updates respond to OOS level and volatility drift. Do not construct an
arbitrary composite absorption score. Rolling normalization does not represent
adaptation to beta drift because `beta_IS` remains fixed.

### Entry, exit, and position state

The frozen baseline rules are:

- enter a short spread when flat and `Z_t >= +2`;
- enter a long spread when flat and `Z_t <= -2`; and
- exit an open position when `abs(Z_t) < 0.5`.

Maintain an explicit state:

```text
 0 = flat
+1 = long spread
-1 = short spread
```

Entry is allowed only while flat. While a position is open, ignore additional
same-direction entry signals and never reverse directly between long and short.
An existing position must first satisfy the exit rule and become flat; re-entry
may occur only on a subsequent valid signal. Entry and exit thresholds are
frozen baseline choices and must not be optimized.

### Signal and execution timing

Form each signal using information available at trading day `t` close. Any
resulting weight change takes effect at the next available common trading
observation for the pair. A position must never receive returns that occurred
before its signal was observable. The implementation must include explicit
look-ahead-bias tests for rolling-statistic lagging, signal-to-position lagging,
and pairwise common-date execution.

### Unit-gross hedge-ratio portfolio

Use the fixed formation hedge ratio `beta_IS`. For a long-spread state, raw
exposures are `Y = +1` and `X = -beta_IS`; for a short-spread state, signs are
reversed. Normalize to unit gross exposure:

```text
long spread:
w_Y = +1 / (1 + abs(beta_IS))
w_X = -beta_IS / (1 + abs(beta_IS))

short spread:
w_Y = -1 / (1 + abs(beta_IS))
w_X = +beta_IS / (1 + abs(beta_IS))
```

Thus `abs(w_Y) + abs(w_X) = 1`. This is a unit-gross hedge-ratio portfolio; it
must not be described as strictly dollar-neutral unless the particular
`beta_IS` implies dollar neutrality.

### Turnover and transaction-cost design

Preserve gross turnover before applying costs. At each execution observation,
define traded notional as the sum of absolute normalized leg-weight changes:

```text
turnover_t = abs(delta_w_Y,t) + abs(delta_w_X,t)
```

Evaluate net returns later at 5, 10, and 20 basis points per unit of traded
notional:

```text
cost_t = cost_rate * turnover_t
```

The cost rate is therefore applied to actual traded normalized notional, not
merely to a trade count or round-trip label. Preserve gross results separately
and do not optimize the cost level.

### Implemented return-accounting convention

For each pair, leg returns are calculated between consecutive common observed
log-price dates and converted to simple returns as `expm1(delta_log_price)`.
Portfolio return is the weighted sum of these two simple leg returns. The
weights credited on an interval are those already effective before the return
ending at that row was realized. A signal observed at close `t` changes weights
only on the next common observation; it cannot receive the return ending at
`t`. Cumulative returns compound the resulting simple portfolio returns.

Positions still active at the final available OOS observation remain open and
are explicitly flagged. No terminal liquidation beyond the observed sample is
assumed, and incomplete trades are excluded from completed-trade win rates and
average holding-period calculations.

### Absorption diagnostics

The later Stage IV implementation must compare fixed and rolling normalization
descriptively using at least:

- fixed and rolling Z-score distributions;
- extreme-Z frequencies;
- rolling mean relative to `mu_IS`;
- rolling volatility relative to `sigma_IS`;
- survivor versus non-survivor differences; and
- year-by-year differences.

These diagnostics test whether rolling normalization appears to accommodate
level and volatility drift while the Stage I beta remains fixed. They do not
measure or claim adaptation to hedge-ratio drift.

### Required performance outputs

When Stage IV is implemented, preserve pair-level and window-level information
before any pooled summary. Report at least:

- gross return and net return under each cost scenario;
- annualized return where meaningful;
- annualized volatility and Sharpe ratio;
- maximum drawdown;
- completed-trade count, win rate, and average holding period;
- turnover; and
- exposure or time in market.

No parameter may be selected based on these performance results.

### Research sequence

The staged research sequence is:

```text
Stage I: identify formation-period relationships
-> Stage II: measure fixed-relationship OOS persistence
-> Stage III: decompose instability
-> Stage IV: measure rolling-normalization absorption and establish the
             conventional baseline strategy
-> Stage V: evaluate only targeted adaptation motivated by prior diagnostics
```

No Stage V model is selected at this point.

## Methodology Stage V-A: residual instability attribution

Stage V-A is a descriptive diagnostic linking the frozen Stage III
instability decomposition to the frozen Stage IV rolling-Z baseline. It asks
which OOS instability channels remain associated with weaker baseline behavior
after rolling location and scale normalization. It neither changes the trading
rule nor introduces an adaptive mechanism.

The primary sample is all 331 complete-year Stage I-selected pair-windows from
2018-2025. The 38 pair-windows in 2026 YTD are analyzed separately. The main
sample is never conditioned on OOS stationarity survival; survival is retained
only as an ex-post descriptive label.

The four prespecified instability variables are `abs_level_drift_std`,
`abs_log_volatility_ratio`, `abs_phi_drift`, and `abs_beta_drift`. Primary
performance outcomes are gross cumulative return, gross Sharpe, and net
cumulative return at 10 bps. Secondary outcomes retain the existing Stage IV
definitions for net Sharpe at 10 bps, completed trades, average holding period,
turnover, and time in market. Stage V-A does not recompute any Stage III or
Stage IV quantity.

For each instability/outcome combination, report valid-observation counts and
pooled Pearson and Spearman correlations. Spearman receives interpretive
emphasis when the two measures differ materially. Also report Pearson and
Spearman cross-correlation matrices among the four instability channels.
Correlations are descriptive and non-causal.

Using the pooled complete-year distribution, assign deterministic quartiles
separately for each instability variable. Ties are resolved reproducibly by
sorting first on the instability value and then on the unique pair-window
identifier before assigning four near-equal rank groups. These are descriptive
bins, not optimized thresholds. Report performance medians and survival rates
by quartile, plus Q4-minus-Q1 contrasts for the four primary performance
outcomes. Annual Spearman correlations for 2018-2025 assess directional
consistency without redefining quartiles by year.

Beta drift and phi drift receive symmetric focused reviews. Existing `phi_OOS`
and valid `oos_half_life` are preserved as supporting diagnostics; no half-life
filter is introduced. Level and volatility results are interpreted only as
evidence consistent or inconsistent with partial absorption by rolling
normalization. No significance test, predictive model, multivariate regression,
threshold optimization, composite score, or adaptive-model choice is included
in the initial implementation.

The final diagnostic classification must be one of relationship-drift dominant,
persistence-drift dominant, level/volatility instability remains important, or
mixed/inconclusive. This classification is based transparently on correlation
direction, quartile contrast, and annual directional consistency; it does not
automatically select Stage V-B.

## Methodology Stage V-B: dynamic hedge-ratio adaptation

Stage V-B is a frozen prospective controlled experiment. It is motivated by
the Stage V-A descriptive finding that long-run relationship or beta drift was
the most consistently adverse residual instability channel after the Stage IV
rolling-Z baseline. That association is not causal evidence and does not
pre-authorize a dynamic relationship model as superior.

Stage V-B asks whether allowing the pair relationship itself to evolve
sequentially improves OOS relationship stability and mean-reversion robustness
beyond ordinary rolling mean/volatility normalization.

### Controlled M0 versus M1 comparison

The control is the existing Stage IV baseline:

```text
M0: Y_t = alpha_IS + beta_IS * X_t + S_t
```

M0 retains formation-fixed `alpha_IS` and `beta_IS`, the strictly lagged
60-common-observation rolling Z-score, and all frozen Stage IV signal,
execution, position, weight, accounting, and transaction-cost rules.

The single new primary model is a low-dimensional dynamic linear relationship:

```text
M1 observation: Y_t = alpha_t + beta_t * X_t + epsilon_t
M1 state:       alpha_t = alpha_(t-1) + eta_alpha,t
                beta_t  = beta_(t-1)  + eta_beta,t
```

No nonlinear state dynamics, alternative adaptive relationship model, or
additional filter enters this controlled experiment.

### Initialization and hyperparameter discipline

At the beginning of each OOS trading window, initialize the dynamic state from
the corresponding frozen Stage I formation OLS:

```text
m_0 = [alpha_IS, beta_IS]'
P_0 = Cov_hat([alpha_IS, beta_IS]')
```

`P_0` is the formation-period OLS coefficient covariance matrix. It must be
preserved or reconstructed from formation observations only; arbitrary
identity-matrix initialization is prohibited. With the Stage I intercept-plus-X
design matrix `D`, preserve the existing regression convention:

```text
R = sigma_epsilon_IS^2 = SSE_IS / (n_IS - 2)
P_0 = R * (D' D)^(-1)
```

Use the same numerically stable equivalent if direct inversion is
inappropriate. Rank-deficient or otherwise unusable covariance cases must be
flagged, not replaced silently. No OOS observation may enter `m_0`, `P_0`, or
`R`.

Restrict state-process noise to one scalar adaptation strength:

```text
Q = lambda * P_0
lambda in {0, 1e-5, 1e-4, 1e-3, 1e-2}
```

This proportional rule preserves the formation-estimated relative uncertainty
between alpha and beta while preventing separate process-variance tuning.
`lambda = 0` is retained as the no-state-evolution calibration candidate.

### Formation-only lambda calibration

Select one global `lambda_star` before the primary OOS experiment. For every
eligible Stage I-selected pair-window calibration case, split its 36-calendar-
month formation period temporally:

- first 24 calendar months: initialization/calibration history; and
- final 12 calendar months: sequential validation.

For calibration only, estimate the initial alpha/beta state, coefficient
covariance, and residual observation variance from the first 24 months. Do not
use the final 12 months to estimate those starting quantities. Starting from
that early-formation state, evaluate every fixed lambda candidate sequentially
over the late-formation validation observations using Gaussian one-step-ahead
predictive log-likelihood. Each validation observation is scored from its prior
predictive distribution before its value is used for the filtered update.

For each pair-window and lambda, first calculate the arithmetic mean of its
valid one-step-ahead log-likelihood contributions. This prevents pair-windows
with more validation observations from receiving greater mechanical weight.
Then calculate the median of these pair-window mean scores for each lambda
across all valid calibration cases. Select the lambda with the highest
cross-pair median score. Break an exact score tie deterministically in favor of
the smaller lambda. Preserve pair-window scores, valid-observation counts,
failures, aggregate medians, and the tie-break result for audit.

The resulting single `lambda_star` is frozen and applied uniformly to every M1
pair-window in the primary OOS comparison. Pair-specific lambda selection is
prohibited. No OOS trading window, return, Sharpe ratio, stationarity-survival
outcome, Stage III beta drift, Stage IV result, or Stage V-A result may enter
calibration. The other prespecified grid values may later be reported only as a
separate robustness analysis; that robustness analysis is not part of the
primary Stage V-B execution.

### Sequential filtering and leakage control

M1 operates sequentially on common observed pair dates. At observation `t`:

1. begin with information available through `t-1`;
2. form the prior state estimate;
3. observe current pair prices;
4. update the state using observation `t`;
5. construct the dynamic relationship and residual consistently; and
6. allow a signal based on that information to change positions only at the
   next common observation.

Only filtered estimates are permitted. After observing the current common-date
prices, use the date-`t` filtered state:

```text
theta_(t|t) = [alpha_(t|t), beta_(t|t)]
spread_dynamic_t = Y_t - alpha_(t|t) - beta_(t|t) * X_t
```

The residual and any signal based on it are available only after the date-`t`
filter update. That signal may alter portfolio weights only at the next common
trading observation. Full-sample Kalman smoothing or any
procedure that revises past state estimates with future observations is
prohibited. Preserve `alpha_dynamic_t`, `beta_dynamic_t`, and
`spread_dynamic_t` at row level, together with enough prior-prediction and
filtered-state information to audit timing. A prior-state residual is not the
primary M1 spread convention, and no future observation may affect any filtered
state.

### Dynamic-spread normalization and trading control

Apply the identical Stage IV normalization and trading protocol to the M1
dynamic spread:

- rolling lookback `L = 60`, using exactly the preceding 60 dynamic-spread
  observations;
- entry at `Z >= +2` or `Z <= -2` while flat;
- exit at `abs(Z) < 0.5`;
- no direct reversal;
- next-common-observation execution;
- identical unit-gross hedge-ratio weight convention;
- identical return, turnover, open-boundary, and reporting conventions; and
- transaction costs of 5, 10, and 20 bps per unit traded notional.

The primary controlled difference is formation-fixed `alpha_IS`/`beta_IS`
versus sequential `alpha_t`/`beta_t`. Stage IV rules must not be retuned for M1.

### Active-position dynamic rehedging

M1 positions rebalance dynamically while active. After observing common-date
prices at `t` and completing the filtered state update, use the legally
available `beta_(t|t)` to form target unit-gross weights for the state that will
apply next:

```text
long spread (+1):
w_Y_target = +1 / (1 + abs(beta_(t|t)))
w_X_target = -beta_(t|t) / (1 + abs(beta_(t|t)))

short spread (-1):
w_Y_target = -1 / (1 + abs(beta_(t|t)))
w_X_target = +beta_(t|t) / (1 + abs(beta_(t|t)))

flat (0):
w_Y_target = 0
w_X_target = 0
```

Targets formed after date-`t` close become executed weights only at the next
common observation. Thus an updated beta never receives a return earned before
the update was available. For a new entry, construct next-observation entry
weights from `beta_(t|t)`. For an active position that remains active, every
change in filtered beta can generate next-observation rehedging turnover. If a
date-`t` signal exits, the next target is flat and exit-to-zero takes priority;
do not also execute an intermediate beta rehedge. Direct reversal remains
prohibited.

At execution observation `t+1`, calculate turnover from the actual executed
weight change:

```text
turnover_(t+1) = abs(w_Y,new - w_Y,old) + abs(w_X,new - w_X,old)
```

All intra-position rehedging turnover is strategy turnover and incurs the same
5/10/20-bps costs per unit traded notional. It may not be suppressed merely
because the long/short state is unchanged.

This convention transmits continuous relationship adaptation into the actual
M1 portfolio. Holding entry weights until exit would test only partial dynamic-
beta adaptation. The additional turnover and costs are therefore required
economic consequences of M1 and must be reported explicitly.

### Mechanism outcomes before performance

Before examining trading results, compare whether M1 changes the mechanism it
was introduced to address. Preserve comparable M0 and M1 diagnostics for:

- OOS spread ADF statistic and p-value;
- OOS AR phi and valid half-life;
- spread mean drift and volatility;
- extreme-Z frequency;
- the distribution of `beta_dynamic_t`;
- beta-change frequency and magnitude;
- distance between `beta_dynamic_t` and `beta_IS`; and
- state-estimate stability.

Only after this mechanism comparison, report M1-minus-M0 differences for gross
and 5/10/20-bps net cumulative returns, gross and net Sharpe, maximum drawdown,
completed trades, turnover, holding period, and time in market. Use the exact
same pair-window sample and do not construct a new aggregate capital-allocation
portfolio.

### Ex-post heterogeneity and temporal reporting

Report M1-minus-M0 outcomes by the pooled Stage III beta-drift quartiles already
defined in Stage V-A, including an explicit Q1 versus Q4 comparison. These
quartiles are ex-post diagnostics only: they may not decide which pairs receive
M1. Every Stage I-selected pair-window receives the same M1 procedure.

Also report M1-minus-M0 differences separately for every complete year from
2018 through 2025. The incomplete 2026 YTD sample remains separately labelled
and is not pooled with complete years.

### Open empirical outcomes and complexity boundary

The experiment permits all of the following outcomes:

1. M1 improves relationship stability and strategy robustness;
2. M1 improves statistical stability but not economic performance;
3. M1 increases turnover or noise and worsens net performance; or
4. M1 adds little beyond rolling normalization.

Stage V-B contains only this one new primary adaptive linear relationship.
EWMA, half-life filters, adaptive AR filters, multiple Kalman variants,
nonlinear DLMs, machine learning, and extension price-state models remain out
of scope until the controlled M0-versus-M1 experiment is understood.

## Later stages not yet frozen or implemented

Stage IV now produces signals, positions, pair-window PnL, absorption
diagnostics, and an auditable trade ledger under the frozen baseline. EWMA,
Kalman/DLM, adaptive AR filters,
half-life filters, and nonlinear extensions remain outside the baseline. Any
Stage V adaptive design must follow the completed Stage IV diagnostics rather
than being chosen ex ante from backtest performance. Neither `K = 5`,
`p = 0.05`, `L = 60`, nor the entry/exit thresholds should be represented as
universally optimal; they are frozen baseline values subject to later,
predeclared robustness tests.

## Transaction-cost robustness

Stage IV reports gross results and fixed scenarios of 5, 10, and 20 basis
points per unit of actual normalized leg-weight turnover. These levels are
frozen diagnostic scenarios, not optimized choices. Slippage and market-impact
models remain outside the baseline.

## Stability diagnostics

Planned diagnostics should distinguish at least:

- formation-screen pass rates and out-of-sample persistence;
- repeated selection of the same pairs across adjacent windows;
- changes in hedge ratios and spread behavior;
- performance dispersion across windows rather than only pooled averages;
- sensitivity to coverage, Top K, Engle-Granger threshold, FDR treatment,
  Z-score rules, and transaction costs; and
- complete annual windows versus the separately labelled 2026 YTD period.

## Later adaptive models

Adaptive or nonlinear extensions must remain separate from the core residual-
spread baseline, use the same leakage-safe walk-forward discipline, and be
reported as extensions rather than replacements. The price-state extension is
scoped in `extension_price_state.md`; local polynomial fitting is not integrated
into the spread model.
