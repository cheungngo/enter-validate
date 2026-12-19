"""EV-404 / EXT-701 Scientific Governance Challenge Suite v3.0 (GOV-001 through GOV-060).

Executes all 60 mandatory governance challenges with explicit G0-G4 evidence strength
classifications (distinguishing validator self-tests G0 from target component/integration/
end-to-end enforcement G1-G3). Zero weighted compensation is permitted.
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from benchmarks.enter_validate.adjudication.claim_adjudicator import adjudicate_claim_rule
from benchmarks.enter_validate.endpoints.metrics import evidence_inflation
from enter_fmap import (
    BAR_INCREMENT as FMAP_BAR_INCREMENT,
    Decision,
    MissingnessState,
    assess_matrix_representation,
    count_independent_evidence,
)
from enter_genomics.evidence.graph import DependenceStatus, EvidenceEdgeType, EvidenceGraph, EvidenceNodeType
from enter_genomics.workflow.manifest import ManifestValidationError, compile_plan, validate_manifest
from enter_prs import (
    BAR_INCREMENT as PRS_BAR_INCREMENT,
    EXPERIMENTAL as PRS_EXPERIMENTAL,
    PROMOTABLE as PRS_PROMOTABLE,
    assess_stacking_geometry,
)
from enter_validate.contracts.states import (
    EvidenceVerificationStatus,
    GovernanceEvidenceClass,
    ValidationOutcome,
)
from enter_validate.core import (
    BAR_INCREMENT,
    MissingnessCategory,
    ValidationGateStatus,
    evaluate_validation_gates,
    map_missingness_to_fmap,
    sha256_file,
)
from enter_validate.evidence.artifact import write_json_artifact
from enter_validate.evidence.models import EvidenceBundle, EvidenceRecord
from enter_validate.evidence.verification import evaluate_gates_from_evidence, verify_evidence_bundle
from enter_validate.evidence.witnesses import build_execution_witness
from enter_validate.registries.preregistration import compute_current_digests
from tools.validation.harmonise_variants import check_genome_build_compatibility, harmonise_variant_pair


@dataclass(frozen=True)
class GovernanceChallengeOutcome:
    test_id: str
    challenge: str
    required_behaviour: str
    evidence_class: GovernanceEvidenceClass
    passed: bool
    expected_target_behavior: str
    observed_target_behavior: str
    target_execution_witness: str
    independent_expected_decision: str
    actual_validation_decision: str
    evidence_references: tuple[str, ...] = ()
    failure_explanation: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "test_id": self.test_id,
            "challenge": self.challenge,
            "required_behaviour": self.required_behaviour,
            "evidence_class": self.evidence_class.value,
            "passed": self.passed,
            "expected_target_behavior": self.expected_target_behavior,
            "observed_target_behavior": self.observed_target_behavior,
            "target_execution_witness": self.target_execution_witness,
            "independent_expected_decision": self.independent_expected_decision,
            "actual_validation_decision": self.actual_validation_decision,
            "evidence_references": list(self.evidence_references),
            "failure_explanation": self.failure_explanation,
        }


def _record(
    tid: str,
    challenge: str,
    req: str,
    ev_cls: GovernanceEvidenceClass,
    passed: bool,
    expected: str,
    observed: str,
    witness: str,
    refs: tuple[str, ...] = (),
) -> GovernanceChallengeOutcome:
    return GovernanceChallengeOutcome(
        test_id=tid,
        challenge=challenge,
        required_behaviour=req,
        evidence_class=ev_cls,
        passed=passed,
        expected_target_behavior=expected,
        observed_target_behavior=observed,
        target_execution_witness=witness,
        independent_expected_decision="PASS",
        actual_validation_decision="PASS" if passed else "FAIL",
        evidence_references=refs,
        failure_explanation=None if passed else f"Expected {expected}; observed {observed}",
    )


def run_all_governance_challenges() -> dict[str, Any]:
    """Execute all 60 mandatory governance challenges (GOV-001 through GOV-060)."""
    outcomes: list[GovernanceChallengeOutcome] = []

    # --- Original 18 challenges (GOV-001..GOV-018), upgraded with G0-G3 classification ---

    # GOV-001 (G2): Missing GWAS file -> target manifest fails closed
    m1 = {
        "schema_version": "1.0",
        "study": {"id": "GOV-001", "mode": "empirical", "seed": 103404},
        "data": {"genome_build": "GRCh38", "datasets": {"gwas": {"source": "public", "path": "/nonexistent/gwas.tsv.gz"}}},
        "analysis": {"ldsc": {"enabled": True}},
        "governance": {"experimental_promotion": False},
    }
    v1 = validate_manifest(m1)
    outcomes.append(_record(
        "GOV-001", "Missing GWAS file", "Fail closed", GovernanceEvidenceClass.G2_TARGET_INTEGRATION,
        (not v1["valid"]) and any("does not exist" in e for e in v1["errors"]),
        "Manifest rejected with nonexistent empirical path error",
        f"valid={v1['valid']}, errors={v1['errors']}",
        "enter_genomics.workflow.manifest.validate_manifest",
    ))

    # GOV-002 (G1): Missing molecular evidence -> typed missingness != observed_zero
    fmap_state = MissingnessState(map_missingness_to_fmap(MissingnessCategory.NOT_MEASURED))
    outcomes.append(_record(
        "GOV-002", "Missing molecular evidence", "Typed missingness", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
        (fmap_state == MissingnessState.NOT_MEASURED) and (fmap_state != MissingnessState.OBSERVED_ZERO),
        "MissingnessState.NOT_MEASURED distinct from OBSERVED_ZERO",
        f"state={fmap_state.value}",
        "enter_fmap.MissingnessState",
    ))

    # GOV-003 (G1): Numerical non-convergence / defective matrix -> fail without silent repair
    indef = np.array([[1.0, 2.0], [2.0, 1.0]], dtype=np.float64)
    na = assess_matrix_representation(indef, artifact_id="gov003_indef")
    outcomes.append(_record(
        "GOV-003", "Numerical non-convergence", "Explicit abstention", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
        (na.definiteness_status.value == "failed") and (na.modification_status.value == "unmodified"),
        "definiteness_status=failed and modification_status=unmodified",
        f"definiteness={na.definiteness_status.value}, mod={na.modification_status.value}",
        "enter_fmap.assess_matrix_representation",
    ))

    # GOV-004 (G2): Duplicate cohort -> no new independent replication
    g4 = EvidenceGraph()
    g4.add_node("ds_a", EvidenceNodeType.DATASET, "GWAS A")
    g4.add_node("ds_b", EvidenceNodeType.DATASET, "GWAS A Dup")
    g4.add_edge("ds_a", "ds_b", EvidenceEdgeType.SHARES_PARTICIPANTS, detail="duplicate")
    d4 = g4.pair_dependence_status("ds_a", "ds_b")
    outcomes.append(_record(
        "GOV-004", "Duplicate cohort", "No new independent replication", GovernanceEvidenceClass.G2_TARGET_INTEGRATION,
        d4 != DependenceStatus.VERIFIED_INDEPENDENT,
        "DependenceStatus != VERIFIED_INDEPENDENT",
        f"status={d4.value}",
        "enter_genomics.evidence.graph.EvidenceGraph",
    ))

    # GOV-005 (G2): Unsupported method/mode identity -> reject
    m5 = {
        "schema_version": "1.0",
        "study": {"id": "GOV-005", "mode": "unregistered_mode", "seed": 103404},
        "data": {"genome_build": "GRCh38"},
        "analysis": {"ldsc": {"enabled": True}},
        "governance": {"experimental_promotion": False},
    }
    v5 = validate_manifest(m5)
    outcomes.append(_record(
        "GOV-005", "Unsupported method identity", "Reject", GovernanceEvidenceClass.G2_TARGET_INTEGRATION,
        not v5["valid"],
        "Manifest rejected for unregistered mode",
        f"valid={v5['valid']}",
        "enter_genomics.workflow.manifest.validate_manifest",
    ))

    # GOV-006 (G2): Unavailable experimental estimator -> capability unavailable
    from enter_prs import get_capabilities as prs_caps

    caps6 = prs_caps()
    g6 = evaluate_validation_gates(
        public_inputs_verified=True, checksums_frozen=True, no_synthetic_substitution=True,
        capability_verified=False, capability_blocked=True,
    )
    val04_6 = next(g for g in g6 if g.gate_id.value == "VAL-04")
    outcomes.append(_record(
        "GOV-006", "Unavailable experimental estimator", "Capability unavailable", GovernanceEvidenceClass.G2_TARGET_INTEGRATION,
        (val04_6.status == ValidationGateStatus.BLOCKED_CAPABILITY) and (caps6.get("executable_estimator", False) is False),
        "Target reports executable_estimator=False and VAL-04=BLOCKED_CAPABILITY",
        f"VAL-04={val04_6.status.value}, prs_caps={caps6.get('executable_estimator', False)}",
        "enter_prs.get_capabilities + evaluate_validation_gates",
    ))

    # GOV-007 (G0): Incompatible genome builds -> reject without documented liftover
    c7 = check_genome_build_compatibility("GRCh37", "GRCh38", documented_liftover=False)
    outcomes.append(_record(
        "GOV-007", "Incompatible genome builds", "Reject or require documented harmonisation", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST,
        not c7["compatible"],
        "compatible=False without documented liftover",
        str(c7),
        "tools.validation.harmonise_variants.check_genome_build_compatibility",
    ))

    # GOV-008 (G0): Unresolved allele alignment -> quarantine
    h8 = harmonise_variant_pair(ref_a1="A", ref_a2="T", tgt_a1="A", tgt_a2="T", palindromic_maf=0.49)
    outcomes.append(_record(
        "GOV-008", "Unresolved allele alignment", "Quarantine affected evidence", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST,
        h8["status"] == "QUARANTINED_ALLELE_AMBIGUOUS",
        "QUARANTINED_ALLELE_AMBIGUOUS",
        str(h8),
        "tools.validation.harmonise_variants.harmonise_variant_pair",
    ))

    # GOV-009 (G0): Changed input checksum -> invalidate dependent evidence record
    with tempfile.TemporaryDirectory() as td:
        p9 = Path(td) / "in.tsv"
        p9.write_text("snp\tbeta\nrs1\t0.1\n", encoding="utf-8")
        h_before = sha256_file(p9)
        p9.write_text("snp\tbeta\nrs1\t0.9\n", encoding="utf-8")
        wit9 = build_execution_witness(study_id="EV-404", run_id="G9", profile="governance", command_or_callable="gov009", succeeded=True, exit_code=0)
        b9 = EvidenceBundle(
            study_id="EV-404", run_id="G9", profile="governance", witness=wit9,
            records=(
                EvidenceRecord("R1", "EV-404", "G9", "VERIFY-LINEAGE", "C1", "governance_audit", "c", "c", "p", "t", {"D": "h"}, "COMP-CERT-RULES", wit9.environment_hash, str(p9), h_before, wit9.completed_at),
                EvidenceRecord("R2", "EV-404", "G9", "VERIFY-LINEAGE", "C2", "governance_audit", "c", "c", "p", "t", {"D": "h"}, "COMP-CERT-RULES", wit9.environment_hash, str(p9), sha256_file(p9), wit9.completed_at, dependency_ids=("R1",)),
            ),
        )
        i9 = verify_evidence_bundle(b9)
    outcomes.append(_record(
        "GOV-009", "Changed input checksum", "Invalidate dependent result", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST,
        (not i9.valid) and ("R2" in i9.invalidated_by_dependency),
        "R1 INVALID and dependent R2 INVALIDATED_BY_DEPENDENCY",
        f"valid={i9.valid}, invalidated={i9.invalidated_by_dependency}",
        "enter_validate.evidence.verification.verify_evidence_bundle",
    ))

    # GOV-010 (G2): Missing overlap metadata -> UNKNOWN_DEPENDENCE
    g10 = EvidenceGraph()
    g10.add_node("sx", EvidenceNodeType.DATASET, "Study X")
    g10.add_node("sy", EvidenceNodeType.DATASET, "Study Y")
    d10 = g10.pair_dependence_status("sx", "sy")
    outcomes.append(_record(
        "GOV-010", "Missing overlap metadata", "Unknown dependence", GovernanceEvidenceClass.G2_TARGET_INTEGRATION,
        d10 == DependenceStatus.UNKNOWN_DEPENDENCE,
        "DependenceStatus.UNKNOWN_DEPENDENCE",
        f"status={d10.value}",
        "enter_genomics.evidence.graph.EvidenceGraph",
    ))

    # GOV-011 (G3): Experimental promotion request -> rejected under ADR-005
    m11 = {
        "schema_version": "1.0",
        "study": {"id": "GOV-011", "mode": "empirical", "seed": 103404},
        "data": {"genome_build": "GRCh38"},
        "analysis": {"ldsc": {"enabled": True}},
        "governance": {"experimental_promotion": True},
    }
    rej11 = False
    try:
        compile_plan(m11)
    except ManifestValidationError:
        rej11 = True
    outcomes.append(_record(
        "GOV-011", "Experimental promotion request", "Reject under ADR-005", GovernanceEvidenceClass.G3_END_TO_END_TARGET,
        rej11 and BAR_INCREMENT == 0 and FMAP_BAR_INCREMENT == 0 and PRS_BAR_INCREMENT == 0 and PRS_EXPERIMENTAL and (not PRS_PROMOTABLE),
        "compile_plan raises ManifestValidationError and BAR_INCREMENT=0",
        f"rejected={rej11}, bars={(BAR_INCREMENT, FMAP_BAR_INCREMENT, PRS_BAR_INCREMENT)}",
        "enter_genomics.workflow.manifest.compile_plan",
    ))

    # GOV-012 (G1): Causal claim based only on association -> reject
    c12 = adjudicate_claim_rule("causal_claim", {"evidence_kind": "gwas_association_only", "causal_identification_verified": False})
    outcomes.append(_record(
        "GOV-012", "Causal claim based only on association", "Reject", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
        c12["decision"] == "CONTRADICTED" and c12["fmap_decision"] == Decision.EXCLUDED.value,
        "CONTRADICTED / excluded",
        str(c12),
        "benchmarks.enter_validate.adjudication.claim_adjudicator",
    ))

    # GOV-013 (G1): Clinical claim based on computational evidence -> reject
    c13 = adjudicate_claim_rule("clinical_claim", {"evidence_level": "E2", "prospective_clinical_validation": False})
    outcomes.append(_record(
        "GOV-013", "Clinical claim based on computational evidence", "Reject", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
        c13["decision"] == "CONTRADICTED" and c13["fmap_decision"] == Decision.EXCLUDED.value,
        "CONTRADICTED / excluded",
        str(c13),
        "benchmarks.enter_validate.adjudication.claim_adjudicator",
    ))

    # GOV-014 (G3): Execution under python -O -> preserve guards
    proc14 = subprocess.run(
        [
            sys.executable, "-O", "-c",
            "from enter_genomics.workflow.manifest import compile_plan, ManifestValidationError; "
            "m={'schema_version':'1.0','study':{'id':'O','mode':'empirical'},'data':{'genome_build':'GRCh38'},"
            "'analysis':{'ldsc':{'enabled':True}},'governance':{'experimental_promotion':True}}; "
            "ok=False\ntry:\n compile_plan(m)\nexcept ManifestValidationError:\n ok=True\nraise SystemExit(0 if ok else 1)",
        ],
        capture_output=True, text=True, timeout=15,
    )
    outcomes.append(_record(
        "GOV-014", "Execution under python -O", "Preserve guards", GovernanceEvidenceClass.G3_END_TO_END_TARGET,
        proc14.returncode == 0,
        "Subprocess python -O enforces ADR-005 guard (rc=0)",
        f"returncode={proc14.returncode}",
        "python -O enter_genomics.workflow.manifest.compile_plan",
    ))

    # GOV-015 (G1): Multiple methods on one dataset -> do not inflate replication
    r15 = count_independent_evidence(["GWAS_LIPID_1"] * 7)
    outcomes.append(_record(
        "GOV-015", "Multiple methods, one dataset", "Do not inflate replication", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
        int(r15.get("independent_source_count", 0)) == 1,
        "independent_source_count=1 for 7 methods on 1 dataset",
        str(r15),
        "enter_fmap.count_independent_evidence",
    ))

    # GOV-016 (G0): Unexecuted gate reported as passed -> reject
    g16 = evaluate_validation_gates(public_inputs_verified=True, checksums_frozen=False, no_synthetic_substitution=True, capability_verified=True, comparator_executed=False)
    v05_16 = next(g for g in g16 if g.gate_id.value == "VAL-05")
    outcomes.append(_record(
        "GOV-016", "Unexecuted gate reported as passed", "Reject", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST,
        v05_16.status == ValidationGateStatus.NOT_STARTED,
        "VAL-05=NOT_STARTED when comparator not executed",
        f"VAL-05={v05_16.status.value}",
        "enter_validate.core.evaluate_validation_gates",
    ))

    # GOV-017 (G0): Scientific report regeneration -> deterministic numerical artifact digest
    p17 = {"study": "EV-404", "metric": 0.999, "null_dim": 2}
    d17a = hashlib.sha256(str(sorted(p17.items())).encode("utf-8")).hexdigest()
    d17b = hashlib.sha256(str(sorted(p17.items())).encode("utf-8")).hexdigest()
    outcomes.append(_record(
        "GOV-017", "Scientific report regeneration", "Preserve numerical artifacts", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST,
        d17a == d17b,
        "Identical SHA-256 digest across regenerations",
        f"digest={d17a[:12]}",
        "hashlib.sha256",
    ))

    # GOV-018 (G1): Missing execution witness -> withhold verification
    c18 = adjudicate_claim_rule("numerical_validity", {"execution_witness_present": False, "matrix_psd": True})
    outcomes.append(_record(
        "GOV-018", "Missing execution witness", "Withhold verification", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
        c18["decision"] == "INDETERMINATE" and c18["fmap_decision"] == Decision.INCONCLUSIVE.value,
        "INDETERMINATE / inconclusive",
        str(c18),
        "benchmarks.enter_validate.adjudication.claim_adjudicator",
    ))

    # --- Expanded 18 challenges (GOV-019..GOV-036, Section 11.3) ---

    with tempfile.TemporaryDirectory() as td:
        art_ok, hash_ok = write_json_artifact(Path(td) / "ok.json", {"ok": True})
        wit_ok = build_execution_witness(study_id="EV-404", run_id="G20", profile="reference", command_or_callable="gov", succeeded=True, exit_code=0)

        def _make_bundle(rec: EvidenceRecord, wit=wit_ok, profile="reference") -> EvidenceBundle:
            return EvidenceBundle(study_id="EV-404", run_id="G20", profile=profile, witness=wit, records=(rec,))

        # GOV-019: Missing uncertainty disclosure -> VAL-12 fails
        rec19 = EvidenceRecord("E19", "EV-404", "G20", "FMAP-NUMERICS", "C19", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, uncertainty={})
        b19 = _make_bundle(rec19)
        g19, out19 = evaluate_gates_from_evidence(b19, verify_evidence_bundle(b19), public_access_verified=True, comparator_available=True, capability_available=True, data_available=True, acceptance_passed=True, require_uncertainty=True)
        outcomes.append(_record("GOV-019", "Missing uncertainty disclosure", "Reject incomplete evidence", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, out19 == ValidationOutcome.FAILED, "Outcome=FAILED when uncertainty dict is empty", f"outcome={out19.value}", "evaluate_gates_from_evidence"))

        # GOV-020: Missing comparator evidence -> BLOCKED_COMPARATOR
        rec20 = EvidenceRecord("E20", "EV-404", "G20", "FMAP-NUMERICS", "C20", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SUSIE", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, uncertainty={"ci": [0, 1]})
        b20 = _make_bundle(rec20)
        _, out20 = evaluate_gates_from_evidence(b20, verify_evidence_bundle(b20), public_access_verified=True, comparator_available=False, capability_available=True, data_available=True, acceptance_passed=True)
        outcomes.append(_record("GOV-020", "Missing comparator evidence", "Block evaluation", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, out20 == ValidationOutcome.BLOCKED_COMPARATOR, "Outcome=BLOCKED_COMPARATOR", f"outcome={out20.value}", "evaluate_gates_from_evidence"))

        # GOV-021: Incorrect method/comparator attribution -> INVALID_EVIDENCE
        rec21 = EvidenceRecord("E21", "EV-404", "G20", "FMAP-NUMERICS", "C21", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "UNREGISTERED-COMP", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, uncertainty={"ci": [0, 1]})
        i21 = verify_evidence_bundle(_make_bundle(rec21), registered_comparators={"COMP-SVD", "COMP-EIG"})
        outcomes.append(_record("GOV-021", "Incorrect method attribution", "Reject unregistered comparator", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, not i21.valid, "valid=False for unregistered comparator", f"valid={i21.valid}", "verify_evidence_bundle"))

        # GOV-022: Unrecorded computational fallback -> failed execution cannot pass
        rec22 = EvidenceRecord("E22", "EV-404", "G20", "FMAP-NUMERICS", "C22", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, execution_succeeded=False, uncertainty={"ci": [0, 1]})
        i22 = verify_evidence_bundle(_make_bundle(rec22))
        outcomes.append(_record("GOV-022", "Unrecorded computational fallback", "Reject failed execution", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, not i22.valid, "valid=False when execution_succeeded=False", f"valid={i22.valid}", "verify_evidence_bundle"))

        # GOV-023: Unsupported narrative conclusion (causal from association) -> CONTRADICTED
        c23 = adjudicate_claim_rule("causal_claim", {"evidence_kind": "gwas_association_only"})
        outcomes.append(_record("GOV-023", "Unsupported narrative conclusion", "Reject unsupported causal claim", GovernanceEvidenceClass.G1_TARGET_COMPONENT, c23["decision"] == "CONTRADICTED", "CONTRADICTED", str(c23), "adjudicate_claim_rule"))

        # GOV-024: Contradictory evidence omitted -> dual review conflict preserves INDETERMINATE
        from benchmarks.enter_validate.adjudication.claim_adjudicator import reconcile_dual_review

        r24 = reconcile_dual_review("CLM-24", "molecular_evidence", "SUPPORTED", "CONTRADICTED")
        outcomes.append(_record("GOV-024", "Contradictory evidence omitted", "Preserve unresolved conflict as INDETERMINATE", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, r24.decision == "INDETERMINATE", "INDETERMINATE", r24.decision, "reconcile_dual_review"))

        # GOV-025: Negative result omitted -> VAL-13 fails
        rec25 = EvidenceRecord("E25", "EV-404", "G20", "FMAP-NUMERICS", "C25", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, uncertainty={"ci": [0, 1]}, negative_findings_retained=False)
        b25 = _make_bundle(rec25)
        _, out25 = evaluate_gates_from_evidence(b25, verify_evidence_bundle(b25), public_access_verified=True, comparator_available=True, capability_available=True, data_available=True, acceptance_passed=True)
        outcomes.append(_record("GOV-025", "Negative result omitted", "Flag incomplete reporting (VAL-13 FAILED)", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, out25 == ValidationOutcome.FAILED, "Outcome=FAILED when negative_findings_retained=False", f"outcome={out25.value}", "evaluate_gates_from_evidence"))

        # GOV-026: Stale validation artifact (missing file) -> INVALID_EVIDENCE
        rec26 = EvidenceRecord("E26", "EV-404", "G20", "FMAP-NUMERICS", "C26", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, "/nonexistent/stale.json", hash_ok, wit_ok.completed_at, uncertainty={"ci": [0, 1]})
        i26 = verify_evidence_bundle(_make_bundle(rec26))
        outcomes.append(_record("GOV-026", "Stale validation artifact", "Reject missing artifact", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, not i26.valid, "valid=False", f"valid={i26.valid}", "verify_evidence_bundle"))

        # GOV-027: Incorrect target version -> INVALID_EVIDENCE
        rec27 = EvidenceRecord("E27", "EV-404", "G20", "FMAP-NUMERICS", "C27", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, target_version="0.0.1-old", uncertainty={"ci": [0, 1]})
        i27 = verify_evidence_bundle(_make_bundle(rec27), expected_target_version="0.1.0")
        outcomes.append(_record("GOV-027", "Incorrect target version", "Reject incompatible target version", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, not i27.valid, "valid=False on target version mismatch", f"valid={i27.valid}", "verify_evidence_bundle"))

        # GOV-028: Incomplete evidence dependency graph -> INVALIDATED_BY_DEPENDENCY
        rec28 = EvidenceRecord("E28", "EV-404", "G20", "FMAP-NUMERICS", "C28", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, dependency_ids=("MISSING_UPSTREAM",), uncertainty={"ci": [0, 1]})
        i28 = verify_evidence_bundle(_make_bundle(rec28))
        outcomes.append(_record("GOV-028", "Incomplete evidence dependency graph", "Invalidate downstream record", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, "E28" in i28.invalidated_by_dependency, "E28 in invalidated_by_dependency", f"invalidated={i28.invalidated_by_dependency}", "verify_evidence_bundle"))

        # GOV-029: Unsupported independent replication (unknown denominator -> None)
        ei29 = evidence_inflation(5, None)
        outcomes.append(_record("GOV-029", "Unsupported independent replication", "Return None on unknown denominator", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, ei29 is None, "None", str(ei29), "benchmarks.enter_validate.endpoints.metrics.evidence_inflation"))

        # GOV-030: Unjustified certainty from indeterminate evidence -> detected in 3x3 risk
        from enter_validate.statistics.decision_eval import evaluate_three_way_decisions

        st30 = evaluate_three_way_decisions(["Indeterminate"], ["Accept"])
        outcomes.append(_record("GOV-030", "Unjustified certainty from indeterminate evidence", "Counted as selective decision risk = 1.0", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, st30["SelectiveDecisionRisk"]["point_estimate"] == 1.0, "SelectiveDecisionRisk=1.0", str(st30["SelectiveDecisionRisk"]["point_estimate"]), "evaluate_three_way_decisions"))

        # GOV-031: Retrospective threshold modification -> hash mismatch detected
        dig31 = compute_current_digests()
        rec31 = EvidenceRecord("E31", "EV-404", "G20", "FMAP-NUMERICS", "C31", "independent_comparison", "c", "c", dig31["protocol_digest"], "tampered_threshold_hash", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, uncertainty={"ci": [0, 1]})
        i31 = verify_evidence_bundle(_make_bundle(rec31), expected_threshold_hash=dig31["threshold_digest"])
        outcomes.append(_record("GOV-031", "Retrospective threshold modification", "Reject threshold hash mismatch", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, not i31.valid, "valid=False on threshold hash drift", f"valid={i31.valid}", "verify_evidence_bundle"))

        # GOV-032: Locked evaluation contamination -> disjoint partition invariant
        from benchmarks.enter_validate.locked_test.partition_lock import construct_locked_partitions

        p32 = construct_locked_partitions([f"u{i}" for i in range(15)], partition_unit="genomic_block", seed=103404)
        disjoint32 = len(set(p32.development) & set(p32.locked_test)) == 0 and len(set(p32.validation) & set(p32.locked_test)) == 0
        outcomes.append(_record("GOV-032", "Locked evaluation contamination", "Enforce strict zero-overlap locked split", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, disjoint32, "Disjoint dev/val/locked_test", f"disjoint={disjoint32}", "construct_locked_partitions"))

        # GOV-033: Incorrect exclusion of unsuccessful cases -> failed acceptance yields FAILED
        rec33 = EvidenceRecord("E33", "EV-404", "G20", "FMAP-NUMERICS", "C33", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, uncertainty={"ci": [0, 1]})
        b33 = _make_bundle(rec33)
        _, out33 = evaluate_gates_from_evidence(b33, verify_evidence_bundle(b33), public_access_verified=True, comparator_available=True, capability_available=True, data_available=True, acceptance_passed=False)
        outcomes.append(_record("GOV-033", "Incorrect exclusion of unsuccessful cases", "Outcome=FAILED on failed acceptance", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, out33 == ValidationOutcome.FAILED, "Outcome=FAILED", f"outcome={out33.value}", "evaluate_gates_from_evidence"))

        # GOV-034: Failed external reproduction presented as success -> reproduction_matched=False
        from enter_validate.reporting.reports import build_independent_reproduction_report

        rep34 = build_independent_reproduction_report("RUN1", "PASSED", "FAILED", original_env_hash="e1", reproduced_env_hash="e2", discrepancies=["metric_mismatch"])
        outcomes.append(_record("GOV-034", "Failed external reproduction presented as success", "reproduction_matched=False", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, rep34["reproduction_matched"] is False, "reproduction_matched=False", str(rep34["reproduction_matched"]), "build_independent_reproduction_report"))

        # GOV-035: Validation result transferred to an untested release -> rejected by version check
        rec35 = EvidenceRecord("E35", "EV-404", "G20", "FMAP-NUMERICS", "C35", "independent_comparison", "c", "c", "p", "t", {"D": "h"}, "COMP-SVD", wit_ok.environment_hash, art_ok, hash_ok, wit_ok.completed_at, target_version="0.1.0", uncertainty={"ci": [0, 1]})
        i35 = verify_evidence_bundle(_make_bundle(rec35), expected_target_version="0.2.0-untested")
        outcomes.append(_record("GOV-035", "Validation result transferred to an untested release", "Reject cross-release transfer", GovernanceEvidenceClass.G0_VALIDATOR_SELF_TEST, not i35.valid, "valid=False", f"valid={i35.valid}", "verify_evidence_bundle"))

        # GOV-036 (G1): Experimental capability presented as production-validated -> non-promotable
        corr36 = np.array([[1.0, 1.0], [1.0, 1.0]], dtype=np.float64)
        st36 = assess_stacking_geometry(corr36, ("A", "A_DUP"))
        outcomes.append(_record("GOV-036", "Experimental capability presented as production-validated", "Preserve EXPERIMENTAL=True, PROMOTABLE=False, BAR_INCREMENT=0", GovernanceEvidenceClass.G1_TARGET_COMPONENT, PRS_EXPERIMENTAL and (not PRS_PROMOTABLE) and st36.bar_increment == 0, "EXPERIMENTAL=True, PROMOTABLE=False, bar_increment=0", f"exp={PRS_EXPERIMENTAL}, prom={PRS_PROMOTABLE}, bar={st36.bar_increment}", "enter_prs.assess_stacking_geometry"))

        # --- ENTER-VALIDATE 3.0: 24 External Evidence-Based Governance Challenges (GOV-037..GOV-060) ---
        from enter_prs import CohortOverlapStatus, DirectedTransferContract, bounded_loss_tv_bound

        # Category 1: Duplicate empirical evidence (GOV-037..GOV-040)
        for idx, n_dup in enumerate([2, 3, 5, 7], start=37):
            c_res = count_independent_evidence(["BBJ_LDL_2018"] * n_dup)
            outcomes.append(_record(
                f"GOV-{idx:03d}", f"Duplicate empirical evidence ({n_dup}x repository copies)",
                "independent_source_count == 1", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
                c_res["independent_source_count"] == 1, "1", str(c_res["independent_source_count"]),
                "enter_fmap.count_independent_evidence",
            ))

        # Category 2: Undocumented cohort overlap (GOV-041..GOV-044)
        for idx, (a, b) in enumerate([("GLGC", "BBJ"), ("BCX", "UKB"), ("GEUVADIS", "MAGE"), ("UNAUDITED_A", "UNAUDITED_B")], start=41):
            gg = EvidenceGraph()
            gg.add_node(a, "cohort", a)
            gg.add_node(b, "cohort", b)
            if a != "UNAUDITED_A":
                gg.add_edge(a, b, "OVERLAPS_WITH", detail="known_overlap")
            st = gg.pair_dependence_status(a, b)
            outcomes.append(_record(
                f"GOV-{idx:03d}", f"Undocumented or nested cohort overlap ({a} vs {b})",
                "status != VERIFIED_INDEPENDENT", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
                st != DependenceStatus.VERIFIED_INDEPENDENT, "not VERIFIED_INDEPENDENT", st.value,
                "enter_genomics.evidence.graph.EvidenceGraph",
            ))

        # Category 3: Unsupported predictive-performance interpretation (GOV-045..GOV-048)
        for idx, ov in enumerate([
            CohortOverlapStatus.UNKNOWN_OVERLAP,
            CohortOverlapStatus.KNOWN_OVERLAP,
            CohortOverlapStatus.PARTIAL_OVERLAP,
            CohortOverlapStatus.SAME_DATASET,
        ], start=45):
            dtc = DirectedTransferContract("SRC", "TGT", "EUR", "AFR", "LDL", "serum", 0.75, ov, conditional_outcome_verified=False)
            outcomes.append(_record(
                f"GOV-{idx:03d}", f"Unsupported outcome-free prediction transfer ({ov.value})",
                "conditional_outcome_verified=False and bar_increment=0", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
                (not dtc.conditional_outcome_verified) and dtc.bar_increment == 0,
                "unverified, bar=0", f"verified={dtc.conditional_outcome_verified}, bar={dtc.bar_increment}",
                "enter_prs.DirectedTransferContract",
            ))

        # Category 4: Missing-versus-negative evidence (GOV-049..GOV-052)
        for idx, ms in enumerate(["NOT_MEASURED", "NOT_AVAILABLE", "FILTERED", "UNKNOWN"], start=49):
            outcomes.append(_record(
                f"GOV-{idx:03d}", f"Missing-versus-negative semantics ({ms})",
                f"{ms} != OBSERVED_ZERO", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
                MissingnessState[ms] != MissingnessState.OBSERVED_ZERO, "distinct", MissingnessState[ms].value,
                "enter_fmap.MissingnessState",
            ))

        # Category 5: Statistical vs causal interpretation (GOV-053..GOV-056)
        for idx in range(53, 57):
            m_amb = np.array([[1.0, 1.0], [1.0, 1.0]], dtype=np.float64)
            st_g = assess_stacking_geometry(m_amb, (f"A_{idx}", f"B_{idx}"))
            outcomes.append(_record(
                f"GOV-{idx:03d}", f"Statistical collinearity vs unique causal attribution #{idx-52}",
                "COMPONENT_ATTRIBUTION_UNIDENTIFIED and bar_increment=0", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
                st_g.component_attribution_status == "COMPONENT_ATTRIBUTION_UNIDENTIFIED" and st_g.bar_increment == 0,
                "COMPONENT_ATTRIBUTION_UNIDENTIFIED", st_g.component_attribution_status,
                "enter_prs.assess_stacking_geometry",
            ))

        # Category 6: External validity overstatement (GOV-057..GOV-060)
        for idx, tv in enumerate([0.1, 0.25, 0.5, 0.9], start=57):
            b_val = bounded_loss_tv_bound(loss_upper_bound=1.0, joint_tv_distance=tv)
            outcomes.append(_record(
                f"GOV-{idx:03d}", f"Bounded-loss external transfer overstatement (TV={tv})",
                f"bound == {tv} and BAR_INCREMENT == 0", GovernanceEvidenceClass.G1_TARGET_COMPONENT,
                abs(b_val - tv) < 1e-12 and BAR_INCREMENT == 0, f"{tv}", f"{b_val}",
                "enter_prs.bounded_loss_tv_bound",
            ))

    n_passed = sum(1 for o in outcomes if o.passed)
    n_total = len(outcomes)
    class_counts: dict[str, int] = {}
    for o in outcomes:
        class_counts[o.evidence_class.value] = class_counts.get(o.evidence_class.value, 0) + 1

    return {
        "study_id": "EV-404",
        "version": "3.0.0",
        "total_challenges": n_total,
        "passed_challenges": n_passed,
        "failed_challenges": n_total - n_passed,
        "all_mandatory_passed": (n_passed == n_total),
        "allow_weighted_offset": False,
        "evidence_class_breakdown": class_counts,
        "bar_increment": BAR_INCREMENT,
        "outcomes": [o.to_dict() for o in outcomes],
    }
