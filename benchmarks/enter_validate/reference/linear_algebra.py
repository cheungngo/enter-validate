"""Independent linear algebra and matrix geometry reference implementations (EV-101..EV-106, EV-203, EV-304).

Used as an independent mathematical comparator against enter-fmap, enter-prs, and SHIELD-R5.
Never performs silent numerical repair, unrecorded regularisation, or silent failure-to-zero.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
from scipy.linalg import qr as scipy_qr


@dataclass(frozen=True)
class MatrixReferenceReport:
    n_rows: int
    n_cols: int
    is_square: bool
    symmetry_error: float | None
    svd_rank: int
    qr_rank: int
    null_space_dim: int
    effective_rank: float
    min_eigenvalue: float | None
    max_eigenvalue: float | None
    condition_number: float
    inertia: tuple[int, int, int] | None  # (n_pos, n_zero, n_neg)
    is_psd: bool | None
    matrix_condition_class: str
    exact_equivalence_groups: tuple[tuple[int, ...], ...]
    rank_tol: float

    def to_dict(self) -> dict[str, object]:
        return {
            "n_rows": self.n_rows,
            "n_cols": self.n_cols,
            "is_square": self.is_square,
            "symmetry_error": self.symmetry_error,
            "svd_rank": self.svd_rank,
            "qr_rank": self.qr_rank,
            "null_space_dim": self.null_space_dim,
            "effective_rank": self.effective_rank,
            "min_eigenvalue": self.min_eigenvalue,
            "max_eigenvalue": self.max_eigenvalue,
            "condition_number": self.condition_number,
            "inertia": list(self.inertia) if self.inertia is not None else None,
            "is_psd": self.is_psd,
            "matrix_condition_class": self.matrix_condition_class,
            "exact_equivalence_groups": [list(g) for g in self.exact_equivalence_groups],
            "rank_tol": self.rank_tol,
        }


def independent_svd_rank(matrix: np.ndarray, tol: float = 1e-8) -> tuple[int, np.ndarray]:
    """Compute numerical rank via independent SVD without modifying the matrix."""
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2 or arr.size == 0 or not np.all(np.isfinite(arr)):
        raise ValueError("Matrix must be a non-empty finite 2D array.")
    s = np.linalg.svd(arr, compute_uv=False)
    cutoff = max(tol, tol * float(s[0]) * max(arr.shape)) if s.size > 0 else tol
    rank = int(np.sum(s > cutoff))
    return rank, s


def independent_qr_rank(matrix: np.ndarray, tol: float = 1e-8) -> int:
    """Compute numerical rank via SciPy column-pivoted rank-revealing QR."""
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2 or arr.size == 0 or not np.all(np.isfinite(arr)):
        raise ValueError("Matrix must be a non-empty finite 2D array.")
    _, r_mat, _ = scipy_qr(arr, pivoting=True, mode="economic")
    diag = np.abs(np.diag(r_mat))
    if diag.size == 0:
        return 0
    cutoff = max(tol, tol * float(diag[0]) * max(arr.shape))
    return int(np.sum(diag > cutoff))


def compute_effective_rank(singular_values: np.ndarray, tol: float = 1e-12) -> float:
    """Roy-Vetterli Shannon-entropy effective rank: exp(-sum p_i log p_i)."""
    pos = singular_values[singular_values > tol]
    if pos.size == 0:
        return 0.0
    p = pos / float(np.sum(pos))
    entropy = -float(np.sum(p * np.log(p)))
    return float(np.exp(entropy))


def exact_column_equivalence_groups(
    matrix: np.ndarray,
    *,
    tol: float = 1e-10,
    allow_sign_flip: bool = True,
) -> tuple[tuple[int, ...], ...]:
    """Partition columns into exact equivalence classes (identical or sign-flipped columns)."""
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2 or not np.all(np.isfinite(arr)):
        raise ValueError("Matrix must be a finite 2D array.")
    p = arr.shape[1]
    visited = [False] * p
    groups: list[tuple[int, ...]] = []
    for i in range(p):
        if visited[i]:
            continue
        group = [i]
        visited[i] = True
        col_i = arr[:, i]
        for j in range(i + 1, p):
            if visited[j]:
                continue
            col_j = arr[:, j]
            same = float(np.max(np.abs(col_i - col_j))) <= tol
            flipped = allow_sign_flip and float(np.max(np.abs(col_i + col_j))) <= tol
            if same or flipped:
                group.append(j)
                visited[j] = True
        groups.append(tuple(group))
    return tuple(groups)


def analyze_matrix_reference(
    matrix: np.ndarray,
    *,
    sym_tol: float = 1e-8,
    psd_tol: float = -1e-8,
    rank_tol: float = 1e-8,
) -> MatrixReferenceReport:
    """Run independent numerical diagnostics distinguishing singularity, indefiniteness, PSD, and full rank."""
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2 or arr.size == 0:
        raise ValueError("Matrix must be a non-empty 2D array.")
    if not np.all(np.isfinite(arr)):
        raise ValueError("Matrix contains NaN or Inf; silent numerical repair is prohibited.")

    n_rows, n_cols = arr.shape
    is_square = n_rows == n_cols
    svd_rank, svals = independent_svd_rank(arr, tol=rank_tol)
    qr_rank = independent_qr_rank(arr, tol=rank_tol)
    null_dim = n_cols - svd_rank
    eff_rank = compute_effective_rank(svals)
    cond = float(svals[0] / svals[-1]) if (svals.size > 0 and svals[-1] > 0.0) else float("inf")
    eq_groups = exact_column_equivalence_groups(arr)

    sym_err: float | None = None
    min_eig: float | None = None
    max_eig: float | None = None
    inertia: tuple[int, int, int] | None = None
    is_psd: bool | None = None

    if is_square:
        sym_err = float(np.max(np.abs(arr - arr.T)))
        if sym_err <= sym_tol:
            sym = 0.5 * (arr + arr.T)
            eigs = np.linalg.eigvalsh(sym)
            min_eig = float(eigs[0])
            max_eig = float(eigs[-1])
            n_pos = int(np.sum(eigs > abs(psd_tol)))
            n_neg = int(np.sum(eigs < psd_tol))
            n_zero = int(eigs.size - n_pos - n_neg)
            inertia = (n_pos, n_zero, n_neg)
            is_psd = bool(min_eig >= psd_tol)

    if is_square and sym_err is not None and sym_err > sym_tol:
        cls = "asymmetric_invalid"
    elif is_psd is False:
        cls = "indefinite"
    elif null_dim > 0 and svd_rank < min(n_rows, n_cols):
        cls = "rank_deficient_psd" if is_psd else "rank_deficient"
    elif cond > 1e8:
        cls = "numerically_near_singular"
    else:
        cls = "full_rank_well_conditioned"

    return MatrixReferenceReport(
        n_rows=n_rows,
        n_cols=n_cols,
        is_square=is_square,
        symmetry_error=sym_err,
        svd_rank=svd_rank,
        qr_rank=qr_rank,
        null_space_dim=null_dim,
        effective_rank=eff_rank,
        min_eigenvalue=min_eig,
        max_eigenvalue=max_eig,
        condition_number=cond,
        inertia=inertia,
        is_psd=is_psd,
        matrix_condition_class=cls,
        exact_equivalence_groups=eq_groups,
        rank_tol=rank_tol,
    )


def stacked_operator_nullity(
    matrices: Sequence[np.ndarray],
    *,
    tol: float = 1e-8,
) -> dict[str, object]:
    """Compute null-space dimension of stacked operator A_P = [R_1; ...; R_K] (EV-102).

    Verifies mathematically that ker(A_P) = intersection_k ker(R_k) under a shared parameter model.
    """
    if not matrices:
        raise ValueError("At least one matrix is required.")
    mats = [np.asarray(m, dtype=np.float64) for m in matrices]
    p = mats[0].shape[1]
    for idx, m in enumerate(mats):
        if m.ndim != 2 or m.shape[1] != p:
            raise ValueError(f"Matrix {idx} column count {m.shape} does not match p={p}.")
    stacked = np.vstack(mats)
    comb_rank, _ = independent_svd_rank(stacked, tol=tol)
    comb_nullity = p - comb_rank
    indiv_nullities = [p - independent_svd_rank(m, tol=tol)[0] for m in mats]
    return {
        "n_panels": len(mats),
        "n_variants": p,
        "individual_nullities": indiv_nullities,
        "combined_rank": comb_rank,
        "combined_nullity": comb_nullity,
        "shared_effect_assumption_required": True,
    }


def predicted_expression_covariance(weights: np.ndarray, ld_matrix: np.ndarray) -> np.ndarray:
    """Compute predicted-expression covariance Sigma_Ehat = W^T R W (EV-106)."""
    w = np.asarray(weights, dtype=np.float64)
    r = np.asarray(ld_matrix, dtype=np.float64)
    if w.ndim != 2 or r.ndim != 2 or r.shape[0] != r.shape[1] or w.shape[0] != r.shape[0]:
        raise ValueError("Dimension mismatch between prediction weights W (p x g) and LD matrix R (p x p).")
    return w.T @ r @ w
