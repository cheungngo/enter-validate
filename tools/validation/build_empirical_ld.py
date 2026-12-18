#!/usr/bin/env python3
"""ENTER-VALIDATE Empirical LD Matrix Constructor (EV-101..EV-104, EV-303, EV-304).

Constructs standardized empirical genotype matrix X in R^{n x p} and LD matrix
R = (X^T X) / (n - 1) strictly from empirical genotype matrices, plus permitted
empirical stress tests (variant masking, sample subsampling) retaining parent dataset IDs.
Never generates artificial genotypes.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np


def standardize_genotype_matrix(genotypes: np.ndarray) -> tuple[np.ndarray, dict[str, Any]]:
    """Standardize an empirical (n x p) genotype dosage matrix without silent missingness-to-zero."""
    g = np.asarray(genotypes, dtype=np.float64)
    if g.ndim != 2 or g.shape[0] < 2 or g.shape[1] < 1:
        raise ValueError("Genotype matrix must be 2D with n >= 2 individuals and p >= 1 variants.")
    missing_mask = ~np.isfinite(g)
    missing_rate = float(np.mean(missing_mask))
    if np.any(missing_mask):
        raise ValueError(
            f"Empirical genotype matrix contains {int(np.sum(missing_mask))} missing/non-finite entries "
            f"(rate={missing_rate:.4f}); silent mean- or zero-imputation is prohibited."
        )
    means = np.mean(g, axis=0, keepdims=True)
    stds = np.std(g, axis=0, ddof=1, keepdims=True)
    monomorphic = np.where(stds.ravel() == 0.0)[0].tolist()
    if monomorphic:
        raise ValueError(
            f"Monomorphic variant columns detected at indices {monomorphic}; exclude or quarantine explicitly."
        )
    x_std = (g - means) / stds
    return x_std, {
        "n_individuals": int(g.shape[0]),
        "n_variants": int(g.shape[1]),
        "missing_rate": missing_rate,
    }


def compute_empirical_ld(genotypes: np.ndarray) -> tuple[np.ndarray, dict[str, Any]]:
    """Compute empirical correlation LD matrix R = (X^T X) / (n - 1)."""
    x_std, meta = standardize_genotype_matrix(genotypes)
    n = x_std.shape[0]
    r_mat = (x_std.T @ x_std) / float(n - 1)
    return r_mat, meta


def subsample_empirical_panel(
    genotypes: np.ndarray,
    *,
    parent_dataset_id: str,
    target_n: int,
    seed: int = 103103,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Permitted empirical stress test: sample-size subsampling retaining parent_dataset_id."""
    if not parent_dataset_id:
        raise ValueError("Derived stress test must retain parent_dataset_id (Section 3.3).")
    g = np.asarray(genotypes, dtype=np.float64)
    if target_n < 2 or target_n > g.shape[0]:
        raise ValueError(f"target_n={target_n} must satisfy 2 <= target_n <= {g.shape[0]}.")
    rng = np.random.default_rng(seed)
    idx = np.sort(rng.choice(g.shape[0], size=target_n, replace=False))
    return g[idx, :], {
        "parent_dataset_id": parent_dataset_id,
        "transformation": "sample_size_subsampling",
        "counts_as_independent_replication": False,
        "original_n": int(g.shape[0]),
        "subsampled_n": int(target_n),
        "seed": int(seed),
    }


def mask_empirical_variants(
    genotypes: np.ndarray,
    *,
    parent_dataset_id: str,
    keep_indices: Sequence[int],
) -> tuple[np.ndarray, dict[str, Any]]:
    """Permitted empirical stress test: variant masking retaining parent_dataset_id."""
    if not parent_dataset_id:
        raise ValueError("Derived stress test must retain parent_dataset_id (Section 3.3).")
    g = np.asarray(genotypes, dtype=np.float64)
    idx = np.asarray(keep_indices, dtype=int)
    return g[:, idx], {
        "parent_dataset_id": parent_dataset_id,
        "transformation": "variant_masking",
        "counts_as_independent_replication": False,
        "original_p": int(g.shape[1]),
        "kept_p": int(idx.size),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build empirical LD matrix from a saved .npy genotype matrix.")
    parser.add_argument("--input-npy", required=True)
    parser.add_argument("--output-npy", required=True)
    args = parser.parse_args(argv)
    g = np.load(args.input_npy)
    r_mat, meta = compute_empirical_ld(g)
    Path(args.output_npy).parent.mkdir(parents=True, exist_ok=True)
    np.save(args.output_npy, r_mat)
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
