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

## Methodology Stage VI-A: ex-ante relationship quality and OOS persistence

Stage VI-A is a frozen prospective diagnostic stage. Stages II through V-B
showed that formation relationships often fail OOS, that realized relationship
drift is associated with weaker strategy behavior, and that continuously
adapting beta under the frozen M1 design did not improve robustness. Stage VI-A
therefore changes the question from adapting a deteriorating relationship to
identifying formation relationships that appear fragile before OOS begins.

It asks: among pairs passing the frozen Stage I formation stationarity screen,
which characteristics known by the end of formation are associated with
persistence during the following trading window? Stage VI-A does not create a
strategy, pair filter, threshold, or new selection rule.

### Sample and outcome

Use only frozen Stage I-selected pair-windows. The primary sample is the 331
complete annual OOS pair-windows from 2018 through 2025. The 38 pair-windows in
2026 YTD remain a separate incomplete descriptive sample and may not define
quartiles, transformations, model specification, or FDR conclusions.

The primary binary outcome is the exact frozen Stage II result:

```text
survive_OOS = 1 if stationary_oos_baseline = True
              0 otherwise
```

Stage II defines `stationary_oos_baseline` as an OOS ADF p-value below 0.05 on
the spread constructed with frozen formation coefficients. OOS ADF p-value and
OOS AR phi may be secondary continuous outcomes. Every outcome is ex post and
must never enter predictor construction.

### Frozen formation-only predictors

The initial predictor set contains exactly the following 13 interpretable
variables. Preserve continuous quantities without optimized cutoffs or
automatic transformations.

1. `engle_granger_pvalue_IS`;
2. `engle_granger_stat_IS`;
3. `residual_adf_pvalue_IS`;
4. `residual_adf_stat_IS`;
5. `phi_IS` from `S_t = c + phi_IS S_(t-1) + error_t`;
6. `half_life_IS`, subject to the existing valid-half-life convention;
7. `abs_beta_IS = abs(beta_IS)`;
8. `beta_IS_standard_error`;
9. `beta_relative_se = beta_IS_standard_error / max(abs(beta_IS), 1e-12)`;
10. `return_correlation_IS`;
11. `mutual_top_k`, true only when `y_selected_x` and `x_selected_y` are both
    true in the Stage I directed Top-K construction;
12. `formation_residual_std = sqrt(OLS residual_variance_IS)`, where the frozen
    Stage I residual variance is `SSE / (n_price_overlap - 2)`; and
13. `formation_ols_r_squared = 1 - SSE / SST_Y`, from the formation OLS with an
    intercept.

The numerical guard `1e-12` prevents division by zero in relative beta
uncertainty and is not a fitted threshold. Invalid half-lives remain missing
with their validity flag; they are not capped or filled. Undefined R-squared,
standard-error, rank, or denominator cases must be flagged rather than silently
imputed.

Do not add squared terms, blanket logarithms, interactions, polynomial
expansions, technical indicators, momentum, regimes, fundamentals, or learned
features. `abs_beta_drift`, other Stage III OOS drift variables, and all Stage
IV/V-B outcomes are explicitly prohibited as predictors.

### Predictor provenance and information-boundary audit

Implementation must produce the following auditable mapping before analysis:

| Predictor | Frozen source or reconstruction input | Permitted source dates | Formation-only proof |
|---|---|---|---|
| Engle-Granger p-value/statistic | Stage I stationarity artifact | Pair's 36-month formation window | Stage I tests use overlapping formation log prices only. |
| Residual ADF p-value/statistic | Stage I stationarity artifact | Formation window | Residual and ADF are constructed before the OOS window. |
| `phi_IS`, valid `half_life_IS` | Existing Stage III formation diagnostics or identical reconstruction | Formation window | Stage III reconstructs the spread with `alpha_IS`/`beta_IS` using formation prices only. |
| `abs_beta_IS` | Stage I coefficient | Formation window | Frozen formation OLS estimate. |
| Beta standard error and relative SE | Reconstruct from the formation OLS design, residual variance, and coefficient covariance | Formation window | Uses `R_IS (D'D)^(-1)` from overlapping formation prices only. |
| Return correlation | Stage I pair-selection artifact | Formation window | Pairwise observed formation returns only; no fill. |
| Mutual Top-K | Stage I `y_selected_x` and `x_selected_y` flags | Formation window | Both directed rankings are completed before OOS begins. |
| Residual standard deviation | Stage I OLS residual variance | Formation window | `sqrt(SSE/(n-2))` from formation residuals. |
| OLS R-squared | Reconstruct from formation Y and Stage I OLS residuals | Formation window | Uses formation response variation and SSE only. |

