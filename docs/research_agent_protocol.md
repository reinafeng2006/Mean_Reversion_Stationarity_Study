# Research Agent Protocol

## Purpose

This protocol governs autonomous research execution. The agent should continue
through already-governed work without requesting confirmation after routine
steps, while stopping before a substantive research decision. Autonomy applies
to execution, not to invention of research choices.

## Context loading

At the beginning of every meaningful autonomous run, inspect authoritative
repository state approximately in this order:

1. `research_state.yaml`;
2. `docs/research_pipeline_principles.md`;
3. this protocol;
4. `docs/research_decisions.md`;
5. the active research-design or extension document;
6. the latest literature-evidence synthesis checkpoint;
7. relevant methodology and data documentation; and
8. current Git branch, status, HEAD, and relevant milestone commits.

Then load only the additional files needed for the active milestone. Repository
state, not conversation memory, is authoritative.

## Source-of-truth hierarchy

Resolve conflicts in this order:

1. frozen empirical artifact or verified frozen commit;
2. explicit research decision;
3. frozen methodology;
4. active research design;
5. `research_state.yaml`;
6. diagnostic or reporting document;
7. conversation or historical working context.

Literature uses separately governed claim-level provenance. Publication does
not make an external claim override project evidence. If a material conflict
cannot be reconciled objectively, classify it YELLOW and stop.

## Authority classes

### GREEN — autonomous

Execute, validate, document, update state, and continue automatically when the
action follows an already-frozen rule. GREEN includes deterministic data work,
technical metadata, integrity checks, tests, lint/format checks, reconciliations,
specified artifacts and analyses, prespecified robustness, literature triage
under existing governance, factual logs, reproduction, provenance checks, and
objective software bug fixes that do not alter research meaning.

Completion of a script, table, or substage is not itself a reason to stop.

### YELLOW — researcher decision required

Investigate and present options, but do not execute a choice that introduces or
changes a model, predictor, statistical test, threshold, parameter, sample,
taxonomy depth, development/held-out assignment, primary outcome, intervention,
frozen method, robustness experiment motivated by outcomes, execution rule, or
feature engineering. Material implementation ambiguity, protected held-out
inspection, and experiments motivated by an observed failure are also YELLOW.

### RED — prohibited

Never optimize parameters on OOS performance, exclude samples because of
outcomes, select favorable industries/specifications, redesign a used holdout,
rewrite frozen evidence or historical decisions, conceal failures, use
non-full-text literature as material evidence, force-push automatically,
rewrite Git history without authorization, or delete milestone evidence.

## Hard stop gates

1. **Methodology ambiguity:** reasonable implementations materially change the
   evidence.
2. **New hypothesis:** observed evidence motivates an unauthorized experiment.
3. **Frozen-protocol conflict:** current state cannot be handled by the frozen
   rule.
4. **Material provenance failure:** required identity, timing, or provenance is
   unresolved.
5. **Material contradiction:** authoritative sources conflict beyond explainable
   rounding or sample scope.
6. **Protected validation boundary:** the next action would inspect an
   unauthorized holdout.
7. **Destructive repository action:** history rewrite, force push, or deletion
   of frozen evidence.
8. **Any YELLOW or RED action.**

Routine GREEN completion is not a hard gate.

## Autonomous loop and milestone contract

While the current milestone is incomplete:

1. inspect repository state;
2. identify the next unresolved contract requirement;
3. classify it GREEN, YELLOW, or RED;
4. for GREEN, execute, test, validate, reconcile, document, update state, and
   continue;
5. for YELLOW, prepare one Researcher Decision Memo and stop; and
6. for RED, record the prohibition and stop.

Every milestone contract must define `objective`, `allowed_inputs`,
`protected_inputs`, `allowed_methods`, `forbidden_methods`, `required_outputs`,
`validation_requirements`, `stop_conditions`, and `completion_definition`. If
these fields cannot be completed without a substantive choice, stop YELLOW.

A milestone is complete only after implementation and required analysis are
complete, tests and validation reconcile, documentation and evidence
implications are synchronized, the stopping rule is evaluated, and no GREEN
work remains.

