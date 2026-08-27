# Research Pipeline Principles

## Purpose

These principles define what constitutes credible research in this repository.
They are project-agnostic and apply to future quantitative research as well as
the current study.

1. **Question before model.** State the research question and the evidence
   needed to answer it before choosing a model.
2. **Evidence before design.** Use verified evidence to identify the relevant
   mechanism and missing link before designing an experiment.
3. **Full text for material literature claims.** Abstracts, previews, and
   secondary summaries cannot support a material claim.
4. **Claim-level traceability.** Every literature claim must retain its source,
   location, evidence status, limitation, and permitted-use boundary.
5. **Freeze before outcome inspection.** Freeze samples, definitions,
   parameters, tests, and reporting rules before inspecting protected outcomes.
6. **Separate formation, OOS, and held-out evidence.** Information from later
   stages must not influence earlier-stage selection, calibration, or design.
7. **Diagnosis before intervention.** Establish that a diagnostic measures the
   intended deterioration before testing an action based on it.
8. **Mechanism before performance claims.** Economic improvement alone does
   not establish why a method works.
9. **Keep distinct concepts distinct.** Statistical significance, statistical
   persistence, economic usefulness, and intervention value answer different
   questions.
10. **Robustness before generalization.** Test prespecified sensitivity before
    claiming that a result is stable.
11. **External validation before transferability.** Development evidence,
    including successful discovery evidence, is not external validation.
12. **Failed models are evidence.** Preserve failures and use them to delimit
    mechanisms and permitted claims.
13. **Negative results do not authorize parameter search.** A disappointing
    result is not permission to optimize repeatedly on the same evidence.
14. **Experiments must close a gap.** A new experiment must address an
    identified logical or evidentiary missing link.
15. **Research-program adaptation is information use.** Proposing a model from
    inspected OOS results and evaluating it on the same OOS sample is adaptive
    reuse even without code-level look-ahead.
16. **Adapt the future path, not frozen evidence.** New evidence may change the
    next question but must never rewrite prior definitions or results.
17. **Literature review is missing-link driven.** Paper count is not a research
    objective.
18. **Review effort is impact-proportional.** Escalate evidence review only
    when it could change a decision, evidence-question answer, missing-link
    assessment, or permitted-use boundary.
19. **Stop when marginal evidence is immaterial.** End a branch when further
    work is unlikely to change the active answer or an important missing-link
    assessment.
20. **Claims require an auditable chain.** Every important claim must map:
    `data/evidence -> analysis -> inference -> limitation -> permitted wording`.

## Operating implications

Robustness is an audit of dependence on prespecified choices, not a search for
the best cell. Generalization requires evidence that remained genuinely unseen
during development. Leakage includes both observation-level future use and
researcher-level adaptation to inspected validation evidence. A negative or
null result is a valid endpoint when it answers the governed question.

