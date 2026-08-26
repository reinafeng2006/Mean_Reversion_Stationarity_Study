# 5. Discussion

The empirical evidence points to several distinct forms of stability in within-industry A-share spread relationships. A pair can fail to satisfy a full-window OOS stationarity criterion while still producing locally structured spread movements; a locally adaptive normalization can remain useful without restoring the formation-period relationship; and an informative deterioration diagnostic need not imply that immediate intervention improves economic outcomes. The findings therefore do not support treating statistical persistence, local statistical adaptation, and economic tradability as interchangeable concepts.

## 5.1 Weak stationarity persistence alongside positive economic performance

The central empirical puzzle is the coexistence of weak OOS stationarity survival and positive median baseline performance. Under the raw formation-stage Engle–Granger screen, only 18.43% of complete-year selected pair-windows satisfied the frozen OOS residual-ADF criterion. Even under stricter BH/FDR formation selection, survival was 36.4%. At the same time, the Stage-IV baseline produced median gross and 10-bps net returns of 4.23% and 3.53%, annual median gross returns were positive in every complete year, and positive median economic outcomes persisted across broad robustness specifications.

These findings are not logically contradictory because the stationarity and trading evaluations ask different questions. The OOS ADF criterion summarizes whether the fixed formation relationship exhibits a particular full-window statistical property. The trading rule instead reacts sequentially to standardized spread movements and does not require the complete OOS path to pass that same hypothesis test at every point. A pair-window can contain local or temporary mean-reverting episodes even when the full path does not provide sufficient evidence to reject a unit root under the prespecified test.

The rolling Z-score also changes the information used by the trading rule. Its center and scale are updated from trailing observations, allowing the signal to respond to local distributional change while the formation hedge ratio remains fixed. This creates room for economic activity under a spread path that is not globally stable in the Stage-II sense. The result does not imply that stationarity is generally unnecessary, nor that the ADF test is defective. It shows that, within this design, full-window statistical persistence and the economic behavior of a locally normalized rule are related but non-equivalent objects.

## 5.2 Rolling normalization as simple local adaptation

Stages III, IV, and VII jointly indicate that a substantial component of apparent spread-distribution instability can be absorbed by simple local recentering and rescaling. With formation-fixed normalization, approximately 35.33% of standardized observations were extreme. Under rolling normalization, the corresponding frequency fell to about 14.14%. Across lookbacks of 20, 40, 60, and 120 observations, the rolling extreme frequency remained in a relatively narrow range of roughly 13.7%–15.9%.

This evidence is consistent with rolling estimates of local location and scale adapting to changes that would otherwise appear as persistent standardized extremes. The mechanism is deliberately limited: rolling normalization updates the local mean and standard deviation, but it does not update the frozen formation coefficient `beta_IS`. It can therefore absorb residual level and volatility changes without repairing a shifting long-run price relationship or re-establishing cointegration.

That distinction matters for interpreting both the statistical and economic evidence. Improved local calibration of a signal is not evidence that the underlying relationship remains structurally unchanged. Conversely, relationship instability need not make every locally standardized deviation unusable. The robustness of positive median performance across the rolling-lookback family and all prespecified entry/exit cells further indicates that the Stage-IV result did not depend on one isolated normalization window or threshold combination. These checks define a broad region of similar behavior; they do not identify an optimal lookback or trading threshold.

## 5.3 Relationship drift is descriptively important but difficult to exploit

The instability decomposition and Stage V-A attribution results consistently identify hedge-relationship drift as economically relevant. Absolute beta drift had the strongest descriptive negative association with the primary performance outcomes, including a Spearman correlation of approximately -0.344 with gross return. The upper-versus-lower beta-drift quartile contrasts were materially negative, the annual directions were consistently negative for the relevant comparisons, and the association persisted under applicable Stage-VII specifications. Within the frozen evidence framework, this supports the classification of relationship drift as the dominant residual instability channel.

The controlled Stage V-B experiment provides an important counter-result. The prespecified dynamic-beta model reduced some spread-dispersion and persistence diagnostics, yet median gross return fell from 4.23% under M0 to 3.02% under M1; median 10-bps net return fell from 3.53% to 2.17%, and turnover increased. The mechanism evidence was mixed rather than uniformly favorable.

There is no contradiction between these findings. A variable can be negatively associated with performance without a direct adaptive response to that variable improving the strategy. Tracking a changing coefficient may reduce residual dispersion while also attenuating economically useful deviations. Rehedging introduces additional turnover and costs. Some coefficient movement may be transitory, and sequential estimates may transmit sampling noise into portfolio weights. These are plausible interpretations rather than identified mechanisms. The empirical conclusion is limited to the prespecified M1 state-space experiment; it does not establish that dynamic-beta models as a class are inferior.