The implementation must retain predictor source artifact, formation start/end,
reconstruction status, and a formation-only audit flag for every predictor.
Forbidden sources include all trading-window observations and all Stage II OOS,
Stage III OOS drift, Stage IV performance, Stage V-A, and Stage V-B results.

### Survivor comparison and univariate diagnostics

For every predictor, compare survivors and non-survivors using count, mean,
standard deviation, P25, median, and P75. Treat differences as descriptive and
non-causal.

For continuous predictors, report point-biserial correlation and a univariate
logistic regression after standardizing the predictor on the pooled complete-
year sample. For the binary `mutual_top_k` indicator, retain its 0/1 scale and
fit the analogous univariate logistic model without continuous
standardization. Report coefficient, odds ratio, heteroskedasticity-robust
`HC1` standard error, two-sided 95% confidence interval, raw p-value, and valid
sample size. Preserve numerical failures and separation diagnostics. P-values
must not mechanically rank economic importance.

Optionally report orientation-adjusted univariate ROC AUC as a discrimination
diagnostic, with direction established from the fitted univariate coefficient.
Do not optimize or report a classification cutoff.

### Quartile ordering and annual consistency

Assign deterministic pooled 2018-2025 quartiles separately for each continuous
predictor by sorting `(predictor_value, trading_window, ticker_y, ticker_x)` and
placing valid observations into four near-equal rank groups. Exact ties are
therefore resolved by the unique pair-window identifier. Quartile boundaries
are descriptive and may not become trading thresholds. Report Q1-Q4 survival
rates and assess approximate ordering. `mutual_top_k` is reported directly by
its two categories rather than forced into quartiles.

For every complete OOS year from 2018 through 2025, prioritize survivor minus
non-survivor median differences, association direction, and broad ordered-group
survival rates where cell sizes permit. Small annual survivor counts prohibit
strong interpretation of unstable annual logistic coefficients. The objective
is directional consistency, not annual threshold selection.

### Multiple testing and secondary multivariate diagnostic

Preserve raw univariate p-values and apply Benjamini-Hochberg FDR once across
the 13 prespecified primary univariate survival tests. Report adjusted p-values
and rejection indicators at `q = 0.05` as robustness diagnostics. FDR does not
change historical Stage I selection and cannot replace economic interpretation.

The primary multivariate diagnostic is one pre-frozen logistic regression:

```text
logit(P(survive_OOS = 1)) = alpha
  + gamma_1 * z(engle_granger_stat_IS)
  + gamma_2 * z(phi_IS)
  + gamma_3 * z(beta_relative_se)
  + gamma_4 * z(return_correlation_IS)
  + gamma_5 * mutual_top_k
  + gamma_6 * z(formation_residual_std)
  + gamma_7 * z(formation_ols_r_squared)
```

The gamma coefficients are unrestricted in sign. Standardize the six
continuous predictors using means and sample standard deviations calculated
from their valid observations in the pooled complete-year 2018-2025 analysis
sample. Keep `mutual_top_k` binary on its 0/1 scale and do not standardize it.

This formula deliberately uses the Engle-Granger statistic without its
p-value, `phi_IS` without mechanically derived half-life, and relative beta
standard error without raw beta standard error. It also represents pair
co-movement, reciprocal Top-K selection, absolute residual scale, and relative
OLS fit as distinct formation-quality dimensions.

The following frozen predictors remain fully included in survivor/non-survivor,
univariate, quartile or categorical, FDR, and yearly analyses but are excluded
only from the primary multivariate formula:

- `engle_granger_pvalue_IS`;
- `residual_adf_pvalue_IS`;
- `residual_adf_stat_IS`;
- `half_life_IS`;
- `abs_beta_IS`; and
- `beta_IS_standard_error`.

Exclusion from this joint model does not remove a predictor from Stage VI-A.

Before fitting, perform a predictor-only collinearity audit using no survival or
other OOS outcome. Report Pearson and Spearman cross-correlations among the
seven design variables and inspect the standardized design matrix including
the intercept. The formula remains fixed when correlations are merely moderate.
Stop before fitting and report the problem without automatically removing a
variable if any of the following occurs:

- the intercept-plus-predictor matrix has rank below eight;
- its numerical condition number exceeds `1e12`; or
- any absolute pairwise Pearson correlation among the seven predictors exceeds
  `0.95`.

These are numerical identification guards, not empirically optimized cutoffs.
Do not use VIF, stepwise selection, p-values, survival outcomes, ROC AUC,
accuracy, model fit, or trading results to revise the formula. No LASSO, tree
model, boosting, neural network, or tuning is permitted. Report standardized
coefficients and odds ratios; the model is a secondary explanatory diagnostic,
not a causal model, production classifier, feature-selection procedure, or
trading filter. Primary Stage VI-A evidence remains the survivor distributions,
univariate associations, quartile ordering, annual directional consistency,
and BH/FDR robustness.

