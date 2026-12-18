#!/usr/bin/env python3
"""ENTER-VALIDATE Checksum Verification Tool (VAL-02, GOV-009)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

from enter_validate import sha256_file


def verify_lockfile_checksums(lockfile_path: str | Path) -> dict[str, Any]:
    """Verify every recorded file SHA-256 in a datasets.lock.json or acquired.lock.json."""
    lp = Path(lockfile_path)
    if not lp.exists():
        return {"valid": False, "error": f"Lockfile not found: {lp}", "results": []}

    data = json.loads(lp.read_text(encoding="utf-8"))
    entries = data.get("files", data.get("datasets", []))
    results: list[dict[str, Any]] = []
    all_ok = True

    for entry in entries:
        expected = entry.get("sha256")
        local_path = entry.get("local_path")
        if expected in (None, "", "PENDING_ACQUISITION") or not local_path:
            results.append({
                "id": entry.get("dataset_id", entry.get("id", "UNKNOWN")),
                "status": "PENDING_DATA_ACQUISITION",
                "matched": False,
            })
            all_ok = False
            continue
        p = Path(local_path)
        if not p.exists():
            results.append({
                "id": entry.get("dataset_id", entry.get("id", "UNKNOWN")),
                "status": "FILE_MISSING",
                "matched": False,
            })
            all_ok = False
            continue
        actual = sha256_file(p)
        matched = actual == expected
        if not matched:
            all_ok = False
        results.append({
            "id": entry.get("dataset_id", entry.get("id", "UNKNOWN")),
            "status": "VERIFIED" if matched else "CHECKSUM_MISMATCH_INVALIDATED",
            "expected": expected,
            "actual": actual,
            "matched": matched,
        })

    return {"valid": all_ok and len(results) > 0, "n_entries": len(results), "results": results}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify SHA-256 checksums for ENTER-VALIDATE.")
    parser.add_argument("lockfile", help="Path to lockfile JSON.")
    args = parser.parse_args(argv)
    res = verify_lockfile_checksums(args.lockfile)
    print(json.dumps(res, indent=2))
    return 0 if res["valid"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
