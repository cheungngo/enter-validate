---
document_id: DOC-RES-VAL-007
title: ENTER-VALIDATE 2.0 Evidence Architecture and State Machine
status: experimental
---

# ENTER-VALIDATE 2.0 Architecture

Every validation decision flows from versioned target execution through `ExecutionWitness`es and `EvidenceBundle`s (`src/enter_validate/evidence/`) into evidence-derived `VAL-01`–`VAL-16` gate evaluation and non-collapsed `V1`–`V5` capability verdicts.

## Validation lifecycle and ten outcomes

Studies progress through `REGISTERED` → `PREREGISTERED` → `READY` → `EXECUTING` → `EXECUTED` → `EVIDENCE_VERIFIED` → `EVALUATED`, resolving to one of ten explicit outcomes: `PASSED`, `FAILED`, `INCONCLUSIVE`, `BLOCKED_DATA`, `BLOCKED_CAPABILITY`, `BLOCKED_COMPARATOR`, `INVALID_EVIDENCE`, `EXECUTION_ERROR`, `NOT_STARTED`, or `NOT_APPLICABLE` (retrospective `NOT_APPLICABLE` is prohibited).

## Three separated reports

1. **Infrastructure Readiness Report** (`report_kind = "infrastructure_readiness"`): Confirms manifests, 20/20 thresholds, schemas, and `preregistration.lock.json`.
2. **Scientific Validation Report** (`report_kind = "scientific_validation"`): Emits non-collapsed `V1`–`V5` capability rows and 9-value `ClaimVerdict` classifications.
3. **Independent Reproduction Report** (`report_kind = "independent_reproduction"`): Records cross-environment re-execution parity and discrepancies.