### Separation from earlier and later stages

Stage II supplies the outcome definition only. Stage V-A related realized OOS
instability to realized OOS strategy deterioration; none of its OOS drift
variables may become a Stage VI-A predictor. Stage V-B tested continuous
relationship adaptation and supplies neither predictors nor outcomes here.

Even if a formation predictor appears strong, Stage VI-A cannot create rules
such as stricter p-value or half-life cutoffs. Any later filter would require a
separately frozen controlled experiment. The valid possibility that simple
formation information has little ability to distinguish future survivors must
remain open.

## Methodology Stage VI-B: online relationship breakdown detection

Stage VI-B is frozen as a detection study, not a trading intervention. Stage II
found limited OOS stationarity survival, Stage V-A identified realized beta
drift as the strongest residual descriptive correlate of weaker rolling-Z
performance, Stage V-B found that continuous dynamic-beta adaptation did not
improve robustness and increased turnover, and Stage VI-A found mixed and
unstable formation-only persistence information. Stage VI-B therefore changes
the question from predicting failure at formation to detecting deterioration
causally after OOS observation begins.

The primary question is whether simple, interpretable diagnostics available in
real time distinguish relatively healthy from fragile periods early enough to
make a later deactivation experiment plausible without excessive false alarms.
Stage VI-B itself defines no deactivation, trading filter, classifier, or
breakdown threshold. A finding that no useful early-warning signal exists is a
valid result.

### Sample and frozen monitored relationship

Monitor every Stage I-selected pair-window; Stage II survival does not decide
which relationships enter observation. Complete OOS years 2018-2025 form the
primary sample. Compute 2026 YTD paths where data permit, but report them
separately and exclude them from primary pooled distributions, thresholds, and
conclusions.

The monitored relationship remains the frozen Stage I residual spread:

```text
S_t = Y_t - alpha_IS - beta_IS * X_t
```

Neither `beta_OOS`, a Kalman beta, nor any rolling or dynamically refitted beta
may replace this spread. Rolling coefficient estimates are monitoring
diagnostics only. This preserves the distinction between Stage V-B adaptation
and Stage VI-B detection.

### Causal information boundary and timing

At OOS date `t`, diagnostic construction may use formation information and OOS
observations dated no later than `t-1`. It may not use the current observation
or any later observation. The baseline diagnostic lookback is exactly `W = 60`
common pair observations, matching the Stage IV normalization horizon and
approximately three trading months without introducing a newly optimized
baseline horizon.

For every channel, the diagnostic associated with date `t` uses the strictly
lagged common observations `t-60` through `t-1`. Therefore the first valid
diagnostic date requires 60 prior common observations. Dates are indexed by
the realized common observed-price sequence for the pair; no filling or
synthetic observations are introduced. Later robustness may consider
`W in {40, 60, 120}`, but no alternative window is part of the primary design
and none is tested at this documentation stage.

Full-window OOS ADF results, final Stage II survival, Stage III full-window
drift, future Stage IV performance, future observations, Kalman smoothing, and
any ex-post classification are forbidden inputs to a diagnostic path.

### Frozen channel A: level displacement

Use formation spread moments `mu_IS` and `sigma_IS`. On the lagged 60-observation
window, define:

```text
mu_roll_t = mean(S_(t-60), ..., S_(t-1))
D_mu_t = abs(mu_roll_t - mu_IS) / sigma_IS
```

`D_mu_t` measures displacement of the original spread's local equilibrium
relative to its formation scale. It is not the Stage IV rolling Z-score: Stage
IV normalizes a trading signal, whereas Stage VI-B monitors deterioration of
the frozen relationship.

### Frozen channel B: persistence deterioration

On the same lagged spread window, estimate the intercept-inclusive AR(1):

```text
S_tau = c_t + phi_roll_t * S_(tau-1) + error_tau
D_phi_t = phi_roll_t - phi_IS
abs_phi_change_t = abs(phi_roll_t - phi_IS)
```

Preserve `phi_roll_t`, `D_phi_t`, `abs_phi_change_t`, and an indicator for
`abs(phi_roll_t) >= 1`. `D_phi_t` is the primary signed persistence diagnostic.
Half-life is not a primary detector because it is unstable near a unit root;
it may later be retained only as a supplementary diagnostic where valid.

### Frozen channel C: relationship-coefficient deviation

On the same lagged 60-observation window, estimate the diagnostic-only OLS:

