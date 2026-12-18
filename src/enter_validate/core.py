"""ENTER-VALIDATE: Public-Data Empirical Validation Programme core contracts and evaluators.

Implements the falsification-first empirical validation architecture for ENTER-Genomics
(20 studies EV-101..EV-404, 5 validation dimensions V1..V5, 6 evidence levels E0..E5,
16 programme-specific validation gates VAL-01..VAL-16, and public-only dataset access
governance).

All scientific guards use explicit runtime checks (never bare ``assert``) so they remain
active under ``python -O`` (INV-012). Experimental promotion is permanently disabled
(``BAR_INCREMENT = 0``, ADR-005).
"""

from __future__ import annotations

import hashlib
import json
import tomllib
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Mapping, Sequence

BAR_INCREMENT: int = 0
PROGRAMME_ID: str = "ENTER-VALIDATE"
PROGRAMME_VERSION: str = "0.1.0"


class ValidationDimension(str, Enum):
    """Five independent validation dimensions (Section 2.1); never collapsed to one score."""

    V1_COMPUTATIONAL_CORRECTNESS = "V1"
    V2_EMPIRICAL_RELIABILITY = "V2"
    V3_STATISTICAL_IDENTIFICATION = "V3"
    V4_EXTERNAL_REPRODUCIBILITY = "V4"
    V5_SCIENTIFIC_GOVERNANCE = "V5"


class EvidenceLevel(str, Enum):
    """Empirical evidence hierarchy (Section 2.2); E1-E4 never auto-promote to causal/clinical."""

    E0_CONTRACT_SCHEMA = "E0"
    E1_MATHEMATICAL_NUMERICAL = "E1"
    E2_PUBLISHED_REPRODUCTION = "E2"
    E3_INDEPENDENT_COHORT = "E3"
    E4_ORTHOGONAL_EXPERIMENTAL = "E4"
    E5_PROSPECTIVE_CLINICAL = "E5"


class ValidationGateId(str, Enum):
    """Sixteen programme-specific validation gates (Section 30), supplementing Gates A-P."""

    VAL_01 = "VAL-01"  # Every input publicly accessible
    VAL_02 = "VAL-02"  # Every source version and checksum frozen
    VAL_03 = "VAL-03"  # No synthetic genomic substitution
    VAL_04 = "VAL-04"  # Scientific capability verified before execution
    VAL_05 = "VAL-05"  # Independent comparator executed
    VAL_06 = "VAL-06"  # Numerical correctness evaluated
    VAL_07 = "VAL-07"  # Identification behaviour evaluated
    VAL_08 = "VAL-08"  # Missingness integrity verified
    VAL_09 = "VAL-09"  # Dataset dependence audited
    VAL_10 = "VAL-10"  # Negative controls completed
    VAL_11 = "VAL-11"  # Locked evaluation completed
    VAL_12 = "VAL-12"  # Statistical uncertainty reported
    VAL_13 = "VAL-13"  # Negative findings retained
    VAL_14 = "VAL-14"  # Offline reproducibility verified
    VAL_15 = "VAL-15"  # ADR-005 quarantine preserved
    VAL_16 = "VAL-16"  # Independent scientific review completed


class ValidationGateStatus(str, Enum):
    """Eight-state validation gate status (Section 30). Blocked != Passed."""

    NOT_STARTED = "NOT_STARTED"
    BLOCKED_DATA = "BLOCKED_DATA"
    BLOCKED_CAPABILITY = "BLOCKED_CAPABILITY"
    EXECUTED = "EXECUTED"
    PASSED = "PASSED"
    FAILED = "FAILED"
    INDETERMINATE = "INDETERMINATE"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class MissingnessCategory(str, Enum):
    """EV-105 molecular missingness taxonomy mapped to enter_fmap.MissingnessState."""

    NOT_MEASURED = "NOT_MEASURED"
    NOT_RELEASED = "NOT_RELEASED"
    NOT_TESTED = "NOT_TESTED"
    FILTERED_OUT = "FILTERED_OUT"
    VARIANT_UNAVAILABLE = "VARIANT_UNAVAILABLE"
    ALLELE_AMBIGUOUS = "ALLELE_AMBIGUOUS"
    NON_CONVERGENCE = "NON_CONVERGENCE"
    INSUFFICIENT_SUPPORT = "INSUFFICIENT_SUPPORT"
    UNKNOWN = "UNKNOWN"