## 5.4 Limited power of formation-time selection

Stage VI-A examined whether formation-period relationship quality could distinguish later stationarity survivors before the OOS window began. Across 13 strictly formation-only predictors, no univariate association survived BH/FDR at 5%. The frozen seven-variable logit retained an association for formation OLS R-squared, but annual directions were unstable and the overall evidence classification remained mixed. Its AUC of 0.659 measures in-sample descriptive discrimination on the complete-year analysis sample, not externally validated forecasting performance.

The evidence suggests that strong-looking formation relationships do not map cleanly into persistent OOS relationships under the present predictor set and design. This supports caution toward adding increasingly elaborate ex-ante filters merely because they improve in-sample separation. It does not show that prediction is impossible. The number of positive survival cases is modest, pair-windows are dependent because they can share stocks and recur through time, the universe covers one industry, and the predictor set is intentionally limited and interpretable. Without external or nested temporal validation, the Stage VI-A estimates remain descriptive diagnostics rather than a deployable classification rule.

## 5.5 Detecting deterioration is not the same as knowing when to stop

The contrast between Stages VI-B and VI-C sharpens the distinction between diagnostic information and intervention value. In Stage VI-B, the rolling persistence-change channel `D_phi` displayed the strongest early-warning evidence: survivor-minus-non-survivor differences were negative in every normalized trajectory bin, and the annual direction was negative in all eight complete years. The persistence channel was accordingly classified as strong early-warning information, although no threshold or trading response was chosen at that stage.

Stage VI-C translated that information into one prespecified permanent-deactivation rule. The rule was targeted in a statistical sense: it deactivated 70.7% of eventual non-survivors compared with 37.7% of survivors, and it reduced both exposure and subsequent turnover. Economic results nevertheless deteriorated. Among executed deactivations, the median gross-return and 10-bps net-return differences were approximately -3.79% and -3.49%. Frozen M0 subsequently earned a median +3.93% gross return after the deactivation dates, and only 30.4% of executed cases had negative subsequent M0 gross returns.

These outcomes show why deterioration detection and optimal stopping are separate problems. A spread can exhibit worsening persistence relative to its formation benchmark while still generating economically useful subsequent reversals. A diagnostic may identify a change in the statistical state without identifying whether that change is permanent, whether an open opportunity remains, or whether the opportunity cost of stopping exceeds avoided losses. Online monitoring may therefore retain value as state information even when the tested hard-switch policy does not. The negative economic result applies to the frozen persistence-threshold, confirmation, and permanent-deactivation convention; it is not evidence that online monitoring has no value.

## 5.6 Multiple testing and the measured degree of fragility

The BH/FDR robustness result materially qualifies the magnitude of the baseline persistence finding. Under raw formation-stage `p < 0.05` screening, 18.43% of selected complete-year pair-windows satisfied the frozen OOS criterion. With within-window BH/FDR selection, survival rose to 36.4%. The more disciplined formation screen therefore selected a smaller set whose later persistence was appreciably stronger.

This pattern suggests that part of the extremely low baseline survival rate reflects permissive formation screening in a multiple-testing environment. It would be inappropriate to describe the complement of 18.43% as the fraction of “true” cointegrating relationships that broke. The supported statement is narrower: under the baseline screening protocol, only 18.43% met the prespecified OOS stationarity criterion. Under FDR selection, survival increased materially, but a majority still did not meet that criterion.

Relationship instability therefore remains substantial, while its measured magnitude depends on formation-stage statistical discipline. This is a methodological qualification that improves the interpretation of R1 rather than invalidating the study. It also reinforces the value of reporting both the baseline and the multiple-testing-aware specification.

## 5.7 Robustness and parameter dependence

Stage VII indicates that the main baseline patterns are not confined to single parameter choices. Variations in Top K, raw Engle–Granger alpha, and coverage preserved R1–R4 under their applicable classifications, aside from the explicit weakening of R1 under BH/FDR. Rolling lookbacks preserved the reduction in extreme-Z incidence and positive median economics. Every prespecified entry/exit cell retained positive median gross and net performance, while transaction-cost decay was smooth rather than driven by an isolated sign-changing cost assumption. The negative beta-drift association also persisted across the applicable perturbations.

Broadly positive regions across the lookback and entry/exit families reduce the likelihood that R3 is an artifact of one hand-picked parameter point. They do not establish an optimal specification: the robustness families were evaluated one factor at a time, were not ranked for adoption, and did not replace the baseline. The same boundary applies to secondary experiments. R5 and R6 were not re-estimated under Stage VII perturbations; the dynamic-beta and deactivation findings remain frozen results for their original prespecified designs.

## 5.8 Limitations

Several limitations restrict the scope of the findings without removing their relevance to the stated prototype question.

