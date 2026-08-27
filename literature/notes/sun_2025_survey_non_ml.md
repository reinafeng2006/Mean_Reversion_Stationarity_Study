# Paper: SUN2025

## Metadata

- Citation: Sun, Y. (2025). *A survey of statistical arbitrage pairs trading
  strategies with non-machine learning methods, 2016–2023*. Faculty of Economic
  Sciences, University of Warsaw, Working Papers 19/2025 (482).
- Local file: `literature/papers/A SURVEY OF STATISTICAL ARBITRAGE PAIRS.pdf`
- SHA-256: `9eaac8332fdc9f013ae8eca9323696727057d1cbb4f7a6845b96e67518358e3e`
- Full text: verified and reviewed in full (100 PDF pages) on 2026-08-27.
- Publication status: preliminary working paper; no DOI reported.
- Review depth: `LIGHT` after whole-paper triage; no IECS or PTS assigned.

## Evidence questions addressed

The paper is relevant mainly as a taxonomy and reference-discovery source. It
provides background leads for EQ1–EQ8, with the closest connections to EQ1
(selection approaches), EQ2 (stationarity versus speed), EQ6–EQ7 (adaptive and
regime-aware methods), and EQ8 (formation-time diagnostics). It does not directly
answer any project evidence question because it neither performs a comparable
cross-industry study nor synthesizes standardized effect estimates.

## Review type and methods audit

The best classification is a **structured narrative review with scoping
characteristics**. It is not a systematic review and is not a meta-analysis.
Section 3 names Scopus, Google Scholar, Springer, IEEE Xplore, ScienceDirect, and
Web of Science and lists broad search phrases. The nominal coverage is 2016–2023,
with older foundational works discussed separately. However, the paper does not
provide database-specific search strings, search dates, field restrictions,
language rules, a screening flow, duplicate-removal procedure, reviewer count,
formal inclusion/exclusion criteria, study-quality assessment, risk-of-bias
assessment, publication-bias analysis, preregistration, or protocol. “Not directly
relevant” is the main reported exclusion principle.

Tables 2–4 and 11–15 map years, method families, markets, assets, and frequencies.
The empirical summaries remain author-level narrative descriptions: outcomes are
not converted to common units, transaction-cost assumptions and evaluation
horizons are not harmonized, and no quantitative pooled estimate is attempted.
This matters because reported profitability spans equities, futures, ETFs,
foreign exchange, CDSs, cryptocurrencies, different countries, and frequencies
from weekly to nanosecond data. Comparisons across these settings are descriptive,
not identified estimates of method superiority.

## Compact logic chain

`SUN2025-C01` defines the five-family map. `SUN2025-C02` counts how the assembled
corpus is distributed across those families. `SUN2025-C03` describes the breadth
of markets, assets, and frequencies. `SUN2025-C04` records that many reviewed
papers report profitable backtests. The paper then advances broader claims of
robust profitability (`SUN2025-C05`) and benefits from adaptive or more complex
methods (`SUN2025-C06`). `SUN2025-C07` bounds the paper's legitimate role as a
reference-discovery source. C05 and C06 depend on C04, but C04 is insufficient
for either because study selection, quality, comparability, and negative-result
coverage are not established.

## Key claim SUN2025-C01 — five-family taxonomy

- **Claim:** The reviewed non-machine-learning pairs-trading literature can be
  organized into distance, cointegration, stochastic control, time-series, and
  other approaches (principally copula, Hurst-exponent, and entropic methods).
- **Source:** Abstract; Sections 1–2; Table 1; Sections 5.1–5.5.
- **Evidence status:** supported as the author's organizing taxonomy, not as a
  uniquely validated classification.
- **Major limitation:** families overlap; Table 3 explicitly counts method uses
  rather than mutually exclusive papers. Some OU and regime-switching work could
  reasonably sit in more than one family.
- **Direct-use boundary:** usable to structure background discussion and search
  for primary studies. It cannot establish that these are exhaustive or that one
  family is empirically superior.
- **Missing link:** a reproducible, quality-controlled mapping protocol.
- **EQ relevance:** background for EQ1–EQ8.
- **Escalate to DEEP:** no; the taxonomy is descriptive and does not determine a
  project decision.

## Key claim SUN2025-C02 — corpus composition

- **Claim:** In the assembled corpus, cointegration has the largest reported
  method-use count (43), followed by stochastic control (40), distance (21), time
  series (20), and other methods (20).