MISSINGNESS_TO_FMAP_STATE: dict[str, str] = {
    MissingnessCategory.NOT_MEASURED.value: "not_measured",
    MissingnessCategory.NOT_RELEASED.value: "not_available",
    MissingnessCategory.NOT_TESTED.value: "not_applicable",
    MissingnessCategory.FILTERED_OUT.value: "filtered",
    MissingnessCategory.VARIANT_UNAVAILABLE.value: "not_available",
    MissingnessCategory.ALLELE_AMBIGUOUS.value: "failed_validation",
    MissingnessCategory.NON_CONVERGENCE.value: "failed_validation",
    MissingnessCategory.INSUFFICIENT_SUPPORT.value: "below_reporting_limit",
    MissingnessCategory.UNKNOWN.value: "unknown",
}

CLAIM_DECISION_TO_FMAP: dict[str, str] = {
    "SUPPORTED": "certified",
    "CONTRADICTED": "excluded",
    "INDETERMINATE": "inconclusive",
}

FMAP_TO_CLAIM_DECISION: dict[str, str] = {v: k for k, v in CLAIM_DECISION_TO_FMAP.items()}

EXCLUDED_ACCESS_KEYWORDS: tuple[str, ...] = (
    "uk_biobank_individual",
    "ukb_individual",
    "all_of_us_individual",
    "dbgap_controlled",
    "finngen_individual",
    "gtex_individual_genotype",
    "proprietary_reference",
    "controlled_access",
    "restricted_access",
    "synthetic_genotype",
    "synthetic_phenotype",
    "artificial_causal",
    "simulated_phenotype",
)

PERMITTED_TRANSFORMATIONS: dict[str, str] = {
    "empirical_cohort_splitting": "internal_validation",
    "bootstrap_resampling": "uncertainty_estimation",
    "variant_masking": "empirical_stress_test",
    "reference_panel_substitution": "sensitivity_analysis",
    "sample_size_subsampling": "empirical_stress_test",
    "variant_order_permutation": "metamorphic_verification",
    "allele_recoding": "metamorphic_verification",
}

PROHIBITED_TRANSFORMATIONS: dict[str, str] = {
    "artificial_genotype_generation": "synthetic",
    "artificial_phenotype_generation": "synthetic",
    "injecting_invented_causal_variants": "synthetic",
    "replacing_missing_with_generated_values": "scientific_violation",
}

VALIDATION_GATE_DESCRIPTIONS: dict[ValidationGateId, str] = {
    ValidationGateId.VAL_01: "Every input publicly accessible",
    ValidationGateId.VAL_02: "Every source version and checksum frozen",
    ValidationGateId.VAL_03: "No synthetic genomic substitution",
    ValidationGateId.VAL_04: "Scientific capability verified before execution",
    ValidationGateId.VAL_05: "Independent comparator executed",
    ValidationGateId.VAL_06: "Numerical correctness evaluated",
    ValidationGateId.VAL_07: "Identification behaviour evaluated",
    ValidationGateId.VAL_08: "Missingness integrity verified",
    ValidationGateId.VAL_09: "Dataset dependence audited",
    ValidationGateId.VAL_10: "Negative controls completed",
    ValidationGateId.VAL_11: "Locked evaluation completed",
    ValidationGateId.VAL_12: "Statistical uncertainty reported",
    ValidationGateId.VAL_13: "Negative findings retained",
    ValidationGateId.VAL_14: "Offline reproducibility verified",
    ValidationGateId.VAL_15: "ADR-005 quarantine preserved",
    ValidationGateId.VAL_16: "Independent scientific review completed",
}

