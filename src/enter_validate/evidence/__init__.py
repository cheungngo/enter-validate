"""Formal Evidence Architecture (v2.0) for ENTER-VALIDATE."""
from enter_validate.evidence.artifact import write_json_artifact
from enter_validate.evidence.dependencies import affected_downstream_records
from enter_validate.evidence.models import EVIDENCE_SCHEMA_VERSION, EvidenceBundle, EvidenceRecord, ExecutionWitness
from enter_validate.evidence.provenance import capture_git_commit, capture_target_version, compute_environment_hash
from enter_validate.evidence.verification import (
    IntegrityCheckResult,
    evaluate_gates_from_evidence,
    load_evidence_bundle,
    save_evidence_bundle,
    verify_evidence_bundle,
)
from enter_validate.evidence.witnesses import build_execution_witness

__all__ = [
    "EVIDENCE_SCHEMA_VERSION",
    "EvidenceBundle",
    "EvidenceRecord",
    "ExecutionWitness",
    "IntegrityCheckResult",
    "affected_downstream_records",
    "build_execution_witness",
    "capture_git_commit",
    "capture_target_version",
    "compute_environment_hash",
    "evaluate_gates_from_evidence",
    "load_evidence_bundle",
    "save_evidence_bundle",
    "verify_evidence_bundle",
    "write_json_artifact",
]
