"""Formal Evidence Model (schema v2.0) for ENTER-VALIDATE (Section 3.2)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from enter_validate.contracts.states import EvidenceVerificationStatus

EVIDENCE_SCHEMA_VERSION = "2.0"


@dataclass(frozen=True)
class ExecutionWitness:
    """Tamper-evident witness proving that a target or comparator execution actually ran."""

    witness_id: str
    study_id: str
    run_id: str
    profile: str
    command_or_callable: str
    target_version: str
    target_commit: str
    validator_version: str
    validator_commit: str
    environment_hash: str
    started_at: str
    completed_at: str
    succeeded: bool
    exit_code: int
    error_message: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "study_id": self.study_id,
            "run_id": self.run_id,
            "profile": self.profile,
            "command_or_callable": self.command_or_callable,
            "target_version": self.target_version,
            "target_commit": self.target_commit,
            "validator_version": self.validator_version,
            "validator_commit": self.validator_commit,
            "environment_hash": self.environment_hash,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "succeeded": self.succeeded,
            "exit_code": self.exit_code,
            "error_message": self.error_message,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ExecutionWitness:
        return cls(
            witness_id=str(data["witness_id"]),
            study_id=str(data["study_id"]),
            run_id=str(data["run_id"]),
            profile=str(data["profile"]),
            command_or_callable=str(data["command_or_callable"]),
            target_version=str(data["target_version"]),
            target_commit=str(data["target_commit"]),
            validator_version=str(data["validator_version"]),
            validator_commit=str(data["validator_commit"]),
            environment_hash=str(data["environment_hash"]),
            started_at=str(data["started_at"]),
            completed_at=str(data["completed_at"]),
            succeeded=bool(data["succeeded"]),
            exit_code=int(data["exit_code"]),
            error_message=data.get("error_message"),
        )


@dataclass(frozen=True)
class EvidenceRecord:
    """Full 17-field scientific evidence record (Section 3.2)."""

    evidence_id: str
    study_id: str
    run_id: str
    capability_id: str
    claim_id: str
    evidence_type: str
    target_commit: str
    validator_commit: str
    protocol_hash: str
    threshold_hash: str
    dataset_hashes: dict[str, str]
    comparator_identity: str
    environment_hash: str
    artifact_path: str
    artifact_hash: str
    created_at: str
    dependency_ids: tuple[str, ...] = ()
    verification_status: EvidenceVerificationStatus = EvidenceVerificationStatus.PENDING
    schema_version: str = EVIDENCE_SCHEMA_VERSION
    target_version: str = "unknown"
    execution_succeeded: bool = True
    metrics: dict[str, Any] = field(default_factory=dict)
    uncertainty: dict[str, Any] = field(default_factory=dict)
    negative_findings_retained: bool = True
    is_non_empirical_fixture: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "evidence_id": self.evidence_id,
            "study_id": self.study_id,
            "run_id": self.run_id,
            "capability_id": self.capability_id,
            "claim_id": self.claim_id,
            "evidence_type": self.evidence_type,
            "target_commit": self.target_commit,
            "target_version": self.target_version,
            "validator_commit": self.validator_commit,
            "protocol_hash": self.protocol_hash,
            "threshold_hash": self.threshold_hash,
            "dataset_hashes": dict(self.dataset_hashes),
            "comparator_identity": self.comparator_identity,
            "environment_hash": self.environment_hash,
            "artifact_path": self.artifact_path,
            "artifact_hash": self.artifact_hash,
            "created_at": self.created_at,
            "dependency_ids": list(self.dependency_ids),
            "verification_status": self.verification_status.value,
            "execution_succeeded": self.execution_succeeded,
            "metrics": dict(self.metrics),
            "uncertainty": dict(self.uncertainty),
            "negative_findings_retained": self.negative_findings_retained,
            "is_non_empirical_fixture": self.is_non_empirical_fixture,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EvidenceRecord:
        return cls(
            schema_version=str(data.get("schema_version", EVIDENCE_SCHEMA_VERSION)),
            evidence_id=str(data["evidence_id"]),
            study_id=str(data["study_id"]),
            run_id=str(data["run_id"]),
            capability_id=str(data["capability_id"]),
            claim_id=str(data["claim_id"]),
            evidence_type=str(data["evidence_type"]),
            target_commit=str(data["target_commit"]),
            target_version=str(data.get("target_version", "unknown")),
            validator_commit=str(data["validator_commit"]),
            protocol_hash=str(data["protocol_hash"]),
            threshold_hash=str(data["threshold_hash"]),
            dataset_hashes=dict(data.get("dataset_hashes", {})),
            comparator_identity=str(data["comparator_identity"]),
            environment_hash=str(data["environment_hash"]),
            artifact_path=str(data["artifact_path"]),
            artifact_hash=str(data["artifact_hash"]),
            created_at=str(data["created_at"]),
            dependency_ids=tuple(data.get("dependency_ids", ())),
            verification_status=EvidenceVerificationStatus(data.get("verification_status", "PENDING")),
            execution_succeeded=bool(data.get("execution_succeeded", True)),
            metrics=dict(data.get("metrics", {})),
            uncertainty=dict(data.get("uncertainty", {})),
            negative_findings_retained=bool(data.get("negative_findings_retained", True)),
            is_non_empirical_fixture=bool(data.get("is_non_empirical_fixture", False)),
        )


@dataclass(frozen=True)
class EvidenceBundle:
    """Complete evidence bundle for one study execution run."""

    study_id: str
    run_id: str
    profile: str
    witness: ExecutionWitness
    records: tuple[EvidenceRecord, ...]
    schema_version: str = EVIDENCE_SCHEMA_VERSION

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "study_id": self.study_id,
            "run_id": self.run_id,
            "profile": self.profile,
            "witness": self.witness.to_dict(),
            "records": [r.to_dict() for r in self.records],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EvidenceBundle:
        return cls(
            schema_version=str(data.get("schema_version", EVIDENCE_SCHEMA_VERSION)),
            study_id=str(data["study_id"]),
            run_id=str(data["run_id"]),
            profile=str(data["profile"]),
            witness=ExecutionWitness.from_dict(data["witness"]),
            records=tuple(EvidenceRecord.from_dict(r) for r in data.get("records", ())),
        )