```text
Y_tau = alpha_roll_t + beta_roll_t * X_tau + error_tau
beta_deviation_t = abs(beta_roll_t - beta_IS)
beta_deviation_se_t = abs(beta_roll_t - beta_IS) / SE(beta_IS)
```

The Stage VI-A formation reconstruction supplies `SE(beta_IS)` without OOS
information. `beta_deviation_se_t` is the primary relationship-deviation
measure because it scales coefficient change by formation estimation
uncertainty; preserve the unscaled deviation as a supplementary measure.
`beta_roll_t` must never redefine the monitored spread, hedge weights, signals,
or returns.

### Continuous-path evaluation without thresholds

Preserve the full causal time path of every diagnostic for every pair-window.
Initial analysis studies continuous values only and does not define statements
such as `D_mu > x`, `phi > y`, or beta deviation above a cutoff as a breakdown
event. Do not use ROC-optimal cutoffs, Youden criteria, grid searches, PnL,
Sharpe, drawdown, transaction costs, or final survival to optimize a threshold.

Pair-window summaries should retain the median, P75, P90, maximum, the fraction
of valid dates above the pooled complete-year diagnostic median, and a simple
fixed trend measure once its exact deterministic convention is frozen before
implementation. These summaries do not themselves constitute a detection
rule.

After paths are fully constructed, frozen ex-post outcomes may be joined for
evaluation only: Stage II survival, final OOS ADF p-value and phi, Stage III
realized beta drift, and Stage IV baseline performance. They may be used for
survivor/non-survivor medians and quantiles or descriptive Pearson/Spearman
associations, but never to construct or revise a path.

### Early-warning and temporal analysis

Split each complete OOS pair-window ex post by the ordered common-observation
sequence into first and second halves and, where feasible, four chronological
observation-count quarters. Compare period summaries and survivor versus
non-survivor differences without revising any historical diagnostic value.

For trajectory visualization only, map complete OOS paths onto deterministic
relative-progress bins from 0% to 100% and report median paths for eventual
survivors and non-survivors. Binning or interpolation occurs only after the
causal paths exist and cannot feed back into calculation. Report primary
directions and median differences separately for every year from 2018 through
2025; small survivor counts prohibit overinterpretation of unstable annual
inference.

The descriptive questions are whether beta deviation, persistence change, or
level displacement separates eventual survivors from non-survivors; whether
separation appears early; whether changes are gradual or abrupt; and whether
directions are consistent across years. Initial analysis permits simple
distribution summaries, descriptive correlations with continuous OOS
persistence outcomes, and pre-specified simple effect sizes. It prohibits ML,
hidden Markov models, change-point algorithms, survival models, optimized
classifiers, threshold searches, and sequential-test tuning.

### Separation from Stages IV, V-B, VI-A, and future VI-C

Stage IV continues to use rolling location/scale normalization for its baseline
trading mechanism and is not modified. Stage V-B asked whether the relationship
should adapt continuously; Stage VI-B instead treats rolling relationship
estimates as warnings about whether the original relationship remains
trustworthy. The Kalman strategy is not reused as a detector. Stage VI-A's
formation-only evidence neither selects monitored pairs nor sets online
thresholds.

Only if VI-B later reveals strong, early, and year-consistent information may a
separate Stage VI-C protocol freeze and test a simple deactivation rule. Such a
rule must be specified without OOS performance optimization. No Stage VI-C rule
is authorized here.

### Frozen numerical validity and temporal-summary conventions

Use the fixed numerical guard `EPS = 1e-12`. This is an invalidity threshold,
not a replacement denominator. If `sigma_IS` is non-finite or
`sigma_IS <= EPS`, `D_mu_t` is invalid for the entire pair-window and the
implementation must preserve `invalid_sigma_IS = True`. If `SE(beta_IS)` is
non-finite or `SE(beta_IS) <= EPS`, `beta_deviation_se_t` is invalid for the
entire pair-window and the implementation must preserve
`invalid_beta_se = True`. Do not replace either denominator with `EPS`, and do
not winsorize, impute, or otherwise repair it.

Every diagnostic dated `t` requires exactly the 60 prior common observations
`t-60` through `t-1`, with every required input finite. Never shorten the
window, fill missing inputs, carry a previous diagnostic forward, or include
observation `t`.

For the diagnostic rolling OLS

```text
Y_tau = alpha_roll_t + beta_roll_t * X_tau + error_tau
```

require exactly 60 finite paired `Y` and `X` observations, a full-rank
intercept-inclusive design, `variance(X) > EPS`, and finite fitted
coefficients. If any condition fails, the rolling beta diagnostics dated `t`
are invalid and an explicit rolling-OLS invalid/failure flag and reason must be
preserved. Do not substitute another regression.

For the rolling AR(1), the same 60 finite frozen-spread observations produce
exactly 59 lagged transitions in

