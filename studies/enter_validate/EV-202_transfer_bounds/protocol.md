# EV-202: Bounded-Loss Distributional Shift

- **Programme:** ENTER-VALIDATE (Phase 2, Priority `P0`, Manuscript `M4`)
- **Primary target:** `SHIELD-R3 / SHIELD-R6` (`enter-prs`)
- **Primary inferential unit:** `held_out_donor` (target scale: 445)

## Research question

Can ENTER-PRS correctly distinguish feature-distribution shift from predictive-risk transfer?

## Preregistered hypotheses

- H1: Arm A (1000G + PGS weights) withholds unsupported disease-risk bounds because joint TV(P^T_XY, P^S_XY) is unavailable.
- H2: Arm B (GEUVADIS matched expression) directly verifies |R_T(f) - R_S(f)| <= B * TV(P^T_XY, P^S_XY).

## Public datasets

- **Primary:** `PGS_CATALOG_SCORES`, `1000G_PHASE3`, `GEUVADIS`
- **Secondary:** `PGS_CATALOG_EVALUATIONS`

## Governance constraints

- Exclusively open-access public data (`public_only = true`, zero synthetic genomic data).
- `BAR_INCREMENT = 0`; `ADR-005` experimental quarantine preserved.
- Missing evidence is typed (`MISS != 0.0`) and never coerced to `0.0`.