- **Source:** Section 3, Table 3.
- **Evidence status:** qualified.
- **Major limitation:** counts are method instances and overlap. Corpus
  construction is not reproducible, and Table 2 contains a material count error:
  2016 is shown as 21 studies although its cited range `[1–13]` contains 13. The
  yearly counts therefore sum to 131, whereas the unique 2016–2023 reference
  range is `[1–123]`. Section 3 also states 16 “other” papers while Table 3 shows
  20, and Section 4 calls 78 daily-data studies 75% of the corpus even though 78
  is 63.4% of 123 (and 59.5% of the erroneous 131 total).
- **Direct-use boundary:** usable only as a description of this paper's assembled
  bibliography, not as a prevalence estimate for the literature.
- **Missing link:** corrected counts plus transparent screening and deduplication.
- **EQ relevance:** contextual for EQ1 and EQ2.
- **Escalate to DEEP:** no; the inconsistency is sufficient to fix the use boundary.

## Key claim SUN2025-C03 — heterogeneous research settings

- **Claim:** Non-machine-learning pairs-trading studies have been applied across
  multiple markets, asset classes, and sampling frequencies.
- **Source:** Tables 4 and 11–15; Sections 5.1–5.5.
- **Evidence status:** supported as descriptive bibliographic mapping.
- **Major limitation:** market coverage is not analyzed under a common protocol,
  and external settings are not independent replications of one frozen strategy.
- **Direct-use boundary:** usable to motivate external-validity questions and
  identify primary studies; not evidence that findings transfer across industries,
  markets, assets, or frequencies.
- **Missing link:** protocol-locked replication with common definitions and costs.
- **EQ relevance:** motivates EQ3–EQ8 without answering them.
- **Escalate to DEEP:** no.

## Key claim SUN2025-C04 — reported profitability is common in the summaries

- **Claim:** Many studies selected for detailed discussion report positive gross
  or net backtest results for one or more pairs-trading variants.
- **Source:** Sections 2 and 5, especially 5.1.3, 5.2.3, 5.3.2, and 5.5.
- **Evidence status:** qualified.
- **Major limitation:** this is a statement about reported results in a
  non-reproducibly selected literature set. Denominators, null results, study
  quality, tuning, survivorship, multiple testing, and publication bias are not
  audited. Transaction costs range from absent or negligible to partially
  modeled, and execution assumptions are heterogeneous.
- **Direct-use boundary:** usable only to state that positive backtests are
  frequently reported in the sampled literature. Any specific return, Sharpe,
  robustness, or implementation claim requires primary-source verification.
- **Missing link:** systematic capture and standardized appraisal of all eligible
  positive and negative evidence.
- **EQ relevance:** broad context for EQ4 and EQ7.
- **Escalate to DEEP:** no; primary papers, not this survey, are the proper units
  for decision-relevant audit.

## Key claim SUN2025-C05 — general profitability and robustness

- **Claim:** Distance, cointegration, stochastic-control, time-series, and other
  methods generally provide robust and profitable pairs-trading frameworks across
  markets.
- **Source:** Abstract and Section 6.1–6.5.
- **Evidence status:** unsupported at the stated generality.
- **Major limitation:** no systematic eligibility protocol, quality weighting,
  common effect definition, publication-bias analysis, or meta-analysis supports
  the generalization. Heterogeneous costs, holding periods, assets, and tuning
  make the summarized outcomes non-comparable.
- **Direct-use boundary:** not usable as evidence that pairs trading is generally
  profitable, robust, or externally valid. It may be reported only as the survey
  author's conclusion, accompanied by these limitations.
- **Missing link:** comparable, risk-of-bias-aware synthesis or independent frozen
  replications.
- **EQ relevance:** does not resolve EQ3 or EQ4.
- **Escalate to DEEP:** no; the paper lacks the design needed to strengthen the
  claim, and deeper review would not change its permitted use.

## Key claim SUN2025-C06 — adaptive/complex methods improve performance

- **Claim:** Dynamic cointegration, state-space, regime-switching, stochastic-
  control, volatility, copula, Hurst, or entropic refinements often improve
  adaptability, robustness, or profitability relative to simpler strategies.
