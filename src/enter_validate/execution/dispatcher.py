"""Phase III General-Purpose Study Execution Framework & Dispatcher (Section 5.2-5.4)."""

from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

import numpy as np

import sys
from enter_fmap import assess_matrix_representation
from enter_prs import assess_stacking_geometry, bounded_loss_tv_bound
from enter_validate.contracts.states import (
    ComparatorMaturity,
    EvidenceVerificationStatus,
    ExecutionProfile,
    PROFILE_COUNTS_AS_EMPIRICAL,
    ValidationOutcome,
)
from enter_validate.core import (
    BAR_INCREMENT,
    VALIDATION_STUDY_DIRS,
    find_validation_root,
    load_validation_registries,
)
from enter_validate.evidence.artifact import write_json_artifact
from enter_validate.evidence.models import EvidenceBundle, EvidenceRecord
from enter_validate.evidence.provenance import capture_git_commit, capture_target_version, compute_environment_hash
from enter_validate.evidence.verification import (
    evaluate_gates_from_evidence,
    save_evidence_bundle,
    verify_evidence_bundle,
)
from enter_validate.evidence.witnesses import build_execution_witness
from enter_validate.registries.preregistration import compute_current_digests


@dataclass(frozen=True)
class ExecutionContext:
    study_id: str
    run_id: str
    profile: ExecutionProfile
    repo_root: Path
    evidence_dir: Path


class ValidationStudy(Protocol):
    """Standard 8-method study lifecycle protocol (Section 5.2)."""

    def inspect(self, context: ExecutionContext) -> dict[str, Any]: ...
    def check_eligibility(self, context: ExecutionContext) -> dict[str, Any]: ...
    def prepare(self, context: ExecutionContext) -> dict[str, Any]: ...
    def execute_target(self, context: ExecutionContext) -> dict[str, Any]: ...
    def execute_reference(self, context: ExecutionContext) -> dict[str, Any]: ...
    def compare(self, context: ExecutionContext) -> dict[str, Any]: ...
    def evaluate(self, context: ExecutionContext) -> dict[str, Any]: ...
    def generate_report(self, context: ExecutionContext) -> dict[str, Any]: ...


def resolve_study_dir(study_id: str, repo_root: str | Path | None = None) -> Path:
    root = find_validation_root(repo_root)
    base = root / "studies" / "enter_validate"
    for name in VALIDATION_STUDY_DIRS:
        if name.startswith(f"{study_id}_") or name == study_id:
            return base / name
    raise KeyError(f"Unknown validation study_id: {study_id!r}")


def inspect_study_specification(study_id: str, repo_root: str | Path | None = None) -> dict[str, Any]:
    """Inspect a study's manifest, sidecar, thresholds, comparators, and lockfile readiness."""
    root = find_validation_root(repo_root)
    sdir = resolve_study_dir(study_id, root)
    regs = load_validation_registries(root)
    val_meta = tomllib.loads((sdir / "validation.toml").read_text(encoding="utf-8"))
    comp_meta = tomllib.loads((sdir / "comparators.toml").read_text(encoding="utf-8"))
    lock_meta = json.loads((sdir / "datasets.lock.json").read_text(encoding="utf-8"))

    comp_lookup = {c["id"]: c for c in regs["comparators"].get("comparators", [])}
    pinned_comps = [comp_lookup[cid] for cid in comp_meta.get("comparators", {}).get("pinned_ids", []) if cid in comp_lookup]
    all_comps_implemented = all(bool(c.get("implemented_in_repo", False)) for c in pinned_comps) and len(pinned_comps) > 0
    all_data_acquired = all(
        d.get("sha256") not in (None, "", "PENDING_ACQUISITION") and bool(d.get("local_path"))
        for d in lock_meta.get("datasets", [])
    )
    has_threshold = study_id in regs["thresholds"].get("studies", {})

    return {
        "study_id": study_id,
        "directory": sdir.name,
        "name": val_meta["study"]["name"],
        "package": val_meta["scope"]["package"],
        "research_programme": val_meta["scope"]["research_programme"],
        "threshold_registered": has_threshold,
        "comparators": [{"id": c["id"], "maturity": c.get("maturity_level", "C1"), "implemented": c.get("implemented_in_repo", False)} for c in pinned_comps],
        "all_comparators_implemented": all_comps_implemented,
        "all_empirical_data_acquired": all_data_acquired,
        "datasets": lock_meta.get("datasets", []),
    }


