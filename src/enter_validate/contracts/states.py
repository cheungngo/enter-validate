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
