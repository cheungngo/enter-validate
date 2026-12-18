# EV-303: Fine-Mapping Edge Reliability

- **Programme:** ENTER-VALIDATE (Phase 3, Priority `P1`, Manuscript `M2`)
- **Primary target:** `SHIELD-R4` (`enter-core`)
- **Primary inferential unit:** `locus_reference_panel_cluster` (target scale: 500)

## Research question

Can inconsistencies between association statistics and LD information be recognized at a sufficiently local level?

## Preregistered hypotheses

- H1: Local edge-level diagnostics localize consequential LD discrepancies better than locus-wide summaries alone.
- H2: Diagnostics distinguish data incompatibility from numerical error and biological heterogeneity.

## Public datasets

- **Primary:** `GEUVADIS`, `1000G_PHASE3`, `EQTL_CATALOGUE_R8`
- **Secondary:** `GWAS_CATALOG_SUMSTATS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
