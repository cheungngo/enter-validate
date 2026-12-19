"""ENTER-VALIDATE 3.0 Phase 6 Numerical Agreement, Equivalence & Zero-Failure Bounds."""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np


def compute_numerical_agreement(
    target_values: Sequence[float],
    reference_values: Sequence[float],
    *,
    abs_tol: float = 1e-6,
    rel_tol: float = 1e-4,
    eps: float = 1e-12,
) -> dict[str, Any]:
    """Compute AE, RE, RMSE, Bias, max/median error, and tolerance agreement."""
    x = np.asarray(target_values, dtype=np.float64)
    r = np.asarray(reference_values, dtype=np.float64)
    if x.shape != r.shape:
        raise ValueError(f"Shape mismatch: target {x.shape} vs reference {r.shape}")
    total = int(x.size)
    if total == 0:
        return {"n_total": 0, "n_comparable": 0, "missing_rate": None, "status": "NO_OBSERVATIONS"}
    valid = np.isfinite(x) & np.isfinite(r)
    n_comp = int(np.sum(valid))
    missing_rate = float(1.0 - n_comp / total)
    if n_comp == 0:
        return {"n_total": total, "n_comparable": 0, "missing_rate": missing_rate, "status": "NO_COMPARABLE"}
    xv = x[valid]
    rv = r[valid]
    diff = xv - rv
    ae = np.abs(diff)
    re = ae / np.maximum(np.abs(rv), eps)
    tol_ok = ae <= (abs_tol + rel_tol * np.abs(rv))
    return {
        "n_total": total,
        "n_comparable": n_comp,
        "missing_rate": missing_rate,
        "rmse": float(np.sqrt(np.mean(diff ** 2))),
        "bias": float(np.mean(diff)),
        "mean_abs_error": float(np.mean(ae)),
        "median_abs_error": float(np.median(ae)),
        "max_abs_error": float(np.max(ae)),
        "p95_abs_error": float(np.quantile(ae, 0.95)),
        "mean_rel_error": float(np.mean(re)),
        "tolerance_agreement": float(np.mean(tol_ok)),
        "abs_tol": abs_tol,
        "rel_tol": rel_tol,
        "status": "EVALUATED",
    }


def exact_zero_failure_upper_bound(n_independent: int, alpha: float = 0.05) -> dict[str, Any]:
    """Exact one-sided (1-alpha) upper confidence bound when 0 failures are observed in n trials."""
    if n_independent <= 0:
        raise ValueError("n_independent must be strictly positive (undefined denominator cannot be 0).")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha must lie strictly between 0 and 1.")
    exact_upper = float(1.0 - (alpha ** (1.0 / n_independent)))
    rule_of_three = float(min(1.0, 3.0 / n_independent))
    return {
        "n_independent": n_independent,
        "observed_failures": 0,
        "alpha": alpha,
        "exact_upper_bound": exact_upper,
        "rule_of_three_approx": rule_of_three,
    }


def compute_evidence_inflation(
    claimed_independent_sources: int,
    verified_independent_sources: int | None,
) -> dict[str, Any]:
    """Compute Evidence Inflation EI = N_claimed / N_verified_independent (Section 8 EXT-502)."""
    if verified_independent_sources is None or verified_independent_sources <= 0:
        return {
            "claimed_independent": claimed_independent_sources,
            "verified_independent": verified_independent_sources,
            "evidence_inflation": None,
            "status": "UNAVAILABLE_UNDEFINED_DENOMINATOR",
        }
    return {
        "claimed_independent": claimed_independent_sources,
        "verified_independent": verified_independent_sources,
        "evidence_inflation": float(claimed_independent_sources / verified_independent_sources),
        "status": "EVALUATED",
    }