```text
S_tau = c_t + phi_roll_t * S_(tau-1) + error_tau.
```

Require a full-rank intercept-inclusive AR design,
`variance(lagged S) > EPS`, and a finite phi estimate. If any condition fails,
the rolling persistence diagnostics dated `t` are invalid and an explicit
rolling-AR invalid/failure flag and reason must be preserved. Do not substitute
another AR specification.

For each diagnostic separately, order its `n` valid observations
chronologically. If `n > 1`, assign rank `k = 1,...,n` and normalized position

```text
u_k = (k - 1) / (n - 1).
```

Estimate the pair-window descriptive trend with an intercept:

```text
D_k = a + b * u_k + error_k.
```

Persist `b` as the diagnostic trend slope; it approximates fitted change from
the beginning to the end of the valid diagnostic period. If fewer than two
valid observations exist, the slope is invalid. It is a summary only, not a
detector or threshold variable.

Use exactly ten normalized OOS-progress bins for aggregation and visualization.
For `n > 1`, assign each valid diagnostic observation using:

```text
progress_bin = min(10, floor(10 * u_k) + 1).
```

Thus bin 1 covers `[0.0, 0.1)`, bins 2 through 9 use the analogous left-closed,
right-open intervals, and bin 10 covers `[0.9, 1.0]`. An observation exactly
on an interior 10% boundary enters the higher bin; the first observation is in
bin 1 and the final observation is in bin 10. If `n = 1`, assign the sole valid
observation to bin 1 because no within-window progress can be estimated. Do not
interpolate values. Bins are ex-post summaries of already causal paths and may
not enter diagnostic construction.

For halves and quarters, use chronological rank among each diagnostic's valid
observations rather than calendar months:

```text
half_k = floor(2 * (k - 1) / n) + 1
quarter_k = floor(4 * (k - 1) / n) + 1
```

Cap `half_k` at 2 and `quarter_k` at 4 only for numerical protection. This
allocates observations as evenly as possible and is an ex-post temporal
summary; no future diagnostic value affects its original calculation.

Persist rolling half-life as a supplementary diagnostic only. For a valid
`phi_roll_t`, define

```text
half_life_roll_t = -ln(2) / ln(phi_roll_t)
```

only when `0 < phi_roll_t < 1`. Otherwise store it as missing and preserve
`invalid_half_life = True`. Rolling half-life is not a fourth channel and may
not define a threshold or detector state.

These rules fully resolve the known Stage VI-B pre-implementation numerical
and temporal ambiguities. `beta_roll_t`, `phi_roll_t`, and every other rolling
diagnostic remain monitoring variables only. They may not modify `alpha_IS`,
`beta_IS`, the frozen spread, Stage IV rolling Z, weights, signals, positions,
or PnL.

## Methodology Stage VI-C: persistence-based causal deactivation

Stage VI-C is frozen as one controlled mechanism experiment motivated by Stage
VI-B: only rolling persistence deterioration showed strong, early, and
year-consistent monitoring information. Level displacement and scaled beta
deviation remain excluded. The primary question is whether a simple,
formation-calibrated persistence warning improves the robustness of the frozen
Stage IV rolling-Z strategy by ending exposure after evidence that mean
reversion has deteriorated.

### Controlled baseline and detection variable

`M0` is exactly the frozen Stage IV strategy. Stage I pair selection,
`alpha_IS`, `beta_IS`, rolling-Z lookback `L=60`, entry at `abs(Z)>=2`, exit at
`abs(Z)<0.5`, next-common-observation execution, fixed-beta unit-gross weights,
turnover accounting, and 5/10/20-bps cost scenarios remain unchanged.

`M2` differs from `M0` only through the deactivation rule below. Its sole
detection variable is the exact Stage VI-B causal diagnostic:

```text
D_phi_t = phi_roll_t - phi_IS,
```

where the diagnostic dated `t` uses exactly common observations `t-60` through
`t-1` and excludes observation `t`. Neither `D_mu`, beta deviation, Stage II
survival, Stage III drift, Stage IV performance, nor any Stage V result may
enter the decision.

### Formation-only pair-specific threshold

For each pair-window, reconstruct the frozen Stage I spread throughout its
36-month formation period. On every eligible formation pseudo-diagnostic date
`f`, apply the same Stage VI-B validity rules and estimate `phi_roll_form_f`
from exactly the 60 prior common formation observations `f-60` through `f-1`.
Using the pair-window's frozen full-formation `phi_IS`, define:

```text
D_phi_form_f = phi_roll_form_f - phi_IS.
```

The pair-specific threshold is the empirical 95th percentile of all valid
`D_phi_form_f` values:

