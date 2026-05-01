"""
triage.py — Core pipeline orchestrating all agents for each support ticket.

Flow:
  Input Issue
    → Domain Detection
    → Intent / Request Type Classification
    → Product Area Classification
    → Risk / Safety Check
    → Retrieval from corpus
    → Confidence Scoring
    → Reply vs Escalate Decision
    → Grounded Response Generation
    → Result dict
"""

from typing import Dict, List

from config import CONFIDENCE_ESCALATE
from classifier import EnsembleClassifier
from retriever import HybridRetriever
from safety import check_escalation, is_sensitive_pii, sanitize_response
from responder import build_grounded_response, build_escalation_response
from utils import normalize


class TriageAgent:
    def __init__(self, retriever: HybridRetriever, classifier: EnsembleClassifier):
        self.retriever  = retriever
        self.classifier = classifier

    def process(self, ticket_id: str, issue_text: str) -> Dict:
        """Run full pipeline on one ticket. Returns result dict."""

        # ── 0. Preprocess ──────────────────────────────────────────────────
        clean = issue_text.strip()

        # ── 1. Domain Detection ────────────────────────────────────────────
        domain, domain_score, domain_reason = self.classifier.classify_domain(clean)

        # ── 2. Request Type ────────────────────────────────────────────────
        req_type, req_score, req_reason = self.classifier.classify_request_type(clean)

        # ── 3. Product Area ────────────────────────────────────────────────
        prod_area, prod_score, prod_reason = self.classifier.classify_product_area(clean, domain)

        # ── 4. Retrieval ───────────────────────────────────────────────────
        source_docs = self.retriever.retrieve(clean, domain_hint=domain)
        retrieval_conf = self.retriever.get_confidence(source_docs)

        # ── 5. Composite confidence ────────────────────────────────────────
        # Weighted blend: retrieval quality + classification certainty
        confidence = round(
            0.55 * retrieval_conf
            + 0.25 * min(req_score * 5, 1.0)     # scale kw score
            + 0.20 * min(prod_score * 5, 1.0),
            4,
        )

        # ── 6. Escalation check ────────────────────────────────────────────
        decision, escalation_reason = check_escalation(
            clean, req_type, retrieval_conf, source_docs
        )

        # ── 7. PII sensitivity note ────────────────────────────────────────
        has_pii = is_sensitive_pii(clean)
        if has_pii and decision == "reply":
            decision         = "escalate"
            escalation_reason = "PII detected in ticket (card number, SSN, etc.) — escalated for safety"

        # ── 8. Response generation ─────────────────────────────────────────
        if decision == "reply":
            response = build_grounded_response(
                clean, domain, req_type, source_docs, confidence
            )
        else:
            response = build_escalation_response(domain, escalation_reason)

        # Sanitize response
        response = sanitize_response(response)

        # ── 9. Build result ────────────────────────────────────────────────
        source_doc_names = [d["source"] for d in source_docs]

        result = {
            # Core output fields (CSV)
            "ticket_id":    ticket_id,
            "domain":       domain,
            "request_type": req_type,
            "product_area": prod_area,
            "decision":     decision,
            "confidence":   confidence,
            "source_docs":  "; ".join(source_doc_names),
            "response":     response,

            # Extra fields for logging
            "issue_text":           clean,
            "domain_score":         domain_score,
            "domain_reason":        domain_reason,
            "classification_reason": (
                f"ReqType: {req_reason} | ProdArea: {prod_reason}"
            ),
            "escalation_reason":    escalation_reason,
            "source_docs_detail":   source_docs,
        }
        return result
