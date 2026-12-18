# EV-102: Cross-Population Resolution and Identification Refinement

- **Programme:** ENTER-VALIDATE (Phase 1, Priority `P0`, Manuscript `M1`)
- **Primary target:** `FMAP-R1 / ENTER-DISCRIMINATE` (`enter-fmap`)
- **Primary inferential unit:** `genomic_block` (target scale: 3600)

## Research question

Can additional empirical population information resolve ambiguities that cannot be resolved within a single reference panel?

## Preregistered hypotheses

- H1: Stacked multi-population LD operators reduce empirical null-space dimension under a shared-effect model.
- H2: Negative controls (same-population additions, duplicated labels) produce zero false refinement certificates.

## Public datasets

- **Primary:** `1000G_PHASE3`
- **Secondary:** `1000G_30X`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
