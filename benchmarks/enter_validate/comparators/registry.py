"""Pinned benchmark comparator registry loader and availability verifier (Section 26)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from enter_validate import load_validation_registries


def list_pinned_comparators(repo_root: str | Path | None = None) -> list[dict[str, Any]]:
    """Return all pinned comparators from registries/validation/comparators.toml."""
    regs = load_validation_registries(repo_root)
    return list(regs["comparators"].get("comparators", []))


def get_comparator(comparator_id: str, repo_root: str | Path | None = None) -> dict[str, Any]:
    """Fetch a pinned comparator record by ID, failing closed if unregistered."""
    for comp in list_pinned_comparators(repo_root):
        if comp.get("id") == comparator_id:
            return dict(comp)
    raise KeyError(f"Unregistered comparator_id: {comparator_id!r}")
