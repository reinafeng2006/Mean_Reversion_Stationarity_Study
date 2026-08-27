# Literature Management Layer

This directory provides reusable literature-management infrastructure for this
and future research projects. It separates source documents, paper-level
analysis, structured bibliography metadata, and cross-paper synthesis.

```text
Full-text source
    literature/papers/
        ↓
Paper-level evidence record
    literature/notes/
        ↓
Cross-paper evidence synthesis and control
    docs/literature_evidence_register.md
```

## Research pipeline

```text
Current Evidence Question
    ↓
Literature discovery and full-text verification
    ↓
Triage: ARCHIVE / LIGHT / DEEP
    ↓
Proportionate claim-level review
    ↓
Missing evidence link
    ↓
Research question / experiment
    ↓
Project evidence
    ↓
Updated evidence map
```

The research path may adapt prospectively to credible new evidence. Review
effort is proportional to a claim's expected impact on research decisions and
optimizes research credibility per unit of review effort, not the number of
claims scored. Previously frozen empirical evidence must not be altered,
relabelled, or reinterpreted retroactively to fit later literature.

Record structured evidence first and write integrated prose synthesis once at
paper level. Future notes should function as compact evidence databases: shared
context and limitations are stored once and referenced by stable Claim and
Contradiction IDs.

## Layer responsibilities

- `papers/` contains local full-text research inputs. These sources are ignored
  by Git by default.
- `notes/` contains tracked, paper-specific claim and logic-chain audits.
- `metadata/bibliography.yaml` contains tracked objective source metadata and
  workflow status. It is not evidence evaluation.
- `docs/literature_evidence_register.md` is the tracked cross-paper control
  layer: governance, indices, synthesis, gaps, and claim traceability.

## Adaptive full-text review workflow

1. Discover a potentially relevant paper.
2. Obtain the complete full text lawfully.
3. Place the local source in `literature/papers/`.
4. Verify its bibliographic identity and record its SHA-256 hash.
5. Read the complete paper and complete a triage note against the Current
   Evidence Questions.
6. Route it to `ARCHIVE`, `LIGHT`, or `DEEP`.
7. Stop when more review is unlikely to change a research decision, central
   claim, Current Evidence Question answer, missing-link assessment, permitted-
   use boundary, or evidence-map conclusion.
8. For light admission, record bounded usable claims, qualitative evidence
   status, limitations, source locations, and direct-use boundaries.
9. For decision-relevant deep claims, complete schema-v2 IECS, relevant PTS,
   temporal-integrity, contradiction, dependency, denominator, missing-link,
   and direct-use audits.
10. Set the matching workflow status in `metadata/bibliography.yaml` and add
    admitted claims and the note link to the evidence register.
11. Escalate an individual light claim later if it becomes decision-relevant;
    the whole paper need not be reclassified as deep.

Two distinctions are mandatory:

```text
FULL TEXT AVAILABLE
does not imply
EVIDENCE ADMITTED

EVIDENCE ADMITTED
does not imply
ALL CLAIMS ACCEPTED
```

Admission means that a paper has undergone the documented light or deep review
appropriate to its use. Each admitted claim retains its evidence status,
limitations, missing links, and direct-use boundary; deep claims additionally
retain the full schema-v2 audit.

## Default copyright and source policy

- Local full-text source: not tracked.
- Derived research note: tracked.
- Bibliographic metadata: tracked.
- Cross-paper evidence register: tracked.

Local possession does not establish redistribution rights. Full texts should
not normally be pushed to GitHub because of copyright, licensing, repository
size, and source-of-truth concerns. Explicitly verified redistribution rights,
if any, must be handled separately and do not follow from a file hash.
