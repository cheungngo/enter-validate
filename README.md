# ENTER-VALIDATE

Standalone public-data, falsification-first empirical validation programme for [`cheungngo/enter-genomics`](https://github.com/cheungngo/enter-genomics).

## Central research question

> Can ENTER-Genomics reliably distinguish scientifically identifiable conclusions from computationally plausible but unsupported conclusions under realistic genomic data conditions?

## Scope & invariants

- **20 studies**: 16 primary empirical studies (`EV-101`–`EV-304`) + 4 integrated validation studies (`EV-401`–`EV-404`).
- **5 non-collapsed validation dimensions**: `V1` (Computational correctness), `V2` (Empirical reliability), `V3` (Statistical identification), `V4` (External reproducibility), `V5` (Scientific governance).
- **6 evidence levels (`E0`–`E5`)** & **16 validation gates (`VAL-01`–`VAL-16`)**: `BLOCKED_DATA` and `BLOCKED_CAPABILITY` are never reported as `PASSED`.
- **Public-only data policy**: Open-access datasets `D01`–`D10` only; zero controlled-access cohorts, zero synthetic genomic data, zero automatic experimental promotion (`BAR_INCREMENT = 0`, `ADR-005`).
- **`python -O` safe**: All scientific guards use explicit runtime checks, never bare `assert`.

## Quickstart

```bash
# 1. Install target ENTER-Genomics monorepo
git clone --depth 1 https://github.com/cheungngo/enter-genomics.git ../enter-genomics
pip install --no-deps -e ../enter-genomics/packages/* -e ../enter-genomics

# 2. Install enter-validate
pip install -e ".[dev]"

# 3. Verify tests under standard Python and python -O
pytest tests/
python -O -m pytest tests/

# 4. Run EV-404 governance challenges (GOV-001..GOV-018) and programme evaluator
python tools/validation/run_reference.py --mode governance
python tools/validation/evaluate_results.py
```

## Repository layout

- `src/enter_validate/` — Core contracts, dataset access policy, and `VAL-01`–`VAL-16` gate evaluator.
- `studies/enter_validate/` — All 20 preregistered studies (`EV-101_ld_equivalence` through `EV-404_governance`, 12 files each).
- `registries/validation/` — 7 TOML registries (`datasets`, `cohorts`, `dependencies`, `comparators`, `endpoints`, `thresholds`, `capabilities`).
- `benchmarks/enter_validate/` — Independent mathematical references, Section 25/27 metrics, EV-107 claim adjudicator, EV-404 18 governance challenges, V1–V5 evaluator, and 40/30/30 locked partitioner.
- `tools/validation/` — 9 CLI tools for public acquisition, SHA-256 verification, access auditing, harmonisation, empirical LD, partitioning, overlap graphs, reference runs, and evaluation.
- `docs/research/validate/` — Protocol, statistical analysis plan, dataset eligibility, evidence hierarchy, limitations, and publication policy.
- `reports/enter_validate_pilot_report.json` — Live open-access PGS Catalog (`PGS005000`) pilot and EV-404 governance verification output.
