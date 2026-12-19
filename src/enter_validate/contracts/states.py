"""ENTER-VALIDATE 2.0 formal state machines, controlled vocabularies, and exit codes.

All enums and guards are enforced with explicit runtime checks (never bare ``assert``)
so they remain active under ``python -O``.
"""

from __future__ import annotations

from enum import Enum, IntEnum


class ValidationLifecycleState(str, Enum):
    """Explicit study lifecycle states (Section 3.4)."""

    REGISTERED = "REGISTERED"
    PREREGISTERED = "PREREGISTERED"
    READY = "READY"
    EXECUTING = "EXECUTING"
    EXECUTED = "EXECUTED"
    EVIDENCE_VERIFIED = "EVIDENCE_VERIFIED"
    EVALUATED = "EVALUATED"


class ValidationOutcome(str, Enum):
    """Ten-state validation outcome distinguishing inconclusive evidence from operational failure."""

    PASSED = "PASSED"
    FAILED = "FAILED"
    INCONCLUSIVE = "INCONCLUSIVE"
    BLOCKED_DATA = "BLOCKED_DATA"
    BLOCKED_CAPABILITY = "BLOCKED_CAPABILITY"
    BLOCKED_COMPARATOR = "BLOCKED_COMPARATOR"
    INVALID_EVIDENCE = "INVALID_EVIDENCE"
    EXECUTION_ERROR = "EXECUTION_ERROR"
    NOT_STARTED = "NOT_STARTED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class ClaimVerdict(str, Enum):
    """Nine-value controlled vocabulary for scoped scientific claim verdicts (Section 13.5)."""

    SUPPORTED_WITHIN_SCOPE = "SUPPORTED_WITHIN_SCOPE"
    PARTIALLY_SUPPORTED = "PARTIALLY_SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    INCONCLUSIVE = "INCONCLUSIVE"
    NOT_EVALUATED = "NOT_EVALUATED"
    BLOCKED_DATA = "BLOCKED_DATA"
    BLOCKED_CAPABILITY = "BLOCKED_CAPABILITY"
    INVALID_EVIDENCE = "INVALID_EVIDENCE"
    EXPERIMENTAL_NON_PROMOTABLE = "EXPERIMENTAL_NON_PROMOTABLE"


class ComparatorMaturity(str, Enum):
    """Comparator maturity levels C0-C5 (Section 6.2)."""

    C0_IDENTIFIED = "C0"
    C1_REGISTERED = "C1"
    C2_ADAPTER_AVAILABLE = "C2"
    C3_VERIFIED_KNOWN_ANSWERS = "C3"
    C4_EXECUTED_EMPIRICAL = "C4"
    C5_INDEPENDENTLY_REPRODUCED = "C5"


class ReferenceEvidenceType(str, Enum):
    """Five distinct types of reference evidence (Section 6.4)."""

    ANALYTICAL_MATHEMATICAL = "analytical_mathematical_reference"
    INDEPENDENT_IMPLEMENTATION = "independent_implementation"
    ESTABLISHED_EXTERNAL_SOFTWARE = "established_external_software"
    PUBLISHED_EMPIRICAL_RESULT = "published_empirical_result"
    INDEPENDENT_EXPERT_ADJUDICATION = "independent_expert_adjudication"


class GovernanceEvidenceClass(str, Enum):
    """Evidence strength classification for EV-404 governance challenges (Section 11.1)."""

    G0_VALIDATOR_SELF_TEST = "G0"
    G1_TARGET_COMPONENT = "G1"
    G2_TARGET_INTEGRATION = "G2"
    G3_END_TO_END_TARGET = "G3"
    G4_INDEPENDENTLY_REPRODUCED = "G4"


class DatasetLifecycleState(str, Enum):
    """Eight-stage dataset availability lifecycle (Section 10.1)."""

    REGISTERED = "REGISTERED"
    ELIGIBLE = "ELIGIBLE"
    ACQUIRED = "ACQUIRED"
    CHECKSUM_VERIFIED = "CHECKSUM_VERIFIED"
    PROVENANCE_VERIFIED = "PROVENANCE_VERIFIED"
    DEPENDENCE_AUDITED = "DEPENDENCE_AUDITED"
    FROZEN = "FROZEN"
    AVAILABLE_FOR_EVALUATION = "AVAILABLE_FOR_EVALUATION"


