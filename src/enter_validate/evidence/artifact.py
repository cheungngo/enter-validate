"""Artifact writing and SHA-256 hashing utilities."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from enter_validate.core import sha256_file

def write_json_artifact(path: str | Path, payload: Any) -> tuple[str, str]:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return str(p.resolve()), sha256_file(p)
