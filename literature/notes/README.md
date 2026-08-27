# Paper-Level Evidence Notes

This tracked directory contains paper-level evidence notes produced by the
adaptive review pipeline. Use the paper's internal identifier as the Markdown
filename:

```text
literature/notes/ti_2024_cointegration_convergence.md
```

Do not create a substantive note from an abstract, preview, snippet, secondary
summary, citation, or AI-generated description. A note begins only after the
complete local source has been identified and verified. The default sequence is
**triage first, deep audit by exception**.

The recording rule is **structured evidence first; prose synthesis only once**.
Future notes should behave like evidence databases rather than literature-review
essays. Record shared context, dependencies, contradictions, and limitations once;
reference stable IDs elsewhere.

## Review depths

- **Triage** determines whether more evidence work is worthwhile. Read the
  whole verified paper at a reasonable review level; record the research
  question, sample/design, a 3–10-claim logic skeleton, obvious material red
  flags, Current Evidence Question IDs, missing-link relevance, and an
  `ARCHIVE`, `LIGHT`, or `DEEP` recommendation. Do not assign IECS or PTS.
- **Light** admits bounded supporting evidence. Record key claims and source
  locations, qualitative status (`supported`, `qualified`, `weak`, or
  `unsupported`), limitations, direct-use boundaries, missing links, and major
  dependencies needed to understand the inference.
- **Deep** retains the full schema-v2 forensic standard for decision-relevant
  or central claims.

Review depth may apply at claim level. A light paper may contain a claim later
escalated to deep review, while minor observations in a deep paper need not be
numerically scored. Evidence-review effort should be proportional to expected
impact on research decisions.

Target review budgets are 800-1,500 words for triage, 1,500-2,500 for light,
2,000-3,500 for selective deep, and 4,000-6,000 for exceptional full deep.
These are guidance, not permission to omit necessary evidence. Deep claim records
should normally remain within 150-250 words.

Each deep claim record must contain the paper-specific material required by
`docs/literature_evidence_register.md`, including:

- objective paper metadata and research context;
- logic-chain graph;
- unique Claim IDs, one `claim_evidence_mode` per claim, and typed dependency
  edges;
- exact claim-level supporting evidence;
- evidence-mode-specific IECS component scores and written reasoning;
- empirical `unit_of_analysis`, `denominator`, and `comparison_set` fields;
- the four-field missing-link record (`missing_link`, `validation_test`,
  `project_testability`, and `relevant_stage`);
- PTS component scores and transferability reasoning;
- separate observation-level leakage and researcher-level adaptation/holdout-
  reuse audits;
- a formal Contradiction Ledger;
- direct-use and prohibited-use boundaries;
- dependency propagation;
- connection to frozen project evidence;
- Stage VIII relevance; and
- paper-level synthesis without one overall paper grade.

Copy the triage template first. Use the light or deep template only after the
triage decision. The detailed logic chain belongs here. The register should
link to the note and retain cross-paper indices and synthesis rather than
duplicating the complete note.

Do not repeat dependency explanations, contradiction descriptions, source
context, or methodological background inside multiple claims. Write, for
example, `Dependencies: necessary C01/C02; corroborative T05` and
`Contradictions: X01/X03`. Concentrate integrated prose in one final synthesis.

## Evidence-mode and scoring rule for deep claims

Assign exactly one `claim_evidence_mode`:

- `theoretical` for definitions, theorems, proofs, and assumption-based
  deductions;
- `empirical` for observed, estimated, simulated, tested, or backtested claims;
- `mixed` only when a material theoretical-empirical statement cannot be
  faithfully decomposed.

Decompose mixed claims into linked theoretical and empirical Claim IDs whenever
feasible. Theoretical IECS uses assumption clarity, logical validity,
mathematical completeness, parameter/estimation bridge, and scope discipline.
Empirical IECS uses evidence directness, identification, statistical support,
robustness, and temporal integrity. Each component is scored 0-20 and the IECS
remains 0-100. A non-decomposable mixed claim requires both component tables and
a reasoned final IECS; do not average the two subscores mechanically.

PTS remains a separate 0-100 transferability assessment and must not be inferred
from IECS. Calculate it only when a project-relevant claim's transferability
materially affects its use. Triage claims receive neither score; light claims
normally receive only qualitative evidence status.

For future deep records, IECS and any required PTS should use compact component
tables with one concise phrase or sentence per component. Do not restate the
claim analysis below the score table.

## Dependency and temporal-integrity rule

Label every dependency edge as `necessary`, `sufficient`, `corroborative`, or
`contextual`. A necessary dependency need not be sufficient. Propagate a weakness
through necessary edges unless another valid evidence path independently supports
the downstream claim.

Audit temporal integrity at two distinct levels:

1. observation-level leakage, including future observations, formation/OOS
   ordering, signal/execution timing, and point-in-time universe construction;
2. researcher-level adaptation/holdout reuse, including OOS threshold tuning,
   repeated holdout inspection, data snooping, and post hoc subgroup selection.

Do not combine these into a single generic "no look-ahead" statement.

## Contradictions and empirical denominators

Deep notes must contain a Contradiction Ledger using stable IDs and the complete
schema in the register. At triage, record only obvious material contradictions
encountered during reading. At light depth, check contradictions relevant to
the claims intended for use.

Every empirical or mixed claim must state its unit of analysis, exact denominator,
and comparison set. Purely theoretical claims must retain these fields with `Not
applicable`; do not omit them.

## Backward compatibility

Notes completed under an earlier schema remain historical records until the
researcher authorizes migration. Do not silently translate or re-score their IECS.
A later migration must add evidence modes, typed dependencies, empirical-record
fields, split temporal audits, and contradiction IDs while preserving the original
scores and statuses unless a separate re-scoring decision is made. The register
must identify any such record as `legacy schema pending migration` until that work
is complete.

No actual paper note is initialized by this README.

## Stopping rule

Stop reviewing when additional work is unlikely to change a research decision,
a Current Evidence Question answer, a missing-link assessment, or the claim's
permitted-use boundary. This does not authorize suppressing known material
evidence.

Ti, Brunetti, Chen, and Dai remain unchanged historical records under the
templates used when they were reviewed; do not retroactively compress them.
