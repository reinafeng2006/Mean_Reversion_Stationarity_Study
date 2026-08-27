# Local Full-Text Papers

Store complete, locally reviewable source papers in this directory. All files
here are research inputs and are ignored by Git except this README.

Presence in this directory means only that the complete text is locally
available for review. It does **not** mean that the paper has been admitted into
the formal evidence register. Admission requires complete claim-level
logic-chain review in `literature/notes/`, including IECS, missing-link,
transferability, leakage, dependency, and direct-use assessments.

## Frozen naming convention

Use deterministic lowercase ASCII filenames where practical:

```text
authorlastname_year_shorttitle.pdf
```

Examples:

```text
ti_2024_cointegration_convergence.pdf
chen_alexiou_2025_etf_pairs.pdf
brunetti_deluca_2023_preselection.pdf
```

For multiple papers associated with the same first-author/year identifier, use
alphabetic year suffixes:

```text
author_2025a_shorttitle.pdf
author_2025b_shorttitle.pdf
```

The filename is an internal source identifier, not the formal citation. Record
the formal citation and exact local filename separately in
`literature/metadata/bibliography.yaml`.

## Source integrity

Record a SHA-256 hash in the bibliography metadata before review. The hash:

- identifies the exact local version reviewed;
- helps detect accidental source replacement; and
- supports evidence provenance.

It does not establish copyright, licensing, authenticity, or redistribution
rights by itself.

PDFs and other full texts should not normally be committed or pushed because
of copyright, licensing, repository-size, and source-of-truth concerns.
