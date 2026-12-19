"""ENTER-VALIDATE 3.0 External Validation, INV-023 Gate Applicability & Statistical Tests."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from benchmarks.enter_validate.adjudication.governance_challenges import run_all_governance_challenges
from enter_validate.contracts.states import (
    AccessClassification,
    DatasetReadinessLevel,
    ExecutionRole,
    ExternalReleaseGateId,
    GateApplicability,
    IndependenceClassification,
    ReproducibilityLevel,
    ValidationLevel,
    ValidationOutcome,
)
from enter_validate.core import BAR_INCREMENT, PROGRAMME_VERSION, ValidationGateId, find_validation_root
from enter_validate.evidence.artifact import write_json_artifact
from enter_validate.evidence.models import EvidenceBundle, EvidenceRecord
from enter_validate.evidence.verification import evaluate_gates_from_evidence, verify_evidence_bundle
from enter_validate.evidence.witnesses import build_execution_witness
from enter_validate.external.gates import evaluate_external_release_gates
from enter_validate.external.independence import audit_cohort_dependency_families
from enter_validate.external.runner import load_external_registries, verify_external_preregistration_lock
from enter_validate.registries.preregistration import compute_current_digests
from enter_validate.statistics.agreement import (
    compute_evidence_inflation,
    compute_numerical_agreement,
    exact_zero_failure_upper_bound,
)


def test_v3_version_contracts_and_40_external_experiments() -> None:
    if PROGRAMME_VERSION != "3.0.0":
        raise AssertionError(f"Expected 3.0.0, got {PROGRAMME_VERSION}")
    if BAR_INCREMENT != 0:
        raise AssertionError("BAR_INCREMENT must be 0")
    regs = load_external_registries()
    exps = regs["experiments"]["experiments"]
    if len(exps) != 40:
        raise AssertionError(f"Expected 40 external experiments, got {len(exps)}")
    if any(e["automatic_scientific_pass"] for e in exps):
        raise AssertionError("No external experiment may allow automatic_scientific_pass")
    if any(e["initial_state"] != "NOT_STARTED" for e in exps):
        raise AssertionError("All external experiments must start in NOT_STARTED")
    lock = verify_external_preregistration_lock()
    if not lock["valid"]:
        raise AssertionError(f"External preregistration lock invalid: {lock}")
    if len(list(ExternalReleaseGateId)) != 12:
        raise AssertionError("Expected 12 external release gates")
    if len(list(ValidationLevel)) != 6 or len(list(ReproducibilityLevel)) != 6:
        raise AssertionError("Expected E1-E6 and R0-R5")
    if len(list(AccessClassification)) != 8 or len(list(IndependenceClassification)) != 7 or len(list(DatasetReadinessLevel)) != 9:
        raise AssertionError("Expected A0-A7, I0-I6, D0-D8")
    if ExecutionRole.TARGET.value != "TARGET":
        raise AssertionError("ExecutionRole.TARGET missing")


def test_phase1_inv023_incomplete_required_gate_forbids_pass() -> None:
    root = find_validation_root()
    digests = compute_current_digests(root)
    with tempfile.TemporaryDirectory() as tmpd:
        ap, ah = write_json_artifact(Path(tmpd) / "ref.json", {"rank_match": True})
        w = build_execution_witness(
            study_id="EV-103", run_id="V3INV023", profile="reference",
            command_or_callable="ref_check", succeeded=True, exit_code=0,
        )
        rec = EvidenceRecord(
            evidence_id="E-INV023", study_id="EV-103", run_id="V3INV023",
            capability_id="FMAP-NUMERICS", claim_id="NUMERICAL-QUARANTINE-001",
            evidence_type="independent_comparison", target_commit="target_sha_123",
            target_version="1.0.0", validator_commit="validator_sha_456",
            protocol_hash=digests["protocol_digest"], threshold_hash=digests["threshold_digest"],
            dataset_hashes={"D01": "hash1"}, comparator_identity="COMP-SVD",
            environment_hash=w.environment_hash, artifact_path=ap, artifact_hash=ah,
            created_at=w.completed_at, metrics={"rank_match": True},
            uncertainty={"method": "exact_tol"}, negative_findings_retained=True,
            is_non_empirical_fixture=True,
        )
        bundle = EvidenceBundle("EV-103", "V3INV023", "reference", w, (rec,))
        integrity = verify_evidence_bundle(
            bundle,
            expected_protocol_hash=digests["protocol_digest"],
            expected_threshold_hash=digests["threshold_digest"],
        )
        # Require VAL-16 (which is NOT_STARTED) -> INV-023 must prevent PASSED!
        _, outcome = evaluate_gates_from_evidence(
            bundle, integrity,
            public_access_verified=True, comparator_available=True,
            capability_available=True, data_available=True, acceptance_passed=True,
            gate_applicability={ValidationGateId.VAL_16: GateApplicability.REQUIRED},
        )
        if outcome != ValidationOutcome.INCONCLUSIVE:
            raise AssertionError(f"INV-023 violated: incomplete REQUIRED gate yielded {outcome}")


def test_cohort_dependency_families_and_evidence_inflation() -> None:
    audit = audit_cohort_dependency_families()
    if audit["total_families"] != 15:
        raise AssertionError(f"Expected 15 dependency families, got {audit['total_families']}")
    if not (audit["all_dependent_flagged"] and audit["all_corrected_ei_unity"] and audit["unknown_dependence_propagated"]):
        raise AssertionError(f"Dependency audit failed: {audit}")
    undef = compute_evidence_inflation(4, 0)
    if undef["evidence_inflation"] is not None or undef["status"] != "UNAVAILABLE_UNDEFINED_DENOMINATOR":
        raise AssertionError("Zero denominator must return UNAVAILABLE_UNDEFINED_DENOMINATOR")


def test_60_mandatory_governance_challenges_and_numerical_agreement() -> None:
    gov = run_all_governance_challenges()
    if gov["total_challenges"] != 60 or gov["passed_challenges"] != 60 or not gov["all_mandatory_passed"]:
        raise AssertionError(f"Expected 60/60 governance challenges to pass, got {gov['passed_challenges']}/{gov['total_challenges']}")
    agr = compute_numerical_agreement([1.0, 2.0, 3.0], [1.0, 2.0000001, 3.0], abs_tol=1e-5, rel_tol=1e-5)
    if agr["tolerance_agreement"] != 1.0 or agr["n_comparable"] != 3:
        raise AssertionError(f"Unexpected numerical agreement: {agr}")
    ub = exact_zero_failure_upper_bound(60, alpha=0.05)
    if not (0.048 < ub["exact_upper_bound"] < 0.050):
        raise AssertionError(f"Unexpected exact zero-failure bound for n=60: {ub}")


def test_external_gates_and_embedded_v3_report() -> None:
    root = find_validation_root()
    rep = json.loads((root / "reports" / "enter_validate_3_0_execution_report.json").read_text(encoding="utf-8"))
    if rep["programme_status"]["total_ext_experiments"] != 40:
        raise AssertionError("Embedded v3.0 report must reconcile all 40 EXT-* experiments")
    if rep["programme_status"]["collapsed_scalar_score"] is not None:
        raise AssertionError("V1-V5 must never be collapsed to a scalar score")
    gate_map = {g["gate_id"]: g["status"] for g in rep["external_gates"]}
    eval_g = evaluate_external_release_gates(gate_map)
    if eval_g["total_gates"] != 12 or eval_g["passed_gates"] != 10 or eval_g["all_passed"]:
        raise AssertionError(f"Unexpected external gate summary: {eval_g}")
