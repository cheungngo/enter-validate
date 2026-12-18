# EV-204: Published PRS Performance Transportability

- **Programme:** ENTER-VALIDATE (Phase 2, Priority `P1`, Manuscript `M4`)
- **Primary target:** `ENTER-PRS` (`enter-prs`)
- **Primary inferential unit:** `independent_evaluation_cohort` (target scale: 200)

## Research question

Can published PRS performance be evaluated without confusing population differences, training overlap and incompatible evaluation designs?

## Preregistered hypotheses

- H1: Published PGS evaluations separate cleanly into comparable, conditionally comparable, incompatible, and overlapping classes.
- H2: Incompatible metrics (incremental R2, total R2, AUROC, OR/SD, HR/SD) are never combined.

## Public datasets

- **Primary:** `PGS_CATALOG_EVALUATIONS`, `PGS_CATALOG_SCORES`
- **Secondary:** None

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
