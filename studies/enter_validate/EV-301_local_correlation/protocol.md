# EV-301: Local Genetic Correlation Reliability

- **Programme:** ENTER-VALIDATE (Phase 3, Priority `P1`, Manuscript `M6`)
- **Primary target:** `SHIELD-R1` (`enter-ldsc`)
- **Primary inferential unit:** `independent_genomic_region` (target scale: 2000)

## Research question

When does local genetic correlation become unreliable because local genetic information is insufficient or numerically unstable?

## Preregistered hypotheses

- H1: Weak local heritability denominators destabilize local genetic correlation estimates r_g.
- H2: SHIELD-R1 diagnostics abstain when local heritability support is insufficient.

## Public datasets

- **Primary:** `GWAS_CATALOG_SUMSTATS`, `1000G_PHASE3`
- **Secondary:** `1000G_30X`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
