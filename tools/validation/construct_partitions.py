#!/usr/bin/env python3
"""ENTER-VALIDATE Partition Construction Tool (Section 25.2: 40/30/30 Dev/Val/Locked Test)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from benchmarks.enter_validate.locked_test.partition_lock import construct_locked_partitions


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Construct deterministic 40/30/30 locked validation partitions.")
    parser.add_argument("--units-json", required=True, help="JSON file containing a list of independent unit IDs.")
    parser.add_argument("--partition-unit", default="genomic_block")
    parser.add_argument("--seed", type=int, default=103101)
    parser.add_argument("--output-json", required=True)
    args = parser.parse_args(argv)

    units = json.loads(Path(args.units_json).read_text(encoding="utf-8"))
    manifest = construct_locked_partitions(units, partition_unit=args.partition_unit, seed=args.seed)
    out = Path(args.output_json)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"lock_digest": manifest.lock_digest, "counts": manifest.to_dict()["counts"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
