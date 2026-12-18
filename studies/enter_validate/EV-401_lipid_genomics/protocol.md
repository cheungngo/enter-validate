# EV-401: Public Lipid Genomics Benchmark

- **Programme:** ENTER-VALIDATE (Phase 4, Priority `P1`, Manuscript `M6`)
- **Primary target:** `All engines` (`enter-genomics`)
- **Primary inferential unit:** `independent_study_or_cohort_lineage` (target scale: 10)

## Research question

What proportion of lipid genomic claims retain their interpretation after dataset, LD, tissue, missingness, dependence, and identification audits?

## Preregistered hypotheses

- H1: End-to-end lipid integration across 10 prespecified loci (LDLR, PCSK9, APOB, APOE, CETP, LPL, SORT1, ANGPTL3, ABCG5, ABCG8) preserves quarantine of experimental outputs.
- H2: Identification and dependence auditing reduces unsupported claims without suppressing reproducible signals.

## Public datasets

- **Primary:** `GWAS_CATALOG_SUMSTATS`, `EQTL_CATALOGUE_R8`, `GTEX_V8_PUBLIC_SUMSTATS`, `PGS_CATALOG_SCORES`, `1000G_PHASE3`
- **Secondary:** `PGS_CATALOG_EVALUATIONS`, `GWAS_CATALOG_HARMONISATION`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
