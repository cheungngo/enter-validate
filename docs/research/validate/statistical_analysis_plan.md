---
document_id: DOC-RES-VAL-002
title: ENTER-VALIDATE Statistical Analysis Plan
status: experimental
---

# Statistical Analysis Plan

## Units of analysis

Inferential units are defined per study family (`registries/validation/endpoints.toml`): independent genomic regions for fine-mapping, locus/reference-panel clusters for matrix diagnostics, held-out donors for molecular prediction, score-family/panel clusters for PRS geometry, independent evaluation cohorts for PRS performance, independent study/cohort lineages for evidence integration, and adjudicated challenge cases for governance.

## Development, validation, and locked test splits

Where sufficient independent units exist, units are partitioned deterministically (40% development, 30% validation, 30% locked test) using `benchmarks/enter_validate/locked_test/partition_lock.py` with explicit disjointness checks and SHA-256 lock digests. `EV-401` (lipids) serves as the development/threshold domain and `EV-402` (hematological traits) serves as the locked held-out biological domain.

## Uncertainty, multiple testing, and zero-error bounds

- Report 95% confidence intervals via genomic block bootstrap or cohort cluster bootstrap (`benchmarks/enter_validate/endpoints/metrics.py`).
- Apply Holm step-down correction for confirmatory test families and Benjamini-Hochberg FDR for exploratory genomic scans.
- Report zero observed failures across $n$ independent cases with the one-sided 95% rule-of-three upper bound $p_{\mathrm{upper}} \approx 3/n$.

## Three-way decision evaluation and joint risk-coverage (v2.0)

`src/enter_validate/statistics/decision_eval.py` evaluates `Supported` / `Unsupported` / `Indeterminate` references against `Accept` / `Reject` / `Abstain` target decisions, jointly reporting `FSAR`, `FSRR`, `CAR`, `DecisionCoverage`, and `SelectiveDecisionRisk` with Wilson 95% confidence intervals.
