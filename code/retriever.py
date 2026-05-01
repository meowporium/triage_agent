"""
retriever.py — Hybrid retrieval: BM25 + TF-IDF/SVD semantic + fuzzy + re-ranking.
Uses sklearn only — no network access required.
"""

import os
import math
import numpy as np
from typing import List, Dict, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize as sk_normalize
from sklearn.metrics.pairwise import cosine_similarity
from rapidfuzz import fuzz, process as rfuzz_process

from config import (
    CHUNK_SIZE, CHUNK_OVERLAP,
    TOP_K_BM25, TOP_K_SEMANTIC, TOP_K_FUZZY, TOP_K_FINAL,
    BM25_WEIGHT, SEMANTIC_WEIGHT, FUZZY_WEIGHT,
)
from utils import chunk_text, normalize, extract_snippet


class BM25:
    def __init__(self, corpus, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self._build(corpus)

    def _tok(self, text): return normalize(text).split()

    def _build(self, corpus):
        self.tokenized = [self._tok(d) for d in corpus]
        N = len(corpus)
        avgdl = sum(len(t) for t in self.tokenized) / max(N, 1)
        self.avgdl = avgdl
        df = {}
        for tok_doc in self.tokenized:
            for term in set(tok_doc):
                df[term] = df.get(term, 0) + 1
        self.idf = {t: math.log((N - f + 0.5) / (f + 0.5) + 1) for t, f in df.items()}

    def score(self, query, doc_idx):
        q_terms = self._tok(query)
        doc = self.tokenized[doc_idx]
        dl = len(doc)
        tf_map = {}
        for t in doc: tf_map[t] = tf_map.get(t, 0) + 1
        s = 0.0
        for term in q_terms:
            if term not in self.idf: continue
            tf = tf_map.get(term, 0)
            s += self.idf[term] * (tf * (self.k1 + 1)) / (
                tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
        return s

    def get_top_k(self, query, k):
        scores = [(i, self.score(query, i)) for i in range(len(self.tokenized))]
        scores.sort(key=lambda x: -x[1])
        return scores[:k]


class LocalEmbedder:
    N_COMPONENTS = 150

    def __init__(self, corpus_texts):
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=20000,
                                          sublinear_tf=True, min_df=1)
        self.svd = TruncatedSVD(n_components=self.N_COMPONENTS, random_state=42)
        tfidf = self.vectorizer.fit_transform(corpus_texts)
        self.doc_embs = sk_normalize(self.svd.fit_transform(tfidf))

    def encode(self, texts):
        tfidf = self.vectorizer.transform(texts)
        return sk_normalize(self.svd.transform(tfidf))

    def similarity(self, q_emb):
        return cosine_similarity(q_emb, self.doc_embs)[0]


class HybridRetriever:
    def __init__(self, docs):
        self.raw_docs = docs
        self.chunks = []
        for doc in docs:
            for ch in chunk_text(doc["text"], CHUNK_SIZE, CHUNK_OVERLAP):
                self.chunks.append({"domain": doc["domain"], "filename": doc["filename"],
                                    "text_chunk": ch, "orig_text": doc["text"]})

        chunk_texts = [c["text_chunk"] for c in self.chunks]
        self.bm25 = BM25(chunk_texts)
        self.embedder = LocalEmbedder(chunk_texts)
        self.fuzzy_corpus = [normalize(c["text_chunk"])[:300] for c in self.chunks]

    def retrieve(self, query, domain_hint=None):
        n = len(self.chunks)
        if n == 0: return []
        scores_map = {i: 0.0 for i in range(n)}

        bm25_results = self.bm25.get_top_k(query, TOP_K_BM25)
        if bm25_results:
            max_bm25 = max(s for _, s in bm25_results) or 1.0
            for idx, s in bm25_results:
                scores_map[idx] += BM25_WEIGHT * (s / max_bm25)

        q_emb = self.embedder.encode([query])
        sem_scores = self.embedder.similarity(q_emb)
        top_sem_idxs = np.argsort(-sem_scores)[:TOP_K_SEMANTIC]
        max_sem = float(sem_scores[top_sem_idxs[0]]) if len(top_sem_idxs) > 0 else 1.0
        for idx in top_sem_idxs:
            scores_map[int(idx)] += SEMANTIC_WEIGHT * (float(sem_scores[idx]) / max(max_sem, 1e-6))

        norm_q = normalize(query)
        fuzzy_results = rfuzz_process.extract(norm_q, self.fuzzy_corpus,
                                              scorer=fuzz.token_set_ratio, limit=TOP_K_FUZZY)
        for _, fuz_score, fuz_idx in fuzzy_results:
            scores_map[fuz_idx] += FUZZY_WEIGHT * (fuz_score / 100.0)

        if domain_hint:
            for i, chunk in enumerate(self.chunks):
                if chunk["domain"] == domain_hint:
                    scores_map[i] *= 1.30

        sorted_idxs = sorted(scores_map, key=lambda i: -scores_map[i])
        seen_files, results = set(), []
        for idx in sorted_idxs:
            chunk = self.chunks[idx]
            fkey = f"{chunk['domain']}:{chunk['filename']}"
            if fkey in seen_files: continue
            seen_files.add(fkey)
            results.append({
                "source": chunk["filename"],
                "domain": chunk["domain"],
                "score": scores_map[idx],
                "snippet": extract_snippet(chunk["text_chunk"], query),
                "text_chunk": chunk["text_chunk"],
            })
            if len(results) >= TOP_K_FINAL: break
        return results

    def get_confidence(self, results):
        if not results: return 0.0
        return min(results[0]["score"] / 1.30, 1.0)
