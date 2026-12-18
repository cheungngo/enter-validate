# EV-103: Numerical Quarantine Using Empirical LD Matrices

- **Programme:** ENTER-VALIDATE (Phase 1, Priority `P0`, Manuscript `M2`)
- **Primary target:** `FMAP-R2` (`enter-fmap`)
- **Primary inferential unit:** `locus_reference_panel_cluster` (target scale: 10000)

## Research question

Can ENTER-FMAP detect numerical conditions under which genomic inference should be withheld?

## Preregistered hypotheses

- H1: Empirical LD matrices exhibit near-singularity, rank deficiency, exact redundancy, and finite-precision sensitivity.
- H2: ENTER-FMAP detects unusable numerical conditions with zero silent repair or failure-to-zero conversion.

## Public datasets

- **Primary:** `1000G_PHASE3`, `1000G_30X`
- **Secondary:** `GEUVADIS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
