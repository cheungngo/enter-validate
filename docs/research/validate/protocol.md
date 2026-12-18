---
document_id: DOC-RES-VAL-001
title: ENTER-VALIDATE Empirical Validation Protocol
status: experimental
---

# ENTER-VALIDATE: Public-Data Empirical Validation Protocol

ENTER-VALIDATE is a falsification-first empirical validation programme for `enter-genomics` (20 studies: `EV-101` through `EV-404`) evaluated exclusively on open-access public genomic datasets (`D01`–`D10`) with zero synthetic genomic data and strict `ADR-005` quarantine (`BAR_INCREMENT = 0`).

## Central research question

Can ENTER-Genomics reliably distinguish scientifically identifiable conclusions from computationally plausible but unsupported conclusions under realistic genomic data conditions?

## Five independent validation dimensions

- **V1 (Computational correctness):** Independent mathematical/numerical reference verification.
- **V2 (Empirical reliability):** Behaviour on real public genomic datasets.
- **V3 (Statistical identification):** Recognition of observational equivalence, rank deficiency, and sensitivity.
- **V4 (External reproducibility):** Reproducibility across independent empirical cohorts.
- **V5 (Scientific governance):** Claim audits, provenance checks, and fail-closed invariants (`GOV-001`–`GOV-018`).

Outcomes across V1–V5 are reported separately and never collapsed into a single benchmark score.

## Programme validation gates

Supplementing Platform Gates A–P, ENTER-VALIDATE defines 16 validation gates (`VAL-01` through `VAL-16`) with eight explicit states (`NOT_STARTED`, `BLOCKED_DATA`, `BLOCKED_CAPABILITY`, `EXECUTED`, `PASSED`, `FAILED`, `INDETERMINATE`, `NOT_APPLICABLE`). A blocked capability or missing dataset is never reported as `PASSED`.

## ENTER-VALIDATE 2.0 Upgrades

See `architecture_v2.md`, `meta_validation.md`, and `cli_reference.md` for the evidence-driven gate evaluator, 10-state outcome machine, 36 EV-404 governance challenges (`G0`–`G4`), 20/20 preregistered thresholds, and `EV-700` meta-validation suite.
