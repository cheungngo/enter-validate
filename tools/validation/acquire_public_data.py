#!/usr/bin/env python3
"""ENTER-VALIDATE Public-Only Data Acquisition Tool (Section 28).

Downloads exclusively open-access public genomic metadata and empirical files (e.g., PGS Catalog
REST API, eQTL Catalogue, GWAS Catalog, 1000 Genomes open URLs), enforces Section 3.2 access
eligibility before any transfer, records SHA-256 checksums, and never falls back to synthetic data.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from enter_validate import (
    ValidationPolicyError,
    check_dataset_eligibility,
    sha256_file,
)

USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
PGS_CATALOG_REST = "https://www.pgscatalog.org/rest"


def fetch_public_json(url: str, *, timeout: int = 20) -> Any:
    """Fetch JSON from an open-access public URL with explicit User-Agent."""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def acquire_pgs_score_bundle(
    pgs_ids: Sequence[str],
    output_dir: str | Path,
    *,
    include_performance: bool = True,
) -> dict[str, Any]:
    """Acquire public PGS Catalog score metadata and evaluation performance records (D08, D09)."""
    verdict = check_dataset_eligibility({
        "id": "PGS_CATALOG_SCORES",
        "access_tier": "public_summary_statistics",
        "controlled_access": False,
        "synthetic": False,
    })
    if not verdict.eligible:
        raise ValidationPolicyError(f"Dataset policy blocked PGS Catalog acquisition: {verdict.reasons}")

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    acquired_files: list[dict[str, Any]] = []

    for pgs_id in pgs_ids:
        score_url = f"{PGS_CATALOG_REST}/score/{pgs_id}"
        score_data = fetch_public_json(score_url)
        score_file = out_path / f"{pgs_id}_score.json"
        score_file.write_text(json.dumps(score_data, indent=2, sort_keys=True), encoding="utf-8")
        acquired_files.append({
            "dataset_id": "D08",
            "pgs_id": pgs_id,
            "kind": "score_metadata",
            "url": score_url,
            "local_path": str(score_file),
            "sha256": sha256_file(score_file),
            "license": "EBI Open Access / CC BY 4.0",
        })

        if include_performance:
            perf_url = f"{PGS_CATALOG_REST}/performance/search?pgs_id={pgs_id}"
            perf_data = fetch_public_json(perf_url)
            perf_file = out_path / f"{pgs_id}_performance.json"
            perf_file.write_text(json.dumps(perf_data, indent=2, sort_keys=True), encoding="utf-8")
            acquired_files.append({
                "dataset_id": "D09",
                "pgs_id": pgs_id,
                "kind": "evaluation_performance",
                "url": perf_url,
                "local_path": str(perf_file),
                "sha256": sha256_file(perf_file),
                "license": "EBI Open Access / CC BY 4.0",
            })

    lock_record = {
        "programme": "ENTER-VALIDATE",
        "acquired_utc": datetime.now(timezone.utc).isoformat(),
        "public_only": True,
        "synthetic_fallback": False,
        "files": acquired_files,
    }
    lock_path = out_path / "acquired.lock.json"
    lock_path.write_text(json.dumps(lock_record, indent=2, sort_keys=True), encoding="utf-8")
    return lock_record


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ENTER-VALIDATE public-only data acquisition.")
    parser.add_argument("--pgs-ids", nargs="+", default=["PGS005000"])
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--no-performance", action="store_true")
    args = parser.parse_args(argv)
    lock = acquire_pgs_score_bundle(
        args.pgs_ids,
        args.output_dir,
        include_performance=not args.no_performance,
    )
    print(json.dumps({"acquired_count": len(lock["files"]), "output_dir": args.output_dir}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
