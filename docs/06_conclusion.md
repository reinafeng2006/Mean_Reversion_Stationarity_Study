# 6. Conclusion

## 6.1 Research question and direct answer

This study asked how stable within-industry A-share mean-reversion relationships are out of sample, how much instability conventional rolling normalization can absorb, and whether additional adaptive modeling improves robustness. The evidence gives a three-part answer.

First, the formation-selected relationships exhibited substantial OOS statistical instability under the prespecified persistence criterion. Of 331 complete-year selected pair-windows, 61 satisfied the frozen OOS stationarity rule, a survival rate of 18.43%. When formation selection was made more stringent through within-window BH/FDR correction, survival rose to 36.4%. The measured degree of instability therefore depends materially on formation-stage statistical discipline, but a majority of selected relationships still did not satisfy the OOS criterion under either procedure. These rates describe the outcome of the study's screening and testing design; they are not estimates of how many “true” cointegrating relationships failed.

Second, weak full-window persistence did not eliminate useful local spread behavior within this design. Rolling normalization reduced the frequency of absolute Z-scores at or above two from approximately 35.33% under formation-fixed normalization to 14.14%. This reduction persisted across the prespecified rolling lookbacks. The frozen baseline also exhibited positive median pair-window gross and cost-adjusted performance across broad parameter families. Rolling recentering and rescaling therefore absorbed a substantial component of local residual-distribution change even though it did not update the formation hedge relationship or restore cointegration. Within the studied sample, weak strict stationarity persistence was not equivalent to an absence of local mean-reversion behavior or economic usefulness.

Third, greater adaptive flexibility did not automatically improve robustness. Beta drift had the strongest and most consistent descriptive negative association with economic outcomes, but the prespecified dynamic-beta M1 produced lower median gross and net performance than the fixed-beta M0 and generated more turnover. Similarly, the online persistence diagnostic contained temporally consistent early-warning information, but the prespecified permanent-deactivation rule reduced performance relative to M0. Observing instability thus did not imply that faster or stronger adaptation was economically beneficial.

## 6.2 Principal contributions

This study contributes an empirical framework for separating several questions that are often compressed into a single assessment of whether a pair is “stable.”

The first contribution is the explicit separation of formation-stage stationarity from OOS persistence. Formation-period Engle–Granger selection defines a relationship at a particular point in the walk-forward process; it is not treated as a permanent property. Holding the formation relationship fixed during OOS evaluation makes subsequent persistence, drift, and economic behavior separately observable.

The second contribution is the separation of long-run relationship instability from local residual-distribution instability. Rolling normalization adapts the residual mean and volatility while leaving the formation hedge ratio unchanged. Its ability to reduce extreme standardized observations therefore represents local distributional adaptation, not evidence that the original long-run relationship has been restored.

The third contribution is the separation of descriptive mechanism evidence from adaptive-model success. Beta drift was associated with weaker OOS performance across pooled, quartile, annual, and robustness summaries. Nevertheless, directly adapting alpha and beta through the frozen M1 specification did not improve the baseline. Identifying an adverse instability channel is therefore not sufficient evidence for a profitable mechanism-specific response.

The fourth contribution is the distinction between deterioration detection and intervention value. The rolling persistence channel supplied consistent early-warning information, and the subsequent deactivation rule targeted eventual non-survivors more frequently. Yet permanent deactivation removed exposure that often remained economically useful. An informative diagnostic does not, by itself, determine when or how a strategy should change.

Finally, the study evaluates its principal findings through prespecified one-factor-at-a-time robustness families rather than selecting a preferred specification after observing outcomes. The robustness analysis qualifies the magnitude of the persistence result—most importantly through BH/FDR—while showing that the rolling-normalization, baseline-economic, and beta-drift findings are not dependent on one isolated parameter point. This is robustness assessment, not parameter optimization.

## 6.3 Stability as a multidimensional concept

The central conceptual result is that strategy stability is multidimensional.

**Relationship stability** asks whether the formation-period long-run spread relationship persists. On this dimension, the complete-year evidence was weak: stationarity survival was low under the baseline and remained below one-half under the stricter FDR selection.

**Distributional stability** asks whether the residual level and volatility remain locally calibrated. Rolling normalization substantially reduced extreme standardized observations, showing that local mean and scale can be adapted even when the frozen relationship itself is unstable.

**Signal stability** asks whether standardized deviations continue to produce coherent trading behavior. The Stage-IV rule generated activity and positive median pair-window outcomes across broad lookback and entry/exit specifications, rather than at only one parameter cell.

**Economic stability** asks whether outcomes remain positive after execution timing, turnover, and transaction costs. The baseline retained positive median cost-adjusted performance across the prespecified families, but these are pair-window distributions rather than portfolio returns.

**Diagnostic stability** asks whether deterioration can be identified consistently. The persistence-change diagnostic exhibited the clearest temporal and annual consistency, but its information did not translate successfully into the tested permanent-stop policy.

These dimensions can diverge. Relationship stability was weak while local normalization remained effective and median baseline economic behavior remained positive. Beta drift was informative about poorer outcomes while dynamic-beta adaptation deteriorated. Persistence deterioration was detectable while deactivation also deteriorated. The evidence therefore does not support a binary mapping in which stationarity automatically implies usability and non-stationarity automatically implies unusability. Nor does it make stationarity irrelevant: relationship persistence remains an important statistical property whose connection to signals and economic outcomes must be evaluated rather than assumed.

