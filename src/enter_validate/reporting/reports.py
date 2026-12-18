"""Phase XI Three-Report Architecture (Section 13): Readiness, Scientific Validation, and Reproduction."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from enter_validate.contracts.states import ClaimVerdict, ValidationOutcome
from enter_validate.core import (
    BAR_INCREMENT,
    PROGRAMME_ID,
    PROGRAMME_VERSION,
    inspect_all_validation_studies,
    load_validation_registries,
)
from enter_validate.registries.preregistration import verify_preregistration_lock


def build_infrastructure_readiness_report(repo_root: str | Path | None = None) -> dict[str, Any]:
    """Report 1 (Section 13.1): Infrastructure readiness—distinct from scientific validation."""
    studies = inspect_all_validation_studies(repo_root)
    regs = load_validation_registries(repo_root)
    lock_check = verify_preregistration_lock(repo_root)
    thresholds_covered = sorted(regs["thresholds"].get("studies", {}).keys())
    comparators = regs["comparators"].get("comparators", [])

    ready = (
        all(s.manifest_valid for s in studies)
        and all(s.required_files_present for s in studies)
        and len(thresholds_covered) == len(studies)
        and lock_check["valid"]
    )
    return {
        "report_kind": "infrastructure_readiness",
        "programme": PROGRAMME_ID,
        "version": PROGRAMME_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "infrastructure_ready": ready,
        "n_studies_registered": len(studies),
        "all_manifests_valid": all(s.manifest_valid for s in studies),
        "all_required_files_present": all(s.required_files_present for s in studies),
        "thresholds_registered_count": len(thresholds_covered),
        "preregistration_lock_valid": lock_check["valid"],
        "comparators_summary": {
            "total": len(comparators),
            "implemented_in_repo": sum(1 for c in comparators if c.get("implemented_in_repo")),
        },
        "note": "Infrastructure readiness confirms schemas, registries, and preregistration locks; it never implies scientific validation.",
        "bar_increment": BAR_INCREMENT,
    }


def build_scientific_validation_report(
    study_runs: Sequence[dict[str, Any]],
    *,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Report 2 (Section 13.2 & 13.4-13.5): Evidence-derived scientific validation & non-collapsed V1-V5 dashboard."""
    regs = load_validation_registries(repo_root)
    run_by_study = {r["study_id"]: r for r in study_runs}

    dashboard: list[dict[str, Any]] = []
    for cap in regs["capabilities"].get("components", []):
        cap_studies = cap.get("studies", [])
        outcomes = [run_by_study[sid]["outcome"] for sid in cap_studies if sid in run_by_study]
        if not outcomes:
            overall = ClaimVerdict.NOT_EVALUATED.value
        elif any(o == ValidationOutcome.INVALID_EVIDENCE.value for o in outcomes):
            overall = ClaimVerdict.INVALID_EVIDENCE.value
        elif any(o == ValidationOutcome.FAILED.value for o in outcomes):
            overall = ClaimVerdict.CONTRADICTED.value
        elif any(o == ValidationOutcome.BLOCKED_DATA.value for o in outcomes):
            overall = ClaimVerdict.BLOCKED_DATA.value
        elif any(o == ValidationOutcome.BLOCKED_CAPABILITY.value for o in outcomes):
            overall = ClaimVerdict.BLOCKED_CAPABILITY.value
        elif all(o == ValidationOutcome.PASSED.value for o in outcomes):
            overall = (
                ClaimVerdict.EXPERIMENTAL_NON_PROMOTABLE.value
                if cap.get("package") in {"enter-fmap", "enter-prs"}
                else ClaimVerdict.SUPPORTED_WITHIN_SCOPE.value
            )
        else:
            overall = ClaimVerdict.INCONCLUSIVE.value

        v5 = "PASS" if ("EV-404" in run_by_study and run_by_study["EV-404"]["outcome"] == ValidationOutcome.PASSED.value) else "NOT_EVALUATED"
        v1 = "PASS" if any(o == ValidationOutcome.PASSED.value for o in outcomes) else "NOT_EVALUATED"
        v2 = "BLOCKED_DATA" if any(o == ValidationOutcome.BLOCKED_DATA.value for o in outcomes) else "NOT_EVALUATED"
        v3 = "PASS" if any(o == ValidationOutcome.PASSED.value for o in outcomes) else "NOT_EVALUATED"
        v4 = "NOT_EVALUATED"

        dashboard.append({
            "capability_id": cap["id"],
            "package": cap["package"],
            "V1": v1,
            "V2": v2,
            "V3": v3,
            "V4": v4,
            "V5": v5,
            "collapsed_scalar_score": None,
            "overall_verdict": overall,
            "studies": cap_studies,
        })

    return {
        "report_kind": "scientific_validation",
        "programme": PROGRAMME_ID,
        "version": PROGRAMME_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "studies_evaluated": len(study_runs),
        "capability_dashboard": dashboard,
        "study_outcomes": {r["study_id"]: r["outcome"] for r in study_runs},
        "bar_increment": BAR_INCREMENT,
    }


def build_independent_reproduction_report(
    run_id: str,
    original_outcome: str,
    reproduced_outcome: str,
    *,
    original_env_hash: str,
    reproduced_env_hash: str,
    discrepancies: Sequence[str] = (),
) -> dict[str, Any]:
    """Report 3 (Section 13.3): Independent reproduction report."""
    matched = (original_outcome == reproduced_outcome) and (len(discrepancies) == 0)
    return {
        "report_kind": "independent_reproduction",
        "programme": PROGRAMME_ID,
        "version": PROGRAMME_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "reproduction_matched": matched,
        "original_outcome": original_outcome,
        "reproduced_outcome": reproduced_outcome,
        "original_environment_hash": original_env_hash,
        "reproduced_environment_hash": reproduced_env_hash,
        "discrepancies": list(discrepancies),
        "bar_increment": BAR_INCREMENT,
    }