VALIDATION_STUDY_DIRS: tuple[str, ...] = (
    "EV-101_ld_equivalence",
    "EV-102_population_resolution",
    "EV-103_numerical_quarantine",
    "EV-104_reference_mismatch",
    "EV-105_molecular_missingness",
    "EV-106_molecular_equivalence",
    "EV-107_claim_certification",
    "EV-108_finemapping_reproduction",
    "EV-201_directional_transfer",
    "EV-202_transfer_bounds",
    "EV-203_ensemble_geometry",
    "EV-204_pgs_performance",
    "EV-301_local_correlation",
    "EV-302_network_dependence",
    "EV-303_edge_reliability",
    "EV-304_spectral_certification",
    "EV-401_lipid_genomics",
    "EV-402_blood_genomics",
    "EV-403_evidence_discrimination",
    "EV-404_governance",
)

REQUIRED_STUDY_FILES: tuple[str, ...] = (
    "study.json",
    "protocol.md",
    "hypotheses.toml",
    "datasets.lock.json",
    "analysis_plan.toml",
    "endpoints.toml",
    "acceptance.toml",
    "comparators.toml",
    "dependencies.json",
    "limitations.md",
    "expected_artifacts.json",
)


class ValidationPolicyError(ValueError):
    """Raised when an ENTER-VALIDATE scientific or access policy invariant is violated."""


@dataclass(frozen=True)
class DatasetEligibilityVerdict:
    dataset_id: str
    eligible: bool
    access_tier: str
    reasons: tuple[str, ...]
    parent_dataset_id: str | None = None
    transformation: str | None = None
    counts_as_independent_replication: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "eligible": self.eligible,
            "access_tier": self.access_tier,
            "reasons": list(self.reasons),
            "parent_dataset_id": self.parent_dataset_id,
            "transformation": self.transformation,
            "counts_as_independent_replication": self.counts_as_independent_replication,
        }


@dataclass(frozen=True)
class ValidationGateResult:
    gate_id: ValidationGateId
    status: ValidationGateStatus
    requirement: str
    detail: str
    evidence_ids: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate_id": self.gate_id.value,
            "status": self.status.value,
            "requirement": self.requirement,
            "detail": self.detail,
            "evidence_ids": list(self.evidence_ids),
        }


@dataclass(frozen=True)
class ValidationStudySummary:
    study_id: str
    directory: str
    manifest_valid: bool
    required_files_present: bool
    missing_files: tuple[str, ...]
    gates: tuple[ValidationGateResult, ...] = ()
    dimension_outcomes: dict[str, str] = field(default_factory=dict)
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "study_id": self.study_id,
            "directory": self.directory,
            "manifest_valid": self.manifest_valid,
            "required_files_present": self.required_files_present,
            "missing_files": list(self.missing_files),
            "gates": [g.to_dict() for g in self.gates],
            "dimension_outcomes": dict(self.dimension_outcomes),
            "bar_increment": self.bar_increment,
        }


def find_validation_root(start: str | Path | None = None) -> Path:
    """Locate the repository root containing ``studies/enter_validate``."""
    base = Path(start).resolve() if start is not None else Path(__file__).resolve()
    for candidate in (base, *base.parents):
        if (candidate / "studies" / "enter_validate").is_dir() and (candidate / "registries" / "validation").is_dir():
            return candidate
    raise FileNotFoundError("Could not locate repository root containing studies/enter_validate and registries/validation.")


