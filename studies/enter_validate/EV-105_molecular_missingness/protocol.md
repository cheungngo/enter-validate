# EV-105: Missingness-Honest Molecular Evidence

- **Programme:** ENTER-VALIDATE (Phase 2, Priority `P0`, Manuscript `M3`)
- **Primary target:** `FMAP-R3` (`enter-fmap`)
- **Primary inferential unit:** `independent_genomic_region` (target scale: 500)

## Research question

Does explicit molecular evidence missingness prevent unsupported gene prioritisation?

## Preregistered hypotheses

- H1: Typed missingness prevents silent zero-imputation and conversion of missing evidence into negative evidence.
- H2: Complete missingness provenance is preserved across all 9 missingness categories.

## Public datasets

- **Primary:** `EQTL_CATALOGUE_R8`, `GTEX_V8_PUBLIC_SUMSTATS`
- **Secondary:** `GEUVADIS`, `GWAS_CATALOG_SUMSTATS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
