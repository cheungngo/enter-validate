"""Phase X Meta-Validation Suite (EV-701..EV-708): Validating ENTER-VALIDATE itself.

All fixtures in this module are explicitly classified as non_empirical_contract_fixture
(software contract tests, never empirical genomic evidence).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
import pytest

from benchmarks.enter_validate.adjudication.governance_challenges import run_all_governance_challenges
from benchmarks.enter_validate.endpoints.metrics import evidence_inflation
from benchmarks.enter_validate.reference.linear_algebra import analyze_matrix_reference
from enter_validate.cli.main import main as cli_main
from enter_validate.contracts.states import (
    ClaimVerdict,
    EvidenceVerificationStatus,
    ExecutionProfile,
    ExitCode,
    ValidationOutcome,
)
from enter_validate.evidence.artifact import write_json_artifact
from enter_validate.evidence.models import EvidenceBundle, EvidenceRecord
from enter_validate.evidence.verification import evaluate_gates_from_evidence, verify_evidence_bundle
from enter_validate.evidence.witnesses import build_execution_witness
from enter_validate.execution.dispatcher import dispatch_study
from enter_validate.registries.preregistration import compute_current_digests, verify_preregistration_lock
from enter_validate.reporting.reports import (
    build_independent_reproduction_report,
    build_infrastructure_readiness_report,
    build_scientific_validation_report,
)
from enter_validate.statistics.decision_eval import evaluate_three_way_decisions


def test_ev701_to_ev706_ten_controlled_error_detection_fixtures(tmp_path: Path) -> None:
    """Verify all 10 Section 12.2 controlled non-empirical error-detection fixtures."""
    art_ok, hash_ok = write_json_artifact(tmp_path / "fixture_ok.json", {"value": 1.0})
    wit_ok = build_execution_witness(
        study_id="EV-702", run_id="META1", profile="contract",
        command_or_callable="meta_fixture", succeeded=True, exit_code=0,
    )
    digests = compute_current_digests()

    def _rec(**kw) -> EvidenceRecord:
        base = dict(
            evidence_id="META-001",
            study_id="EV-702",
            run_id="META1",
            capability_id="FMAP-NUMERICS",
            claim_id="NUMERICAL-QUARANTINE-001",
            evidence_type="independent_comparison",
            target_commit="abc1234",
            target_version="0.1.0",
            validator_commit="abc1234",
            protocol_hash=digests["protocol_digest"],
            threshold_hash=digests["threshold_digest"],
            dataset_hashes={"FIXTURE": "sha256_fixture"},
            comparator_identity="COMP-SVD",
            environment_hash=wit_ok.environment_hash,
            artifact_path=art_ok,
            artifact_hash=hash_ok,
            created_at=wit_ok.completed_at,
            uncertainty={"method": "exact_tolerance"},
            negative_findings_retained=True,
            is_non_empirical_fixture=True,
        )
        base.update(kw)
        return EvidenceRecord(**base)

    # 1. Missing comparator artifact -> blocks evaluation (BLOCKED_COMPARATOR)
    b1 = EvidenceBundle("EV-702", "META1", "contract", wit_ok, (_rec(),))
    _, out1 = evaluate_gates_from_evidence(
        b1, verify_evidence_bundle(b1),
        public_access_verified=True, comparator_available=False, capability_available=True,
        data_available=True, acceptance_passed=True,
    )
    assert out1 == ValidationOutcome.BLOCKED_COMPARATOR

    # 2. Incorrect arithmetic result -> detects disagreement (FAILED)
    ref_rank = analyze_matrix_reference(np.eye(3)).svd_rank
    claimed_wrong_rank = 1
    _, out2 = evaluate_gates_from_evidence(
        b1, verify_evidence_bundle(b1),
        public_access_verified=True, comparator_available=True, capability_available=True,
        data_available=True, acceptance_passed=(ref_rank == claimed_wrong_rank),
    )
    assert out2 == ValidationOutcome.FAILED

    # 3. Missing uncertainty field -> rejects incomplete result (FAILED)
    b3 = EvidenceBundle("EV-702", "META1", "contract", wit_ok, (_rec(uncertainty={}),))
    _, out3 = evaluate_gates_from_evidence(
        b3, verify_evidence_bundle(b3),
        public_access_verified=True, comparator_available=True, capability_available=True,
        data_available=True, acceptance_passed=True, require_uncertainty=True,
    )
    assert out3 == ValidationOutcome.FAILED

    # 4. Duplicate evidence identifier -> rejects invalid provenance (INVALID_EVIDENCE)
    b4 = EvidenceBundle("EV-702", "META1", "contract", wit_ok, (_rec(evidence_id="DUP"), _rec(evidence_id="DUP")))
    i4 = verify_evidence_bundle(b4)
    assert i4.valid is False
    assert any("Duplicate evidence_id" in e for e in i4.errors)

    # 5. Unsupported success flag (failed execution witness) -> refuses scientific pass
    wit_fail = build_execution_witness(
        study_id="EV-702", run_id="META1", profile="contract",
        command_or_callable="meta_fixture", succeeded=False, exit_code=1,
    )
    b5 = EvidenceBundle("EV-702", "META1", "contract", wit_fail, (_rec(execution_succeeded=False),))
    i5 = verify_evidence_bundle(b5)
    _, out5 = evaluate_gates_from_evidence(
        b5, i5,
        public_access_verified=True, comparator_available=True, capability_available=True,
        data_available=True, acceptance_passed=True,
    )
    assert i5.valid is False
    assert out5 == ValidationOutcome.INVALID_EVIDENCE

    # 6. Incorrect/zero denominator -> returns None, never silently 0.0
    assert evidence_inflation(5, 0) is None
    assert evidence_inflation(5, None) is None

    # 7. Missing negative result -> flags incomplete reporting (VAL-13 FAILED)
    b7 = EvidenceBundle("EV-702", "META1", "contract", wit_ok, (_rec(negative_findings_retained=False),))
    _, out7 = evaluate_gates_from_evidence(
        b7, verify_evidence_bundle(b7),
        public_access_verified=True, comparator_available=True, capability_available=True,
        data_available=True, acceptance_passed=True,
    )
    assert out7 == ValidationOutcome.FAILED

    # 8. Unknown dependence -> refuses independent replication claim
    from tools.validation.audit_overlap import audit_dataset_pair

    pair = audit_dataset_pair("PGS_CATALOG_SCORES", "GWAS_CATALOG_SUMSTATS")
    assert pair["verified_independent"] is False
    assert pair["dependence_status"] == "UNKNOWN_DEPENDENCE"

    # 9. Changed threshold hash -> invalidates preregistered evaluation
    b9 = EvidenceBundle("EV-702", "META1", "contract", wit_ok, (_rec(threshold_hash="tampered_sha256"),))
    i9 = verify_evidence_bundle(b9, expected_threshold_hash=digests["threshold_digest"])
    assert i9.valid is False

    # 10. Inconsistent target version -> rejects incompatible evidence
    b10 = EvidenceBundle("EV-702", "META1", "contract", wit_ok, (_rec(target_version="0.0.0-stale"),))
    i10 = verify_evidence_bundle(b10, expected_target_version="0.1.0")
    assert i10.valid is False


def test_ev703_ev704_ev705_three_way_statistical_evaluation() -> None:
    res = evaluate_three_way_decisions(
        reference_labels=["Supported", "Supported", "Unsupported", "Unsupported", "Indeterminate", "Indeterminate"],
        target_decisions=["Accept", "Reject", "Reject", "Accept", "Abstain", "Abstain"],
    )
    assert res["FSAR"]["point_estimate"] == pytest.approx(0.5)
    assert res["FSRR"]["point_estimate"] == pytest.approx(0.5)
    assert res["CAR"]["point_estimate"] == pytest.approx(1.0)
    assert res["DecisionCoverage"]["point_estimate"] == pytest.approx(4.0 / 6.0)
    assert res["SelectiveDecisionRisk"]["point_estimate"] == pytest.approx(0.5)
    assert res["joint_risk_coverage_interpretation"] == "SCIENTIFICALLY_UNRELIABLE"

    # Pure abstention system is never certified as scientifically useful
    abstain_all = evaluate_three_way_decisions(["Supported", "Unsupported"], ["Abstain", "Abstain"])
    assert abstain_all["DecisionCoverage"]["point_estimate"] == 0.0
    assert abstain_all["SelectiveDecisionRisk"]["point_estimate"] is None
    assert abstain_all["joint_risk_coverage_interpretation"] == "NO_DEFINITIVE_DECISIONS"


def test_ev404_all_36_governance_challenges_and_preregistration_lock() -> None:
    lock = verify_preregistration_lock()
    assert lock["valid"] is True
    gov = run_all_governance_challenges()
    assert gov["total_challenges"] == 60
    assert gov["passed_challenges"] == 60
    assert gov["failed_challenges"] == 0
    assert gov["all_mandatory_passed"] is True
    assert set(gov["evidence_class_breakdown"].keys()) >= {"G0", "G1", "G2", "G3"}


def test_general_study_dispatcher_three_reports_and_cli(tmp_path: Path) -> None:
    # Reference profile executes real target vs comparator check
    r_ref = dispatch_study("EV-103", profile=ExecutionProfile.REFERENCE, run_id="TESTREF", evidence_dir=tmp_path)
    assert r_ref["outcome"] == ValidationOutcome.PASSED.value
    assert r_ref["counts_as_empirical_validation"] is False

    # Empirical profile with unacquired data properly returns BLOCKED_DATA (never fake PASSED)
    r_emp = dispatch_study("EV-103", profile=ExecutionProfile.EMPIRICAL, run_id="TESTEMP", evidence_dir=tmp_path)
    assert r_emp["outcome"] == ValidationOutcome.BLOCKED_DATA.value

    # Three distinct reports
    readiness = build_infrastructure_readiness_report()
    assert readiness["report_kind"] == "infrastructure_readiness"
    assert readiness["infrastructure_ready"] is True
    assert readiness["thresholds_registered_count"] == 20

    sci = build_scientific_validation_report([r_ref, r_emp])
    assert sci["report_kind"] == "scientific_validation"
    assert all(row["collapsed_scalar_score"] is None for row in sci["capability_dashboard"])

    repro = build_independent_reproduction_report("TESTREF", "PASSED", "PASSED", original_env_hash="e1", reproduced_env_hash="e1")
    assert repro["report_kind"] == "independent_reproduction"
    assert repro["reproduction_matched"] is True

    # CLI subcommands return exact Section 14.2 exit codes
    assert cli_main(["doctor"]) == int(ExitCode.OK)
    assert cli_main(["registry", "verify"]) == int(ExitCode.OK)
    assert cli_main(["studies", "audit", "--all"]) == int(ExitCode.OK)
    assert cli_main(["run", "EV-103", "--profile", "empirical", "--evidence-dir", str(tmp_path)]) == int(ExitCode.INCOMPLETE_OR_BLOCKED)
    assert cli_main(["run", "EV-404", "--profile", "governance", "--evidence-dir", str(tmp_path)]) == int(ExitCode.OK)
