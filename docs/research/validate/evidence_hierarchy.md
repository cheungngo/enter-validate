---
document_id: DOC-RES-VAL-004
title: ENTER-VALIDATE Evidence Hierarchy
status: experimental
---

# Evidence Hierarchy

ENTER-VALIDATE classifies empirical validation evidence into six levels:

| Level | Evidence type | Permitted interpretation |
|---|---|---|
| `E0` | Contract and schema verification | Software compliance |
| `E1` | Mathematical and numerical verification using empirical matrices | Computational correctness |
| `E2` | Reproduction of published empirical analyses | Reference consistency |
| `E3` | Independent cohort evaluation | Empirical reproducibility |
| `E4` | Orthogonal experimental evidence | Biological corroboration |
| `E5` | Prospective or clinically validated evidence | Outside this programme |

No study automatically promotes `E0`–`E4` evidence into causal (`INV-007`) or clinical (`INV-008`) claims, nor promotes experimental packages out of `ADR-005` quarantine (`BAR_INCREMENT = 0`).
