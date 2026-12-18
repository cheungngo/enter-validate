"""Evidence dependency invalidation utilities."""
from __future__ import annotations
from typing import Collection
from enter_validate.evidence.models import EvidenceBundle

def affected_downstream_records(bundle: EvidenceBundle, invalidated_ids: Collection[str]) -> tuple[str, ...]:
    bad = set(invalidated_ids)
    changed = True
    while changed:
        changed = False
        for rec in bundle.records:
            if rec.evidence_id not in bad and any(d in bad for d in rec.dependency_ids):
                bad.add(rec.evidence_id)
                changed = True
    return tuple(sorted(bad - set(invalidated_ids)))
