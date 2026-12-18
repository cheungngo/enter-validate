#!/usr/bin/env python3
"""ENTER-VALIDATE Cohort & Dataset Dependence Auditor (EV-302, EV-403, VAL-09).

Builds an EvidenceGraph from registries/validation/dependencies.toml, preserves missing
edges as UNKNOWN_DEPENDENCE, and computes EvidenceInflation without fabricating
independent replications.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

from benchmarks.enter_validate.endpoints.metrics import evidence_inflation
from enter_genomics.evidence.graph import (
    DependenceStatus,
    EvidenceEdgeType,
    EvidenceGraph,
    EvidenceNodeType,
)
from enter_validate import load_validation_registries


def build_validation_dependence_graph(repo_root: str | Path | None = None) -> EvidenceGraph:
    """Build EvidenceGraph from registries/validation/datasets.toml and dependencies.toml."""
    regs = load_validation_registries(repo_root)
    graph = EvidenceGraph()
    for ds in regs["datasets"].get("datasets", []):
        code = str(ds["code"])
        graph.add_node(code, EvidenceNodeType.DATASET, str(ds["name"]))
    for edge in regs["dependencies"].get("edges", []):
        src, tgt = str(edge["source"]), str(edge["target"])
        for nid in (src, tgt):
            if nid not in graph.nodes:
                graph.add_node(nid, EvidenceNodeType.DATASET, nid)
        rel = str(edge.get("relation", "SHARES_PARTICIPANTS"))
        if rel == "DERIVED_FROM":
            edge_type = EvidenceEdgeType.DERIVED_FROM
        elif rel == "REUSES_SUMMARY_STATISTICS":
            edge_type = EvidenceEdgeType.PARTIAL_OVERLAP
        else:
            edge_type = EvidenceEdgeType.SHARES_PARTICIPANTS
        graph.add_edge(src, tgt, edge_type, detail=str(edge.get("notes", "")))
    return graph


def audit_dataset_pair(
    dataset_a: str,
    dataset_b: str,
    *,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Audit pairwise dependence between two registered datasets."""
    graph = build_validation_dependence_graph(repo_root)
    status = graph.pair_dependence_status(dataset_a, dataset_b)
    return {
        "dataset_a": dataset_a,
        "dataset_b": dataset_b,
        "dependence_status": status.value,
        "verified_independent": status == DependenceStatus.VERIFIED_INDEPENDENT,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit ENTER-VALIDATE dataset dependence graph.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--claimed-independent", type=int, default=None)
    parser.add_argument("--verified-independent", type=int, default=None)
    args = parser.parse_args(argv)

    graph = build_validation_dependence_graph(args.repo_root)
    report: dict[str, Any] = {
        "n_nodes": len(graph.nodes),
        "n_edges": len(graph.edges),
        "missing_edge_semantics": DependenceStatus.UNKNOWN_DEPENDENCE.value,
    }
    if args.claimed_independent is not None:
        report["evidence_inflation"] = evidence_inflation(
            args.claimed_independent, args.verified_independent
        )
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
