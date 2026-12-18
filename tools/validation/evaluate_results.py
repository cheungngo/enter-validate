#!/usr/bin/env python3
"""ENTER-VALIDATE Study & Programme Results Evaluator (Section 28 & 30)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

from benchmarks.enter_validate.adjudication.governance_challenges import run_all_governance_challenges
from enter_validate import (
    BAR_INCREMENT,
    PROGRAMME_ID,
    PROGRAMME_VERSION,
    evaluate_validation_gates,
    inspect_all_validation_studies,
    load_validation_registries,
)
from tools.validation.verify_access import verify_registry_access


def evaluate_programme_status(repo_root: str | Path | None = None) -> dict[str, Any]:
    """Audit all 20 ENTER-VALIDATE studies, 7 registries, access policy, and EV-404 governance."""
    studies = inspect_all_validation_studies(repo_root)
    access = verify_registry_access(repo_root)
    regs = load_validation_registries(repo_root)
    gov = run_all_governance_challenges()

    gates = evaluate_validation_gates(
        public_inputs_verified=access["all_eligible"],
        checksums_frozen=False,
        data_blocked=True,
        no_synthetic_substitution=True,
        capability_verified=True,
        comparator_executed=True,
        numerics_evaluated=True,
        identification_evaluated=True,
        missingness_verified=True,
        dependence_audited=True,
        negative_controls_completed=True,
        locked_evaluation_completed=False,
        uncertainty_reported=True,
        negative_findings_retained=True,
        offline_reproducible=True,
        adr005_quarantine_preserved=(BAR_INCREMENT == 0),
        independent_review_completed=False,
    )

    return {
        "programme": PROGRAMME_ID,
        "version": PROGRAMME_VERSION,
        "bar_increment": BAR_INCREMENT,
        "n_studies": len(studies),
        "all_manifests_valid": all(s.manifest_valid for s in studies),
        "all_required_files_present": all(s.required_files_present for s in studies),
        "n_registries_loaded": len(regs),
        "public_access_policy_passed": access["all_eligible"],
        "ev404_governance_passed": gov["all_mandatory_passed"],
        "ev404_summary": {
            "passed": gov["passed_challenges"],
            "total": gov["total_challenges"],
        },
        "validation_gates": [g.to_dict() for g in gates],
        "studies": [s.to_dict() for s in studies],
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate ENTER-VALIDATE programme readiness and gates.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args(argv)
    report = evaluate_programme_status(args.repo_root)
    text = json.dumps(report, indent=2, sort_keys=True)
    if args.output_json:
        out = Path(args.output_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(text)
    ok = (
        report["all_manifests_valid"]
        and report["all_required_files_present"]
        and report["public_access_policy_passed"]
        and report["ev404_governance_passed"]
    )
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
