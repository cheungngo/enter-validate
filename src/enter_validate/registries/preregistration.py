"""Preregistration lock freezing and tamper-evident verification (Section 4.3)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from enter_validate.core import find_validation_root, sha256_file

LOCKED_REGISTRY_FILES: dict[str, str] = {
    "protocol_digest": "protocols.toml",
    "threshold_digest": "thresholds.toml",
    "endpoint_digest": "endpoints.toml",
    "capability_digest": "capabilities.toml",
    "comparator_digest": "comparators.toml",
    "dataset_digest": "datasets.toml",
}


def compute_current_digests(repo_root: str | Path | None = None) -> dict[str, str]:
    root = find_validation_root(repo_root)
    reg_dir = root / "registries" / "validation"
    return {k: sha256_file(reg_dir / fname) for k, fname in LOCKED_REGISTRY_FILES.items()}


def freeze_preregistration(
    repo_root: str | Path | None = None,
    *,
    protocol_version: str = "2.0.0",
    amendment_note: str | None = None,
) -> dict[str, Any]:
    """Write or update registries/validation/preregistration.lock.json with current SHA-256 digests."""
    root = find_validation_root(repo_root)
    lock_path = root / "registries" / "validation" / "preregistration.lock.json"
    amendments: list[dict[str, str]] = []
    if lock_path.exists():
        prev = json.loads(lock_path.read_text(encoding="utf-8"))
        amendments = list(prev.get("amendments", []))
    if amendment_note:
        amendments.append({
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "note": amendment_note,
        })
    digests = compute_current_digests(root)
    payload: dict[str, Any] = {
        "protocol_version": protocol_version,
        "status": "FROZEN",
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(),
        **digests,
        "test_results_inspected": False,
        "amendments": amendments,
    }
    lock_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload


def verify_preregistration_lock(repo_root: str | Path | None = None) -> dict[str, Any]:
    """Verify current registry SHA-256 hashes match the frozen preregistration.lock.json."""
    root = find_validation_root(repo_root)
    lock_path = root / "registries" / "validation" / "preregistration.lock.json"
    if not lock_path.exists():
        return {"valid": False, "errors": [f"Missing preregistration lock: {lock_path}"], "mismatches": []}
    locked = json.loads(lock_path.read_text(encoding="utf-8"))
    current = compute_current_digests(root)
    mismatches: list[dict[str, str]] = []
    for key, cur_hash in current.items():
        exp_hash = locked.get(key)
        if exp_hash != cur_hash:
            mismatches.append({"field": key, "expected": str(exp_hash), "actual": cur_hash})
    return {
        "valid": len(mismatches) == 0 and locked.get("status") == "FROZEN",
        "protocol_version": locked.get("protocol_version"),
        "status": locked.get("status"),
        "mismatches": mismatches,
        "digests": current,
    }
