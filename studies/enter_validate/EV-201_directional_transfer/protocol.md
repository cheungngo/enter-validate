# EV-201: Directional Polygenic Score Transfer

- **Programme:** ENTER-VALIDATE (Phase 2, Priority `P0`, Manuscript `M4`)
- **Primary target:** `SHIELD-R3` (`enter-prs`)
- **Primary inferential unit:** `score_family_evaluation_panel_cluster` (target scale: 1000)

## Research question

Can ENTER-PRS represent directional cross-population polygenic score transfer without symmetric or outcome-free overclaiming?

## Preregistered hypotheses

- H1: Ordered 5x4=20 directional comparisons per score preserve asymmetric contract semantics.
- H2: 1000G genotype distributions alone never certify disease prediction accuracy.

## Public datasets

- **Primary:** `PGS_CATALOG_SCORES`, `1000G_PHASE3`, `1000G_30X`
- **Secondary:** `PGS_CATALOG_EVALUATIONS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
