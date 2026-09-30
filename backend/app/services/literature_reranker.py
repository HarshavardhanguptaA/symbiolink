"""
SymbioLink — Hybrid Literature Reranker
========================================
Reranks OpenAlex candidate papers using a hybrid BM25 + semantic score.

⚠  MVP RETRIEVAL HEURISTIC — NOT a validated scientific relevance metric.
   Weights (BM25_WEIGHT=0.4, SEMANTIC_WEIGHT=0.6) are chosen empirically
   for materials-science recycling queries and have not been benchmarked.

Pipeline:
  1. BM25 lexical score over title+abstract corpus
  2. BGE-small-en-v1.5 cosine semantic score (loaded once per process)
  3. hybrid_score = BM25_WEIGHT * bm25 + SEMANTIC_WEIGHT * semantic
  4. Domain sanity check — papers lacking any material/process/recycling
     signal are flagged domain_relevance=False and excluded from Qwen.
  5. Filter by MIN_RELEVANCE_SCORE, keep top MAX_RESULTS.

Public API
----------
rerank_candidates(candidates, query_context) -> list[dict]
    candidates   : list of dicts from search_openalex()
    query_context: {"material": str, "process": str, "waste_type": str}
"""

from __future__ import annotations

import logging
import math
import re
from typing import Any

log = logging.getLogger(__name__)

# ── Configurable weights ───────────────────────────────────────────────────────
# ⚠ MVP heuristic values — adjust after benchmarking on real queries.
BM25_WEIGHT: float = 0.4
SEMANTIC_WEIGHT: float = 0.6

MIN_RELEVANCE_SCORE: float = 0.35   # papers below this are dropped before Qwen
MIN_PAPERS_FLOOR: int = 3           # if fewer pass threshold, return what we have
MAX_RESULTS: int = 5                # top-N sent to Qwen after reranking


# ── BGE model — loaded once per process ───────────────────────────────────────
_bge_model = None


def _get_bge_model():
    """Lazy-load BAAI/bge-small-en-v1.5 exactly once per process."""
    global _bge_model
    if _bge_model is None:
        from sentence_transformers import SentenceTransformer
        log.info("Loading BGE model BAAI/bge-small-en-v1.5 (one-time)…")
        _bge_model = SentenceTransformer("BAAI/bge-small-en-v1.5")
        log.info("BGE model loaded.")
    return _bge_model


# ── Text helpers ───────────────────────────────────────────────────────────────

def _paper_text(paper: dict) -> str:
    """Combine title and abstract into a single text for scoring."""
    parts = [paper.get("title") or "", paper.get("evidence_text") or ""]
    return " ".join(p for p in parts if p).strip()


def _tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, split into tokens for BM25."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return text.split()


# ── BM25 implementation (no external dependency on rank_bm25) ─────────────────
# Using rank_bm25 when available; falling back to a minimal BM25Okapi clone.

def _build_bm25(corpus_tokens: list[list[str]], k1: float = 1.5, b: float = 0.75):
    """
    Build a BM25 index.  Returns a scoring callable: score(query_tokens) -> list[float]
    """
    try:
        from rank_bm25 import BM25Okapi
        index = BM25Okapi(corpus_tokens, k1=k1, b=b)

        def score_fn(query_tokens: list[str]) -> list[float]:
            return index.get_scores(query_tokens).tolist()

        return score_fn

    except ImportError:
        # Minimal BM25 fallback (no numpy needed)
        log.warning("rank_bm25 not available — using minimal BM25 fallback.")
        N = len(corpus_tokens)
        avgdl = sum(len(d) for d in corpus_tokens) / max(N, 1)
        df: dict[str, int] = {}
        for doc in corpus_tokens:
            for term in set(doc):
                df[term] = df.get(term, 0) + 1
        idf: dict[str, float] = {
            t: math.log((N - f + 0.5) / (f + 0.5) + 1)
            for t, f in df.items()
        }

        def score_fn(query_tokens: list[str]) -> list[float]:
            scores = []
            for doc in corpus_tokens:
                dl = len(doc)
                tf_map: dict[str, int] = {}
                for w in doc:
                    tf_map[w] = tf_map.get(w, 0) + 1
                s = 0.0
                for qt in query_tokens:
                    tf = tf_map.get(qt, 0)
                    idf_val = idf.get(qt, 0.0)
                    s += idf_val * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl / avgdl))
                scores.append(s)
            return scores

        return score_fn


