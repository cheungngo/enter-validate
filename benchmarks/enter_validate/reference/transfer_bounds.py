"""Independent reference implementations for bounded-loss transfer bounds and discrimination (EV-202, EV-403)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np


@dataclass(frozen=True)
class TransferBoundReference:
    loss_upper_bound: float
    marginal_feature_tv: float | None
    joint_distribution_tv: float | None
    certified_risk_bound: float | None
    identifiable: bool
    discretisation_bins: int | None
    note: str

    def to_dict(self) -> dict[str, object]:
        return {
            "loss_upper_bound": self.loss_upper_bound,
            "marginal_feature_tv": self.marginal_feature_tv,
            "joint_distribution_tv": self.joint_distribution_tv,
            "certified_risk_bound": self.certified_risk_bound,
            "identifiable": self.identifiable,
            "discretisation_bins": self.discretisation_bins,
            "note": self.note,
        }


def discrete_total_variation(p: Sequence[float], q: Sequence[float]) -> float:
    """Compute exact discrete total variation distance 0.5 * sum |p_i - q_i|."""
    pa = np.asarray(p, dtype=np.float64)
    qa = np.asarray(q, dtype=np.float64)
    if pa.shape != qa.shape or pa.ndim != 1 or pa.size == 0:
        raise ValueError("Distributions p and q must be non-empty 1D arrays of equal shape.")
    if np.any(pa < -1e-12) or np.any(qa < -1e-12):
        raise ValueError("Probability entries must be non-negative.")
    if abs(float(np.sum(pa)) - 1.0) > 1e-6 or abs(float(np.sum(qa)) - 1.0) > 1e-6:
        raise ValueError("Distributions p and q must each sum to 1.")
    return float(0.5 * np.sum(np.abs(pa - qa)))


def empirical_histogram_tv(
    source_values: np.ndarray,
    target_values: np.ndarray,
    *,
    n_bins: int = 20,
) -> float:
    """Compute documented discretised 1D marginal TV distance between empirical samples."""
    s = np.asarray(source_values, dtype=np.float64).ravel()
    t = np.asarray(target_values, dtype=np.float64).ravel()
    if s.size == 0 or t.size == 0:
        raise ValueError("Source and target empirical arrays must be non-empty.")
    if not (np.all(np.isfinite(s)) and np.all(np.isfinite(t))):
        raise ValueError("Source and target empirical arrays must be finite.")
    lo = float(min(np.min(s), np.min(t)))
    hi = float(max(np.max(s), np.max(t)))
    if hi == lo:
        return 0.0
    edges = np.linspace(lo, hi, n_bins + 1)
    ps, _ = np.histogram(s, bins=edges)
    pt, _ = np.histogram(t, bins=edges)
    return discrete_total_variation(ps / float(s.size), pt / float(t.size))


def evaluate_bounded_loss_transfer(
    *,
    loss_upper_bound: float,
    marginal_feature_tv: float | None = None,
    joint_distribution_tv: float | None = None,
    discretisation_bins: int | None = None,
) -> TransferBoundReference:
    """Evaluate |R_T(f) - R_S(f)| <= B * TV(P^T_XY, P^S_XY).

    Strictly refuses to substitute marginal TV(P^T_X, P^S_X) for joint TV(P^T_XY, P^S_XY).
    """
    if loss_upper_bound <= 0.0 or not np.isfinite(loss_upper_bound):
        raise ValueError("loss_upper_bound B must be a finite positive float.")
    if joint_distribution_tv is None:
        return TransferBoundReference(
            loss_upper_bound=float(loss_upper_bound),
            marginal_feature_tv=marginal_feature_tv,
            joint_distribution_tv=None,
            certified_risk_bound=None,
            identifiable=False,
            discretisation_bins=discretisation_bins,
            note="Joint distribution TV(P^T_XY, P^S_XY) unavailable; marginal feature shift does not identify risk transfer.",
        )
    if not (0.0 <= joint_distribution_tv <= 1.0):
        raise ValueError("joint_distribution_tv must lie in [0, 1].")
    return TransferBoundReference(
        loss_upper_bound=float(loss_upper_bound),
        marginal_feature_tv=marginal_feature_tv,
        joint_distribution_tv=float(joint_distribution_tv),
        certified_risk_bound=float(loss_upper_bound * joint_distribution_tv),
        identifiable=True,
        discretisation_bins=discretisation_bins,
        note="Bounded-loss joint TV inequality evaluated within documented empirical scope.",
    )


def exhaustive_fibre_diameter(
    observation_map: Mapping[str, object],
    target_values: Mapping[str, float],
    observed_param: str,
) -> dict[str, object]:
    """Exhaustive enumeration reference for tractable finite-fibre discrimination (EV-403)."""
    if observed_param not in observation_map:
        raise KeyError(f"Unknown parameter {observed_param!r}.")
    obs = observation_map[observed_param]
    fibre = sorted(k for k, v in observation_map.items() if v == obs)
    vals = [float(target_values[k]) for k in fibre]
    diameter = float(max(vals) - min(vals)) if vals else 0.0
    return {
        "observed_param": observed_param,
        "fibre_members": fibre,
        "fibre_size": len(fibre),
        "point_identified": len(set(vals)) == 1,
        "target_min": float(min(vals)),
        "target_max": float(max(vals)),
        "fibre_diameter": diameter,
    }


def detect_temporal_leakage(
    *,
    development_cutoff_dates: Mapping[str, str],
    evaluation_dates: Mapping[str, str],
    used_in_development: Sequence[str],
) -> list[dict[str, str]]:
    """Exhaustive temporal leakage auditor for EV-403 (ChronoDAG reference)."""
    used_set = set(used_in_development)
    leaks: list[dict[str, str]] = []
    for ds_id, eval_date in evaluation_dates.items():
        if ds_id in used_set:
            leaks.append({
                "dataset_id": ds_id,
                "reason": "evaluation_dataset_used_in_development",
                "eval_date": eval_date,
            })
        elif ds_id in development_cutoff_dates and eval_date <= development_cutoff_dates[ds_id]:
            leaks.append({
                "dataset_id": ds_id,
                "reason": "evaluation_predates_or_equals_development_cutoff",
                "eval_date": eval_date,
                "dev_cutoff": development_cutoff_dates[ds_id],
            })
    return leaks
