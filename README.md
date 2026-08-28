# Mean-Reversion Stability in China A-Shares

This repository studies whether residual-spread mean reversion between
economically related China A-share stocks remains stable out of sample under an
annual walk-forward design.

## Research question

How stable are formation-period mean-reverting stock-pair relationships when
they are evaluated in the following out-of-sample trading year?

## Current research design

- Market and frequency: China A-shares, daily data.
- Prototype area: pharmaceutical/healthcare.
- Main taxonomy path: `医药生物 / 化学制药 / 医药化学制剂`.
- Economic universe: fixed static snapshot of 63 stocks.
- Prototype price source: Sina through AKShare, uniformly `qfq` adjusted.
- Provider availability: 59 Sina-available stocks and four unavailable stocks;
  all 63 remain economic-universe members.
- Walk-forward schedule: 36 calendar months of formation followed by 12 calendar
  months of trading, rolled annually.
- Basic formation eligibility: verified listing by formation start, full
  observable formation span, and at least 95% coverage against a common market
  calendar.
- Complete annual OOS windows run through 2025. The 2026 YTD window is separate
  incomplete/pseudo-live evidence.

The frozen core pair baseline uses formation-period return-correlation
screening, Top `K = 5`, a log-price OLS residual spread, an ADF screen at
`p < 0.05`, and a rolling residual-spread Z-score. The empirical pipeline is
complete through the frozen Stage VII robustness analysis. The cross-industry
extension is complete through its frozen Stage VIII-A–C development-sample
evidence: broad descriptive replication and heterogeneity were documented, and
the prespecified LOIO predictive model failed its acceptance rule.

## Project status

**Research synthesis: complete for the frozen Pharma core and Stage VIII
development evidence.**

- Research design: complete.
- Data layer: complete for the frozen study.
- Methodology: complete and frozen.
- Pharma Results, Discussion, and Conclusion: complete.
- Cross-industry development Results and Discussion: complete.
- Final integrated synthesis: complete.
- Seven external held-out industries: sealed and outcome-uninspected after the
  Stage VIII-C development gate failed.
- Nonlinear Price-State Estimation extension: design documented; implementation
  not started.

## Repository map

```text
configs/                       Project paths and data settings; frozen methods are documented
data/
  raw/                         Immutable local inputs; ignored by Git
    metadata/taxonomy/         Company and industry snapshots
    prices/sina/               Uniform per-stock Sina/qfq files
    legacy_exports/            Preserved non-core source exports and logs
  intermediate/
    universe/                  Universe, metadata, availability, eligibility
    validation/                Validation artifacts
    panels/                    Aligned intermediate panels
  processed/
    panels/                    Final clean and feature panels
    core/                      Frozen core-analysis datasets
    extension/                 Extension-only datasets when implemented
docs/                          Research protocol, data notes, decisions, results
src/
  data/                        Production data-acquisition code
  core/                        Core spread-research code
  extension/                   Separately scoped extensions
tests/                         Tests organized by source responsibility
notebooks/                     Inspection and analysis only
prototypes/                    Preserved single-stock AKShare workflow
outputs/                       Generated diagnostics, tables, and figures
```

The frozen publication-facing outputs are version-controlled under

- `outputs/tables/core/final_report/` (nine final tables); and
- `outputs/figures/core/final_report/` (six final figures).

Other generated diagnostics, tables, figures, and numerical data artifacts
remain ignored by Git.

Start with:

- [`docs/01_research_design.md`](docs/01_research_design.md)
- [`docs/02_data.md`](docs/02_data.md)
- [`docs/03_methodology.md`](docs/03_methodology.md)
- [`docs/04_results.md`](docs/04_results.md)
- [`docs/05_discussion.md`](docs/05_discussion.md)
- [`docs/06_conclusion.md`](docs/06_conclusion.md)
- [`docs/final_research_synthesis.md`](docs/final_research_synthesis.md) —
  integrated Pharma and cross-industry development evidence
- [`docs/final_publication_inventory.md`](docs/final_publication_inventory.md)
- [`docs/reusable_research_pipeline.md`](docs/reusable_research_pipeline.md)
- [`docs/future_research_map.md`](docs/future_research_map.md)
- [`docs/research_decisions.md`](docs/research_decisions.md)
- [`docs/extension_cross_industry.md`](docs/extension_cross_industry.md)
- [`docs/extension_price_state.md`](docs/extension_price_state.md) — separate,
  unimplemented extension design

## Reproducibility

Python 3.11 or newer is required. Use the repository-specific virtual
environment rather than a global Python installation:

```bash
python -m venv .venv
```

Activate it, then install only declared project and test dependencies:

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

The production downloader is `src/data/download_prices.py`. Raw prices are
cached per ticker and are deliberately excluded from Git. Reproduction of the
current local datasets also requires provider access and the source/provenance
conditions documented in [`docs/02_data.md`](docs/02_data.md).

## Data and research policy

- Never force-add raw market data or generated datasets.
- Do not mix providers inside a saved research dataset.
- Do not forward-fill missing prices without a separately approved protocol.
- Keep notebooks for inspection and analysis; reusable logic belongs in `src/`.
- Keep core and extension models separate.
- Do not report 2026 YTD as comparable to a complete 12-month OOS window.
