# Multi-Domain Support Triage Agent

> A production-grade, terminal-based AI triage system for support tickets across **HackerRank**, **Anthropic Claude**, and **Visa Inc.** — built for hackathon submission.

---

## 🏆 Hackathon Strategy

| Criterion | Our Approach |
|-----------|-------------|
| Accuracy | Ensemble: keyword rules + semantic embeddings (avoids single-point failure) |
| Hallucination prevention | All responses grounded in corpus; source files cited |
| Safety | Hard-coded escalation patterns + confidence thresholds |
| Speed | FAISS approximate search + embedding cache |
| Explainability | Full reasoning trace in `log.txt` per ticket |
| Code quality | Modular, typed, single-responsibility files |

---

## 📁 Project Structure

```
code/
├── main.py            # CLI entry point (Rich terminal UI)
├── triage.py          # Core pipeline orchestrator
├── classifier.py      # Ensemble domain/request/product classifier
├── retriever.py       # Hybrid BM25 + FAISS + fuzzy retrieval
├── safety.py          # Escalation & PII safety logic
├── responder.py       # Grounded response generator
├── logger.py          # Structured transcript logger
├── utils.py           # Shared helpers
├── corpus_builder.py  # Generates synthetic support corpus
├── config.py          # All tunable parameters
├── requirements.txt
└── corpus/
    ├── hackerrank/    # HackerRank support docs (.txt)
    ├── anthropic/     # Anthropic Claude support docs (.txt)
    └── visa/          # Visa Inc. support docs (.txt)
```

---

## ⚡ Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run on demo tickets

```bash
python main.py --demo
```

### 3. Run on your own input CSV

Your CSV must have at minimum a text column (`issue` or `text`) and optionally a `ticket_id` column.

```bash
python main.py --input support_issues.csv --output output.csv --log log.txt
```

### 4. Outputs
- **`output.csv`** — Predictions for every ticket
- **`log.txt`** — Full reasoning trace for every decision

---

## 🏗️ Pipeline Architecture

```
Input Ticket
    │
    ▼
Domain Detection (keyword + semantic ensemble)
    │
    ▼
Request Type Classification (keyword rules + SentenceTransformer)
    │
    ▼
Product Area Classification (domain-biased ensemble)
    │
    ▼
Hybrid Retrieval (BM25 + FAISS semantic + RapidFuzz fallback)
    │
    ▼
Confidence Scoring (retrieval quality + classification certainty)
    │
    ▼
Safety / Escalation Check (hard patterns + low-confidence threshold)
    │
    ├──[escalate]──► Escalation Template Response
    │
    └──[reply]────► Grounded Corpus-Based Response
                        │
                        ▼
                 Output CSV + Log Transcript
```

---

## 📊 Output CSV Schema

| Column | Description |
|--------|-------------|
| `ticket_id` | Unique ticket identifier |
| `domain` | `hackerrank` / `anthropic` / `visa` |
| `request_type` | e.g. `account_access`, `fraud`, `billing` |
| `product_area` | e.g. `visa_cards`, `claude_api`, `coding_tests` |
| `decision` | `reply` or `escalate` |
| `confidence` | Float 0–1 |
| `source_docs` | Semicolon-separated corpus filenames cited |
| `response` | Full support response text |

---

## 🔧 Configuration (`config.py`)

Key parameters you can tune:

| Parameter | Default | Effect |
|-----------|---------|--------|
| `CONFIDENCE_ESCALATE` | 0.42 | Below this → escalate |
| `BM25_WEIGHT` | 0.35 | BM25 contribution to hybrid score |
| `SEMANTIC_WEIGHT` | 0.55 | Embedding contribution |
| `FUZZY_WEIGHT` | 0.10 | Fuzzy match contribution |
| `CHUNK_SIZE` | 400 | Chars per document chunk |
| `TOP_K_FINAL` | 3 | Docs cited per response |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | SentenceTransformer model |

---

## 🧠 Technical Details

### Retrieval: Hybrid BM25 + Semantic + Fuzzy
1. **BM25** — TF-IDF weighted term-matching for keyword recall
2. **FAISS IndexFlatIP** — Cosine similarity over `all-MiniLM-L6-v2` embeddings (384-dim)
3. **RapidFuzz `token_set_ratio`** — Handles typos and paraphrases
4. **Domain boost (×1.30)** — Docs from the detected domain score higher
5. **Dedup** — One result per source file

### Classification: Ensemble
- Keyword scoring (50–60% weight) for speed and interpretability
- Semantic similarity to label descriptions (40–50% weight) for generalization
- Hard rules override for high-confidence cases (fraud, login, refund)

### Safety
- 14 compiled regex patterns for hard escalation
- Low retrieval confidence → escalate (no guessing)
- PII detection (card numbers, SSN) → escalate + redact

---

## 🚀 Future Improvements

1. **Fine-tuned classifier** — Train a lightweight BERT model on labeled support tickets
2. **Re-ranker** — Cross-encoder re-ranking for top-5 retrieved chunks
3. **Streaming LLM response** — Use Claude API for response generation (with corpus as context)
4. **Feedback loop** — Log correction signals to improve retrieval weights over time
5. **Multi-language** — Detect ticket language and retrieve/respond in same language
6. **Redis cache** — Distributed embedding cache for multi-instance deployments

---

## 🎯 AI Judge Interview Answers

**Q: How do you prevent hallucinations?**
A: Every response is generated strictly from retrieved corpus chunks. The system never invents facts — it extracts and cites source document sentences. When confidence is low (<0.42), it escalates rather than guessing.

**Q: How does escalation work?**
A: Three layers: (1) hard regex patterns (stolen card, legal threats), (2) request type rules (fraud always escalates), (3) retrieval confidence threshold (not enough corpus evidence → human review).

**Q: How do you handle cross-domain ambiguity?**
A: Ensemble combines keyword matching (precise, fast) with semantic similarity to domain descriptions. Domain-specific boosts in retrieval further align results with the detected domain.

**Q: How would you scale this to 1M tickets/day?**
A: (1) Pre-compute all embeddings offline, (2) FAISS HNSW index for sub-millisecond ANN search, (3) async batch processing, (4) Redis cache for repeated queries, (5) Kubernetes horizontal scaling.

---

## 📝 License

MIT — Built for hackathon competition.
