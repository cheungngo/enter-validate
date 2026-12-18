#!/usr/bin/env python3
"""ENTER-VALIDATE 2.0 Evidence-Driven Programme Evaluator (Phase I).

Eliminates all hard-coded scientific completion Booleans. Separates Infrastructure Readiness
from Scientific Validation and derives every gate status from verified evidence bundles.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

from enter_validate.contracts.states import ExecutionProfile, ExitCode, ValidationOutcome
from enter_validate.core import BAR_INCREMENT, PROGRAMME_ID, PROGRAMME_VERSION
from enter_validate.execution.dispatcher import dispatch_study
from enter_validate.reporting.reports import (
    build_infrastructure_readiness_report,
    build_scientific_validation_report,
)
from tools.validation.verify_access import verify_registry_access


def evaluate_programme_status(
    repo_root: str | Path | None = None,
    *,
    evidence_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Produce separated Infrastructure Readiness and evidence-derived EV-404 Scientific Validation."""
    readiness = build_infrastructure_readiness_report(repo_root)
    access = verify_registry_access(repo_root)
    gov_run = dispatch_study("EV-404", profile=ExecutionProfile.GOVERNANCE, evidence_dir=evidence_dir, repo_root=repo_root)
    sci_report = build_scientific_validation_report([gov_run], repo_root=repo_root)

    return {
        "programme": PROGRAMME_ID,
        "version": PROGRAMME_VERSION,
        "bar_increment": BAR_INCREMENT,
        "infrastructure_readiness": readiness,
        "public_access_policy_passed": access["all_eligible"],
        "scientific_validation": sci_report,
        "ev404_run": gov_run,
        # Backward-compatible convenience summary keys derived from real evidence
        "n_studies": readiness["n_studies_registered"],
        "all_manifests_valid": readiness["all_manifests_valid"],
        "all_required_files_present": readiness["all_required_files_present"],
        "ev404_governance_passed": gov_run["outcome"] == ValidationOutcome.PASSED.value,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate ENTER-VALIDATE 2.0 readiness and verified evidence.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--evidence-dir", default=None)
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args(argv)

    report = evaluate_programme_status(args.repo_root, evidence_dir=args.evidence_dir)
    text = json.dumps(report, indent=2, sort_keys=True)
    if args.output_json:
        out = Path(args.output_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(text)

    if not report["infrastructure_readiness"]["infrastructure_ready"] or not report["public_access_policy_passed"]:
        return int(ExitCode.READINESS_FAILED)
    if not report["ev404_governance_passed"]:
        return int(ExitCode.SCIENTIFIC_ACCEPTANCE_FAILED)
    return int(ExitCode.OK)


if __name__ == "__main__":
    raise SystemExit(main())