```text
T_phi = Q_0.95({D_phi_form_f}).
```

Use the deterministic linear (Hyndman-Fan Type 7) empirical-quantile
convention. After sorting `n` valid values ascending, set
`h=(n-1)*0.95`, `j=floor(h)`, and `g=h-j`, with zero-based order statistics;
then `T_phi=(1-g)*x[j]+g*x[j+1]`. If `j=n-1`, use `x[j]`. No OOS observation,
label, or outcome enters threshold construction, and the percentile is not
optimized.

Require at least 120 valid formation pseudo-diagnostics. With fewer than 120,
the Stage VI-C detector is unavailable for that pair-window. Retain the case in
the M0 analysis but exclude it from the primary matched M0-versus-M2
comparison. Do not use a pooled substitute, shorten the 60-observation window,
or repair invalid formation diagnostics.

### Warning, confirmation, and execution

For each valid OOS diagnostic date:

```text
warning_t = (D_phi_t > T_phi).
```

The comparison is strictly greater-than; equality is not a warning. Invalid
diagnostic dates have no warning value and are omitted from the ordered valid-
diagnostic sequence rather than treated as true.

Breakdown is confirmed on valid diagnostic date `t` only when the current and
two immediately preceding valid diagnostic observations all have
`warning=True`. Thus confirmation requires exactly three consecutive warnings
in the valid common-observation diagnostic sequence. The streak length is not
optimized.

The diagnostic dated `t` contains information only through `t-1`. Confirmation
at `t` schedules permanent deactivation for the next common pair observation
after `t`; no same-observation execution is permitted. Preserve the first
warning date, confirmation date, scheduled deactivation date, and actual
execution date.

At the deactivation execution observation, deactivation takes priority over an
ordinary entry or exit instruction. If M2 is flat, it remains flat and all
future entries are prohibited. If a position is open, transition its complete
executed leg weights to zero, recognize the resulting turnover at that
observation, and charge the frozen transaction-cost scenarios. Do not wait for
the ordinary Z-score exit. After execution the pair remains inactive through
the OOS-window boundary: no cooldown, reactivation, or second opportunity is
allowed.

Before the deactivation execution observation, M2 signals, positions, weights,
returns, turnover, and costs must reconcile exactly to M0. This equality is a
required implementation test. Rolling beta and every other Stage VI-B channel
remain irrelevant to M2 weights and spread construction.

### Matched evaluation and mechanism diagnostics

The primary matched comparison uses detector-available complete-year
pair-windows from 2018 through 2025 and reports `M2-M0` for gross cumulative
return, net cumulative return at 5/10/20 bps, gross Sharpe, 10-bps net Sharpe,
turnover, consistently defined maximum drawdown, and completed trades. Apply
the identical frozen rule to 2026 YTD but report it separately.

Before interpreting PnL, report formation-threshold availability, any-warning
and deactivation rates, first-warning and confirmation timing, normalized OOS
progress at execution, quarter of execution, whether the forced action occurs
flat or in-position, prevented later M0 entries, exposure removed, forced-exit
turnover added, and subsequent turnover avoided. Only after detector paths and
decisions are complete may Stage II survival be joined to compare ex-post
deactivation rates.

Report complete-year results both pooled and separately for 2018-2025,
including annual median M2-minus-M0 gross return, 10-bps net return, gross
Sharpe, turnover, and the fraction improved. Do not infer success from pooled
results alone.

The primary specification is exactly `W=60`, pair-specific formation Type-7
95th percentile, three consecutive valid warnings, next-observation execution,
and permanent within-window deactivation. Do not test 90%, 97.5%, 99%, other
streak lengths, other lookbacks, reactivation, channel combinations, ML, or any
performance-optimized alternative. Stage VI-C is not implemented or executed
at this documentation stage.

### Frozen Stage VI-C reporting and counterfactual-accounting conventions

If the three-warning condition is first confirmed on the final common OOS
observation and no next common observation exists within the same window,
record `breakdown_confirmed=True`, the final common date as
`confirmation_date`, `deactivation_executable=False`, and a missing
`deactivation_date`. Do not execute on the confirmation date and do not carry
execution into the next OOS window. The case counts as a confirmed breakdown
but not an executed deactivation; absent an earlier executed deactivation, its
M2 economic path remains identical to M0 through the boundary. Report these
confirmed-but-unexecutable cases separately.

For an executed deactivation on common observation `d`, define exposure removed
counterfactually from frozen M0:

```text
exposure_removed = sum_(t=d through OOS end) abs(position_M0_t)
post_deactivation_observation_count = count_(t=d through OOS end) common observations
exposure_removed_fraction = exposure_removed / post_deactivation_observation_count
```

