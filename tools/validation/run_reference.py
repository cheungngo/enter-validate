#!/usr/bin/env python3
"""ENTER-VALIDATE Independent Reference Runner (VAL-05, VAL-06, EV-404)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from benchmarks.enter_validate.adjudication.governance_challenges import run_all_governance_challenges
from benchmarks.enter_validate.reference.linear_algebra import analyze_matrix_reference


def run_matrix_reference_check(matrix_path: str | Path) -> dict[str, Any]:
    """Run independent SVD, rank-revealing QR, eigendecomposition, and exact equivalence on a .npy matrix."""
    arr = np.load(matrix_path)
    return analyze_matrix_reference(arr).to_dict()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run ENTER-VALIDATE independent reference checks.")
    parser.add_argument("--mode", choices=("governance", "matrix"), default="governance")
    parser.add_argument("--matrix-npy", default=None)
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args(argv)

    if args.mode == "governance":
        result = run_all_governance_challenges()
    else:
        if not args.matrix_npy:
            raise SystemExit("--matrix-npy is required when --mode=matrix")
        result = run_matrix_reference_check(args.matrix_npy)

    text = json.dumps(result, indent=2, sort_keys=True)
    if args.output_json:
        out = Path(args.output_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(text)
    return 0 if result.get("all_mandatory_passed", True) else 2


if __name__ == "__main__":
    raise SystemExit(main())