First, the economic universe contains only chemical pharmaceutical preparation stocks. Within-industry comparability is a design strength, but findings may not generalize to other A-share industries, cross-industry pairs, or other markets.

Second, industry membership is a static taxonomy snapshot rather than a point-in-time reconstruction. Historical entrants, exits, and classification changes are not fully represented, creating survivorship and look-ahead concerns in the economic-universe definition.

Third, the Sina `qfq` price histories are current-provider adjusted histories and have not been demonstrated to be point-in-time adjusted datasets. The analysis therefore should not be interpreted as reproducing the information set of a historical investor with production-grade corporate-action data.

Fourth, pair-windows are not independent observations. Different pairs share stocks, and related pairs can recur across annual windows. Naive classical inference can therefore overstate effective sample size; much of the study intentionally emphasizes descriptive distributions, directions, and robustness classifications.

Fifth, the raw Engle–Granger baseline is permissive in a multiple-testing setting. The BH/FDR exercise partly addresses this and materially moderates R1, but it does not remove all selection uncertainty.

Sixth, the 36-month formation, 12-month OOS, annual-roll design represents one temporal resolution. Stability could differ under other formation lengths, evaluation horizons, or roll frequencies, none of which were optimized here.

Seventh, execution is simplified. The study uses daily data, next-common-observation execution, unit-gross pair weights, and stylized turnover-based costs. It does not model intraday execution, bid–ask dynamics, market impact, capacity, short-sale constraints, or a stock-specific liquidity process.

Eighth, reported returns are pair-window outcomes rather than a portfolio backtest. No capital-allocation rule, overlap constraint, portfolio netting convention, or aggregate risk budget has been imposed, so the results do not describe an implementable fund-level return stream.

Ninth, relationship adaptation was tested through one controlled dynamic-linear specification with a formation-calibrated global adaptation strength. Its deterioration relative to M0 restricts conclusions about that experiment, not nonlinear, regime-dependent, or otherwise structured adaptive models.

Tenth, online intervention was tested through one persistence-based, three-warning, permanent-deactivation rule with a formation-only threshold. The outcome does not identify the value of alternative confirmation, reactivation, sizing, or soft-control rules.

Eleventh, 2026 YTD is incomplete and excluded from primary inference. Its small survivor count and partial horizon make it unsuitable for direct comparison with complete annual windows.

Finally, several stages are explicitly descriptive. Repeated pairs, shared securities, limited positive survival cases, and one-industry coverage constrain causal or population-level interpretation. The evidence is strongest as a transparent walk-forward characterization of this universe under the frozen design.

## 5.9 Implications for model design

The evidence suggests a hierarchy for thinking about adaptive spread models. Simple local adaptation to residual mean and volatility appears useful as a first layer: it materially reduces extreme standardized observations and supports positive median baseline behavior across broad specifications. This flexibility is limited and interpretable because it does not rewrite the formation hedge relationship.

Relationship adaptation requires a higher evidentiary bar. Beta drift is descriptively associated with weaker performance, but the tested continuous dynamic-beta response introduced additional estimation and turnover channels without improving the baseline. Flexibility directed at the relationship itself should therefore be evaluated through both mechanism diagnostics and incremental economic costs, rather than inferred to be useful from drift association alone.

Online diagnostics may be more informative as state variables than as automatic hard switches. The persistence channel anticipated later statistical outcomes, but permanent deactivation removed exposure that often remained profitable. A diagnostic can contribute information without, by itself, specifying the appropriate action.

More generally, stability should be evaluated at several levels: stability of the long-run relationship, stability of the residual distribution, stability of the trading signal, and stability of economic outcomes. Collapsing these layers into a single binary label obscures the principal empirical pattern of this study. Any future model extension would need to state which layer it adapts, what information it uses, and how its additional estimation and turnover costs are evaluated. These are design implications, not results for an untested model.

## 5.10 Discussion summary

Within this A-share industry sample, formation-selected mean-reverting relationships frequently did not retain the prespecified full-window OOS stationarity property. That statistical fragility did not translate mechanically into unusable trading behavior. Rolling local normalization absorbed a substantial amount of distributional change, and positive median baseline outcomes persisted across broad parameter families.

At the same time, different forms of adaptation had different consequences. Relationship drift was consistently associated with weaker performance, yet the prespecified dynamic-beta model did not improve M0. Persistence deterioration was detectable online, yet the prespecified permanent-deactivation response reduced economic performance. Formation-only predictors also supplied only mixed information about later survival.

The resulting picture is layered rather than binary. Statistical persistence, local adaptive fit, diagnostic informativeness, and economic usefulness overlap, but they are not substitutes for one another. Understanding within-industry spread stability therefore requires evaluating each layer separately and preserving the temporal and economic distinctions built into the walk-forward design.
