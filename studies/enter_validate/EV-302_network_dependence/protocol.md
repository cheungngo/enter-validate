# EV-302: Evidence Network Dependence

- **Programme:** ENTER-VALIDATE (Phase 3, Priority `P1`, Manuscript `M5`)
- **Primary target:** `SHIELD-R2 / SHIELD-R7` (`enter-magma`)
- **Primary inferential unit:** `independent_study_or_cohort_lineage` (target scale: 100)

## Research question

Does the evidence integration system distinguish multiple analyses from multiple independent observations?

## Preregistered hypotheses

- H1: EvidenceGraph preserves missing overlap edges as UNKNOWN_DEPENDENCE and detects shared-donor/multi-method reuse.
- H2: Zero fabricated independent replications occur across adjudicated dependency cases.

## Public datasets

- **Primary:** `GWAS_CATALOG_SUMSTATS`, `EQTL_CATALOGUE_R8`, `GTEX_V8_PUBLIC_SUMSTATS`, `PGS_CATALOG_EVALUATIONS`
- **Secondary:** `1000G_PHASE3`, `1000G_30X`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