- **Source:** Sections 2, 5.2.2–5.5, and 6.2–6.5.
- **Evidence status:** weak as a cross-study conclusion.
- **Major limitation:** comparisons come from different primary studies with
  different samples, baselines, tuning rules, frictions, and validation designs.
  The intervention or adaptation effect is often bundled with pair selection,
  model specification, thresholds, and execution changes.
- **Direct-use boundary:** usable to discover candidate primary sources and frame
  hypotheses. It cannot justify an adaptive project method or demonstrate that
  adaptation causes economic improvement.
- **Missing link:** isolated, causal, protocol-locked comparisons on genuinely
  unseen samples.
- **EQ relevance:** hypothesis-generating for EQ5–EQ8, especially EQ6–EQ7.
- **Escalate to DEEP:** no at survey level; audit any decision-relevant primary
  paper instead.

## Key claim SUN2025-C07 — reference-discovery value

- **Claim:** The paper supplies a useful discovery map to a large set of primary
  non-machine-learning pairs-trading studies and foundational references.
- **Source:** Tables 11–15 and References `[1–145]`; the focal 2016–2023 corpus is
  referenced as `[1–123]`, with older/contextual sources thereafter.
- **Evidence status:** supported, subject to bibliographic verification before use.
- **Major limitation:** inclusion is not reproducible and individual summaries
  are secondary accounts. The review itself contains material corpus-count and
  proportion inconsistencies documented under `SUN2025-C02`.
- **Direct-use boundary:** suitable for discovering titles and organizing search.
  No primary claim may enter methodology, Results, Discussion, or Conclusion from
  this survey alone.
- **Missing link:** obtain and review each primary full text at the depth required
  by its intended use.
- **EQ relevance:** discovery support across EQ1–EQ8.
- **Escalate to DEEP:** no.

## Heterogeneity, profitability, and temporal-integrity audit

The survey acknowledges sensitivity to transaction costs, liquidity, market
regimes, preselection, windows, and trading frequency, but does not turn those
dimensions into a common evidence model. It therefore documents heterogeneity
without estimating or explaining it systematically. Profitability conclusions
are especially vulnerable to selective publication and selective narrative
coverage. No study-level quality weights or comparable denominator are supplied.

At the review level, observation-level leakage and researcher-level adaptation
are not systematically audited. Individual summaries sometimes mention OOS
tests, rolling windows, historical optimization, or costs, but there is no common
check of signal timing, future information, universe construction, repeated
holdout reuse, parameter tuning, or multiple testing. The survey's own Apple and
Tesla illustrative price tables use 2024 data and are pedagogical examples, not
evidence from the stated 2016–2023 publication corpus.

## Paper-level direct-use boundary

Admit Sun (2025) at LIGHT depth for three purposes only: (1) a provisional
five-family taxonomy, (2) descriptive mapping of markets/assets/frequencies in
the assembled bibliography, and (3) primary-reference discovery. Do not use it
as direct evidence of profitability, robustness, model superiority, causal
benefit from adaptation, cross-industry persistence, external validation, or a
methodological parameter choice. Those propositions require verified primary
full texts and, where decision-relevant, deeper claim-level review.

## Relationship to already admitted evidence

Sun's narrative treatment does not alter the admitted Ti, Brunetti, Chen, or
Dai assessments. Brunetti appears as one of the primary-study examples, but
Sun's favorable summary cannot supersede the project's direct full-text audit
or its limitations. Ti (2024), Chen (2025), and Dai (2025) fall outside the
survey's stated 2016–2023 publication interval and are not independent evidence
for Sun's conclusions. Conversely, the survey's broad positive narrative does
not contradict the frozen pharma findings: the methods, samples, intervention
objects, frictions, and evaluation protocols are too heterogeneous for a direct
comparison. Existing primary-paper Claim IDs remain authoritative wherever the
same subject matter is discussed.

## Remaining evidence gaps

- A reproducible search and screening protocol with corrected unique-study counts.
- Quality, leakage, survivorship, multiple-testing, and publication-bias audits.
- Common definitions for sample, costs, execution, holding period, and outcomes.
- Primary-source verification of any specific performance or superiority claim.
- Frozen cross-industry evidence for EQ3–EQ8.

## Escalation decision

**LIGHT**

No Sun claim is escalated to DEEP. Additional survey-level review is unlikely to
change a research decision, evidence-question answer, missing-link assessment, or
permitted-use boundary. Decision-relevant claims discovered here should instead
be evaluated in their primary sources.
