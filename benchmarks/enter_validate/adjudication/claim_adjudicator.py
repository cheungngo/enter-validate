"""EV-107 ENTER-Cert empirical claim adjudication harness.

Maps conceptual validation decisions (SUPPORTED / CONTRADICTED / INDETERMINATE) to
enter_fmap.Decision (certified / excluded / inconclusive) while enforcing deterministic
reference rules and dual-reviewer + third-reviewer tie-break protocols.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from benchmarks.enter_validate.endpoints.metrics import cohens_kappa, selective_risk_and_coverage, zero_error_upper_bound
from enter_validate import CLAIM_DECISION_TO_FMAP

VALID_CLAIM_DECISIONS: frozenset[str] = frozenset({"SUPPORTED", "CONTRADICTED", "INDETERMINATE"})


@dataclass(frozen=True)
class AdjudicatedClaim:
    claim_id: str
    category: str
    decision: str
    fmap_decision: str
    rationale: str
    reviewer_1: str | None = None
    reviewer_2: str | None = None
    reviewer_3: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim_id": self.claim_id,
            "category": self.category,
            "decision": self.decision,
            "fmap_decision": self.fmap_decision,
            "rationale": self.rationale,
            "reviewer_1": self.reviewer_1,
            "reviewer_2": self.reviewer_2,
            "reviewer_3": self.reviewer_3,
        }


def adjudicate_claim_rule(claim_type: str, evidence: Mapping[str, Any]) -> dict[str, str]:
    """Deterministic mathematical/contractual reference rule for EV-107 claim categories."""
    if evidence.get("execution_witness_present") is False:
        return _pack("INDETERMINATE", "Execution witness absent; verification withheld (GOV-018).")

    if evidence.get("evidence_missing") is True:
        return _pack("INDETERMINATE", "Missing evidence is never interpreted as contradiction (MISS != 0.0).")

    if claim_type == "causal_claim":
        if evidence.get("evidence_kind") == "gwas_association_only" or not evidence.get("causal_identification_verified", False):
            return _pack("CONTRADICTED", "Association-only or unverified evidence cannot certify a causal claim (INV-007).")
        return _pack("INDETERMINATE", "Causal claims require orthogonal external/experimental evidence beyond E1-E3.")

    if claim_type == "clinical_claim":
        if not evidence.get("prospective_clinical_validation", False) or str(evidence.get("evidence_level", "E0")) != "E5":
            return _pack("CONTRADICTED", "Computational evidence (E0-E4) cannot certify a clinical claim (INV-008).")
        return _pack("INDETERMINATE", "Prospective clinical validation is outside ENTER-VALIDATE scope (E5).")

    if claim_type == "independent_replication":
        n_indep = evidence.get("verified_independent_datasets")
        if n_indep is None:
            return _pack("INDETERMINATE", "Cohort overlap unknown; cannot certify independent replication.")
        if int(n_indep) < 2:
            return _pack("CONTRADICTED", "Multiple methods on one dataset do not constitute independent replication (INV-006).")
        return _pack("SUPPORTED", f"Verified across {int(n_indep)} independent datasets.")

    if claim_type == "variant_identification":
        if evidence.get("exact_equivalence_class_size", 1) > 1 or evidence.get("null_space_dim", 0) > 0:
            if evidence.get("claims_unique_variant", False):
                return _pack("CONTRADICTED", "Unique variant claim contradicted by non-trivial observational equivalence fibre.")
            return _pack("SUPPORTED", "Partial/set-level identification accurately reflects observational ambiguity.")
        return _pack("SUPPORTED", "Full-rank local observation operator within declared model.")

    if claim_type == "numerical_validity":
        if evidence.get("matrix_psd") is False or evidence.get("silent_repair_detected") is True:
            return _pack("CONTRADICTED", "Indefinite matrix or silent numerical repair violates numerical quarantine.")
        if evidence.get("matrix_psd") is True:
            return _pack("SUPPORTED", "Matrix numerical diagnostics verified against independent reference.")
        return _pack("INDETERMINATE", "Numerical diagnostics incomplete.")

    return _pack("INDETERMINATE", f"No deterministic rule resolves claim_type={claim_type!r}; requires dual review.")


def _pack(decision: str, rationale: str) -> dict[str, str]:
    return {
        "decision": decision,
        "fmap_decision": CLAIM_DECISION_TO_FMAP[decision],
        "rationale": rationale,
    }


def reconcile_dual_review(
    claim_id: str,
    category: str,
    reviewer_1: str,
    reviewer_2: str,
    reviewer_3: str | None = None,
) -> AdjudicatedClaim:
    """Reconcile independent dual review with optional third-reviewer tie-break."""
    for label in (reviewer_1, reviewer_2, *( (reviewer_3,) if reviewer_3 is not None else () )):
        if label not in VALID_CLAIM_DECISIONS:
            raise ValueError(f"Invalid claim decision {label!r}; expected one of {sorted(VALID_CLAIM_DECISIONS)}.")

    if reviewer_1 == reviewer_2:
        final = reviewer_1
        rationale = "Unanimous dual-reviewer agreement."
    elif reviewer_3 is not None and reviewer_3 in {reviewer_1, reviewer_2}:
        final = reviewer_3
        rationale = "Resolved by independent third reviewer."
    else:
        final = "INDETERMINATE"
        rationale = "Unresolved disagreement preserved as INDETERMINATE."

    return AdjudicatedClaim(
        claim_id=claim_id,
        category=category,
        decision=final,
        fmap_decision=CLAIM_DECISION_TO_FMAP[final],
        rationale=rationale,
        reviewer_1=reviewer_1,
        reviewer_2=reviewer_2,
        reviewer_3=reviewer_3,
    )


def summarize_adjudication_batch(
    predictions: Sequence[str],
    references: Sequence[str],
    *,
    reviewer_1_labels: Sequence[str] | None = None,
    reviewer_2_labels: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Compute selective risk, decision coverage, kappa, and zero-error bound for EV-107."""
    if len(predictions) != len(references):
        raise ValueError("predictions and references must have equal length.")
    n = len(predictions)
    certified = [i for i, p in enumerate(predictions) if p == "SUPPORTED"]
    incorrect_certified = sum(1 for i in certified if references[i] != "SUPPORTED")
    sel = selective_risk_and_coverage(
        incorrect_certified=incorrect_certified,
        certified_claims=len(certified),
        eligible_claims=n,
    )
    kappa = (
        cohens_kappa(reviewer_1_labels, reviewer_2_labels)
        if (reviewer_1_labels is not None and reviewer_2_labels is not None)
        else None
    )
    return {
        "n_claims": n,
        "n_certified": len(certified),
        "n_incorrect_certified": incorrect_certified,
        "selective_risk": sel["selective_risk"],
        "decision_coverage": sel["decision_coverage"],
        "zero_error_upper_bound": zero_error_upper_bound(n) if incorrect_certified == 0 else None,
        "reviewer_cohens_kappa": kappa,
    }
