"""
classifier.py — Ensemble classifier using keyword rules + TF-IDF cosine similarity.
No network access required.
"""

import re
import numpy as np
from typing import Dict, Tuple, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config import (
    DOMAIN_KEYWORDS, REQUEST_TYPE_KEYWORDS, PRODUCT_AREA_KEYWORDS,
)
from utils import normalize, best_keyword_match

DOMAIN_DESCRIPTIONS = {
    "hackerrank": "HackerRank coding assessment platform coding challenges programming tests interview platform candidate submissions plagiarism detection recruiters coding test compile submission proctoring hackos leaderboard",
    "anthropic":  "Anthropic Claude AI model Claude API language model tokens rate limits AI safety prompt engineering API key billing AI usage claude sonnet opus haiku",
    "visa":       "Visa payment card credit card debit card ATM transaction merchant fraud dispute chargeback international payment card declined stolen card unauthorized contactless pin",
}

REQUEST_TYPE_DESCRIPTIONS = {
    "account_access":   "cannot access account locked out suspended account account blocked account disabled",
    "billing":          "invoice charge subscription fee payment plan billing cycle overcharged",
    "bug_report":       "software bug error message something not working crash glitch broken",
    "fraud":            "unauthorized transaction stolen card hacked account fraud scam compromised",
    "feature_request":  "new feature suggestion product improvement would like to see request",
    "assessment_issue": "coding test problem test case wrong compilation error submission issue assessment",
    "refund":           "refund request money back reimbursement cancel and refund",
    "login":            "login problem password reset two factor authentication issue sign in",
    "policy_question":  "terms of service privacy policy GDPR compliance legal question regulation",
    "unknown":          "general inquiry unclassified support request help",
}

PRODUCT_AREA_DESCRIPTIONS = {
    "auth":          "authentication login password SSO two factor auth account access",
    "payments":      "payment processing charge transaction invoice money billing",
    "subscriptions": "subscription plan renewal cancel plan upgrade downgrade",
    "coding_tests":  "coding assessment programming challenge test case submission compile",
    "interviews":    "interview session CodePair video interview candidate recruiter",
    "visa_cards":    "Visa card credit card debit card ATM contactless payment declined",
    "claude_api":    "Claude API language model tokens rate limits model access endpoint",
    "security":      "fraud stolen hacked unauthorized security breach suspicious",
    "compliance":    "GDPR compliance legal privacy policy data protection regulation",
    "other":         "general support miscellaneous unclassified",
}


class _TFIDFMatcher:
    """Lightweight TF-IDF cosine matcher for label descriptions."""
    def __init__(self, label_descs: Dict[str, str]):
        self.labels = list(label_descs.keys())
        self.descs  = [label_descs[l] for l in self.labels]
        self.vec    = TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True)
        self.corpus_embs = self.vec.fit_transform(self.descs)

    def predict(self, text: str) -> Tuple[str, float, Dict[str, float]]:
        q_emb  = self.vec.transform([text])
        sims   = cosine_similarity(q_emb, self.corpus_embs)[0]
        scores = {l: float(s) for l, s in zip(self.labels, sims)}
        best   = max(scores, key=scores.get)
        return best, scores[best], scores


class EnsembleClassifier:
    def __init__(self):
        self._domain_matcher    = _TFIDFMatcher(DOMAIN_DESCRIPTIONS)
        self._req_type_matcher  = _TFIDFMatcher(REQUEST_TYPE_DESCRIPTIONS)
        self._prod_area_matcher = _TFIDFMatcher(PRODUCT_AREA_DESCRIPTIONS)

    def _ensemble(self, kw_label, kw_sc, sem_label, sem_sc, kw_w=0.55, sem_w=0.45):
        if kw_label == sem_label:
            return kw_label, min(kw_sc * kw_w + sem_sc * sem_w + 0.10, 1.0)
        return (kw_label, kw_sc * kw_w) if kw_sc * kw_w >= sem_sc * sem_w else (sem_label, sem_sc * sem_w)

    def classify_domain(self, text):
        kw_label, kw_sc = best_keyword_match(text, DOMAIN_KEYWORDS)
        sem_label, sem_sc, _ = self._domain_matcher.predict(text)
        label, score = self._ensemble(kw_label, kw_sc, sem_label, sem_sc, 0.60, 0.40)
        reason = f"Keyword='{kw_label}'({kw_sc:.2f}), Semantic='{sem_label}'({sem_sc:.2f}), Final='{label}'"
        return label, score, reason

    def classify_request_type(self, text):
        norm = normalize(text)
        # Hard rules
        if any(w in norm for w in ["stolen card", "unauthorized", "fraud", "scam", "hacked"]):
            return "fraud", 0.92, "Hard-rule: fraud keywords"
        if any(w in norm for w in ["refund", "money back", "reimburse"]):
            return "refund", 0.88, "Hard-rule: refund keywords"
        if any(w in norm for w in ["reset password", "forgot password", "can't log in", "cannot log", "locked out"]):
            return "login", 0.88, "Hard-rule: login keywords"
        if any(w in norm for w in ["assessment", "test case", "compile", "submission", "proctoring", "proctored"]):
            return "assessment_issue", 0.85, "Hard-rule: assessment keywords"

        kw_label, kw_sc = best_keyword_match(text, REQUEST_TYPE_KEYWORDS)
        sem_label, sem_sc, _ = self._req_type_matcher.predict(text)
        label, score = self._ensemble(kw_label, kw_sc, sem_label, sem_sc)
        if score < 0.05: label, score = "unknown", 0.30
        reason = f"Keyword='{kw_label}'({kw_sc:.2f}), Semantic='{sem_label}'({sem_sc:.2f}), Final='{label}'"
        return label, score, reason

    def classify_product_area(self, text, domain):
        norm = normalize(text)
        # Domain-specific biases
        if domain == "hackerrank":
            if any(w in norm for w in ["interview", "codepair", "code pair"]):
                return "interviews", 0.85, "Domain bias: hackerrank+interview"
            if any(w in norm for w in ["test", "assessment", "compile", "submission", "challenge", "proctoring"]):
                return "coding_tests", 0.85, "Domain bias: hackerrank+coding_tests"
        if domain == "anthropic":
            if any(w in norm for w in ["api", "token", "rate limit", "model", "claude", "endpoint"]):
                return "claude_api", 0.87, "Domain bias: anthropic+api"
            if any(w in norm for w in ["gdpr", "compliance", "privacy", "data protection"]):
                return "compliance", 0.85, "Domain bias: anthropic+compliance"
        if domain == "visa":
            if any(w in norm for w in ["fraud", "stolen", "unauthorized", "scam", "hacked"]):
                return "security", 0.90, "Domain bias: visa+fraud"
            if any(w in norm for w in ["card", "atm", "contactless", "pin", "declined", "chargeback", "dispute"]):
                return "visa_cards", 0.85, "Domain bias: visa+card"

        kw_label, kw_sc = best_keyword_match(text, PRODUCT_AREA_KEYWORDS)
        sem_label, sem_sc, _ = self._prod_area_matcher.predict(text)
        label, score = self._ensemble(kw_label, kw_sc, sem_label, sem_sc)
        if score < 0.04: label = "other"
        reason = f"Keyword='{kw_label}'({kw_sc:.2f}), Semantic='{sem_label}'({sem_sc:.2f}), Final='{label}'"
        return label, score, reason
