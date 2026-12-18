---
document_id: DOC-RES-VAL-003
title: ENTER-VALIDATE Dataset Eligibility Policy
status: experimental
---

# Public Dataset Eligibility Policy

All datasets are registered in `registries/validation/datasets.toml` and verified programmatically by `tools/validation/verify_access.py`.

## Permitted public resources (`D01`–`D10`)

- Open-access individual genotypes (`1000 Genomes Phase 3`, `1000 Genomes 30x GRCh38`).
- Open-access matched genotype and expression (`GEUVADIS / QTS000013`).
- Public molecular QTL summary statistics and fine-mapping outputs (`eQTL Catalogue Release 8`, `GTEx v8 public summary statistics`).
- Public GWAS summary statistics and harmonisation metadata (`NHGRI-EBI GWAS Catalog`).
- Public polygenic score weights and published evaluation metadata (`PGS Catalog`).

## Excluded resources

Controlled-access individual-level cohorts (UK Biobank, All of Us, dbGaP, FinnGen, GTEx individual genotypes), proprietary reference panels, data requiring application or author permission, and synthetic genotypes/phenotypes or invented causal architectures are strictly excluded.

## Permitted empirical transformations

Cohort splitting, bootstrap resampling, variant masking, reference-panel substitution, sample-size subsampling, variant-order permutation, and allele recoding are permitted when retaining `parent_dataset_id` and never counted as independent replications.
