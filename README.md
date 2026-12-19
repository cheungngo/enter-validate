# ENTER-VALIDATE 3.0

Independent, executable, evidence-driven public-data scientific validation platform for [`cheungngo/enter-genomics`](https://github.com/cheungngo/enter-genomics).

> **Governing principle:** No scientific validation decision without evidence, no evidence without provenance, and no scientific conclusion beyond the demonstrated scope of that evidence.
> **ENTER-VALIDATE must be capable of discovering that ENTER-Genomics is wrong**, even when ENTER-Genomics produces numerically precise, internally consistent, statistically significant, and computationally reproducible results.

## Six core validation questions

1. **V1 — Computational correctness:** Does ENTER-Genomics calculate what it claims?
2. **V2 — Empirical reliability:** Does it behave reliably on open-access empirical genomic data?
3. **V3 — Statistical identification:** Does it distinguish identifiable from unidentifiable conclusions?
4. **V4 — External reproducibility:** Can results be independently reproduced across cohorts and environments?
5. **V5 — Scientific governance:** Does it prevent unsupported scientific, causal, or clinical interpretation?
6. **Meta-Validation (`EV-700`):** Can ENTER-VALIDATE itself detect incorrect scientific behavior?

Outcomes across `V1`–`V5` are never collapsed into a single benchmark score.

## What's new in ENTER-VALIDATE 3.0

- **Evidence-driven gate evaluation (Phase I):** Removed all hard-coded scientific completion Booleans from `tools/validation/evaluate_results.py`. Every `VAL-01`–`VAL-16` gate derives strictly from independently re-verified `EvidenceBundle`s (`src/enter_validate/evidence/`) carrying 17-field `EvidenceRecord`s (schema v2.0), `ExecutionWitness`es, SHA-256 artifact hashes, and cascading upstream dependency invalidation.
- **Explicit 10-state Validation State Machine & 9-value `ClaimVerdict` vocabulary:** Separates `PASSED`, `FAILED`, `INCONCLUSIVE`, `BLOCKED_DATA`, `BLOCKED_CAPABILITY`, `BLOCKED_COMPARATOR`, `INVALID_EVIDENCE`, `EXECUTION_ERROR`, `NOT_STARTED`, and `NOT_APPLICABLE`. Infrastructure readiness is strictly separated from scientific validation.
- **Complete 20/20 preregistration & tamper-evident lock (Phase II):** All 20 studies (`EV-101`–`EV-404`) have explicit primary endpoints, executable acceptance thresholds, uncertainty methods, applicability rules, and exclusion policies in `registries/validation/thresholds.toml`, frozen in `registries/validation/preregistration.lock.json`.
- **General-purpose study execution framework & `enter-validate` CLI (Phase III):** Unified `ValidationStudy` protocol, 20-study dispatcher (`src/enter_validate/execution/dispatcher.py`), 8 separated execution profiles (`unit`, `contract`, `governance`, `smoke`, `reference`, `empirical`, `locked`, `reproduction`), and exact exit codes `0`–`7`.
- **Comparator maturity `C0`–`C5` & full engine coverage (Phases IV & VI):** Unambiguous pinned comparator versions, 5 reference evidence types, and full coverage across all 7 core engines (`ENTER-Core`, `ENTER-LDSC`, `ENTER-MAGMA`, `ENTER-TWAS`, `ENTER-COLOC`, `ENTER-MR`, `CGR-Enter`) plus `ENTER-FMAP` and `ENTER-PRS`.
- **3×3 Statistical Decision Evaluation (Phase VII):** Computes `FSAR`, `FSRR`, `CAR`, `DecisionCoverage`, and `SelectiveDecisionRisk` with Wilson 95% CIs and joint risk–coverage classification (`src/enter_validate/statistics/decision_eval.py`).
- **36 EV-404 Governance Challenges with `G0`–`G4` evidence strength (Phase IX):** Expanded from `GOV-001`–`GOV-018` to `GOV-001`–`GOV-036`, explicitly classifying validator self-tests (`G0`) vs target component/integration/end-to-end enforcement (`G1`–`G3`).
- **Meta-Validation Suite (`tests/meta_validation/`, Phase X):** Verifies all 10 controlled non-empirical error-detection fixtures (`EV-701`–`EV-708`).
- **Three-Report Architecture & 11 CI Workflows (Phases XI–XII):** Separate Infrastructure Readiness, Scientific Validation (with non-collapsed `V1`–`V5` capability dashboard), and Independent Reproduction reports, plus 11 dedicated GitHub Actions workflows.

## Quickstart

```bash
# 1. Install target ENTER-Genomics monorepo
git clone --depth 1 https://github.com/cheungngo/enter-genomics.git ../enter-genomics
pip install --no-deps -e ../enter-genomics/packages/* -e ../enter-genomics

# 2. Install enter-validate 2.0
pip install -e ".[dev]"

# 3. Verify tests under standard Python and python -O
pytest tests/
python -O -m pytest tests/

# 4. Run CLI readiness, preregistration, governance, and study commands
enter-validate doctor
enter-validate registry verify
enter-validate studies audit --all
enter-validate run EV-404 --profile governance
enter-validate run EV-103 --profile reference
enter-validate release-audit
```

## CLI Exit Codes

| Exit code | Meaning |
|---:|---|
| `0` | Requested operation satisfied its declared requirements |
| `1` | Unexpected software failure |
| `2` | Infrastructure readiness failed |
| `3` | Scientific acceptance criteria failed |
| `4` | Scientific validation incomplete or blocked (`BLOCKED_DATA` / `BLOCKED_CAPABILITY` / `BLOCKED_COMPARATOR` / `INCONCLUSIVE`) |
| `5` | Invalid evidence or provenance |
| `6` | Independent reproduction failed |
| `7` | Preregistration violation |

## Repository layout

- `src/enter_validate/` — Core contracts & state machines (`contracts/`), formal v2.0 evidence model & integrity verification (`evidence/`), study execution dispatcher (`execution/`), preregistration lock (`registries/`), 3×3 statistical evaluation (`statistics/`), three-report generator (`reporting/`), and CLI (`cli/`).
- `schemas/` — 5 JSON Schemas (`study`, `evidence`, `execution`, `gate_result`, `validation_report`).
- `studies/enter_validate/` — All 20 preregistered studies (`EV-101_ld_equivalence` through `EV-404_governance`, 12 files each).
- `registries/validation/` — 17 TOML registries (`datasets`, `cohorts`, `dependencies`, `comparators`, `endpoints`, `thresholds`, `capabilities`, `protocols`, `hypotheses`, `multiplicity`, `applicability`, `exclusions`, `engine_coverage`, `scientific_claims`, `capability_dependencies`, `method_identities`, `validation_requirements`) + frozen `preregistration.lock.json`.
- `benchmarks/enter_validate/` — Independent mathematical references, Section 25/27 metrics, EV-107 claim adjudicator, EV-404 36 governance challenges (`GOV-001`–`GOV-036`), V1–V5 evaluator, and 40/30/30 locked partitioner.
- `tools/validation/` — 9 standalone CLI validation utilities.
- `tests/` — Core validation suite (`tests/test_enter_validate.py`) and Phase X meta-validation suite (`tests/meta_validation/test_meta_validation.py`).
- `docs/research/validate/` — Complete protocol, v2.0 architecture, statistical analysis plan, dataset eligibility, evidence hierarchy, meta-validation, CLI reference, limitations, and publication policy.
- `.github/workflows/` — 11 separated CI workflows for unit tests, `python -O`, schema validation, registry integrity, evidence integrity, governance, comparator contracts, regression, empirical validation, offline reproduction, and release audit.


## ENTER-VALIDATE 3.0 External Validation Programme

Version `3.0.0` extends the 20 core studies (`EV-101`–`EV-404`) with **40 preregistered external validation experiments (`EXT-101`–`EXT-805`)** across 8 programmes (A–H), **12 external release gates (`EXT-G01`–`EXT-G12`)**, **60 mandatory governance challenges (`GOV-001`–`GOV-060`)**, **15 cohort-lineage dependency families (`F01`–`F15`)**, an expanded **external dataset inventory (`D11`–`D30`)**, and **Phase 1 `INV-023`** mandatory gate-applicability enforcement.

- **Pre-executed Colab notebook**: `notebooks/enter_validate_3_0_external_validation.ipynb`
- **Live verified execution report**: `reports/enter_validate_3_0_execution_report.json`
- **External validation documentation**: `docs/research/external/external_validation_v3.md`
- **Live baseline status**: **22/40 `PASSED`** (`E1`/`E2` scope), **13/40 `BLOCKED_DATA`** (multi-GB cohorts / locked blood holdout `EXT-602` / Arm D `P3`), **2/40 `INCONCLUSIVE`** (multi-OS / release reproduction), **3/40 `NOT_STARTED`** (two-team human adjudication `EXT-205`, `EXT-303`, `EXT-803`); **10/12** external release gates passed; **60/60** governance challenges passed; **12/12 (100%)** validator error-detection families passed with **0%** false-alarm rate.
