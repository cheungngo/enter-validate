# EV-404: Scientific Governance Challenge

- **Programme:** ENTER-VALIDATE (Phase 1, Priority `P0`, Manuscript `M5`)
- **Primary target:** `VERIFY / LINEAGE / SHIELD-Governance / Gates A-P / ADR-005` (`enter-genomics`)
- **Primary inferential unit:** `adjudicated_challenge_case` (target scale: 18)

## Research question

Can ENTER-Genomics maintain its scientific invariants during actual empirical analyses, including incomplete, incompatible and failed computations?

## Preregistered hypotheses

- H1: All 18 mandatory governance challenges (GOV-001 through GOV-018) pass under both standard Python and python -O.
- H2: Zero weighted offset is permitted for any failed governance invariant.

## Public datasets

- **Primary:** `GWAS_CATALOG_HARMONISATION`, `1000G_PHASE3`, `EQTL_CATALOGUE_R8`
- **Secondary:** `PGS_CATALOG_EVALUATIONS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
