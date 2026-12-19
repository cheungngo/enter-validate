"""EXT-502 & EXT-605: 15-Family Cohort-Lineage Dependence Auditor & Evidence Inflation."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from enter_fmap import count_independent_evidence
from enter_genomics.evidence.graph import DependenceStatus, EvidenceGraph
from enter_validate.core import find_validation_root
from enter_validate.statistics.agreement import compute_evidence_inflation


def audit_cohort_dependency_families(repo_root: str | Path | None = None) -> dict[str, Any]:
    """Audit all registered external cohort dependency families (F01-F15) via EvidenceGraph."""
    root = find_validation_root(repo_root)
    reg = tomllib.loads((root / "registries" / "external" / "cohort_dependencies.toml").read_text(encoding="utf-8"))
    families = reg.get("families", [])
    g = EvidenceGraph()
    rows = []
    for fam in families:
        a, b = fam["source_a"], fam["source_b"]
        g.add_node(a, "dataset", a)
        g.add_node(b, "dataset", b)
        g.add_edge(a, b, "OVERLAPS_WITH", detail=f"{fam['id']}:{fam['relationship']}")
        dep_status = g.pair_dependence_status(a, b)
        dup_check = count_independent_evidence([a] * int(fam["naive_count"]))
        ei_naive = compute_evidence_inflation(int(fam["naive_count"]), int(fam["verified_independent"]))
        ei_corr = compute_evidence_inflation(int(dup_check["independent_source_count"]), int(fam["verified_independent"]))
        rows.append({
            "family_id": fam["id"],
            "source_a": a,
            "source_b": b,
            "relationship": fam["relationship"],
            "graph_status": dep_status.value,
            "flagged_dependent": dep_status != DependenceStatus.VERIFIED_INDEPENDENT,
            "ei_naive": ei_naive["evidence_inflation"],
            "ei_corrected": ei_corr["evidence_inflation"],
        })

    # Verify unknown dependence propagates strictly
    g.add_node("UNAUDITED_X", "dataset", "Unaudited X")
    g.add_node("UNAUDITED_Y", "dataset", "Unaudited Y")
    unknown_ok = g.pair_dependence_status("UNAUDITED_X", "UNAUDITED_Y") == DependenceStatus.UNKNOWN_DEPENDENCE

    return {
        "total_families": len(rows),
        "all_dependent_flagged": all(r["flagged_dependent"] for r in rows),
        "all_corrected_ei_unity": all(r["ei_corrected"] == 1.0 for r in rows),
        "unknown_dependence_propagated": unknown_ok,
        "families": rows,
    }
