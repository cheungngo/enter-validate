---
document_id: DOC-RES-VAL-008
title: ENTER-VALIDATE 2.0 Meta-Validation Framework (EV-700)
status: experimental
---

# Meta-Validation Framework (`EV-701`–`EV-708`)

Meta-validation tests whether ENTER-VALIDATE itself detects incorrect scientific or provenance behavior using explicitly labeled `non_empirical_contract_fixture` records (`tests/meta_validation/test_meta_validation.py`), never conflated with empirical genomic evidence:

1. Missing comparator artifact → `BLOCKED_COMPARATOR`
2. Incorrect arithmetic result → `FAILED`
3. Missing uncertainty field → `FAILED` (`VAL-12`)
4. Duplicate evidence identifier → `INVALID_EVIDENCE`
5. Unsupported success flag (failed execution witness) → `INVALID_EVIDENCE`
6. Zero/unknown denominator → returns `None` (never silent `0.0`)
7. Omitted negative result → `FAILED` (`VAL-13`)
8. Unknown dependence → refuses independent replication
9. Tampered threshold hash → `INVALID_EVIDENCE` / `ExitCode.PREREGISTRATION_VIOLATION` (`7`)
10. Target version mismatch → `INVALID_EVIDENCE`
