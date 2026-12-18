# EV-304: Spectral and Transfer Certification

- **Programme:** ENTER-VALIDATE (Phase 1, Priority `P0`, Manuscript `M2`)
- **Primary target:** `SHIELD-R5 / SHIELD-R6` (`enter-core`)
- **Primary inferential unit:** `locus_reference_panel_cluster` (target scale: 1000)

## Research question

Can common mathematical certification components be applied consistently across different genomic problems?

## Preregistered hypotheses

- H1: Identical mathematical matrices yield invariant rank, inertia, PSD, condition number, and effective dimension across LD, molecular, and PRS domains.
- H2: Transfer certification consistently separates feature shift from joint-distribution shift.

## Public datasets

- **Primary:** `1000G_PHASE3`, `GEUVADIS`, `PGS_CATALOG_SCORES`
- **Secondary:** `GWAS_CATALOG_SUMSTATS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
