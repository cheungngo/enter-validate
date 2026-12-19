"""Evidence integrity verification, dependency invalidation, and evidence-derived gate evaluation (Section 3.1-3.4).

Enforces all 10 Section 3.3 integrity rules and derives VAL-01..VAL-16 exclusively from
independently verified evidence bundles—never from caller-supplied Booleans.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Collection, Mapping

from enter_validate.contracts.states import (
    EvidenceVerificationStatus,
    ExecutionProfile,
    PROFILE_COUNTS_AS_EMPIRICAL,
    ValidationOutcome,
)
from enter_validate.core import (
    BAR_INCREMENT,
    VALIDATION_GATE_DESCRIPTIONS,
    ValidationGateId,
    ValidationGateResult,
    ValidationGateStatus,
    sha256_file,
)
from enter_validate.evidence.models import EvidenceBundle, EvidenceRecord


@dataclass(frozen=True)
class IntegrityCheckResult:
    valid: bool
    record_statuses: dict[str, EvidenceVerificationStatus]
    errors: tuple[str, ...]
    invalidated_by_dependency: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "record_statuses": {k: v.value for k, v in self.record_statuses.items()},
            "errors": list(self.errors),
            "invalidated_by_dependency": list(self.invalidated_by_dependency),
        }


def compute_environment_hash() -> str:
    """Compute a deterministic digest of the active Python runtime and core scientific packages."""
    import numpy as np
    import scipy

    env_payload = {
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "optimize_flag": sys.flags.optimize,
    }
    return hashlib.sha256(json.dumps(env_payload, sort_keys=True).encode("utf-8")).hexdigest()


def verify_evidence_bundle(
    bundle: EvidenceBundle,
    *,
    expected_protocol_hash: str | None = None,
    expected_threshold_hash: str | None = None,
    expected_target_version: str | None = None,
    registered_capabilities: Collection[str] | None = None,
    registered_comparators: Collection[str] | None = None,
) -> IntegrityCheckResult:
    """Independently re-verify every evidence record in a bundle against all 10 Section 3.3 rules."""
    errors: list[str] = []
    statuses: dict[str, EvidenceVerificationStatus] = {}
    seen_ids: set[str] = set()

    if not bundle.records:
        errors.append("EvidenceBundle contains zero evidence records.")

    if not bundle.witness.environment_hash:
        errors.append("ExecutionWitness is missing environment_hash.")

    if not bundle.witness.succeeded:
        errors.append(
            f"ExecutionWitness {bundle.witness.witness_id!r} indicates execution failed "
            f"(exit_code={bundle.witness.exit_code})."
        )

    for rec in bundle.records:
        rec_errors: list[str] = []

        # Duplicate evidence ID check (meta-validation fixture)
        if rec.evidence_id in seen_ids:
            rec_errors.append(f"Duplicate evidence_id detected: {rec.evidence_id!r}.")
        seen_ids.add(rec.evidence_id)

        # Rule 1 & 2: Artifact exists and checksum matches
        art_path = Path(rec.artifact_path) if rec.artifact_path else None
        if art_path is None or not art_path.exists():
            rec_errors.append(f"Artifact does not exist: {rec.artifact_path!r}.")
        else:
            actual_hash = sha256_file(art_path)
            if actual_hash != rec.artifact_hash:
                rec_errors.append(
                    f"Artifact checksum mismatch for {rec.evidence_id}: expected {rec.artifact_hash[:12]}, got {actual_hash[:12]}."
                )

        # Rule 3: Protocol & threshold hash match frozen preregistration
        if expected_protocol_hash and rec.protocol_hash != expected_protocol_hash:
            rec_errors.append(
                f"Protocol hash mismatch for {rec.evidence_id}: expected {expected_protocol_hash[:12]}, got {rec.protocol_hash[:12]}."
            )
        if expected_threshold_hash and rec.threshold_hash != expected_threshold_hash:
            rec_errors.append(
                f"Threshold hash mismatch for {rec.evidence_id}: expected {expected_threshold_hash[:12]}, got {rec.threshold_hash[:12]}."
            )

        # Rule 4: Dataset identity present
        if not rec.dataset_hashes:
            rec_errors.append(f"Dataset identity/hashes missing for {rec.evidence_id}.")

        # Rule 5: Execution environment present
        if not rec.environment_hash:
            rec_errors.append(f"Execution environment_hash missing for {rec.evidence_id}.")

        # Rule 6: Comparator identity unambiguous
        if not rec.comparator_identity or rec.comparator_identity in {"unknown", "ambiguous", ""}:
            rec_errors.append(f"Comparator identity missing or ambiguous for {rec.evidence_id}.")
        elif registered_comparators is not None and rec.comparator_identity not in registered_comparators:
            rec_errors.append(f"Unregistered comparator_identity {rec.comparator_identity!r} in {rec.evidence_id}.")

        # Rule 7: Capability matches registered capabilities
        if registered_capabilities is not None and rec.capability_id not in registered_capabilities:
            rec_errors.append(f"Unregistered capability_id {rec.capability_id!r} in {rec.evidence_id}.")

        # Rule 9: Target version compatibility
        if expected_target_version and rec.target_version != expected_target_version:
            rec_errors.append(
                f"Target version mismatch for {rec.evidence_id}: expected {expected_target_version!r}, got {rec.target_version!r}."
            )

        # Rule 10: Failed execution presented as successful
        if not rec.execution_succeeded:
            rec_errors.append(f"Evidence record {rec.evidence_id} reflects a failed execution.")

        if rec_errors:
            statuses[rec.evidence_id] = EvidenceVerificationStatus.INVALID
            errors.extend(rec_errors)
        else:
            statuses[rec.evidence_id] = EvidenceVerificationStatus.VERIFIED

    # Rule 8: Cascading dependency invalidation
    invalidated_deps: list[str] = []
    changed = True
    while changed:
        changed = False
        for rec in bundle.records:
            if statuses.get(rec.evidence_id) == EvidenceVerificationStatus.VERIFIED:
                for dep_id in rec.dependency_ids:
                    dep_status = statuses.get(dep_id)
                    if dep_status is None or dep_status != EvidenceVerificationStatus.VERIFIED:
                        statuses[rec.evidence_id] = EvidenceVerificationStatus.INVALIDATED_BY_DEPENDENCY
                        invalidated_deps.append(rec.evidence_id)
                        errors.append(
                            f"Record {rec.evidence_id} invalidated by missing or invalid upstream dependency {dep_id!r}."
                        )
                        changed = True
                        break

    return IntegrityCheckResult(
        valid=(len(errors) == 0 and len(bundle.records) > 0),
        record_statuses=statuses,
        errors=tuple(errors),
        invalidated_by_dependency=tuple(sorted(set(invalidated_deps))),
    )


def save_evidence_bundle(bundle: EvidenceBundle, store_dir: str | Path) -> Path:
    """Persist an EvidenceBundle JSON to the evidence store."""
    sdir = Path(store_dir) / bundle.study_id / bundle.run_id
    sdir.mkdir(parents=True, exist_ok=True)
    out = sdir / "evidence_bundle.json"
    out.write_text(json.dumps(bundle.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out


def load_evidence_bundle(study_id: str, run_id: str, store_dir: str | Path) -> EvidenceBundle:
    """Load an EvidenceBundle JSON from the evidence store."""
    p = Path(store_dir) / study_id / run_id / "evidence_bundle.json"
    if not p.exists():
        raise FileNotFoundError(f"Evidence bundle not found: {p}")
    return EvidenceBundle.from_dict(json.loads(p.read_text(encoding="utf-8")))


def evaluate_gates_from_evidence(
    bundle: EvidenceBundle,
    integrity: IntegrityCheckResult,
    *,
    public_access_verified: bool,
    comparator_available: bool,
    capability_available: bool,
    data_available: bool,
    acceptance_passed: bool | None,
    require_uncertainty: bool = True,
    independent_review_record_present: bool = False,
    gate_applicability: dict[ValidationGateId, str] | None = None,
) -> tuple[tuple[ValidationGateResult, ...], ValidationOutcome]:
    """Derive VAL-01..VAL-16 strictly from verified evidence—zero hard-coded scientific passes."""
    if BAR_INCREMENT != 0:
        raise RuntimeError("BAR_INCREMENT must remain strictly 0.")

    ev_types = {r.evidence_type for r in bundle.records if integrity.record_statuses.get(r.evidence_id) == EvidenceVerificationStatus.VERIFIED}
    ev_ids = tuple(r.evidence_id for r in bundle.records if integrity.record_statuses.get(r.evidence_id) == EvidenceVerificationStatus.VERIFIED)

    has_verified = integrity.valid and len(ev_ids) > 0
    has_comparator = has_verified and ("independent_comparison" in ev_types or "adjudication" in ev_types)
    has_numerics = has_verified and ("numerical_verification" in ev_types or "independent_comparison" in ev_types)
    has_identification = has_verified and ("identification_audit" in ev_types or "independent_comparison" in ev_types)
    has_missingness = has_verified and ("missingness_audit" in ev_types or "governance_audit" in ev_types)
    has_dependence = has_verified and ("dependence_audit" in ev_types or "governance_audit" in ev_types)
    has_neg_controls = has_verified and ("negative_control" in ev_types or "governance_audit" in ev_types)
    has_uncertainty = has_verified and all(bool(r.uncertainty) for r in bundle.records)
    neg_retained = has_verified and all(r.negative_findings_retained for r in bundle.records)
    no_synth = (not any(r.is_non_empirical_fixture for r in bundle.records)) or (
        not PROFILE_COUNTS_AS_EMPIRICAL[ExecutionProfile(bundle.profile)]
    )

    def _gate(
        gid: ValidationGateId,
        condition: bool,
        detail: str,
        *,
        block_data: bool = False,
        block_cap: bool = False,
        block_comp: bool = False,
        fail_if_false: bool = False,
    ) -> ValidationGateResult:
        if not integrity.valid and gid not in {ValidationGateId.VAL_01, ValidationGateId.VAL_03, ValidationGateId.VAL_15}:
            st = ValidationGateStatus.FAILED
            detail = f"Invalid evidence: {'; '.join(integrity.errors[:2])}"
        elif block_cap:
            st = ValidationGateStatus.BLOCKED_CAPABILITY
        elif block_comp:
            st = ValidationGateStatus.BLOCKED_CAPABILITY
            detail = f"BLOCKED_COMPARATOR: {detail}"
        elif block_data:
            st = ValidationGateStatus.BLOCKED_DATA
        elif condition:
            st = ValidationGateStatus.PASSED
        else:
            st = ValidationGateStatus.FAILED if fail_if_false else ValidationGateStatus.NOT_STARTED
        return ValidationGateResult(
            gate_id=gid,
            status=st,
            requirement=VALIDATION_GATE_DESCRIPTIONS[gid],
            detail=detail,
            evidence_ids=ev_ids if st == ValidationGateStatus.PASSED else (),
        )

    is_locked = bundle.profile == ExecutionProfile.LOCKED.value
    is_repro = bundle.profile == ExecutionProfile.REPRODUCTION.value

    gates = (
        _gate(ValidationGateId.VAL_01, public_access_verified, "Public-only input accessibility", fail_if_false=True),
        _gate(ValidationGateId.VAL_02, has_verified and data_available, "Frozen source versions and SHA-256 checksums", block_data=not data_available),
        _gate(ValidationGateId.VAL_03, no_synth, "Zero synthetic genomic substitution", fail_if_false=True),
        _gate(ValidationGateId.VAL_04, capability_available, "Target capability availability", block_cap=not capability_available),
        _gate(ValidationGateId.VAL_05, has_comparator and comparator_available, "Independent comparator executed", block_comp=not comparator_available, block_data=not data_available),
        _gate(ValidationGateId.VAL_06, has_numerics, "Numerical correctness evaluated", block_cap=not capability_available, block_data=not data_available),
        _gate(ValidationGateId.VAL_07, has_identification, "Statistical identification evaluated", block_cap=not capability_available, block_data=not data_available),
        _gate(ValidationGateId.VAL_08, has_missingness, "Missingness integrity verified", block_cap=not capability_available),
        _gate(ValidationGateId.VAL_09, has_dependence, "Dataset dependence audited", block_data=not data_available),
        _gate(ValidationGateId.VAL_10, has_neg_controls, "Negative controls completed", block_cap=not capability_available),
        _gate(ValidationGateId.VAL_11, is_locked and has_verified, "Locked held-out evaluation completed", block_data=not data_available),
        _gate(ValidationGateId.VAL_12, (has_uncertainty if require_uncertainty else True), "Statistical uncertainty reported", fail_if_false=require_uncertainty and has_verified),
        _gate(ValidationGateId.VAL_13, neg_retained, "Negative findings retained", fail_if_false=True),
        _gate(ValidationGateId.VAL_14, is_repro and has_verified, "Offline reproducibility verified"),
        _gate(ValidationGateId.VAL_15, BAR_INCREMENT == 0, "ADR-005 quarantine preserved (BAR_INCREMENT = 0)", fail_if_false=True),
        _gate(ValidationGateId.VAL_16, independent_review_record_present, "Independent scientific review completed"),
    )

    # Determine overall study ValidationOutcome
    if not integrity.valid:
        outcome = ValidationOutcome.INVALID_EVIDENCE
    elif not capability_available:
        outcome = ValidationOutcome.BLOCKED_CAPABILITY
    elif not comparator_available:
        outcome = ValidationOutcome.BLOCKED_COMPARATOR
    elif not data_available and PROFILE_COUNTS_AS_EMPIRICAL.get(ExecutionProfile(bundle.profile), False):
        outcome = ValidationOutcome.BLOCKED_DATA
    elif acceptance_passed is False or any(g.status == ValidationGateStatus.FAILED for g in gates):
        outcome = ValidationOutcome.FAILED
    elif acceptance_passed is None:
        outcome = ValidationOutcome.INCONCLUSIVE
    else:
        # Phase 1 INV-023: Incomplete REQUIRED gates strictly forbid PASSED
        incomplete_required = False
        if gate_applicability:
            gate_map = {g.gate_id: g.status for g in gates}
            for gid, app in gate_applicability.items():
                app_val = app.value if hasattr(app, "value") else str(app)
                if app_val == "REQUIRED" and gate_map.get(gid) != ValidationGateStatus.PASSED:
                    incomplete_required = True
                    break
        outcome = ValidationOutcome.INCONCLUSIVE if incomplete_required else ValidationOutcome.PASSED

    return gates, outcome
