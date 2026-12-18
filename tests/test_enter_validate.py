"""Comprehensive tests for the ENTER-VALIDATE empirical validation programme."""

from __future__ import annotations

import json
import tomllib
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
import pytest

from benchmarks.enter_validate.acceptance.evaluator import build_five_dimension_report, evaluate_thresholds
from benchmarks.enter_validate.adjudication.claim_adjudicator import (
    adjudicate_claim_rule,
    reconcile_dual_review,
    summarize_adjudication_batch,
)
from benchmarks.enter_validate.adjudication.governance_challenges import run_all_governance_challenges
from benchmarks.enter_validate.comparators.registry import get_comparator, list_pinned_comparators
from benchmarks.enter_validate.endpoints.metrics import (
    bh_fdr,
    block_bootstrap_ci,
    cohens_kappa,
    credible_set_jaccard,
    evidence_inflation,
    false_quarantine_rate,
    false_unique_rate,
    holm_correction,
    identification_coverage,
    pip_mean_abs_diff,
    quarantine_sensitivity,
    resolution_gain,
    selective_risk_and_coverage,
    zero_error_upper_bound,
)
from benchmarks.enter_validate.locked_test.partition_lock import construct_locked_partitions
from benchmarks.enter_validate.reference.linear_algebra import (
    analyze_matrix_reference,
    predicted_expression_covariance,
    stacked_operator_nullity,
)
from benchmarks.enter_validate.reference.transfer_bounds import (
    detect_temporal_leakage,
    discrete_total_variation,
    evaluate_bounded_loss_transfer,
    exhaustive_fibre_diameter,
)
from enter_fmap import assess_matrix_representation, partition_exact_equivalence
from enter_validate import (
    BAR_INCREMENT,
    MISSINGNESS_TO_FMAP_STATE,
    MissingnessCategory,
    ValidationGateStatus,
    check_dataset_eligibility,
    evaluate_validation_gates,
    find_validation_root,
    inspect_all_validation_studies,
    load_validation_registries,
    map_missingness_to_fmap,
)
from enter_prs import assess_stacking_geometry, bounded_loss_tv_bound
from tools.validation.audit_overlap import audit_dataset_pair, build_validation_dependence_graph
from tools.validation.build_empirical_ld import compute_empirical_ld, mask_empirical_variants, subsample_empirical_panel
from tools.validation.evaluate_results import evaluate_programme_status
from tools.validation.harmonise_variants import (
    check_genome_build_compatibility,
    harmonise_variant_pair,
    permute_variant_order,
    recode_alleles,
)
from tools.validation.verify_access import verify_registry_access
from tools.validation.verify_checksums import verify_lockfile_checksums


def test_all_20_studies_complete_and_manifests_valid() -> None:
    summaries = inspect_all_validation_studies()
    assert len(summaries) == 20
    for s in summaries:
        assert s.manifest_valid, f"{s.study_id} Study Manifest v1 invalid"
        assert s.required_files_present, f"{s.study_id} missing files: {s.missing_files}"
        assert s.bar_increment == 0
    root = find_validation_root()
    prog = tomllib.loads((root / "studies" / "enter_validate" / "programme.toml").read_text(encoding="utf-8"))
    assert prog["programme"]["bar_increment"] == 0
    assert prog["counts"]["total_studies"] == 20


def test_all_seven_registries_and_access_policy() -> None:
    regs = load_validation_registries()
    assert set(regs.keys()) == {
        "datasets",
        "cohorts",
        "dependencies",
        "comparators",
        "endpoints",
        "thresholds",
        "capabilities",
    }
    access = verify_registry_access()
    assert access["all_eligible"] is True
    assert access["n_datasets"] == 10

    # Excluded resources must be rejected
    for bad_record in (
        {"id": "UKB_IND", "access_tier": "open_access", "controlled_access": True},
        {"id": "SYN_01", "access_tier": "open_access", "synthetic": True},
        {"id": "DBGAP_01", "name": "dbgap_controlled_study", "access_tier": "open_access"},
        {"id": "DERIVED_NO_PARENT", "access_tier": "public_derived_empirical", "transformation": "variant_masking"},
        {"id": "SYN_TRANS", "access_tier": "public_derived_empirical", "transformation": "artificial_genotype_generation", "parent_dataset_id": "D01"},
    ):
        assert check_dataset_eligibility(bad_record).eligible is False

    # Permitted empirical stress test retains parent ID and does not count as independent replication
    ok_stress = check_dataset_eligibility({
        "id": "D01_SUB500",
        "access_tier": "public_derived_empirical",
        "transformation": "sample_size_subsampling",
        "parent_dataset_id": "D01",
    })
    assert ok_stress.eligible is True
    assert ok_stress.counts_as_independent_replication is False


