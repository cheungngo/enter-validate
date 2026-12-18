"""ExecutionWitness builder helpers."""
from __future__ import annotations
from datetime import datetime, timezone
from enter_validate.core import PROGRAMME_VERSION
from enter_validate.evidence.models import ExecutionWitness
from enter_validate.evidence.provenance import capture_git_commit, capture_target_version, compute_environment_hash

def build_execution_witness(
    *,
    study_id: str,
    run_id: str,
    profile: str,
    command_or_callable: str,
    succeeded: bool,
    exit_code: int,
    started_at: str | None = None,
    error_message: str | None = None,
) -> ExecutionWitness:
    now = datetime.now(timezone.utc).isoformat()
    return ExecutionWitness(
        witness_id=f"WIT-{study_id}-{run_id}",
        study_id=study_id,
        run_id=run_id,
        profile=profile,
        command_or_callable=command_or_callable,
        target_version=capture_target_version(),
        target_commit=capture_git_commit(),
        validator_version=PROGRAMME_VERSION,
        validator_commit=capture_git_commit(),
        environment_hash=compute_environment_hash(),
        started_at=started_at or now,
        completed_at=now,
        succeeded=succeeded,
        exit_code=exit_code,
        error_message=error_message,
    )
