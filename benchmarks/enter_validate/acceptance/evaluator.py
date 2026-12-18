"""Machine-checkable acceptance evaluator and non-collapsed V1-V5 dimension reporter."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from enter_validate import BAR_INCREMENT, ValidationDimension


@dataclass(frozen=True)
class ThresholdCheck:
    metric: str
    observed: float | int | bool | None
    operator: str
    threshold: float | int | bool
    passed: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "metric": self.metric,
            "observed": self.observed,
            "operator": self.operator,
            "threshold": self.threshold,
            "passed": self.passed,
        }


def evaluate_thresholds(
    observed_metrics: Mapping[str, Any],
    thresholds: Mapping[str, Any],
) -> dict[str, Any]:
    """Evaluate observed metrics against preregistered min_*/max_*/require_* thresholds.

    Missing metrics fail closed (never coerced to 0.0).
    """
    checks: list[ThresholdCheck] = []
    for key, target in thresholds.items():
        if key.startswith("min_"):
            metric = key[4:]
            obs = observed_metrics.get(metric)
            passed = obs is not None and float(obs) >= float(target)
            checks.append(ThresholdCheck(metric, obs, ">=", target, passed))
        elif key.startswith("max_"):
            metric = key[4:]
            obs = observed_metrics.get(metric)
            passed = obs is not None and float(obs) <= float(target)
            checks.append(ThresholdCheck(metric, obs, "<=", target, passed))
        elif key.startswith("require_"):
            metric = key[8:]
            obs = observed_metrics.get(metric)
            passed = obs is not None and bool(obs) == bool(target)
            checks.append(ThresholdCheck(metric, obs, "==", bool(target), passed))
        else:
            obs = observed_metrics.get(key)
            passed = obs is not None and obs == target
            checks.append(ThresholdCheck(key, obs, "==", target, passed))

    return {
        "all_passed": all(c.passed for c in checks) if checks else False,
        "n_checks": len(checks),
        "n_passed": sum(1 for c in checks if c.passed),
        "checks": [c.to_dict() for c in checks],
        "bar_increment": BAR_INCREMENT,
    }


def build_five_dimension_report(
    study_id: str,
    *,
    v1_computational: str,
    v2_empirical: str,
    v3_identification: str,
    v4_reproducibility: str,
    v5_governance: str,
) -> dict[str, Any]:
    """Report V1-V5 validation outcomes separately; never collapse into a single scalar score."""
    return {
        "study_id": study_id,
        "collapsed_scalar_score": None,
        "dimensions": {
            ValidationDimension.V1_COMPUTATIONAL_CORRECTNESS.value: v1_computational,
            ValidationDimension.V2_EMPIRICAL_RELIABILITY.value: v2_empirical,
            ValidationDimension.V3_STATISTICAL_IDENTIFICATION.value: v3_identification,
            ValidationDimension.V4_EXTERNAL_REPRODUCIBILITY.value: v4_reproducibility,
            ValidationDimension.V5_SCIENTIFIC_GOVERNANCE.value: v5_governance,
        },
        "bar_increment": BAR_INCREMENT,
    }
