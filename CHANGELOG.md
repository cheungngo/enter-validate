# Changelog

## 2.0.0 — 2026-12-18

- **Phase I (Evidence Architecture):** Removed hard-coded scientific Booleans from `tools/validation/evaluate_results.py`; introduced formal v2.0 `EvidenceRecord`, `ExecutionWitness`, `EvidenceBundle`, 10 integrity rules, cascading dependency invalidation, and evidence-derived `VAL-01`–`VAL-16` evaluation.
- **Phase II & VI (Preregistration & Engine Coverage):** Expanded `thresholds.toml` to 20/20 studies, added 10 preregistration/coverage TOML registries covering all 7 core engines + experimental packages, and froze SHA-256 `preregistration.lock.json`.
- **Phase III & IV (Execution Framework, Comparators & CLI):** Added `ValidationStudy` protocol, 20-study dispatcher across 8 profiles, `C0`–`C5` comparator maturity registry, and `enter-validate` CLI with exit codes `0`–`7`.
- **Phase VII (Statistical Validation):** Added 3×3 decision evaluation (`FSAR`, `FSRR`, `CAR`, `DecisionCoverage`, `SelectiveDecisionRisk`) with Wilson 95% CIs and joint risk–coverage classification.
- **Phase IX (Governance Redesign):** Expanded EV-404 from 18 to 36 challenges (`GOV-001`–`GOV-036`) with `G0`–`G4` evidence strength classes.
- **Phase X (Meta-Validation):** Added `tests/meta_validation/` verifying all 10 controlled non-empirical error-detection fixtures (`EV-701`–`EV-708`).
- **Phase XI & XII (Reporting & CI):** Added three-report architecture (Readiness, Scientific Validation, Independent Reproduction), 5 JSON Schemas, and 11 GitHub Actions workflows.

## 0.1.0 — 2026-12-18

- Initial standalone ENTER-VALIDATE repository with 20 preregistered studies (`EV-101`–`EV-404`), 7 registries, 9 CLI tools, and 18 governance challenges (`GOV-001`–`GOV-018`).
