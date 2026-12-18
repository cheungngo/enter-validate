# EV-403: ENTER-DISCRIMINATE and ENTER-EVIDENCE

- **Programme:** ENTER-VALIDATE (Phase 3, Priority `P0`, Manuscript `M5`)
- **Primary target:** `DISC-R1..R14 / EV-R1..R12` (`enter-genomics`)
- **Primary inferential unit:** `independent_study_or_cohort_lineage` (target scale: 100)

## Research question

Do implemented discrimination solvers (FibreMinimax, ReuseBudget, ChronoDAG, MultiWidth) match exact mathematical references on empirical instances?

## Preregistered hypotheses

- H1: Implemented solvers agree 100% with exhaustive enumeration on tractable empirical discrimination instances.
- H2: Non-implication (A !-> B) is strictly preserved distinct from negation (A -> !B) with zero temporal leakage.

## Public datasets

- **Primary:** `GWAS_CATALOG_SUMSTATS`, `EQTL_CATALOGUE_R8`, `PGS_CATALOG_EVALUATIONS`
- **Secondary:** `1000G_PHASE3`, `GEUVADIS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
