"""
utils.py — Shared helpers: text cleaning, chunking, keyword scoring.
"""

import re
import os
import hashlib
import pickle
from typing import List, Dict, Tuple


# ── Text normalization ────────────────────────────────────────────────────────

def normalize(text: str) -> str:
    """Lowercase, collapse whitespace, strip punctuation extremes."""
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def clean_text(text: str) -> str:
    """Remove excessive special chars but keep sentences intact."""
    text = re.sub(r"[^\w\s.,!?;:\-'\"@()/]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ── Chunking ──────────────────────────────────────────────────────────────────

def chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> List[str]:
    """Split text into overlapping character-level chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start += chunk_size - overlap
    return chunks


# ── Keyword scoring ───────────────────────────────────────────────────────────

def keyword_score(text: str, keywords: List[str]) -> float:
    """Count normalized keyword hits in text, return hit ratio."""
    norm = normalize(text)
    hits = sum(1 for kw in keywords if kw in norm)
    return hits / max(len(keywords), 1)


def best_keyword_match(text: str, keyword_map: Dict[str, List[str]]) -> Tuple[str, float]:
    """Return (label, score) of best keyword match from a map."""
    norm = normalize(text)
    scores = {}
    for label, kws in keyword_map.items():
        hits = sum(1 for kw in kws if kw in norm)
        scores[label] = hits / max(len(kws), 1)
    best = max(scores, key=scores.get)
    return best, scores[best]


# ── Corpus loading ────────────────────────────────────────────────────────────

def load_corpus(corpus_dir: str) -> List[Dict]:
    """
    Walk corpus_dir and return list of document dicts:
    {domain, filename, filepath, text}
    """
    docs = []
    for domain in os.listdir(corpus_dir):
        domain_path = os.path.join(corpus_dir, domain)
        if not os.path.isdir(domain_path):
            continue
        for fname in os.listdir(domain_path):
            if not fname.endswith(".txt"):
                continue
            fpath = os.path.join(domain_path, fname)
            with open(fpath, encoding="utf-8") as f:
                text = f.read()
            docs.append({
                "domain":   domain,
                "filename": fname,
                "filepath": fpath,
                "text":     text,
            })
    return docs


# ── Caching helpers ───────────────────────────────────────────────────────────

def cache_key(data: str) -> str:
    return hashlib.md5(data.encode()).hexdigest()


def save_cache(path: str, obj):
    with open(path, "wb") as f:
        pickle.dump(obj, f)


def load_cache(path: str):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return pickle.load(f)


# ── Snippet helper ────────────────────────────────────────────────────────────

def extract_snippet(text: str, query: str, window: int = 200) -> str:
    """Find the most relevant snippet from text for the given query."""
    norm_q   = normalize(query)
    norm_t   = normalize(text)
    words_q  = set(norm_q.split())
    sentences = re.split(r"(?<=[.!?])\s+", text)
    best_s, best_score = sentences[0], 0
    for s in sentences:
        norm_s = normalize(s)
        score  = sum(1 for w in words_q if w in norm_s)
        if score > best_score:
            best_score = score
            best_s = s
    return best_s[:window]
