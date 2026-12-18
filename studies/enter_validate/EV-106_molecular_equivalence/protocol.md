# EV-106: Molecular Prediction Equivalence

- **Programme:** ENTER-VALIDATE (Phase 2, Priority `P1`, Manuscript `M3`)
- **Primary target:** `FMAP-R3 / ENTER-TWAS / ENTER-COLOC` (`enter-fmap`)
- **Primary inferential unit:** `held_out_donor` (target scale: 445)

## Research question

Can different gene prediction models generate statistically indistinguishable genetic predictions?

## Preregistered hypotheses

- H1: Predicted-expression covariance Sigma_Ehat = W^T R W exhibits non-trivial rank deficiency across cis-windows.
- H2: Combined molecular predictions can remain stable while individual gene attributions are non-identifiable.

## Public datasets

- **Primary:** `GEUVADIS`
- **Secondary:** `1000G_PHASE3`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