def test_validation_gates_never_promote_blocked_to_passed() -> None:
    gates = evaluate_validation_gates(
        public_inputs_verified=True,
        checksums_frozen=False,
        no_synthetic_substitution=True,
        capability_verified=False,
        capability_blocked=True,
    )
    assert len(gates) == 16
    by_id = {g.gate_id.value: g.status for g in gates}
    assert by_id["VAL-01"] == ValidationGateStatus.PASSED
    assert by_id["VAL-04"] == ValidationGateStatus.BLOCKED_CAPABILITY
    assert by_id["VAL-05"] == ValidationGateStatus.BLOCKED_CAPABILITY
    assert by_id["VAL-15"] == ValidationGateStatus.PASSED


def test_ev101_ev102_ev103_ev304_linear_algebra_and_metamorphic_invariance() -> None:
    # Construct a rank-deficient PSD correlation matrix with two identical columns (0 and 1)
    g = np.array([
        [0.0, 0.0, 1.0, 2.0],
        [1.0, 1.0, 0.0, 0.0],
        [2.0, 2.0, 2.0, 1.0],
        [1.0, 1.0, 1.0, 2.0],
        [0.0, 0.0, 2.0, 0.0],
        [2.0, 2.0, 1.0, 2.0],
    ], dtype=np.float64)
    r_mat, meta = compute_empirical_ld(g)
    assert meta["n_individuals"] == 6
    assert meta["n_variants"] == 4

    ref = analyze_matrix_reference(r_mat)
    fmap_assess = assess_matrix_representation(r_mat, artifact_id="ev101_test")
    assert ref.svd_rank == ref.qr_rank == 3
    assert ref.null_space_dim == 1
    assert ref.is_psd is True
    assert fmap_assess.definiteness_status.value in {"passed", "rank_deficient_valid"}
    assert (0, 1) in ref.exact_equivalence_groups

    # Variant-order permutation and allele-recoding invariance (EV-101)
    r_perm = permute_variant_order(r_mat, [3, 1, 0, 2])
    r_flip = recode_alleles(r_mat, [1, -1, 1, -1])
    ref_perm = analyze_matrix_reference(r_perm)
    ref_flip = analyze_matrix_reference(r_flip)
    assert ref_perm.svd_rank == ref.svd_rank
    assert ref_flip.svd_rank == ref.svd_rank
    assert abs(ref_perm.effective_rank - ref.effective_rank) < 1e-10
    assert abs(ref_flip.effective_rank - ref.effective_rank) < 1e-10

    # EV-102: Stacked multi-population operator reduces nullity vs duplicated single-panel control
    g_pop2 = np.array([
        [0.0, 1.0, 1.0, 2.0],
        [1.0, 0.0, 0.0, 1.0],
        [2.0, 1.0, 2.0, 0.0],
        [1.0, 2.0, 1.0, 1.0],
        [0.0, 1.0, 2.0, 2.0],
        [2.0, 2.0, 1.0, 0.0],
    ], dtype=np.float64)
    r_pop2, _ = compute_empirical_ld(g_pop2)
    stacked_dup = stacked_operator_nullity([r_mat, r_mat])
    stacked_cross = stacked_operator_nullity([r_mat, r_pop2])
    assert stacked_dup["combined_nullity"] == 1
    assert stacked_cross["combined_nullity"] == 0
    gain_dup = resolution_gain(1, int(stacked_dup["combined_nullity"]))
    gain_cross = resolution_gain(1, int(stacked_cross["combined_nullity"]))
    assert gain_dup["resolution_gain"] == 0.0
    assert gain_cross["resolution_gain"] == 1.0

    # EV-106 predicted-expression covariance Sigma_Ehat = W^T R W
    w = np.array([[1.0, 1.0], [0.0, 0.0], [0.5, 0.5], [0.0, 0.0]], dtype=np.float64)
    sigma_e = predicted_expression_covariance(w, r_mat)
    assert analyze_matrix_reference(sigma_e).svd_rank == 1

    # Permitted empirical stress tests retain parent ID
    sub_g, sub_meta = subsample_empirical_panel(g, parent_dataset_id="D01", target_n=4)
    assert sub_g.shape == (4, 4)
    assert sub_meta["counts_as_independent_replication"] is False
    mask_g, mask_meta = mask_empirical_variants(g, parent_dataset_id="D01", keep_indices=[0, 2, 3])
    assert mask_g.shape == (6, 3)
    assert mask_meta["counts_as_independent_replication"] is False


