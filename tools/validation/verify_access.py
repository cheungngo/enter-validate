#!/usr/bin/env python3
"""ENTER-VALIDATE Dataset Access Eligibility Verifier (Section 3.2, VAL-01, VAL-03)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

from enter_validate import (
    check_dataset_eligibility,
    load_validation_registries,
)


def verify_registry_access(repo_root: str | Path | None = None) -> dict[str, Any]:
    """Audit every dataset registered in registries/validation/datasets.toml."""
    regs = load_validation_registries(repo_root)
    datasets = regs["datasets"].get("datasets", [])
    verdicts = [check_dataset_eligibility(ds).to_dict() for ds in datasets]
    all_eligible = all(v["eligible"] for v in verdicts) and len(verdicts) > 0
    return {
        "all_eligible": all_eligible,
        "n_datasets": len(verdicts),
        "verdicts": verdicts,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify ENTER-VALIDATE public-only dataset eligibility.")
    parser.add_argument("--repo-root", default=None)
    args = parser.parse_args(argv)
    report = verify_registry_access(args.repo_root)
    print(json.dumps(report, indent=2))
    return 0 if report["all_eligible"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
