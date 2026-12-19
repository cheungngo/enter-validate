# ENTER-VALIDATE 3.0 — External Validation Architecture & Live Baseline Results (`DOC-RES-EXT-001`)

**Programme Version:** `3.0.0`  
**Standing Invariants:** `BAR_INCREMENT = 0` · Public-only cohorts (`A0`–`A2`) · Zero synthetic genomic data · Zero automatic scientific passes · Non-collapsed `V1`–`V5` + Meta-Validation

## 1. Architectural Upgrades (v2.0.0 → v3.0.0)
- **Phase 0 & Phase 1 Evidence Integrity**: Added `ExecutionRole` (`TARGET`, `INDEPENDENT_REFERENCE`, `COMPARATOR`, `ENDPOINT_EVALUATOR`, `EVIDENCE_VERIFIER`, `INDEPENDENT_REPRODUCTION`), `GateApplicability` (`REQUIRED`, `CONDITIONAL`, `NOT_APPLICABLE`), and **INV-023** enforcement so any incomplete `REQUIRED` gate strictly forbids `ValidationOutcome.PASSED`.
- **40 External Validation Experiments (`EXT-101`–`EXT-805`)**: Registered across 8 experimental programmes (A–H) in `registries/external/experiments.toml` and `studies/external/`, frozen under SHA-256 `registries/external/preregistration.lock.json`, with six explicit validation levels (`E1`–`E6`) and six reproducibility levels (`R0`–`R5`).
- **Expanded External Dataset Inventory (`D11`–`D30`)**: Classified by access (`A0`–`A7`), scientific independence (`I0`–`I6`), and dataset readiness (`D0`–`D8`) in `registries/external/external_datasets.toml`, plus 15 documented cohort-dependency families (`F01`–`F15`) in `registries/external/cohort_dependencies.toml`.
- **60 Mandatory Governance Challenges (`GOV-001`–`GOV-060`)**: Preserves all 36 `EV-404` challenges and adds 24 live external evidence-based challenges across duplicate evidence, cohort overlap, outcome-free prediction transfer, missingness vs. negative evidence, statistical vs. causal attribution, and external validity overstatement.
- **Statistical Agreement & Zero-Failure Bounds**: Added `src/enter_validate/statistics/agreement.py` (`AE`, `RE`, `RMSE`, `Bias`, tolerance agreement, exact one-sided 95% upper bound $p_{\text{upper}} = 1 - 0.05^{1/n}$, and Evidence Inflation $EI$).

## 2. Live Executed Baseline Results (`reports/enter_validate_3_0_execution_report.json`)
Executed against `cheungngo/enter-genomics` (`6ac2abd`) and live public APIs (**PGS Catalog**, **GWAS Catalog v2**, **Zenodo**) via `notebooks/enter_validate_3_0_external_validation.ipynb`:

| Programme / Suite | Executed Scope | Verified Result |
|---|---|---|
| Programme A (`EXT-101`, `103`, `105`, `801`) | 120 structured matrices vs. independent SVD+QR+eigh | **100/100 (100%)** rank agreement, **100/100 (100%)** unusable detection, **0** silent repairs, **40/40** permutation invariance, **20/20** cross-engine agreement |
| Programme D (`EXT-401`–`405`) | Live PGS Catalog REST API (13 lipid models, 57 perf records) | **13/13** model identities verified (`P1`/`P2`), exact TV bounds (`max AE < 1e-12`), Arm D (`P3` individual outcomes) strictly **`BLOCKED_DATA`** |
| Programmes E & F (`EXT-502`, `605`, `D13`–`D30`) | 15 dependency families (`F01`–`F15`) + 8 live GWAS/Zenodo archives | **15/15** dependent families flagged (`EI` reduced **2.07× → 1.00×**), **8/8** public archives verified live (`D2`), locked blood holdout (`EXT-602`) strictly **`BLOCKED_DATA`** |
| Programme G (`EXT-701`–`705`) | 60 mandatory governance challenges + 3×3 decision evaluation | **60/60 PASSED** (exact 95% upper bound = **4.87%**), `FSAR=0.000`, `FSRR=0.000`, `CAR=1.000`, `Coverage=0.639`, `SelectiveRisk=0.000` |
| Programme H (`EXT-804`) | 12 controlled error families + 6 valid controls | **12/12 (100%)** error detection, **0%** false-alarm rate |
| **40-Experiment Reconciliation** | `EXT-101`–`EXT-805` | **22 `PASSED`** (`E1`/`E2`), **13 `BLOCKED_DATA`**, **2 `INCONCLUSIVE`**, **3 `NOT_STARTED`** |
| **External Release Gates** | `EXT-G01`–`EXT-G12` | **10/12 `PASSED`**, `EXT-G09` **`BLOCKED_DATA`**, `EXT-G11` **`NOT_STARTED`** |

## 3. Running Multi-GB Public Cohorts in Google Colab
Open `notebooks/enter_validate_3_0_external_validation.ipynb` in Google Colab, mount Google Drive, and set `RUN_HEAVY_COHORT_DOWNLOADS = True` in Cell 11 to acquire and SHA-256 lock `HGDP`, `BBJ`, `KCPS2`, `KoGES`, `TWB`, `GLGC`, `BCX`, `MAGE`, and `eQTLGen` for the 13 `BLOCKED_DATA` empirical arms.
