# EV-101: Real-LD Observational Equivalence

- **Programme:** ENTER-VALIDATE (Phase 1, Priority `P0`, Manuscript `M1`)
- **Primary target:** `FMAP-R1` (`enter-fmap`)
- **Primary inferential unit:** `genomic_block` (target scale: 3600)

## Research question

How frequently do real genomic observations fail to distinguish between different variant-level explanations?

## Preregistered hypotheses

- H1: Real LD matrices contain substantial observational ambiguity.
- H2: High posterior inclusion probability does not necessarily imply unique statistical identification.
- H3: ENTER-FMAP can distinguish exact equivalence from approximate similarity.
- H4: Identification-aware summaries are more scientifically defensible than unconditional single-variant rankings.

## Public datasets

- **Primary:** `1000G_PHASE3`, `1000G_30X`
- **Secondary:** `GEUVADIS`, `EQTL_CATALOGUE_R8`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
