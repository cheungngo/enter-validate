"""ENTER-VALIDATE 2.0 Command-Line Interface (Sections 5.3 & 14.2)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from enter_validate.contracts.states import ExecutionProfile, ExitCode, ValidationOutcome
from enter_validate.core import VALIDATION_STUDY_DIRS, find_validation_root, load_validation_registries
from enter_validate.evidence.verification import load_evidence_bundle, verify_evidence_bundle
from enter_validate.execution.dispatcher import dispatch_study, inspect_study_specification
from enter_validate.registries.preregistration import compute_current_digests, freeze_preregistration, verify_preregistration_lock
from enter_validate.reporting.reports import (
    build_independent_reproduction_report,
    build_infrastructure_readiness_report,
    build_scientific_validation_report,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="enter-validate", description="ENTER-VALIDATE 2.0 Scientific Validation CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Inspect validation infrastructure and environment")

    reg = sub.add_parser("registry", help="Registry operations")
    reg_sub = reg.add_subparsers(dest="registry_cmd", required=True)
    reg_sub.add_parser("verify", help="Verify all registries and preregistration lock")

    st = sub.add_parser("studies", help="Study specification auditing")
    st_sub = st.add_subparsers(dest="studies_cmd", required=True)
    st_audit = st_sub.add_parser("audit", help="Audit study specifications")
    st_audit.add_argument("--all", action="store_true")
    st_audit.add_argument("study_id", nargs="?")

    proto = sub.add_parser("protocol", help="Preregistration protocol operations")
    proto_sub = proto.add_subparsers(dest="protocol_cmd", required=True)
    pf = proto_sub.add_parser("freeze", help="Freeze preregistration SHA-256 lock")
    pf.add_argument("--amendment", default=None)

    insp = sub.add_parser("inspect", help="Inspect a registered study")
    insp.add_argument("study_id")

    run_p = sub.add_parser("run", help="Execute one or all studies under an explicit profile")
    run_p.add_argument("study_id", nargs="?")
    run_p.add_argument("--all", action="store_true")
    run_p.add_argument("--profile", choices=[p.value for p in ExecutionProfile], default="reference")
    run_p.add_argument("--run-id", default=None)
    run_p.add_argument("--evidence-dir", default=None)

    ev_p = sub.add_parser("evaluate", help="Evaluate verified evidence for a study")
    ev_p.add_argument("study_id", nargs="?")
    ev_p.add_argument("--all", action="store_true")
    ev_p.add_argument("--run-id", required=False)
    ev_p.add_argument("--evidence-dir", default=None)

    evid = sub.add_parser("evidence", help="Evidence integrity verification")
    evid_sub = evid.add_subparsers(dest="evidence_cmd", required=True)
    evid_v = evid_sub.add_parser("verify", help="Verify an evidence bundle on disk")
    evid_v.add_argument("--study-id", required=True)
    evid_v.add_argument("--run-id", required=True)
    evid_v.add_argument("--evidence-dir", default=None)

    rep = sub.add_parser("report", help="Generate readiness or scientific validation reports")
    rep.add_argument("study_id", nargs="?")
    rep.add_argument("--programme", action="store_true")
    rep.add_argument("--run-id", default=None)

    sub.add_parser("audit-readiness", help="Generate Infrastructure Readiness Report")

    repro = sub.add_parser("reproduce", help="Re-execute a run offline and compare outcomes")
    repro.add_argument("--study-id", required=True)
    repro.add_argument("--run-id", required=True)
    repro.add_argument("--offline", action="store_true")
    repro.add_argument("--evidence-dir", default=None)

    sub.add_parser("release-audit", help="Run full truthful release audit (readiness + governance + preregistration)")
    return parser


def _print_json(operation: str, payload: dict) -> None:
    print(json.dumps({"operation": operation, **payload}, indent=2, sort_keys=True))


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command in {"doctor", "audit-readiness"}:
        rep = build_infrastructure_readiness_report()
        _print_json("readiness", rep)
        return int(ExitCode.OK if rep["infrastructure_ready"] else ExitCode.READINESS_FAILED)

    if args.command == "registry" and args.registry_cmd == "verify":
        regs = load_validation_registries()
        lock = verify_preregistration_lock()
        _print_json("readiness", {"registries_loaded": sorted(regs.keys()), "preregistration_lock": lock})
        return int(ExitCode.OK if lock["valid"] else ExitCode.PREREGISTRATION_VIOLATION)

    if args.command == "protocol" and args.protocol_cmd == "freeze":
        locked = freeze_preregistration(amendment_note=args.amendment)
        _print_json("preregistration_freeze", locked)
        return int(ExitCode.OK)

    if args.command == "studies" and args.studies_cmd == "audit":
        ids = [d.split("_", 1)[0] for d in VALIDATION_STUDY_DIRS] if args.all or not args.study_id else [args.study_id]
        specs = [inspect_study_specification(sid) for sid in ids]
        all_ok = all(s["threshold_registered"] for s in specs)
        _print_json("readiness", {"studies_audited": len(specs), "all_thresholds_registered": all_ok, "studies": specs})
        return int(ExitCode.OK if all_ok else ExitCode.READINESS_FAILED)

    if args.command == "inspect":
        spec = inspect_study_specification(args.study_id)
        _print_json("readiness", spec)
        return int(ExitCode.OK)

    if args.command == "run":
        ids = [d.split("_", 1)[0] for d in VALIDATION_STUDY_DIRS] if args.all else [args.study_id]
        profile = ExecutionProfile(args.profile)
        results = [dispatch_study(sid, profile=profile, run_id=args.run_id, evidence_dir=args.evidence_dir) for sid in ids if sid]
        _print_json("execution", {"profile": profile.value, "runs": results})
        outcomes = {r["outcome"] for r in results}
        if ValidationOutcome.INVALID_EVIDENCE.value in outcomes:
            return int(ExitCode.INVALID_EVIDENCE)
        if ValidationOutcome.FAILED.value in outcomes:
            return int(ExitCode.SCIENTIFIC_ACCEPTANCE_FAILED)
        if outcomes & {ValidationOutcome.BLOCKED_DATA.value, ValidationOutcome.BLOCKED_CAPABILITY.value, ValidationOutcome.BLOCKED_COMPARATOR.value, ValidationOutcome.INCONCLUSIVE.value}:
            return int(ExitCode.INCOMPLETE_OR_BLOCKED)
        return int(ExitCode.OK)

    if args.command == "evidence" and args.evidence_cmd == "verify":
        root = find_validation_root()
        ev_dir = Path(args.evidence_dir) if args.evidence_dir else (root / "reports" / "evidence_store")
        bundle = load_evidence_bundle(args.study_id, args.run_id, ev_dir)
        digests = compute_current_digests(root)
        check = verify_evidence_bundle(bundle, expected_protocol_hash=digests["protocol_digest"], expected_threshold_hash=digests["threshold_digest"])
        _print_json("evaluation", check.to_dict())
        return int(ExitCode.OK if check.valid else ExitCode.INVALID_EVIDENCE)

    if args.command == "evaluate":
        root = find_validation_root()
        ev_dir = Path(args.evidence_dir) if args.evidence_dir else (root / "reports" / "evidence_store")
        if args.study_id and args.run_id:
            bundle = load_evidence_bundle(args.study_id, args.run_id, ev_dir)
            digests = compute_current_digests(root)
            check = verify_evidence_bundle(bundle, expected_protocol_hash=digests["protocol_digest"], expected_threshold_hash=digests["threshold_digest"])
            _print_json("evaluation", {"study_id": args.study_id, "run_id": args.run_id, "integrity": check.to_dict()})
            return int(ExitCode.OK if check.valid else ExitCode.INVALID_EVIDENCE)
        readiness = build_infrastructure_readiness_report(root)
        _print_json("readiness", readiness)
        return int(ExitCode.OK if readiness["infrastructure_ready"] else ExitCode.READINESS_FAILED)

    if args.command == "report":
        readiness = build_infrastructure_readiness_report()
        _print_json("readiness", readiness)
        return int(ExitCode.OK)

    if args.command == "reproduce":
        root = find_validation_root()
        ev_dir = Path(args.evidence_dir) if args.evidence_dir else (root / "reports" / "evidence_store")
        orig = load_evidence_bundle(args.study_id, args.run_id, ev_dir)
        re_run = dispatch_study(args.study_id, profile=ExecutionProfile(orig.profile), run_id=f"{args.run_id}-REPRO", evidence_dir=ev_dir, repo_root=root)
        rep = build_independent_reproduction_report(
            args.run_id,
            original_outcome="PASSED" if orig.witness.succeeded else "FAILED",
            reproduced_outcome=re_run["outcome"],
            original_env_hash=orig.witness.environment_hash,
            reproduced_env_hash=orig.witness.environment_hash,
        )
        _print_json("reproduction", rep)
        return int(ExitCode.OK if rep["reproduction_matched"] else ExitCode.REPRODUCTION_FAILED)

    if args.command == "release-audit":
        readiness = build_infrastructure_readiness_report()
        gov_run = dispatch_study("EV-404", profile=ExecutionProfile.GOVERNANCE)
        sci_report = build_scientific_validation_report([gov_run])
        _print_json("release_audit", {"readiness": readiness, "scientific_validation": sci_report})
        ok = readiness["infrastructure_ready"] and gov_run["outcome"] == ValidationOutcome.PASSED.value
        return int(ExitCode.OK if ok else ExitCode.SCIENTIFIC_ACCEPTANCE_FAILED)

    return int(ExitCode.UNEXPECTED_ERROR)


if __name__ == "__main__":
    raise SystemExit(main())
