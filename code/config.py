# config.py — Central configuration for the Triage Agent

import os

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
CORPUS_DIR = os.path.join(BASE_DIR, "corpus")
CACHE_DIR  = os.path.join(BASE_DIR, ".cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# ── Model ────────────────────────────────────────────────────────────────────
EMBEDDING_MODEL = "all-MiniLM-L6-v2"   # fast, good quality, ~80MB
EMBEDDING_DIM   = 384
USE_LLM_RAG     = True                 # Enable generative AI responses
RAG_MODEL_NAME  = "google/flan-t5-small" # Smaller model to avoid OOM

# ── Retrieval ────────────────────────────────────────────────────────────────
TOP_K_BM25      = 5
TOP_K_SEMANTIC  = 5
TOP_K_FUZZY     = 3
TOP_K_FINAL     = 3          # docs shown in output
CHUNK_SIZE      = 400        # chars per chunk
CHUNK_OVERLAP   = 80
BM25_WEIGHT     = 0.35
SEMANTIC_WEIGHT = 0.55
FUZZY_WEIGHT    = 0.10

# ── Decision thresholds ──────────────────────────────────────────────────────
CONFIDENCE_ESCALATE = 0.42   # below this → escalate
CONFIDENCE_HIGH     = 0.72   # above this → high confidence auto-reply

# ── Domains ──────────────────────────────────────────────────────────────────
DOMAINS = ["hackerrank", "anthropic", "visa"]

DOMAIN_KEYWORDS = {
    "hackerrank": [
        "hackerrank", "coding test", "assessment", "interview", "challenge",
        "leaderboard", "submission", "compile", "test case", "plagiarism",
        "recruiter", "candidate", "proctoring", "codepair", "hackos"
    ],
    "anthropic": [
        "claude", "anthropic", "api key", "claude api", "prompt", "tokens",
        "claude.ai", "model", "llm", "rate limit", "safety", "sonnet",
        "opus", "haiku", "constitution", "fine-tun", "enterprise plan"
    ],
    "visa": [
        "visa", "card", "transaction", "payment", "merchant", "dispute",
        "chargeback", "pin", "atm", "contactless", "fraud", "stolen card",
        "blocked", "declined", "international", "forex", "issuer", "bank"
    ],
}

# ── Request types ─────────────────────────────────────────────────────────────
REQUEST_TYPES = [
    "account_access", "billing", "bug_report", "fraud", "feature_request",
    "assessment_issue", "refund", "login", "policy_question", "unknown",
]

REQUEST_TYPE_KEYWORDS = {
    "account_access": ["access", "locked", "blocked", "suspend", "ban", "account", "log in", "login", "sign in", "password reset"],
    "billing":        ["bill", "invoice", "charge", "subscription", "plan", "payment", "price", "cost", "fee", "renew"],
    "bug_report":     ["bug", "error", "crash", "not working", "broken", "issue", "glitch", "fail", "exception", "timeout"],
    "fraud":          ["fraud", "stolen", "unauthori", "scam", "hack", "breach", "compromis", "suspicious", "dispute"],
    "feature_request":["feature", "request", "suggestion", "would like", "please add", "enhance", "improvement", "wishlist"],
    "assessment_issue":["assessment", "test case", "compile", "submit", "proctoring", "plagiarism", "challenge", "wrong answer"],
    "refund":         ["refund", "money back", "reimburse", "credit back", "cancel", "return"],
    "login":          ["login", "sign in", "otp", "two factor", "2fa", "password", "forgot password", "reset"],
    "policy_question":["policy", "terms", "condition", "gdpr", "compliance", "legal", "privacy", "data", "regulation"],
}

# ── Product areas ────────────────────────────────────────────────────────────
PRODUCT_AREAS = [
    "auth", "payments", "subscriptions", "coding_tests", "interviews",
    "visa_cards", "claude_api", "security", "compliance", "other",
]

PRODUCT_AREA_KEYWORDS = {
    "auth":          ["login", "password", "otp", "2fa", "sso", "sign in", "account access", "authentication"],
    "payments":      ["payment", "charge", "transaction", "invoice", "billing", "refund", "money"],
    "subscriptions": ["subscription", "plan", "renew", "cancel", "upgrade", "downgrade", "tier"],
    "coding_tests":  ["coding test", "challenge", "assessment", "compile", "test case", "submission", "wrong answer"],
    "interviews":    ["interview", "codepair", "video", "session", "recruiter", "candidate", "proctoring"],
    "visa_cards":    ["visa", "card", "atm", "contactless", "pin", "merchant", "declined", "block"],
    "claude_api":    ["api", "claude", "token", "model", "rate limit", "prompt", "endpoint", "sdk"],
    "security":      ["fraud", "stolen", "hack", "breach", "suspicious", "scam", "unauthorized"],
    "compliance":    ["gdpr", "compliance", "policy", "legal", "terms", "privacy", "regulation", "data"],
}

# ── Escalation rules ─────────────────────────────────────────────────────────
ESCALATION_TRIGGERS = {
    "request_types": ["fraud"],
    "keywords": [
        "stolen card", "unauthorized transaction", "hacked account", "legal action",
        "lawsuit", "sue", "attorney", "identity theft", "data breach",
        "police report", "threaten", "abusive", "emergency", "urgent fraud",
        "account compromised", "money missing", "wire transfer", "chargeback dispute",
    ],
    "low_confidence": True,   # escalate when confidence < CONFIDENCE_ESCALATE
}

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_FILE = "log.txt"
