"""Target/validator git commit and environment provenance capture."""
from __future__ import annotations
import subprocess
from pathlib import Path
from enter_validate.evidence.verification import compute_environment_hash

def capture_git_commit(repo_path: str | Path | None = None) -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_path) if repo_path else None,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except Exception:
        pass
    return "untracked-local"

def capture_target_version() -> str:
    try:
        import enter_genomics
        return str(getattr(enter_genomics, "__version__", "unknown"))
    except Exception:
        return "unavailable"

__all__ = ["capture_git_commit", "capture_target_version", "compute_environment_hash"]