def _normalize_scores(scores: list[float]) -> list[float]:
    """Min-max normalize a score list to [0, 1]."""
    if not scores:
        return scores
    lo, hi = min(scores), max(scores)
    if hi - lo < 1e-9:
        return [0.5] * len(scores)
    return [(s - lo) / (hi - lo) for s in scores]


# ── Domain sanity check ────────────────────────────────────────────────────────

# Generic recycling / reprocessing signals
_RECYCLING_TERMS = re.compile(
    r"\b(recycl|regrind|reprocess|reclaim|reuse|re-use|scrap|offcut|regrind|"
    r"post-consumer|post-industrial|waste|recover|upcycl)\w*\b",
    re.IGNORECASE,
)

# Common polymer abbreviations + names
_POLYMER_TERMS = re.compile(
    r"\b(PP|polypropylene|PE|polyethylene|HDPE|LDPE|PET|polyester|"
    r"ABS|acrylonitrile|PS|polystyrene|PVC|polyvinyl|PA|polyamide|nylon|"
    r"PC|polycarbonate|PU|polyurethane|plastic|polymer|thermoplastic|resin)\b",
    re.IGNORECASE,
)

# Common manufacturing process terms
_PROCESS_TERMS = re.compile(
    r"\b(injection.?mold|extrusion|blow.?mold|thermoform|compression.?mold|"
    r"rotomold|3D.?print|additive.?manufactur|melt|pelletiz|compound)\w*\b",
    re.IGNORECASE,
)


def _domain_relevance(paper: dict, material: str, process: str, waste_type: str) -> bool:
    """
    Lightweight deterministic domain check.

    Returns True when the paper has at least ONE signal from:
      - the specific material keyword
      - the specific process keyword
      - generic recycling/polymer/process vocabulary

    Papers with zero signal across all categories are flagged out-of-domain.
    This avoids sending e.g. rare-earth magnet papers to a PP recycling Qwen call.
    """
    text = _paper_text(paper).lower()

    # Specific material hit
    if material.lower() in text:
        return True

    # Specific process hit
    if process.lower().replace(" ", "") in text.replace(" ", ""):
        return True

    # Waste type partial hit (first word)
    first_waste_word = waste_type.lower().split()[0]
    if len(first_waste_word) > 3 and first_waste_word in text:
        return True

    # Generic polymer + recycling vocabulary
    if _POLYMER_TERMS.search(text) and _RECYCLING_TERMS.search(text):
        return True

    # Generic polymer + process vocabulary (covers extrusion, molding studies)
    if _POLYMER_TERMS.search(text) and _PROCESS_TERMS.search(text):
        return True

    return False


# ── Main reranker ─────────────────────────────────────────────────────────────

