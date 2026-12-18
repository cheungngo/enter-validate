# EV-402: Public Hematological Genomics Benchmark

- **Programme:** ENTER-VALIDATE (Phase 4, Priority `P1`, Manuscript `M6`)
- **Primary target:** `All engines` (`enter-genomics`)
- **Primary inferential unit:** `independent_study_or_cohort_lineage` (target scale: 8)

## Research question

Does the frozen ENTER-Genomics validation framework generalize to an independent hematological biological domain?

## Preregistered hypotheses

- H1: Frozen thresholds from EV-401 transfer to 8 hematological traits across blood and immune eQTL contexts (BLUEPRINT, GENCORD, GEUVADIS).
- H2: Cross-trait and cell-type evidence dependence is accounted for without overcounting.

## Public datasets

- **Primary:** `GWAS_CATALOG_SUMSTATS`, `EQTL_CATALOGUE_R8`, `GEUVADIS`, `1000G_PHASE3`
- **Secondary:** `GTEX_V8_PUBLIC_SUMSTATS`, `PGS_CATALOG_SCORES`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
