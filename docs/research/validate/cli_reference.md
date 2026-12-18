---
document_id: DOC-RES-VAL-009
title: ENTER-VALIDATE 2.0 CLI Reference
status: experimental
---

# `enter-validate` CLI Reference

## Commands

- `enter-validate doctor` — Inspect validation infrastructure readiness.
- `enter-validate registry verify` — Verify all 17 TOML registries and `preregistration.lock.json`.
- `enter-validate studies audit --all` — Audit all 20 registered studies and thresholds.
- `enter-validate protocol freeze [--amendment "..."]` — Freeze SHA-256 preregistration lock.
- `enter-validate inspect <STUDY_ID>` — Inspect one study's datasets, thresholds, and comparator maturity.
- `enter-validate run <STUDY_ID | --all> --profile <unit|contract|governance|smoke|reference|empirical|locked|reproduction>` — Execute study and emit verified `EvidenceBundle`.
- `enter-validate evaluate <STUDY_ID> --run-id <RUN_ID>` — Re-verify evidence bundle against frozen preregistration.
- `enter-validate evidence verify --study-id <STUDY_ID> --run-id <RUN_ID>` — Check all 10 evidence integrity rules.
- `enter-validate report [--programme]` — Generate structured readiness/validation report.
- `enter-validate audit-readiness` — Generate Infrastructure Readiness Report.
- `enter-validate reproduce --study-id <STUDY_ID> --run-id <RUN_ID> --offline` — Offline reproduction check.
- `enter-validate release-audit` — Run full readiness + EV-404 governance + scientific validation report.

## Exit codes (`0`–`7`)

`0` OK · `1` Unexpected error · `2` Readiness failed · `3` Scientific acceptance failed · `4` Incomplete/blocked · `5` Invalid evidence · `6` Reproduction failed · `7` Preregistration violation.
