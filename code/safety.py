"""
safety.py — Escalation & safety decision engine.
Determines whether to auto-reply or escalate to a human agent.
"""

import re
from typing import Tuple, List, Dict

from config import ESCALATION_TRIGGERS, CONFIDENCE_ESCALATE
from utils import normalize


# ── Hard escalation patterns ──────────────────────────────────────────────────

HARD_ESCALATE_PATTERNS = [
    r"\bstolen card\b",
    r"\bunauthori[zs]ed (transaction|charge|payment|use)\b",
    r"\bhacked (account|profile)\b",
    r"\baccount (compromised|breach)\b",
    r"\blegal (action|threat|suit)\b",
    r"\blawsuit\b",
    r"\bsue\b",
    r"\battorney\b",
    r"\bidentity theft\b",
    r"\bdata breach\b",
    r"\bpolice report\b",
    r"\bwire transfer\b",
    r"\bemergency\b.*\bfraud\b",
    r"\bfraud\b.*\bemergency\b",
    r"\bchargeback dispute\b",
    r"\bmoney (missing|gone|stolen)\b",
    r"\b(abusive|threatening|harassment)\b",
]

COMPILED_PATTERNS = [re.compile(p, re.I) for p in HARD_ESCALATE_PATTERNS]


def check_escalation(
    text: str,
    request_type: str,
    retrieval_confidence: float,
    source_docs: List[Dict],
) -> Tuple[str, str]:
    """
    Returns (decision, reason) where decision ∈ {'reply', 'escalate'}.
    """
    norm = normalize(text)

    # 1. Hard pattern match
    for pattern in COMPILED_PATTERNS:
        if pattern.search(text):
            return "escalate", f"Hard escalation pattern matched: '{pattern.pattern}'"

    # 2. Request type triggers
    if request_type in ESCALATION_TRIGGERS["request_types"]:
        return "escalate", f"Request type '{request_type}' requires human review"

    # 3. Low retrieval confidence — no evidence in corpus
    if retrieval_confidence < CONFIDENCE_ESCALATE:
        return "escalate", (
            f"Low retrieval confidence ({retrieval_confidence:.3f} < {CONFIDENCE_ESCALATE}); "
            "insufficient corpus evidence to safely answer"
        )

    # 4. No relevant docs found
    if not source_docs:
        return "escalate", "No relevant support documents found in corpus"

    # 5. Keyword triggers from config
    for kw in ESCALATION_TRIGGERS["keywords"]:
        if kw in norm:
            return "escalate", f"Escalation keyword detected: '{kw}'"

    return "reply", "Sufficient corpus evidence; within auto-reply confidence threshold"


def is_sensitive_pii(text: str) -> bool:
    """Detect if text contains sensitive PII (card numbers, SSNs, etc.)."""
    patterns = [
        r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b",   # Card numbers
        r"\b\d{3}-\d{2}-\d{4}\b",                              # SSN
        r"\b[A-Za-z]{2}\d{6}[A-Za-z]?\b",                     # Passport-ish
    ]
    for p in patterns:
        if re.search(p, text):
            return True
    return False


def sanitize_response(response: str) -> str:
    """Remove any PII-like patterns from a generated response."""
    # Mask card numbers
    response = re.sub(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b", "[CARD NUMBER REDACTED]", response)
    response = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[SSN REDACTED]", response)
    return response
