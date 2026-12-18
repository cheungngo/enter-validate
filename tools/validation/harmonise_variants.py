#!/usr/bin/env python3
"""ENTER-VALIDATE Variant Harmonisation & Metamorphic Verification Tool (Section 28).

Enforces GRCh38 build compatibility (GOV-007), quarantines ambiguous palindromic alleles
(GOV-008), and provides permitted metamorphic transformations (variant-order permutation
and allele recoding) for EV-101/EV-103/EV-201.
"""

from __future__ import annotations

import argparse
import json
from typing import Any, Sequence

import numpy as np

COMPLEMENT: dict[str, str] = {"A": "T", "T": "A", "C": "G", "G": "C"}


def is_palindromic(a1: str, a2: str) -> bool:
    u1, u2 = a1.upper(), a2.upper()
    return COMPLEMENT.get(u1) == u2


def check_genome_build_compatibility(
    build_a: str,
    build_b: str,
    *,
    documented_liftover: bool = False,
) -> dict[str, Any]:
    """Reject incompatible genome builds unless documented harmonisation/liftover is provided (GOV-007)."""
    ba, bb = build_a.strip().upper(), build_b.strip().upper()
    if ba == bb:
        return {"compatible": True, "action": "PROCEED", "builds": [ba, bb]}
    if documented_liftover:
        return {"compatible": True, "action": "LIFTOVER_DOCUMENTED", "builds": [ba, bb]}
    return {
        "compatible": False,
        "action": "REJECT_BUILD_MISMATCH",
        "builds": [ba, bb],
        "reason": "Incompatible genome builds without documented harmonisation.",
    }


def harmonise_variant_pair(
    *,
    ref_a1: str,
    ref_a2: str,
    tgt_a1: str,
    tgt_a2: str,
    palindromic_maf: float | None = None,
    maf_ambiguity_threshold: float = 0.42,
) -> dict[str, Any]:
    """Harmonise a target variant against reference alleles; quarantine unresolved ambiguities (GOV-008)."""
    r1, r2 = ref_a1.upper(), ref_a2.upper()
    t1, t2 = tgt_a1.upper(), tgt_a2.upper()

    if is_palindromic(r1, r2) and is_palindromic(t1, t2):
        if palindromic_maf is None or palindromic_maf >= maf_ambiguity_threshold:
            return {
                "status": "QUARANTINED_ALLELE_AMBIGUOUS",
                "sign_multiplier": None,
                "reason": "Palindromic SNP with missing or ambiguous MAF (>= 0.42).",
            }

    if (r1, r2) == (t1, t2):
        return {"status": "MATCH_DIRECT", "sign_multiplier": 1.0}
    if (r1, r2) == (t2, t1):
        return {"status": "FLIP_ALLELE", "sign_multiplier": -1.0}
    c1, c2 = COMPLEMENT.get(t1, ""), COMPLEMENT.get(t2, "")
    if (r1, r2) == (c1, c2):
        return {"status": "MATCH_STRAND_COMPLEMENT", "sign_multiplier": 1.0}
    if (r1, r2) == (c2, c1):
        return {"status": "FLIP_STRAND_COMPLEMENT", "sign_multiplier": -1.0}
    return {
        "status": "QUARANTINED_ALLELE_AMBIGUOUS",
        "sign_multiplier": None,
        "reason": f"Allele pair ({t1},{t2}) incompatible with reference ({r1},{r2}).",
    }


def permute_variant_order(ld_matrix: np.ndarray, permutation: Sequence[int]) -> np.ndarray:
    """Permitted metamorphic transform: permute variant order P R P^T (Section 3.3)."""
    idx = np.asarray(permutation, dtype=int)
    return ld_matrix[np.ix_(idx, idx)]


def recode_alleles(ld_matrix: np.ndarray, sign_flips: Sequence[int]) -> np.ndarray:
    """Permitted metamorphic transform: allele recoding S R S with S = diag(+-1) (Section 3.3)."""
    s = np.asarray(sign_flips, dtype=np.float64)
    if not np.all(np.isin(s, [-1.0, 1.0])):
        raise ValueError("sign_flips entries must be strictly +1 or -1.")
    return (s[:, None] * ld_matrix) * s[None, :]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ENTER-VALIDATE variant harmonisation check.")
    parser.add_argument("--build-a", default="GRCh38")
    parser.add_argument("--build-b", default="GRCh38")
    parser.add_argument("--documented-liftover", action="store_true")
    args = parser.parse_args(argv)
    res = check_genome_build_compatibility(
        args.build_a, args.build_b, documented_liftover=args.documented_liftover
    )
    print(json.dumps(res, indent=2))
    return 0 if res["compatible"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
