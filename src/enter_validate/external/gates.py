"""ENTER-VALIDATE 3.0 External Release Gates Evaluator (EXT-G01..EXT-G12)."""

from __future__ import annotations

from typing import Any, Mapping


EXTERNAL_GATE_REQUIREMENTS: dict[str, str] = {
    "EXT-G01": "Public-data eligibility verified",
    "EXT-G02": "Development exposure documented",
    "EXT-G03": "External holdout integrity established",
    "EXT-G04": "Independent comparator established",
    "EXT-G05": "External numerical correctness verified",
    "EXT-G06": "Statistical non-identification correctly handled",
    "EXT-G07": "Cohort dependence correctly represented",
    "EXT-G08": "External prediction evidence correctly qualified",
    "EXT-G09": "Locked-domain validation completed",
    "EXT-G10": "Scientific governance challenges passed (60/60)",
    "EXT-G11": "Independent reproduction completed",
    "EXT-G12": "Validator error-detection capability established",
}


def evaluate_external_release_gates(gate_statuses: Mapping[str, str]) -> dict[str, Any]:
    """Evaluate EXT-G01..EXT-G12 without ever promoting missing/blocked gates to PASSED."""
    results = []
    for gid, req in EXTERNAL_GATE_REQUIREMENTS.items():
        st = gate_statuses.get(gid, "NOT_STARTED")
        results.append({"gate_id": gid, "requirement": req, "status": st})
    n_passed = sum(1 for r in results if r["status"] == "PASSED")
    return {
        "total_gates": len(results),
        "passed_gates": n_passed,
        "all_passed": n_passed == len(results),
        "gates": results,
    }
