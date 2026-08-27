# Held-Out Assignment Access Control

- **Date:** 2026-08-27 (Asia/Shanghai)
- **Milestone:** Stage VIII-A pre-execution protocol
- **Action:** Added manifest-bound assignment loading and fail-closed scope
  selection for development, LOIO development, and held-out validation.
- **Reason:** Enforce the frozen 18/7 boundary in code before any outcome access.
- **Authority:** GREEN.
- **Inputs:** Frozen technical-only split, namespace, and assignment hashes.
- **Outputs:** Split manifest, access-control module, and mocked tests.
- **Validation:** Manifest and role reconciliation passed; development scope
  returned 18 industries and zero held-out industries; pytest passed 104 tests;
  production Ruff lint and format checks passed.
- **Observed result:** No Stage VIII outcome was calculated or inspected.
- **Research implication:** Held-out access now requires explicit authorization
  bound to the exact split SHA-256.
- **Next action:** Create a local pre-outcome milestone commit before Stage
  VIII-A outcome inspection.
- **Next-action authority:** YELLOW — researcher authorization required.
