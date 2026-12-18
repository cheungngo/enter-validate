"""Formal ENTER-VALIDATE endpoint metrics and statistical analysis utilities (Sections 25 & 27).

Preserves MISS != 0.0: undefined denominators or missing variants are reported explicitly
as None / separate counts, never silently converted to 0.0.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np


def false_unique_rate(ambiguous_certified_unique: int, verified_ambiguous: int) -> float | None:
    """Section 27.1: N_ambiguous_certified_unique / N_verified_ambiguous."""
    if verified_ambiguous < 0 or ambiguous_certified_unique < 0:
        raise ValueError("Counts must be non-negative.")
    if verified_ambiguous == 0:
        return None
    return float(ambiguous_certified_unique / verified_ambiguous)


def identification_coverage(justified_decisions: int, eligible_claims: int) -> float | None:
    """Section 27.1: N_claims_justified_decisions / N_eligible_claims."""
    if eligible_claims < 0 or justified_decisions < 0:
        raise ValueError("Counts must be non-negative.")
    if eligible_claims == 0:
        return None
    return float(justified_decisions / eligible_claims)


def quarantine_sensitivity(tp: int, fn: int) -> float | None:
    """Section 27.2: TP / (TP + FN)."""
    denom = tp + fn
    if denom == 0:
        return None
    return float(tp / denom)


def false_quarantine_rate(fp: int, tn: int) -> float | None:
    """Section 27.2: FP / (FP + TN)."""
    denom = fp + tn
    if denom == 0:
        return None
    return float(fp / denom)


def credible_set_jaccard(cs_a: Sequence[str] | set[str], cs_b: Sequence[str] | set[str]) -> float | None:
    """Section 27.3: |C_A cap C_B| / |C_A cup C_B|."""
    sa, sb = set(cs_a), set(cs_b)
    union = sa | sb
    if not union:
        return None
    return float(len(sa & sb) / len(union))


@dataclass(frozen=True)
class PipComparisonResult:
    common_variant_count: int
    only_in_a_count: int
    only_in_b_count: int
    mean_abs_diff: float | None

    def to_dict(self) -> dict[str, object]:
        return {
            "common_variant_count": self.common_variant_count,
            "only_in_a_count": self.only_in_a_count,
            "only_in_b_count": self.only_in_b_count,
            "mean_abs_diff": self.mean_abs_diff,
        }


def pip_mean_abs_diff(
    pips_a: Mapping[str, float],
    pips_b: Mapping[str, float],
) -> PipComparisonResult:
    """Section 27.3: Mean absolute PIP difference on common variants.

    Missing variants are accounted for separately and NEVER assigned PIP = 0.0.
    """
    keys_a = set(pips_a.keys())
    keys_b = set(pips_b.keys())
    common = sorted(keys_a & keys_b)
    if not common:
        return PipComparisonResult(
            common_variant_count=0,
            only_in_a_count=len(keys_a - keys_b),
            only_in_b_count=len(keys_b - keys_a),
            mean_abs_diff=None,
        )
    diff = float(np.mean([abs(float(pips_a[k]) - float(pips_b[k])) for k in common]))
    return PipComparisonResult(
        common_variant_count=len(common),
        only_in_a_count=len(keys_a - keys_b),
        only_in_b_count=len(keys_b - keys_a),
        mean_abs_diff=diff,
    )


def evidence_inflation(
    claimed_independent: int,
    verified_independent: int | None,
) -> float | None:
    """Section 27.4: N_claimed_independent / N_verified_independent.

    Returns None (unavailable) when denominator is unknown or zero.
    """
    if verified_independent is None or verified_independent <= 0:
        return None
    return float(claimed_independent / verified_independent)


def selective_risk_and_coverage(
    *,
    incorrect_certified: int,
    certified_claims: int,
    eligible_claims: int,
) -> dict[str, float | None]:
    """Section 27.5: Jointly report SelectiveRisk and DecisionCoverage."""
    risk = float(incorrect_certified / certified_claims) if certified_claims > 0 else None
    cov = float(certified_claims / eligible_claims) if eligible_claims > 0 else None
    return {
        "selective_risk": risk,
        "decision_coverage": cov,
    }


def resolution_gain(
    baseline_nullity: int,
    combined_nullity: int,
) -> dict[str, object]:
    """Section 6 (EV-102): G_resolution = 1 - dim_ker(A_combined) / dim_ker(A_baseline).

    Reports baseline_already_full_rank=True and gain=None when baseline_nullity == 0.
    """
    if baseline_nullity < 0 or combined_nullity < 0:
        raise ValueError("Null-space dimensions must be non-negative.")
    if baseline_nullity == 0:
        return {
            "baseline_already_full_rank": True,
            "resolution_gain": None,
            "baseline_nullity": 0,
            "combined_nullity": combined_nullity,
        }
    return {
        "baseline_already_full_rank": False,
        "resolution_gain": float(1.0 - (combined_nullity / baseline_nullity)),
        "baseline_nullity": baseline_nullity,
        "combined_nullity": combined_nullity,
    }


def zero_error_upper_bound(n_independent_cases: int) -> float | None:
    """Section 25.5: Rule-of-three 95% one-sided upper bound p_upper ~ 3 / n for 0 failures."""
    if n_independent_cases <= 0:
        return None
    return float(min(1.0, 3.0 / n_independent_cases))


def block_bootstrap_ci(
    block_values: Sequence[float],
    *,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 103101,
) -> dict[str, float]:
    """Section 25.3: Genomic block / cohort cluster bootstrap confidence interval."""
    arr = np.asarray(block_values, dtype=np.float64)
    if arr.ndim != 1 or arr.size == 0 or not np.all(np.isfinite(arr)):
        raise ValueError("block_values must be a non-empty finite 1D sequence.")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, arr.size, size=(n_boot, arr.size))
    means = np.mean(arr[idx], axis=1)
    lo = float(np.quantile(means, alpha / 2.0))
    hi = float(np.quantile(means, 1.0 - alpha / 2.0))
    return {
        "estimate": float(np.mean(arr)),
        "ci_low": lo,
        "ci_high": hi,
        "n_blocks": int(arr.size),
        "n_boot": int(n_boot),
        "confidence_level": float(1.0 - alpha),
    }


def holm_correction(p_values: Sequence[float]) -> list[float]:
    """Section 25.4: Holm step-down adjusted p-values for confirmatory test families."""
    p = np.asarray(p_values, dtype=np.float64)
    if p.size == 0:
        return []
    m = p.size
    order = np.argsort(p)
    adj = np.empty(m, dtype=np.float64)
    running_max = 0.0
    for rank_idx, orig_idx in enumerate(order):
        val = float(p[orig_idx]) * (m - rank_idx)
        running_max = max(running_max, val)
        adj[orig_idx] = min(1.0, running_max)
    return [float(x) for x in adj]


def bh_fdr(p_values: Sequence[float]) -> list[float]:
    """Section 25.4: Benjamini-Hochberg FDR q-values for exploratory genomic analyses."""
    p = np.asarray(p_values, dtype=np.float64)
    if p.size == 0:
        return []
    m = p.size
    order = np.argsort(p)
    q = np.empty(m, dtype=np.float64)
    running_min = 1.0
    for rev_idx in range(m - 1, -1, -1):
        orig_idx = order[rev_idx]
        val = float(p[orig_idx]) * m / float(rev_idx + 1)
        running_min = min(running_min, val)
        q[orig_idx] = min(1.0, running_min)
    return [float(x) for x in q]


def cohens_kappa(labels_a: Sequence[str], labels_b: Sequence[str]) -> float | None:
    """Section 11 (EV-107): Inter-reviewer Cohen's kappa on adjudicable claims."""
    if len(labels_a) != len(labels_b) or len(labels_a) == 0:
        return None
    n = len(labels_a)
    cats = sorted(set(labels_a) | set(labels_b))
    p_o = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / float(n)
    p_e = sum(
        (sum(1 for a in labels_a if a == c) / float(n))
        * (sum(1 for b in labels_b if b == c) / float(n))
        for c in cats
    )
    if abs(1.0 - p_e) < 1e-12:
        return 1.0 if abs(1.0 - p_o) < 1e-12 else 0.0
    return float((p_o - p_e) / (1.0 - p_e))
