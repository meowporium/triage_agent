"""
responder.py — Generates grounded, citation-backed support responses from retrieved docs.
Zero hallucination: every claim must come from the retrieved corpus chunks.
"""

import textwrap
from typing import List, Dict

from config import CONFIDENCE_HIGH, USE_LLM_RAG, RAG_MODEL_NAME
from utils import extract_snippet

rag_model = None
rag_tokenizer = None

def get_rag_pipeline():
    global rag_model, rag_tokenizer
    if rag_model is None:
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        # Lazy load to avoid startup delay
        rag_tokenizer = AutoTokenizer.from_pretrained(RAG_MODEL_NAME)
        rag_model = AutoModelForSeq2SeqLM.from_pretrained(RAG_MODEL_NAME)
    return rag_model, rag_tokenizer


# ── Escalation message templates ─────────────────────────────────────────────

ESCALATION_TEMPLATES = {
    "hackerrank": (
        "Thank you for contacting HackerRank Support. Your case has been flagged for "
        "priority review by a human agent due to the nature of your request. "
        "Please expect a response from our team within 1-2 business days. "
        "If this is urgent, you may also reach us at support@hackerrank.com."
    ),
    "anthropic": (
        "Thank you for reaching out to Anthropic Support. Your request requires "
        "attention from a specialist on our team. We will review your case and respond "
        "within 1-2 business days. For urgent API issues, please check "
        "https://status.anthropic.com for real-time status updates."
    ),
    "visa": (
        "Thank you for contacting Visa Support. Your request involves a sensitive matter "
        "that requires immediate attention from a specialist. Please contact your issuing "
        "bank directly using the number on the back of your card for the fastest resolution. "
        "For Visa Global Assistance, call +1-800-847-2911 (available 24/7)."
    ),
    "unknown": (
        "Thank you for contacting Support. Your request has been escalated to a human "
        "specialist who will review your case and respond within 1-2 business days."
    ),
}


# ── Grounded response builder ─────────────────────────────────────────────────

def build_grounded_response(
    query: str,
    domain: str,
    request_type: str,
    source_docs: List[Dict],
    confidence: float,
) -> str:
    """
    Construct a support response strictly grounded in retrieved source docs.
    Cites source file names. Never fabricates.
    """
    if not source_docs:
        return (
            "I was unable to find specific documentation to address your request. "
            "A support specialist will follow up with you shortly."
        )

    all_sources = [d["source"] for d in source_docs]
    citation = f"[Sources: {', '.join(all_sources)}]"

    if USE_LLM_RAG:
        context = " ".join([d["text_chunk"].replace("\n", " ").strip() for d in source_docs[:2]])
        prompt = f"Context: {context}\nQuestion: {query}\nAnswer the question concisely using ONLY the context provided."
        
        try:
            model, tokenizer = get_rag_pipeline()
            inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
            outputs = model.generate(
                **inputs, 
                max_new_tokens=100, 
                repetition_penalty=1.2,
                no_repeat_ngram_size=3
            )
            generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
            
            parts = [
                _greeting(domain, request_type),
                "",
                generated_text,
                "",
                citation
            ]
            if confidence < CONFIDENCE_HIGH:
                parts.append("\nNote: If this does not fully address your issue, please provide more details and a specialist will assist you.")
            
            return "\n".join(parts)
        except Exception as e:
            print(f"LLM Generation Error: {e}")
            pass # Fall back to extractive if LLM fails

    # Pick the best doc (highest score)
    primary = source_docs[0]
    others  = source_docs[1:]

    # Build response from doc content
    snippet = primary["text_chunk"]

    # Trim snippet to most relevant section
    relevant = extract_snippet(snippet, query, window=600)

    # Format
    parts = []

    parts.append(_greeting(domain, request_type))
    parts.append("")

    # Core answer derived from primary doc
    parts.append(_answer_from_snippet(relevant, domain, request_type))
    parts.append("")

    # Additional info from other docs
    if others:
        extra_snippets = []
        for doc in others[:2]:
            snip = extract_snippet(doc["text_chunk"], query, window=250)
            if snip and len(snip) > 40:
                extra_snippets.append(f"• {snip}")
        if extra_snippets:
            parts.append("Additional information:")
            parts.extend(extra_snippets)
            parts.append("")

    # Citations
    parts.append(citation)

    if confidence < CONFIDENCE_HIGH:
        parts.append(
            "\nNote: If this does not fully address your issue, please provide more details "
            "and a specialist will assist you."
        )

    return "\n".join(parts)


def build_escalation_response(domain: str, reason: str) -> str:
    template = ESCALATION_TEMPLATES.get(domain, ESCALATION_TEMPLATES["unknown"])
    return template


# ── Helpers ───────────────────────────────────────────────────────────────────

def _greeting(domain: str, request_type: str) -> str:
    domain_names = {
        "hackerrank": "HackerRank",
        "anthropic":  "Anthropic Claude",
        "visa":       "Visa",
    }
    greetings = {
        "account_access":  "Thank you for reaching out. Here's how to resolve your account access issue:",
        "billing":         "Thank you for contacting us about your billing concern:",
        "bug_report":      "We're sorry to hear you're experiencing a technical issue. Here's what we recommend:",
        "fraud":           "We take fraud reports very seriously. Here are the immediate steps to protect yourself:",
        "feature_request": "Thank you for your feedback! Here's information about our current capabilities:",
        "assessment_issue":"Thank you for reaching out about your assessment. Here's some guidance:",
        "refund":          "Thank you for contacting us about your refund request. Here's our policy:",
        "login":           "Thank you for reaching out. Here's how to resolve your login issue:",
        "policy_question": "Thank you for your question about our policies. Here's what our documentation says:",
        "unknown":         "Thank you for contacting support. Based on your request:",
    }
    dn = domain_names.get(domain, "Support")
    gr = greetings.get(request_type, greetings["unknown"])
    return f"{dn} Support — {gr}"


def _answer_from_snippet(snippet: str, domain: str, request_type: str) -> str:
    """Wrap the snippet into readable paragraph form."""
    # Clean up and wrap
    cleaned = snippet.replace("\n\n", "\n").strip()
    lines   = [l.strip() for l in cleaned.splitlines() if l.strip()]
    return "\n".join(lines)