class DependenceClassification(str, Enum):
    """Six-class dataset dependence taxonomy (Section 10.2)."""

    VERIFIED_INDEPENDENT = "VERIFIED_INDEPENDENT"
    KNOWN_OVERLAP = "KNOWN_OVERLAP"
    POSSIBLE_OVERLAP = "POSSIBLE_OVERLAP"
    UNKNOWN_DEPENDENCE = "UNKNOWN_DEPENDENCE"
    IDENTICAL_SOURCE = "IDENTICAL_SOURCE"
    DERIVED_SOURCE = "DERIVED_SOURCE"


class ExecutionProfile(str, Enum):
    """Eight separated execution profiles (Section 5.4)."""

    UNIT = "unit"
    CONTRACT = "contract"
    GOVERNANCE = "governance"
    SMOKE = "smoke"
    REFERENCE = "reference"
    EMPIRICAL = "empirical"
    LOCKED = "locked"
    REPRODUCTION = "reproduction"


class PerformanceAuditLevel(str, Enum):
    """EV-204 four-level separation of published vs externally evaluated PRS metrics (Section 7.2)."""

    LEVEL_A_RETRIEVED = "LEVEL_A_PUBLISHED_RETRIEVED"
    LEVEL_B_CHECKED = "LEVEL_B_PUBLISHED_CHECKED"
    LEVEL_C_REPRODUCED = "LEVEL_C_INDEPENDENTLY_REPRODUCED"
    LEVEL_D_EXTERNALLY_EVALUATED = "LEVEL_D_EXTERNALLY_EVALUATED"


class EvidenceVerificationStatus(str, Enum):
    """Verification state of an evidence record or bundle."""

    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    INVALID = "INVALID"
    INVALIDATED_BY_DEPENDENCY = "INVALIDATED_BY_DEPENDENCY"


class ExitCode(IntEnum):
    """Proposed command exit codes 0-7 (Section 14.2)."""

    OK = 0
    UNEXPECTED_ERROR = 1
    READINESS_FAILED = 2
    SCIENTIFIC_ACCEPTANCE_FAILED = 3
    INCOMPLETE_OR_BLOCKED = 4
    INVALID_EVIDENCE = 5
    REPRODUCTION_FAILED = 6
    PREREGISTRATION_VIOLATION = 7


PROFILE_COUNTS_AS_EMPIRICAL: dict[ExecutionProfile, bool] = {
    ExecutionProfile.UNIT: False,
    ExecutionProfile.CONTRACT: False,
    ExecutionProfile.GOVERNANCE: False,
    ExecutionProfile.SMOKE: False,
    ExecutionProfile.REFERENCE: False,
    ExecutionProfile.EMPIRICAL: True,
    ExecutionProfile.LOCKED: True,
    ExecutionProfile.REPRODUCTION: True,
}


class ExecutionRole(str, Enum):
    """ENTER-VALIDATE 3.0 Phase 1 execution witness roles."""

    TARGET = "TARGET"
    INDEPENDENT_REFERENCE = "INDEPENDENT_REFERENCE"
    COMPARATOR = "COMPARATOR"
    ENDPOINT_EVALUATOR = "ENDPOINT_EVALUATOR"
    EVIDENCE_VERIFIER = "EVIDENCE_VERIFIER"
    INDEPENDENT_REPRODUCTION = "INDEPENDENT_REPRODUCTION"


class GateApplicability(str, Enum):
    """ENTER-VALIDATE 3.0 Phase 1 INV-023 gate applicability model."""

    REQUIRED = "REQUIRED"
    CONDITIONAL = "CONDITIONAL"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class ValidationLevel(str, Enum):
    """ENTER-VALIDATE 3.0 six external validation types (E1-E6)."""

    E1_MATHEMATICAL_VERIFICATION = "E1"
    E2_COMPUTATIONAL_REPRODUCTION = "E2"
    E3_PROCESSING_ROBUSTNESS = "E3"
    E4_EXTERNAL_EMPIRICAL_VALIDATION = "E4"
    E5_POPULATION_GENERALISATION = "E5"
    E6_INDEPENDENT_SCIENTIFIC_REPRODUCTION = "E6"