## 6.4 Implications for model design

The findings suggest a disciplined hierarchy for model design. The first step is to determine whether simple, interpretable local normalization already absorbs the instability relevant to signal construction. In this study, trailing recentering and rescaling captured substantial distributional change without introducing a dynamic hedge relationship.

The second step is to identify which component is changing before adding flexibility. Level, volatility, persistence, and beta drift are distinct channels; adapting one channel does not address the others. Their descriptive association with performance can motivate a controlled experiment, but it cannot establish the value of that experiment in advance.

The third step is to validate any adaptive response economically and separately from its statistical fit. M1 produced some favorable mechanism diagnostics without improving economic outcomes. VI-C used an informative persistence channel but translated it into an economically adverse permanent-deactivation rule. Better statistical tracking or more accurate deterioration targeting therefore need not produce better pair-window performance.

Finally, the cost of adaptation must be treated as part of the mechanism. Dynamic rehedging creates turnover, and sequential parameter estimates can transmit estimation noise into positions. Hard deactivation creates opportunity costs by removing later exposure. An adaptive design should therefore be compared with a simple frozen benchmark under the same timing, accounting, and cost conventions. These implications concern research design and model evaluation; they are not recommendations to trade particular securities.

## 6.5 Limitations and scope

The conclusions apply to the empirical design studied and should not be generalized automatically to all pairs-trading strategies, markets, frequencies, or adaptive models. The sample covers one A-share pharmaceutical sub-industry defined from a static taxonomy snapshot, so industry specificity, survivorship, and point-in-time membership remain concerns. Sina `qfq` histories are current-provider adjusted data rather than demonstrated point-in-time adjusted histories.

The 36-month formation and 12-month annual OOS schedule is one temporal design. Pair-windows share securities and can recur across years, limiting independence and straightforward classical inference. Execution is modeled at daily frequency with next-common-observation timing and stylized transaction costs, without a market-impact or detailed liquidity model. Economic results are distributions across unit-gross pair-windows, not an aggregate portfolio backtest with capital allocation, overlap management, or portfolio-level risk controls.

The adaptive evidence is also specification-bounded. Stage V-B tested one controlled dynamic-linear relationship model, and Stage VI-C tested one formation-calibrated permanent-deactivation rule. Their results do not characterize all adaptive or online-control methods. Several stages are intentionally descriptive, and the 2026 YTD window is incomplete and excluded from the primary conclusions.

## 6.6 Future research

Future research can extend the framework in four disciplined directions.

**Cross-sectional generalization.** Repeating the frozen walk-forward design across other A-share industries and, where appropriate, other markets would show whether the observed separation between relationship, distributional, signal, and economic stability is specific to this pharmaceutical sample or more general.

**Point-in-time universe and data construction.** Historical industry membership, delisting and status histories, and point-in-time corporate-action adjustments would allow direct assessment of how static-universe construction and current-provider adjustment conventions affect measured formation selection and OOS persistence.

**Softer adaptation.** The VI-C result argues against equating an informative warning with an automatic permanent shutdown. Future controlled experiments could examine graded exposure, temporary risk scaling, probabilistic regime weights, or confidence-aware intervention. These are possibilities motivated by the opportunity cost observed under permanent deactivation; the present evidence does not establish that any would improve performance.

**Alternative relationship models.** The M1 result does not imply that every dynamic relationship model is inferior. Other carefully prespecified mechanisms could be compared with M0, provided their calibration excludes OOS performance information and their incremental statistical behavior, turnover, and economic outcomes are evaluated under the same leakage-safe conventions. Such work should remain focused rather than becoming an unrestricted model search.

A separate Nonlinear Price-State Estimation extension is already documented outside the core research. It concerns individual-stock log prices rather than pair spreads and proposes a hierarchy of SMA, EMA, trailing local linear, trailing local quadratic, and cubic-robustness models, with trailing local quadratic regression as the primary candidate. The extension has not been implemented or empirically evaluated. No result or conclusion in the present study depends on it, and it should not be treated as the next stage of the core spread analysis.

## 6.7 Final conclusion

Within this sample and walk-forward design, formation-selected within-industry mean-reversion relationships were statistically fragile out of sample, but they were not immediately or uniformly economically unusable. Conventional rolling normalization absorbed substantial local distributional instability, and the frozen baseline retained positive median pair-window performance across broad prespecified robustness ranges. The result is a qualified one: local signal usefulness can persist without full-window stationarity survival, but it does not make relationship stability irrelevant.

More structural adaptation required stronger evidence than the presence of drift alone. The prespecified dynamic-beta model did not improve the fixed-beta baseline, and the prespecified persistence-based permanent-deactivation rule reduced performance despite using an informative online diagnostic. The main empirical challenge is therefore not only to identify instability, but to determine which dimension of instability matters economically and whether a proposed response improves outcomes after estimation, execution, turnover, and opportunity costs. In this setting, identifying deterioration proved more straightforward than designing a beneficial adaptation to it.