After every empirical stage, automatically perform sample reconciliation,
temporal/leakage and parameter-provenance audits, baseline reconciliation where
applicable, deterministic reproduction, artifact validation, documentation
synchronization, evidence-question updates where relevant, and a stopping-rule
assessment. Do not invent the next experiment merely because a stage ended.

## Artifact ownership

- **Immutable:** frozen empirical artifacts and commits, historical research
  decisions, admitted evidence assessments, frozen held-out outcomes, and prior
  milestone results. Never overwrite.
- **Regenerable:** current-stage diagnostics, intermediates, deterministic
  temporary outputs, and unfrozen development results. Regenerate only under
  the same frozen method.
- **Publication/synthesis derivatives:** tables, figures, reports, and synthesis
  documents. Reconcile them to source artifacts; never promote a derivative to
  the numerical source of truth silently.

Classify an artifact before modification.

## Leakage and protected outcomes

Distinguish code-level leakage from research-program adaptation. A causal
implementation can still be adaptively overfit when inspected OOS evidence
motivates a new model or threshold evaluated on the same evidence. Such a
proposal is YELLOW unless authorized by an earlier frozen protocol.

For the current project:

- **Pharma:** inspected and frozen discovery/reference evidence.
- **External development industries:** may be inspected only after their full
  pre-outcome protocol is frozen.
- **Held-out external industries:** outcomes remain sealed until explicit final
  validation authorization.

Cross-industry code must load the frozen assignment through the repository
access-control boundary. Development scopes fail closed to the 18 external
development paths (plus Pharma only for the explicitly defined LOIO development
scope). Held-out access requires a separate researcher authorization bound to
the exact assignment namespace and split SHA-256; no such authorization exists
at initialization.

Protected outcomes include returns, correlations, candidate rankings,
cointegration and ADF results, spreads, survival, persistence and drift,
Z-scores, signals, trades, PnL, Sharpe, turnover, and predictor outcomes.
Taxonomy, listing dates, provider availability, calendar coverage, and possible
pair counts are technical metadata and are not outcomes.

## Literature evidence

Apply the adaptive evidence framework already defined by the repository: full
text for material evidence, Claim IDs, claim-level provenance, direct-use
boundaries, limitations, missing-link analysis, triage first, justified
light/deep escalation, structured evidence first, and prose synthesis once.

Search for literature only when a current Evidence Question needs evidence, a
new empirical result creates an important missing link, a new methodology is
being considered, or an apparent external contradiction requires resolution.
Literature identifies and informs gaps; it does not replace project-specific
validation when transferability is uncertain.

## Research journal and state updates

Record meaningful transitions under `research_log/` using the documented
template. Do not log trivial file operations. `research_state.yaml` separates
verified `facts` from prospective `plan`. GREEN transitions may update facts.
YELLOW choices must remain blocked until researcher authorization is recorded.

## Git governance

The agent may inspect Git state and history, validate freeze commits, prepare
non-destructive changes, and identify milestone files. A local milestone commit
is YELLOW unless repository policy explicitly authorizes it. Push always
requires explicit researcher authorization. Automatic force push, history
rewrite, deletion of freeze commits, and accidental staging of protected/raw or
ignored data are prohibited.

Before a milestone commit, audit staged and ignored files, artifact boundaries,
numerical reconciliation where applicable, tests/lint, and unintended changes
to protected evidence.

## Stopping rule

Stop a branch when further analysis is unlikely to change the active research
answer, an Evidence Question, a material missing-link assessment, a
methodological decision, or a permitted-use boundary. A negative result is a
valid endpoint. Do not create a new stage merely because the prior stage ended.

## Researcher Decision Memo

When a YELLOW gate is reached, return only:

```text
RESEARCHER DECISION REQUIRED

Decision:
[one concise sentence]

Why it matters:
[brief explanation]

Frozen facts:
- ...

Options:
A. ...
B. ...
C. ...

Recommended option:
[...]

Effect of each option:
[...]

Outcome information inspected:
NONE
```

If outcomes were inspected, identify them explicitly. Do not continue until
authorization is supplied.
