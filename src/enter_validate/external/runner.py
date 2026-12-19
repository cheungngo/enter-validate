"""ENTER-VALIDATE 3.0 External Registries & Preregistration Lock Verification."""

from __future__ import annotations

import hashlib
import json
import tomllib
from pathlib import Path
from typing import Any

from enter_validate.core import find_validation_root


def load_external_registries(repo_root: str | Path | None = None) -> dict[str, Any]:
    root = find_validation_root(repo_root)
    ext_dir = root / "registries" / "external"
    return {
        p.stem: tomllib.loads(p.read_text(encoding="utf-8"))
        for p in sorted(ext_dir.glob("*.toml"))
    }


def verify_external_preregistration_lock(repo_root: str | Path | None = None) -> dict[str, Any]:
    root = find_validation_root(repo_root)
    ext_dir = root / "registries" / "external"
    lock = json.loads((ext_dir / "preregistration.lock.json").read_text(encoding="utf-8"))
    expected = lock.get("digests", {})
    mismatches = []
    current = {}
    for fname, exp_hash in expected.items():
        fpath = ext_dir / fname
        if not fpath.exists():
            mismatches.append(f"MISSING:{fname}")
            continue
        cur_hash = hashlib.sha256(fpath.read_bytes()).hexdigest()
        current[fname] = cur_hash
        if cur_hash != exp_hash:
            mismatches.append(f"MISMATCH:{fname}")
    return {
        "valid": len(mismatches) == 0 and len(expected) > 0,
        "version": lock.get("version"),
        "status": lock.get("status"),
        "mismatches": mismatches,
        "digests": current,
    }
