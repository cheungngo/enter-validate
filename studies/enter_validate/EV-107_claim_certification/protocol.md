# EV-107: ENTER-Cert Empirical Claim Certification

- **Programme:** ENTER-VALIDATE (Phase 1, Priority `P0`, Manuscript `M5`)
- **Primary target:** `FMAP-R4` (`enter-fmap`)
- **Primary inferential unit:** `adjudicated_challenge_case` (target scale: 2000)

## Research question

Can ENTER-Cert correctly distinguish verified evidence, contradicted claims and insufficient evidence?

## Preregistered hypotheses

- H1: ENTER-Cert achieves zero unsupported causal, clinical, or independent-replication certifications across 2,000 claim records.
- H2: Deterministic mathematical/contractual rules achieve 100% agreement and dual reviewers achieve Cohen's kappa >= 0.80.

## Public datasets

- **Primary:** `1000G_PHASE3`, `EQTL_CATALOGUE_R8`, `GWAS_CATALOG_SUMSTATS`
- **Secondary:** `PGS_CATALOG_EVALUATIONS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