The frozen Stage IV state satisfies `abs(position_M0_t) in {0,1}`. Thus
`exposure_removed` counts active M0 pair-observations avoided by M2 from the
execution observation onward. Use M0, not realized M2 exposure. The fraction is
defined only for a positive denominator. Without executed deactivation, store
both exposure measures as zero.

Define `prevented_m0_entries_after_deactivation` as the count of frozen-M0
entry executions strictly after `d` that are absent because M2 remains
inactive. Exclude `d`. If M0 would initiate an entry on `d` but deactivation
priority suppresses it in M2, preserve the separate Boolean
`entry_suppressed_at_deactivation=True`; otherwise store false. Never combine
this flag with the subsequent-entry count.

At `d`, if M2 is open immediately before execution, calculate
`forced_close_turnover` as the frozen Stage IV absolute normalized-leg-weight
change required to move the complete M2 position to zero. Charge the usual
transaction costs. If M2 is already flat, forced-close turnover is zero. This
quantity is added turnover and must not be labelled avoided turnover.

Define future baseline turnover mechanically avoided by permanent inactivity:

```text
subsequent_m0_turnover_avoided = sum_(t strictly after d) turnover_M0_t.
```

Exclude turnover on `d`; M2 turnover is zero strictly after `d`. Preserve
forced-close turnover and subsequent M0 turnover avoided separately and do not
net them in primary diagnostics. If a secondary net effect is shown, define it
only as `net_turnover_change = total_turnover_M2 - total_turnover_M0` using
complete pair-window accounting.

For every pair-window without executed deactivation—including a final-date
confirmation with no executable next observation—store zero forced-close
turnover, zero subsequent M0 turnover avoided, zero subsequent prevented M0
entries, false entry suppression at deactivation, zero exposure removed, and
zero exposure-removed fraction.

At every executable deactivation observation, deactivation has priority over
ordinary Stage IV entry and exit logic. An open pair is forced flat, a flat pair
remains flat, and the pair is permanently inactive afterward. The decision
cannot use information from the execution observation: confirmation dated `t`
uses data only through `t-1`, and execution occurs at the next common
observation. These rules resolve all remaining Stage VI-C reporting ambiguity.

## Methodology Stage VII: robustness and sensitivity analysis

Stage VII is frozen as one-factor-at-a-time sensitivity analysis, not model
selection or parameter optimization. The authoritative baseline remains Top
`K=5`, raw Engle-Granger `p<0.05`, 36-month formation, 12-month OOS, the
formation-fixed OLS spread, rolling normalization `L=60`, entry at
`abs(Z)>=2`, exit at `abs(Z)<0.5`, next-common-observation execution,
5/10/20-bps costs, and 95% coverage. No robustness result may replace it.

The conclusion-level targets are: **R1**, OOS stationarity persistence is weak;
**R2**, rolling normalization absorbs substantial local instability; **R3**,
baseline trading retains some economic usefulness despite weak persistence;
**R4**, relationship/beta drift is descriptively associated with worse OOS
performance; **R5**, dynamic-beta adaptation does not improve the baseline
economically; and **R6**, persistence deterioration has online early-warning
information while permanent deactivation does not improve economically. For
each applicable family, classify each target as preserved, weakened, reversed,
or not comparable using rules frozen before results are viewed.

### Prespecified robustness families

- **A — Top-K screening:** evaluate `K in {3,5,10}`, retaining 5 as baseline.
  Rebuild directed rankings, the undirected candidate union, and required
  downstream samples; report sample-size changes and never select K.
- **B — cointegration selection:** compare baseline raw `p<0.05` with
  within-formation-window BH FDR at `q=0.05`, applied across Stage I candidate
  raw Engle-Granger p-values. Separately evaluate raw
  `alpha_EG in {0.01,0.05,0.10}`. Preserve all raw p-values and report selected
  counts, OOS survival, and relevant Stage IV outcomes.
- **C — rolling normalization:** evaluate `L in {20,40,60,120}`, retaining 60
  as baseline and holding all other Stage IV rules fixed. Report valid-Z
  coverage, extreme-Z frequency, trades, gross return, 10-bps net return,
  gross Sharpe, and turnover.
- **D — entry/exit surface:** evaluate every cell of
  `z_entry in {1.5,2.0,2.5}` by `z_exit in {0.0,0.5}`. The baseline cell is
  2.0/0.5. Present the full surface without identifying an optimal cell.
- **E — transaction costs:** use only the frozen 5, 10, and 20 bps scenarios,
  reusing Stage IV artifacts where possible and adding no new levels.