class ReproducibilityLevel(str, Enum):
    """ENTER-VALIDATE 3.0 Phase 8 independent reproducibility levels (R0-R5)."""

    R0_REPORT_INSPECTABLE = "R0"
    R1_ARTIFACTS_VERIFIABLE = "R1"
    R2_ORIGINAL_ENV_RERUN = "R2"
    R3_CLEAN_ENV_RERUN = "R3"
    R4_INDEPENDENT_OPERATOR = "R4"
    R5_INDEPENDENT_EVIDENCE = "R5"


class ImplementationMaturity(str, Enum):
    """ENTER-VALIDATE 3.0 Phase 0 implementation maturity scale (M0-M7)."""

    M0_DOCUMENTED = "M0"
    M1_TARGET_EXISTS = "M1"
    M2_EXECUTABLE_VIA_VALIDATOR = "M2"
    M3_INDEPENDENT_MATH_DONE = "M3"
    M4_EMPIRICAL_COMPARISON_DONE = "M4"
    M5_LOCKED_EVALUATION_DONE = "M5"
    M6_INDEPENDENT_REPRODUCTION_DONE = "M6"
    M7_INDEPENDENT_REVIEW_DONE = "M7"


class AccessClassification(str, Enum):
    """ENTER-VALIDATE 3.0 dataset access classification (A0-A7)."""

    A0_PUBLIC_EMPIRICAL = "A0"
    A1_PUBLIC_SUMMARY_STATS = "A1"
    A2_PUBLIC_AGGREGATE_RESULTS = "A2"
    A3_REGISTRATION_REQUIRED = "A3"
    A4_APPLICATION_REQUIRED = "A4"
    A5_CONTROLLED_ACCESS = "A5"
    A6_SYNTHETIC_OR_SIMULATED = "A6"
    A7_UNESTABLISHED = "A7"


class IndependenceClassification(str, Enum):
    """ENTER-VALIDATE 3.0 dataset scientific independence classification (I0-I6)."""

    I0_DUPLICATE = "I0"
    I1_DIFFERENT_PROCESSING = "I1"
    I2_INDEPENDENT_IMPLEMENTATION = "I2"
    I3_PARTIALLY_OVERLAPPING = "I3"
    I4_OVERLAP_UNRESOLVED = "I4"
    I5_NON_OVERLAPPING_EXTERNAL = "I5"
    I6_INDEPENDENT_COHORT_AND_TEAM = "I6"


class DatasetReadinessLevel(str, Enum):
    """ENTER-VALIDATE 3.0 Phase 4 dataset readiness levels (D0-D8)."""

    D0_REGISTERED = "D0"
    D1_ACCESS_CONFIRMED = "D1"
    D2_SOURCE_VERSION_ESTABLISHED = "D2"
    D3_ARTIFACT_ACQUIRED = "D3"
    D4_INTEGRITY_VERIFIED = "D4"
    D5_ENDPOINT_SUITABILITY_CONFIRMED = "D5"
    D6_DEPENDENCE_ASSESSED = "D6"
    D7_FROZEN_FOR_EVALUATION = "D7"
    D8_USED_IN_COMPLETED_STUDY = "D8"


class AcceptanceCategory(str, Enum):
    """ENTER-VALIDATE 3.0 four acceptance categories (H0-H3)."""

    H0_HARD_INVARIANT = "H0"
    H1_NUMERICAL_EQUIVALENCE = "H1"
    H2_EMPIRICAL_PERFORMANCE = "H2"
    H3_DESCRIPTIVE_OUTCOME = "H3"


class ExternalReleaseGateId(str, Enum):
    """ENTER-VALIDATE 3.0 twelve external scientific release gates (EXT-G01..EXT-G12)."""

    EXT_G01 = "EXT-G01"
    EXT_G02 = "EXT-G02"
    EXT_G03 = "EXT-G03"
    EXT_G04 = "EXT-G04"
    EXT_G05 = "EXT-G05"
    EXT_G06 = "EXT-G06"
    EXT_G07 = "EXT-G07"
    EXT_G08 = "EXT-G08"
    EXT_G09 = "EXT-G09"
    EXT_G10 = "EXT-G10"
    EXT_G11 = "EXT-G11"
    EXT_G12 = "EXT-G12"
