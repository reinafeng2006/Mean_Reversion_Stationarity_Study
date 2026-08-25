# Extension: Nonlinear Price-State Estimation

## Object

Individual-stock log price.

## Goal

Estimate the current nonlinear local price state using only trailing
information, with lower lag than conventional moving averages while preserving
interpretability.

## Initial models

- **M0:** SMA
- **M1:** EMA
- **M2:** trailing local linear regression
- **M3:** trailing local quadratic regression
- **M4:** trailing local cubic regression, for robustness only

## Primary candidate

The primary candidate is a trailing local quadratic regression:

\[
\log(P) = a + b x + c x^2
\]

where `x = 0` represents the current trading day and every observation used in
the estimate satisfies `x <= 0`.

The associated state variables are:

- `level = a`
- `slope = b`
- `curvature = 2c`

## Design constraints

- Use trailing data only.
- Do not use future observations.
- Keep this extension separate from the spread mean-reversion core research.
- Do not apply local polynomial fitting to the spread in the current design.
- Do not modify or replace the core mean-reversion pipeline.
- Do not implement an extension model until a separate implementation stage is
  explicitly approved.

## Shared data dependency

The extension should later reuse the shared clean price panel and the
individual-stock log-price feature created for the core research. It should not
create a conflicting price-cleaning or log-price pipeline. Reusing these inputs
does not integrate the extension model into the core spread methodology; model
construction, tuning, diagnostics, and results must remain separate.

## Current status

Design note only. No extension model has been implemented and no experiment has
been run.