- **F — data coverage:** evaluate `{0.90,0.95,0.98}`, retaining 0.95 as
  baseline. Rebuild eligibility against the independent calendar and required
  downstream samples without changing listing rules, the economic universe,
  observed-only prices, or the no-fill policy.

Change exactly one family relative to baseline. The only joint variation is
the explicitly frozen 3-by-2 entry/exit surface. Cross-products such as
`K × alpha × L × entry × exit × coverage` are prohibited. Complete 2018-2025
windows determine primary conclusions; report 2026 YTD separately.

For each specification eventually report its identity, sample size, Stage II
survival and rolling-Z absorption where applicable, Stage IV gross return,
10-bps net return, gross Sharpe, turnover, and applicable R1-R6 statuses. Treat
smooth behavior and broad plateaus as robustness and isolated peaks or sign
reversals as sensitivity; neither permits baseline replacement. Do not attach
conventional significance claims to every cell. BH in Family B addresses the
formation-screen multiple-testing problem only.

Future artifacts must be isolated under
`data/processed/core/robustness/`, `outputs/tables/core/robustness/`, and
`outputs/figures/core/robustness/`, with separate diagnostics and a module such
as `src/core/robustness.py`. Never overwrite Stage I-VI-C artifacts.

### Frozen Stage VII implementation conventions

For Family D, `z_exit=0.0` means a directional zero-crossing exit rather than
the impossible condition `abs(Z)<0`. Exit a long-spread state when `Z_t>=0`
and a short-spread state when `Z_t<=0`. For positive exit thresholds retain
the ordinary symmetric rule `abs(Z_t)<z_exit`, so 0.5 is unchanged. Preserve
next-common-observation execution and the prohibition on direct reversal.

Use perturbation-point-specific minimum downstream recomputation:

| Family | Recompute | Applicable targets |
|---|---|---|
| A — Top K | Stage I construction/selection, II, III, IV, V-A | R1, R2, R3, R4 |
| B — cointegration selection | Reuse candidate statistics; change selection, then recompute II, III, IV, V-A | R1, R2, R3, R4 |
| C — rolling lookback | Stage IV normalization, signals, paths, and accounting only | R2, R3 |
| D — entry/exit surface | Stage IV signal/state/trading paths and accounting only; retain L=60 normalization | R3 |
| E — costs | Reuse gross paths, signals, states, weights, and turnover; recalculate cost-dependent outcomes only | R3 |
| F — coverage | Eligibility, then I, II, III, IV, V-A | R1, R2, R3, R4 |

Family B must reuse existing valid Stage I candidate correlations, OLS, and
cointegration statistics rather than recomputing them. Families A and F stop
after V-A. No family reruns Stage V-B, VI-A, VI-B, or VI-C. R5 and R6 are
therefore recorded exactly as “not re-estimated under Stage VII perturbations;
retained as frozen secondary experimental findings.” They cannot be labelled
preserved or reversed from analyses that were not run.

Do not recalibrate `lambda_star`, dynamic-beta state-noise parameters, Stage
VI-C thresholds, warning streaks, detector rules, or any adaptive quantity.
Stage VII stops at the family-specific depth above.

The observational unit is the valid pair-window with equal weight. Primary
pooled summaries report the median and valid pair-window count; the mean is
supplementary. Temporal summaries report year-by-year medians and valid counts.
Do not reweight by pair, stock, trades, year, liquidity, or OOS observations.
When K or coverage changes composition, report the new sample directly rather
than neutralizing it. Keep 2026 YTD separate.

For Family B, run standard BH at `q=0.05` independently within each formation
window over exactly the candidate pairs with a valid Engle-Granger test and a
finite raw p-value. Failed or non-finite tests remain in audit records, are
excluded from the ranking denominator, receive no artificial p-value, are
never selected, and are counted separately. Preserve all original raw p-values
and never pool BH across windows.

For each applicable R1-R4 target, inspect the complete prespecified alternative
set and use these qualitative categories without arbitrary percentage cutoffs:

- **Preserved:** the substantive direction is broadly consistent across the
  alternatives without a systematic materially opposite pattern.
- **Weakened:** the original direction remains visible overall but moves
  materially toward neutrality or is supported by only part of the set.
- **Reversed:** alternatives show a systematic substantive conclusion opposite
  to baseline.
- **Not comparable:** the target was not recomputed/applicable or the changed
  structure prevents a valid direct comparison.

Classification cannot select a specification. Production must expose the full
mechanical evidence, and qualitative interpretation must trace to the complete
table rather than one cell. For Families C and D, report every prespecified
cell, sample size, relevant metric, and direction relative to baseline without
ranking or naming a winner. An isolated strong cell is sensitivity evidence.

These conventions resolve all identified Stage VII implementation ambiguity.
No Stage VII calculation has been executed or inspected.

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