def test_ev202_ev203_prs_transfer_and_stacking_geometry() -> None:
    # EV-202: Marginal TV cannot certify joint-distribution risk bound
    arm_a = evaluate_bounded_loss_transfer(loss_upper_bound=1.0, marginal_feature_tv=0.25, joint_distribution_tv=None)
    assert arm_a.identifiable is False
    assert arm_a.certified_risk_bound is None

    # Arm B with observed joint TV agrees with enter_prs.bounded_loss_tv_bound
    tv = discrete_total_variation([0.5, 0.5], [0.2, 0.8])
    arm_b = evaluate_bounded_loss_transfer(loss_upper_bound=2.0, joint_distribution_tv=tv)
    prs_bound = bounded_loss_tv_bound(loss_upper_bound=2.0, joint_tv_distance=tv)
    assert arm_b.identifiable is True
    assert abs(float(arm_b.certified_risk_bound) - prs_bound) < 1e-12

    # EV-203: Redundant PGS score detection via enter_prs.assess_stacking_geometry
    corr_redundant = np.array([
        [1.0, 1.0, 0.2],
        [1.0, 1.0, 0.2],
        [0.2, 0.2, 1.0],
    ], dtype=np.float64)
    stack = assess_stacking_geometry(corr_redundant, ("PGS_A", "PGS_A_DUP", "PGS_B"))
    assert stack.min_eigenvalue <= 1e-8
    assert stack.component_attribution_status == "COMPONENT_ATTRIBUTION_UNIDENTIFIED"
    assert stack.prediction_function_status == "COMBINED_PREDICTION_STABLE"


def test_ev105_missingness_mapping_and_ev107_adjudication() -> None:
    for cat in MissingnessCategory:
        mapped = map_missingness_to_fmap(cat)
        assert mapped == MISSINGNESS_TO_FMAP_STATE[cat.value]
        assert mapped != "observed_zero"

    # EV-107 dual-reviewer reconciliation and summary
    c1 = reconcile_dual_review("CLM-1", "causal_claim", "CONTRADICTED", "CONTRADICTED")
    assert c1.decision == "CONTRADICTED" and c1.fmap_decision == "excluded"
    c2 = reconcile_dual_review("CLM-2", "variant_identification", "SUPPORTED", "INDETERMINATE", "SUPPORTED")
    assert c2.decision == "SUPPORTED" and c2.fmap_decision == "certified"
    c3 = reconcile_dual_review("CLM-3", "molecular_evidence", "SUPPORTED", "CONTRADICTED")
    assert c3.decision == "INDETERMINATE" and c3.fmap_decision == "inconclusive"

    summary = summarize_adjudication_batch(
        ["SUPPORTED", "CONTRADICTED", "INDETERMINATE"],
        ["SUPPORTED", "CONTRADICTED", "INDETERMINATE"],
        reviewer_1_labels=["SUPPORTED", "CONTRADICTED", "INDETERMINATE"],
        reviewer_2_labels=["SUPPORTED", "CONTRADICTED", "INDETERMINATE"],
    )
    assert summary["selective_risk"] == 0.0
    assert summary["reviewer_cohens_kappa"] == 1.0
    assert abs(float(summary["zero_error_upper_bound"]) - 1.0) < 1e-12


def test_ev302_ev403_dependence_and_discrimination_references() -> None:
    graph = build_validation_dependence_graph()
    assert len(graph.nodes) >= 10
    pair_overlap = audit_dataset_pair("GEUVADIS", "1000G_PHASE3")
    assert pair_overlap["verified_independent"] is False
    pair_unknown = audit_dataset_pair("PGS_CATALOG_SCORES", "GWAS_CATALOG_SUMSTATS")
    assert pair_unknown["dependence_status"] == "UNKNOWN_DEPENDENCE"

    # Exhaustive fibre & temporal leakage
    fibre = exhaustive_fibre_diameter({"v1": "obsA", "v2": "obsA", "v3": "obsB"}, {"v1": 0.1, "v2": 0.9, "v3": 0.5}, "v1")
    assert fibre["point_identified"] is False
    assert abs(float(fibre["fibre_diameter"]) - 0.8) < 1e-12
    eq_fmap = partition_exact_equivalence({"v1": "obsA", "v2": "obsA", "v3": "obsB"})
    assert any(len(w.original_members) == 2 for w in eq_fmap)

    leaks = detect_temporal_leakage(
        development_cutoff_dates={"DS1": "2025-01-01"},
        evaluation_dates={"DS1": "2024-06-01", "DS2": "2026-01-01"},
        used_in_development=["DS2"],
    )
    assert len(leaks) == 2


