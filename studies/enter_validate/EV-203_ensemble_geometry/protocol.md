# EV-203: Polygenic Ensemble Identifiability

- **Programme:** ENTER-VALIDATE (Phase 1, Priority `P0`, Manuscript `M4`)
- **Primary target:** `ENTER-PRS` (`enter-prs`)
- **Primary inferential unit:** `score_family_evaluation_panel_cluster` (target scale: 50)

## Research question

Can a combined polygenic prediction be stable while the individual contribution of its component scores remains unidentified?

## Preregistered hypotheses

- H1: Multi-score PGS matrices S exhibit collinearity and small singular values making ensemble weights non-identifiable.
- H2: assess_stacking_geometry detects 100% of exact redundant scores with 0 false component-uniqueness certifications.

## Public datasets

- **Primary:** `PGS_CATALOG_SCORES`, `1000G_PHASE3`
- **Secondary:** `1000G_30X`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