def dispatch_study(
    study_id: str,
    *,
    profile: ExecutionProfile = ExecutionProfile.REFERENCE,
    run_id: str | None = None,
    evidence_dir: str | Path | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Execute a registered study under an explicit profile and emit a verified EvidenceBundle.

    Never fabricates empirical genomic passes when empirical datasets are unacquired or
    external comparators are unavailable; records explicit BLOCKED_DATA / BLOCKED_COMPARATOR.
    """
    root = find_validation_root(repo_root)
    ev_root = Path(evidence_dir) if evidence_dir is not None else (root / "reports" / "evidence_store")
    rid = run_id or f"RUN-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    spec = inspect_study_specification(study_id, root)
    digests = compute_current_digests(root)
    env_hash = compute_environment_hash()
    target_ver = capture_target_version()
    git_sha = capture_git_commit(root)
    now = datetime.now(timezone.utc).isoformat()

    art_dir = ev_root / study_id / rid / "artifacts"
    art_dir.mkdir(parents=True, exist_ok=True)

    is_empirical = PROFILE_COUNTS_AS_EMPIRICAL[profile]
    data_available = spec["all_empirical_data_acquired"]
    comp_available = spec["all_comparators_implemented"]
    records: list[EvidenceRecord] = []
    acceptance_passed: bool | None = None

    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    if study_id == "EV-404" or profile == ExecutionProfile.GOVERNANCE:
        from benchmarks.enter_validate.adjudication.governance_challenges import run_all_governance_challenges
        gov_res = run_all_governance_challenges()
        art_path, art_hash = write_json_artifact(art_dir / "governance_challenges.json", gov_res)
        acceptance_passed = bool(gov_res["all_mandatory_passed"])
        records.append(EvidenceRecord(
            evidence_id=f"{study_id}-{rid}-GOV",
            study_id=study_id,
            run_id=rid,
            capability_id="VERIFY-LINEAGE",
            claim_id="GOVERNANCE-ADR005-001",
            evidence_type="governance_audit",
            target_commit=git_sha,
            target_version=target_ver,
            validator_commit=git_sha,
            protocol_hash=digests["protocol_digest"],
            threshold_hash=digests["threshold_digest"],
            dataset_hashes={"D10_GOVERNANCE_SUITE": digests["dataset_digest"]},
            comparator_identity="COMP-CERT-RULES",
            environment_hash=env_hash,
            artifact_path=art_path,
            artifact_hash=art_hash,
            created_at=now,
            metrics={"passed": gov_res["passed_challenges"], "total": gov_res["total_challenges"]},
            uncertainty={"method": "deterministic_invariant_zero_violations", "n_challenges": gov_res["total_challenges"]},
            negative_findings_retained=True,
            is_non_empirical_fixture=(profile != ExecutionProfile.EMPIRICAL),
        ))
        data_available = True
        comp_available = True

    elif profile in {ExecutionProfile.REFERENCE, ExecutionProfile.CONTRACT, ExecutionProfile.SMOKE, ExecutionProfile.UNIT}:
        # Execute real mathematical/contract reference checks against target packages
        mat = np.array([[1.0, 0.8, 0.8], [0.8, 1.0, 1.0], [0.8, 1.0, 1.0]], dtype=np.float64)
        from benchmarks.enter_validate.reference.linear_algebra import analyze_matrix_reference
        ref_mat = analyze_matrix_reference(mat).to_dict()
        tgt_mat = assess_matrix_representation(mat, artifact_id=f"{study_id}_{rid}")
        stack = assess_stacking_geometry(mat, ("S1", "S2", "S2_DUP"))
        tv_bound = bounded_loss_tv_bound(loss_upper_bound=1.0, joint_tv_distance=0.25)

        payload = {
            "study_id": study_id,
            "profile": profile.value,
            "reference_matrix": ref_mat,
            "target_matrix_rank": tgt_mat.rank,
            "target_stacking_attribution": stack.component_attribution_status,
            "target_tv_bound": tv_bound,
            "counts_as_empirical_validation": False,
        }
        art_path, art_hash = write_json_artifact(art_dir / "reference_check.json", payload)
        acceptance_passed = (ref_mat["svd_rank"] == tgt_mat.rank) and (abs(tv_bound - 0.25) < 1e-12)
        records.append(EvidenceRecord(
            evidence_id=f"{study_id}-{rid}-REF",
            study_id=study_id,
            run_id=rid,
            capability_id="FMAP-NUMERICS",
            claim_id="NUMERICAL-QUARANTINE-001",
            evidence_type="independent_comparison",
            target_commit=git_sha,
            target_version=target_ver,
            validator_commit=git_sha,
            protocol_hash=digests["protocol_digest"],
            threshold_hash=digests["threshold_digest"],
            dataset_hashes={"MATHEMATICAL_REFERENCE_CONTRACT": digests["dataset_digest"]},
            comparator_identity="COMP-SVD",
            environment_hash=env_hash,
            artifact_path=art_path,
            artifact_hash=art_hash,
            created_at=now,
            metrics={"rank_match": ref_mat["svd_rank"] == tgt_mat.rank, "tv_bound": tv_bound},
            uncertainty={"method": "exact_numerical_tolerance", "rank_tol": 1e-8},
            negative_findings_retained=True,
            is_non_empirical_fixture=True,
        ))
        data_available = True
        comp_available = True

    else:
        # Empirical / Locked / Reproduction profiles require acquired empirical datasets & comparators
        status_payload = {
            "study_id": study_id,
            "profile": profile.value,
            "all_empirical_data_acquired": data_available,
            "all_comparators_implemented": comp_available,
            "note": "Empirical execution blocked until public datasets are acquired and checksum-locked." if not data_available else "Ready for empirical execution.",
        }
        art_path, art_hash = write_json_artifact(art_dir / "empirical_preflight.json", status_payload)
        records.append(EvidenceRecord(
            evidence_id=f"{study_id}-{rid}-PRE",
            study_id=study_id,
            run_id=rid,
            capability_id="FMAP-NUMERICS",
            claim_id="NUMERICAL-QUARANTINE-001",
            evidence_type="empirical_preflight",
            target_commit=git_sha,
            target_version=target_ver,
            validator_commit=git_sha,
            protocol_hash=digests["protocol_digest"],
            threshold_hash=digests["threshold_digest"],
            dataset_hashes={d["dataset_id"]: str(d.get("sha256", "PENDING")) for d in spec["datasets"]},
            comparator_identity=spec["comparators"][0]["id"] if spec["comparators"] else "COMP-SVD",
            environment_hash=env_hash,
            artifact_path=art_path,
            artifact_hash=art_hash,
            created_at=now,
            metrics={"data_available": data_available, "comparator_available": comp_available},
            uncertainty={"method": "preflight_gate_check"},
            negative_findings_retained=True,
            is_non_empirical_fixture=False,
        ))
        acceptance_passed = None

    witness = build_execution_witness(
        study_id=study_id,
        run_id=rid,
        profile=profile.value,
        command_or_callable=f"enter_validate.execution.dispatcher.dispatch_study({study_id!r}, profile={profile.value!r})",
        succeeded=True,
        exit_code=0,
    )
    bundle = EvidenceBundle(
        study_id=study_id,
        run_id=rid,
        profile=profile.value,
        witness=witness,
        records=tuple(records),
    )
    bundle_path = save_evidence_bundle(bundle, ev_root)
    integrity = verify_evidence_bundle(
        bundle,
        expected_protocol_hash=digests["protocol_digest"],
        expected_threshold_hash=digests["threshold_digest"],
        expected_target_version=target_ver,
    )
    gates, outcome = evaluate_gates_from_evidence(
        bundle,
        integrity,
        public_access_verified=True,
        comparator_available=comp_available,
        capability_available=True,
        data_available=data_available,
        acceptance_passed=acceptance_passed,
    )
    return {
        "study_id": study_id,
        "run_id": rid,
        "profile": profile.value,
        "counts_as_empirical_validation": is_empirical,
        "bundle_path": str(bundle_path),
        "integrity": integrity.to_dict(),
        "outcome": outcome.value,
        "gates": [g.to_dict() for g in gates],
        "bar_increment": BAR_INCREMENT,
    }