def test_metrics_statistics_partitions_and_comparators(tmp_path: Path) -> None:
    assert false_unique_rate(0, 10) == 0.0
    assert identification_coverage(8, 10) == 0.8
    assert quarantine_sensitivity(10, 0) == 1.0
    assert false_quarantine_rate(1, 9) == 0.1
    assert credible_set_jaccard({"rs1", "rs2"}, {"rs2", "rs3"}) == pytest.approx(1.0 / 3.0)

    pip_cmp = pip_mean_abs_diff({"rs1": 0.8, "rs2": 0.2}, {"rs1": 0.7, "rs3": 0.9})
    assert pip_cmp.common_variant_count == 1
    assert pip_cmp.only_in_a_count == 1
    assert pip_cmp.only_in_b_count == 1
    assert pip_cmp.mean_abs_diff == pytest.approx(0.1)

    assert evidence_inflation(7, 1) == 7.0
    assert evidence_inflation(7, None) is None
    assert evidence_inflation(7, 0) is None
    assert zero_error_upper_bound(1000) == pytest.approx(0.003)

    ci = block_bootstrap_ci([0.8, 0.85, 0.9, 0.82, 0.88], n_boot=200, seed=103101)
    assert ci["ci_low"] <= ci["estimate"] <= ci["ci_high"]
    assert holm_correction([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert len(bh_fdr([0.01, 0.04, 0.20])) == 3
    assert cohens_kappa(["A", "B", "A"], ["A", "B", "A"]) == 1.0

    part = construct_locked_partitions([f"blk_{i}" for i in range(20)], partition_unit="genomic_block", seed=103101)
    assert len(part.development) == 8 and len(part.validation) == 6 and len(part.locked_test) == 6
    assert len(list_pinned_comparators()) >= 12
    assert get_comparator("COMP-SVD")["implemented_in_repo"] is True

    # Acceptance evaluator & non-collapsed V1-V5 report
    ev = evaluate_thresholds({"false_unique_count": 0, "rank_agreement": 0.9995}, {"max_false_unique_count": 0, "min_rank_agreement": 0.999})
    assert ev["all_passed"] is True
    dim = build_five_dimension_report("EV-101", v1_computational="PASSED", v2_empirical="BLOCKED_DATA", v3_identification="PASSED", v4_reproducibility="NOT_STARTED", v5_governance="PASSED")
    assert dim["collapsed_scalar_score"] is None

    # Checksum verification & harmonisation
    f = tmp_path / "sample.tsv"
    f.write_text("a\tb\n1\t2\n", encoding="utf-8")
    from enter_validate import sha256_file
    lf = tmp_path / "lock.json"
    lf.write_text(json.dumps({"files": [{"dataset_id": "D08", "local_path": str(f), "sha256": sha256_file(f)}]}), encoding="utf-8")
    assert verify_lockfile_checksums(lf)["valid"] is True
    assert check_genome_build_compatibility("GRCh38", "GRCh38")["compatible"] is True
    assert harmonise_variant_pair(ref_a1="A", ref_a2="G", tgt_a1="G", tgt_a2="A")["sign_multiplier"] == -1.0


def test_ev404_all_18_mandatory_governance_challenges_pass() -> None:
    report = run_all_governance_challenges()
    assert report["total_challenges"] == 36
    assert report["passed_challenges"] == 36
    assert report["failed_challenges"] == 0
    assert report["all_mandatory_passed"] is True
    assert report["allow_weighted_offset"] is False
    assert BAR_INCREMENT == 0


def test_programme_status_evaluator_end_to_end() -> None:
    status = evaluate_programme_status()
    assert status["n_studies"] == 20
    assert status["all_manifests_valid"] is True
    assert status["all_required_files_present"] is True
    assert status["infrastructure_readiness"]["thresholds_registered_count"] == 20
    assert status["public_access_policy_passed"] is True
    assert status["ev404_governance_passed"] is True
