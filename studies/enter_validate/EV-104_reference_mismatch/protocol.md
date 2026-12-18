# EV-104: Reference-Panel Mismatch

- **Programme:** ENTER-VALIDATE (Phase 2, Priority `P0`, Manuscript `M2`)
- **Primary target:** `FMAP-R2 / SHIELD-R4` (`enter-fmap`)
- **Primary inferential unit:** `locus_reference_panel_cluster` (target scale: 1000)

## Research question

Can external LD-reference incompatibility be detected before it produces misleading fine-mapping conclusions?

## Preregistered hypotheses

- H1: External reference LD mismatch degrades PIP agreement and credible-set Jaccard similarity across arms A-G.
- H2: Pre-flight diagnostics achieve AUROC >= 0.85 for consequential mismatch without label-only rules.

## Public datasets

- **Primary:** `GEUVADIS`, `1000G_PHASE3`, `1000G_30X`
- **Secondary:** `EQTL_CATALOGUE_R8`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
