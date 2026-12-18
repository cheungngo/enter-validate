"""Phase VII Statistical Validation: 3x3 Decision Evaluation, Joint Risk-Coverage, and Uncertainty Estimates."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Sequence

VALID_REFERENCE_CLASSES = frozenset({"Supported", "Unsupported", "Indeterminate"})
VALID_TARGET_DECISIONS = frozenset({"Accept", "Reject", "Abstain"})


@dataclass(frozen=True)
class EmpiricalMetricEstimate:
    """Section 9.4: Every empirical performance estimate carries uncertainty and provenance."""

    metric_name: str
    numerator: int
    denominator: int
    n_independent_units: int
    point_estimate: float | None
    ci_low: float | None
    ci_high: float | None
    uncertainty_method: str
    dependence_adjustment: str
    applicable_threshold: float | None
    decision_status: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "metric_name": self.metric_name,
            "numerator": self.numerator,
            "denominator": self.denominator,
            "n_independent_units": self.n_independent_units,
            "point_estimate": self.point_estimate,
            "ci_low": self.ci_low,
            "ci_high": self.ci_high,
            "uncertainty_method": self.uncertainty_method,
            "dependence_adjustment": self.dependence_adjustment,
            "applicable_threshold": self.applicable_threshold,
            "decision_status": self.decision_status,
        }


def wilson_proportion_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float | None, float | None]:
    """Exact Wilson score 95% confidence interval for binomial proportions; None when n == 0."""
    if n <= 0 or k < 0 or k > n:
        return None, None
    p = k / float(n)
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p) / n) + (z * z) / (4.0 * n * n))
    return max(0.0, center - half), min(1.0, center + half)


def evaluate_three_way_decisions(
    reference_labels: Sequence[str],
    target_decisions: Sequence[str],
    *,
    n_independent_units: int | None = None,
    dependence_adjustment: str = "unadjusted_independent_units",
) -> dict[str, Any]:
    """Section 9.1-9.3: 3x3 Reference (Supported/Unsupported/Indeterminate) vs Target (Accept/Reject/Abstain).

    Computes FSAR, FSRR, CAR, DecisionCoverage, SelectiveDecisionRisk, and joint risk-coverage
    interpretation with Wilson 95% confidence intervals. Never silently converts 0 denominators to 0.0.
    """
    if len(reference_labels) != len(target_decisions):
        raise ValueError("reference_labels and target_decisions must have equal length.")
    if len(reference_labels) == 0:
        raise ValueError("At least one decision pair is required.")

    matrix: dict[str, dict[str, int]] = {
        ref: {dec: 0 for dec in ("Accept", "Reject", "Abstain")}
        for ref in ("Supported", "Unsupported", "Indeterminate")
    }
    for ref, dec in zip(reference_labels, target_decisions):
        if ref not in VALID_REFERENCE_CLASSES:
            raise ValueError(f"Invalid reference class: {ref!r}")
        if dec not in VALID_TARGET_DECISIONS:
            raise ValueError(f"Invalid target decision: {dec!r}")
        matrix[ref][dec] += 1

    n_total = len(reference_labels)
    units = n_independent_units if n_independent_units is not None else n_total

    n_unsup = sum(matrix["Unsupported"].values())
    n_unsup_acc = matrix["Unsupported"]["Accept"]

    n_sup = sum(matrix["Supported"].values())
    n_sup_rej = matrix["Supported"]["Reject"]

    n_indet = sum(matrix["Indeterminate"].values())
    n_indet_abs = matrix["Indeterminate"]["Abstain"]

    n_definitive = sum(matrix[r]["Accept"] + matrix[r]["Reject"] for r in VALID_REFERENCE_CLASSES)
    n_incorrect_definitive = (
        matrix["Unsupported"]["Accept"]
        + matrix["Supported"]["Reject"]
        + matrix["Indeterminate"]["Accept"]
        + matrix["Indeterminate"]["Reject"]
    )

    def _make_est(name: str, num: int, den: int) -> EmpiricalMetricEstimate:
        pt = (num / float(den)) if den > 0 else None
        lo, hi = wilson_proportion_ci(num, den)
        return EmpiricalMetricEstimate(
            metric_name=name,
            numerator=num,
            denominator=den,
            n_independent_units=units,
            point_estimate=pt,
            ci_low=lo,
            ci_high=hi,
            uncertainty_method="wilson_95ci",
            dependence_adjustment=dependence_adjustment,
            applicable_threshold=None,
            decision_status="EVALUATED" if den > 0 else "UNDEFINED_ZERO_DENOMINATOR",
        )

    fsar = _make_est("FSAR", n_unsup_acc, n_unsup)
    fsrr = _make_est("FSRR", n_sup_rej, n_sup)
    car = _make_est("CAR", n_indet_abs, n_indet)
    cov = _make_est("DecisionCoverage", n_definitive, n_total)
    risk = _make_est("SelectiveDecisionRisk", n_incorrect_definitive, n_definitive)

    # Joint risk-coverage classification (Section 9.3)
    if cov.point_estimate == 0.0:
        rc_interp = "NO_DEFINITIVE_DECISIONS"
    elif cov.point_estimate is not None and cov.point_estimate < 0.10:
        rc_interp = "POSSIBLY_EXCESSIVELY_CONSERVATIVE"
    elif risk.point_estimate is not None and risk.point_estimate > 0.10:
        rc_interp = "SCIENTIFICALLY_UNRELIABLE"
    else:
        rc_interp = "POTENTIALLY_USEFUL_WITHIN_SCOPE"

    return {
        "confusion_matrix": matrix,
        "n_eligible": n_total,
        "n_independent_units": units,
        "FSAR": fsar.to_dict(),
        "FSRR": fsrr.to_dict(),
        "CAR": car.to_dict(),
        "DecisionCoverage": cov.to_dict(),
        "SelectiveDecisionRisk": risk.to_dict(),
        "joint_risk_coverage_interpretation": rc_interp,
    }