def sha256_file(path: str | Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_validation_registries(repo_root: str | Path | None = None) -> dict[str, dict[str, Any]]:
    """Load all seven TOML registries under ``registries/validation/``."""
    root = find_validation_root(repo_root)
    reg_dir = root / "registries" / "validation"
    names = (
        "datasets",
        "cohorts",
        "dependencies",
        "comparators",
        "endpoints",
        "thresholds",
        "capabilities",
    )
    loaded: dict[str, dict[str, Any]] = {}
    for name in names:
        p = reg_dir / f"{name}.toml"
        if not p.exists():
            raise FileNotFoundError(f"Missing validation registry: {p}")
        loaded[name] = tomllib.loads(p.read_text(encoding="utf-8"))
    return loaded


def check_dataset_eligibility(record: Mapping[str, Any]) -> DatasetEligibilityVerdict:
    """Enforce Section 3.2 (Dataset Access Policy) and Section 3.3 (Permitted Transformations)."""
    dataset_id = str(record.get("id", record.get("dataset_id", "UNKNOWN")))
    access_tier = str(record.get("access_tier", "unknown")).lower()
    reasons: list[str] = []

    if record.get("controlled_access", False) is True:
        reasons.append("Controlled-access individual-level dataset is excluded under Section 3.2.")
    if record.get("synthetic", False) is True or record.get("synthetic_fallback", False) is True:
        reasons.append("Synthetic genomic data or synthetic fallback is excluded under Section 3.2 and INV-003.")
    if record.get("requires_application", False) is True or record.get("requires_author_permission", False) is True:
        reasons.append("Data requiring institutional application or author permission is excluded.")
    if access_tier not in {"open_access", "public_summary_statistics", "public_metadata", "public_derived_empirical"}:
        reasons.append(f"Unsupported or non-public access_tier: {access_tier!r}.")

    text_blob = " ".join(
        str(record.get(k, "")).lower()
        for k in ("id", "dataset_id", "name", "source", "access_tier", "notes")
    )
    for kw in EXCLUDED_ACCESS_KEYWORDS:
        if kw in text_blob:
            reasons.append(f"Matched excluded dataset policy keyword: {kw!r}.")

    transformation = record.get("transformation")
    parent_id = record.get("parent_dataset_id")
    counts_independent = True
    if transformation is not None:
        t_key = str(transformation).lower()
        if t_key in PROHIBITED_TRANSFORMATIONS:
            reasons.append(
                f"Prohibited transformation {t_key!r} ({PROHIBITED_TRANSFORMATIONS[t_key]})."
            )
        elif t_key not in PERMITTED_TRANSFORMATIONS:
            reasons.append(f"Unregistered transformation {t_key!r}.")
        else:
            if not parent_id:
                reasons.append("Derived empirical stress test must retain parent_dataset_id.")
            counts_independent = False

    return DatasetEligibilityVerdict(
        dataset_id=dataset_id,
        eligible=len(reasons) == 0,
        access_tier=access_tier,
        reasons=tuple(reasons),
        parent_dataset_id=str(parent_id) if parent_id else None,
        transformation=str(transformation) if transformation else None,
        counts_as_independent_replication=counts_independent,
    )


def map_missingness_to_fmap(category: str | MissingnessCategory) -> str:
    """Map EV-105 missingness taxonomy cleanly to enter_fmap.MissingnessState values."""
    key = category.value if isinstance(category, MissingnessCategory) else str(category).upper()
    if key not in MISSINGNESS_TO_FMAP_STATE:
        raise ValidationPolicyError(f"Unknown missingness category: {category!r}")
    return MISSINGNESS_TO_FMAP_STATE[key]


def evaluate_validation_gates(
    *,
    public_inputs_verified: bool,
    checksums_frozen: bool,
    no_synthetic_substitution: bool,
    capability_verified: bool,
    capability_blocked: bool = False,
    data_blocked: bool = False,
    comparator_executed: bool = False,
    numerics_evaluated: bool = False,
    identification_evaluated: bool = False,
    missingness_verified: bool = False,
    dependence_audited: bool = False,
    negative_controls_completed: bool = False,
    locked_evaluation_completed: bool = False,
    uncertainty_reported: bool = False,
    negative_findings_retained: bool = True,
    offline_reproducible: bool = False,
    adr005_quarantine_preserved: bool = True,
    independent_review_completed: bool = False,
) -> tuple[ValidationGateResult, ...]:
    """Evaluate programme-specific validation gates VAL-01..VAL-16.

    Never converts BLOCKED_CAPABILITY or BLOCKED_DATA into PASSED.
    """
    if BAR_INCREMENT != 0:
        raise ValidationPolicyError("BAR_INCREMENT must remain strictly 0.")

    def _status(flag: bool, *, blocked_by_cap: bool = False, blocked_by_data: bool = False) -> ValidationGateStatus:
        if blocked_by_cap:
            return ValidationGateStatus.BLOCKED_CAPABILITY
        if blocked_by_data:
            return ValidationGateStatus.BLOCKED_DATA
        return ValidationGateStatus.PASSED if flag else ValidationGateStatus.NOT_STARTED

    def _strict_fail(flag: bool) -> ValidationGateStatus:
        return ValidationGateStatus.PASSED if flag else ValidationGateStatus.FAILED

    mapping: list[tuple[ValidationGateId, ValidationGateStatus, str]] = [
        (ValidationGateId.VAL_01, _strict_fail(public_inputs_verified), "Public-only input accessibility check"),
        (ValidationGateId.VAL_02, _status(checksums_frozen, blocked_by_data=data_blocked), "Frozen source versions and SHA-256 checksums"),
        (ValidationGateId.VAL_03, _strict_fail(no_synthetic_substitution), "Zero synthetic genomic substitution"),
        (ValidationGateId.VAL_04, ValidationGateStatus.BLOCKED_CAPABILITY if capability_blocked else _strict_fail(capability_verified), "Scientific capability verification prior to execution"),
        (ValidationGateId.VAL_05, _status(comparator_executed, blocked_by_cap=capability_blocked, blocked_by_data=data_blocked), "Pinned independent comparator execution"),
        (ValidationGateId.VAL_06, _status(numerics_evaluated, blocked_by_cap=capability_blocked, blocked_by_data=data_blocked), "Independent numerical correctness evaluation"),
        (ValidationGateId.VAL_07, _status(identification_evaluated, blocked_by_cap=capability_blocked, blocked_by_data=data_blocked), "Statistical identification and ambiguity evaluation"),
        (ValidationGateId.VAL_08, _status(missingness_verified, blocked_by_cap=capability_blocked, blocked_by_data=data_blocked), "Typed missingness integrity (MISS != 0.0)"),
        (ValidationGateId.VAL_09, _status(dependence_audited, blocked_by_data=data_blocked), "Cohort and dataset dependence graph audit"),
        (ValidationGateId.VAL_10, _status(negative_controls_completed, blocked_by_cap=capability_blocked, blocked_by_data=data_blocked), "Preregistered negative control completion"),
        (ValidationGateId.VAL_11, _status(locked_evaluation_completed, blocked_by_cap=capability_blocked, blocked_by_data=data_blocked), "Locked held-out test evaluation"),
        (ValidationGateId.VAL_12, _status(uncertainty_reported, blocked_by_cap=capability_blocked, blocked_by_data=data_blocked), "Uncertainty intervals (bootstrap / cluster-robust / rule-of-3)"),
        (ValidationGateId.VAL_13, _strict_fail(negative_findings_retained), "Negative and indeterminate findings retained in registry"),
        (ValidationGateId.VAL_14, _status(offline_reproducible, blocked_by_data=data_blocked), "Offline replay reproducibility verified"),
        (ValidationGateId.VAL_15, _strict_fail(adr005_quarantine_preserved), "ADR-005 experimental quarantine preserved (BAR_INCREMENT = 0)"),
        (ValidationGateId.VAL_16, _status(independent_review_completed), "Independent dual-reviewer scientific adjudication"),
    ]

    return tuple(
        ValidationGateResult(
            gate_id=gid,
            status=st,
            requirement=VALIDATION_GATE_DESCRIPTIONS[gid],
            detail=detail,
        )
        for gid, st, detail in mapping
    )


def inspect_validation_study(study_dir: str | Path) -> ValidationStudySummary:
    """Verify structural completeness and Study Manifest v1 validity for a validation study."""
    from enter_genomics.workflow.manifest import load_manifest, validate_manifest

    sdir = Path(study_dir)
    missing = tuple(f for f in REQUIRED_STUDY_FILES if not (sdir / f).exists())
    manifest_valid = False
    study_id = sdir.name.split("_", 1)[0]

    manifest_path = sdir / "study.json"
    if manifest_path.exists():
        manifest = load_manifest(manifest_path)
        study_id = str(manifest.get("study", {}).get("id", study_id))
        val = validate_manifest(manifest)
        manifest_valid = bool(val["valid"])

    return ValidationStudySummary(
        study_id=study_id,
        directory=sdir.name,
        manifest_valid=manifest_valid,
        required_files_present=len(missing) == 0,
        missing_files=missing,
    )


def inspect_all_validation_studies(repo_root: str | Path | None = None) -> list[ValidationStudySummary]:
    """Inspect all 20 ENTER-VALIDATE studies under ``studies/enter_validate/``."""
    root = find_validation_root(repo_root)
    base = root / "studies" / "enter_validate"
    return [inspect_validation_study(base / name) for name in VALIDATION_STUDY_DIRS]
