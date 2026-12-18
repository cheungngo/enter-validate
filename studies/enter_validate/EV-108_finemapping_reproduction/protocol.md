# EV-108: Empirical Fine-Mapping Reproduction

- **Programme:** ENTER-VALIDATE (Phase 2, Priority `P1`, Manuscript `M3`)
- **Primary target:** `ENTER-FMAP` (`enter-fmap`)
- **Primary inferential unit:** `independent_genomic_region` (target scale: 1000)

## Research question

Can ENTER-FMAP faithfully represent, audit and independently evaluate published fine-mapping results?

## Preregistered hypotheses

- H1: Mode A ingestion preserves variant identity, PIPs, and study metadata with zero silent variant drop.
- H2: Mode C remains explicitly BLOCKED_CAPABILITY until experimental estimators are implemented.

## Public datasets

- **Primary:** `EQTL_CATALOGUE_FINEMAP`, `EQTL_CATALOGUE_R8`
- **Secondary:** `GEUVADIS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