def rerank_candidates(
    candidates: list[dict],
    query_context: dict,
    bm25_weight: float = BM25_WEIGHT,
    semantic_weight: float = SEMANTIC_WEIGHT,
    min_relevance_score: float = MIN_RELEVANCE_SCORE,
    max_results: int = MAX_RESULTS,
) -> list[dict]:
    """
    Rerank candidate papers using hybrid BM25 + BGE semantic scoring.

    ⚠  MVP HEURISTIC — weights not validated on a held-out benchmark set.

    Parameters
    ----------
    candidates:
        Output of search_openalex() — list of paper dicts.
    query_context:
        {"material": str, "process": str, "waste_type": str}
    bm25_weight, semantic_weight:
        Must sum to 1.0. Default 0.4/0.6.
    min_relevance_score:
        Papers with hybrid_score < this are excluded (unless floor applies).
    max_results:
        Maximum papers to return after reranking.

    Returns
    -------
    list[dict] — each paper enriched with:
        bm25_score, semantic_score, hybrid_score, domain_relevance
    Sorted descending by hybrid_score.
    Only domain_relevance=True papers are returned (domain_relevance=False
    papers are logged and excluded).
    """
    material = query_context.get("material", "")
    process = query_context.get("process", "")
    waste_type = query_context.get("waste_type", "")

    if not candidates:
        return []

    # ── 1. Build corpus texts ──────────────────────────────────────────────────
    texts = [_paper_text(p) for p in candidates]

    # ── 2. BM25 ───────────────────────────────────────────────────────────────
    # Query is the union of all 5 deterministic search query terms
    bm25_query_text = f"{material} {process} {waste_type} recycling regrind reprocessing"
    bm25_query_tokens = _tokenize(bm25_query_text)
    corpus_tokens = [_tokenize(t) for t in texts]

    score_fn = _build_bm25(corpus_tokens)
    raw_bm25 = score_fn(bm25_query_tokens)
    norm_bm25 = _normalize_scores(raw_bm25)

    # ── 3. Semantic (BGE) ─────────────────────────────────────────────────────
    model = _get_bge_model()

    # Encode the manufacturing context as the single query vector
    semantic_query = (
        f"Recycling of {material} from {process}: {waste_type}. "
        f"Mechanical reprocessing, regrind, blending, tensile impact properties."
    )
    log.info("Encoding semantic query with BGE…")
    query_emb = model.encode(semantic_query, normalize_embeddings=True)
    doc_embs = model.encode(texts, normalize_embeddings=True, batch_size=32, show_progress_bar=False)

    # Cosine similarity (vectors are already normalized → dot product)
    import numpy as np
    raw_semantic = [float(np.dot(query_emb, d)) for d in doc_embs]
    norm_semantic = _normalize_scores(raw_semantic)

    # ── 4. Hybrid score + domain check ────────────────────────────────────────
    enriched = []
    for i, paper in enumerate(candidates):
        bm25_s = norm_bm25[i]
        sem_s = norm_semantic[i]
        hybrid_s = bm25_weight * bm25_s + semantic_weight * sem_s
        domain_ok = _domain_relevance(paper, material, process, waste_type)

        enriched.append({
            **paper,
            "bm25_score": round(bm25_s, 4),
            "semantic_score": round(sem_s, 4),
            "hybrid_score": round(hybrid_s, 4),
            "domain_relevance": domain_ok,
        })

    # ── 5. Sort and filter ────────────────────────────────────────────────────
    # Sort descending by hybrid_score
    enriched.sort(key=lambda x: x["hybrid_score"], reverse=True)

    # Separate domain-relevant from flagged
    domain_ok_papers = [p for p in enriched if p["domain_relevance"]]
    domain_flagged = [p for p in enriched if not p["domain_relevance"]]

    if domain_flagged:
        log.info(
            "Domain sanity check excluded %d paper(s): %s",
            len(domain_flagged),
            [p["title"][:60] for p in domain_flagged],
        )

    # Apply relevance threshold — but respect MIN_PAPERS_FLOOR
    above_threshold = [p for p in domain_ok_papers if p["hybrid_score"] >= min_relevance_score]

    if len(above_threshold) >= MIN_PAPERS_FLOOR:
        final = above_threshold[:max_results]
    else:
        log.warning(
            "Only %d paper(s) above threshold %.2f — returning top %d available.",
            len(above_threshold), min_relevance_score, MIN_PAPERS_FLOOR,
        )
        final = domain_ok_papers[:max(max_results, MIN_PAPERS_FLOOR)]

    return final
