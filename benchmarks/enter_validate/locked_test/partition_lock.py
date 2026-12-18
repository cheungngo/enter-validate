"""Section 25.2 Development (40%) / Validation (30%) / Locked Test (30%) partition lock manager.

Partitions non-overlapping genomic blocks, chromosomes, donors, or cohorts deterministically
and verifies zero overlap between splits before locked evaluation.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class PartitionManifest:
    partition_unit: str
    seed: int
    development: tuple[str, ...]
    validation: tuple[str, ...]
    locked_test: tuple[str, ...]
    lock_digest: str

    def to_dict(self) -> dict[str, object]:
        return {
            "partition_unit": self.partition_unit,
            "seed": self.seed,
            "counts": {
                "development": len(self.development),
                "validation": len(self.validation),
                "locked_test": len(self.locked_test),
            },
            "development": list(self.development),
            "validation": list(self.validation),
            "locked_test": list(self.locked_test),
            "lock_digest": self.lock_digest,
        }


def construct_locked_partitions(
    units: Sequence[str],
    *,
    partition_unit: str,
    seed: int = 103101,
    dev_fraction: float = 0.40,
    val_fraction: float = 0.30,
) -> PartitionManifest:
    """Deterministically partition unique independent units into 40/30/30 splits with zero leakage."""
    unique_units = sorted(set(str(u) for u in units))
    if len(unique_units) < 3:
        raise ValueError("At least 3 independent units are required for a 40/30/30 partition.")
    if not (0.0 < dev_fraction < 1.0 and 0.0 < val_fraction < 1.0 and dev_fraction + val_fraction < 1.0):
        raise ValueError("Partition fractions must be positive and sum to less than 1.0.")

    scored = sorted(
        unique_units,
        key=lambda u: hashlib.sha256(f"{seed}:{partition_unit}:{u}".encode("utf-8")).hexdigest(),
    )
    n = len(scored)
    n_dev = max(1, int(round(n * dev_fraction)))
    n_val = max(1, int(round(n * val_fraction)))
    if n_dev + n_val >= n:
        n_val = max(1, n - n_dev - 1)
        if n_dev + n_val >= n:
            n_dev = max(1, n - 2)
            n_val = 1

    dev = tuple(sorted(scored[:n_dev]))
    val = tuple(sorted(scored[n_dev : n_dev + n_val]))
    test = tuple(sorted(scored[n_dev + n_val :]))

    # Explicit runtime disjointness check (safe under python -O)
    if (set(dev) & set(val)) or (set(dev) & set(test)) or (set(val) & set(test)):
        raise RuntimeError("Partition leakage detected across dev/val/locked_test splits.")

    payload = {
        "partition_unit": partition_unit,
        "seed": seed,
        "development": list(dev),
        "validation": list(val),
        "locked_test": list(test),
    }
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
    return PartitionManifest(
        partition_unit=partition_unit,
        seed=seed,
        development=dev,
        validation=val,
        locked_test=test,
        lock_digest=digest,
    )
