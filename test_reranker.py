"""
Test: hybrid literature retrieval + reranking
=============================================
Runs three test cases:
  1. PP / Injection Molding / Sprues, runners and rejected parts
  2. HDPE / Extrusion
  3. PET / Blow Molding

For each, prints:
  - number of OpenAlex candidates
  - number after deduplication
  - number passing domain relevance
  - top 5 papers with BM25 / semantic / hybrid scores
"""
import sys
import io
import logging

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="[%(levelname)s] %(name)s: %(message)s")

from backend.app.services.query_generator import generate_queries
from backend.app.services.literature_search import search_openalex
from backend.app.services.literature_reranker import rerank_candidates

sep = "=" * 70
pass_count = 0
fail_count = 0


def check(label: str, condition: bool, detail: str = ""):
    global pass_count, fail_count
    icon = "✓" if condition else "✗"
    status = "PASS" if condition else "FAIL"
    suffix = f" — {detail}" if detail else ""
    print(f"  {icon} {label}: {status}{suffix}")
    if condition:
        pass_count += 1
    else:
        fail_count += 1


def run_test(material: str, process: str, waste_type: str):
    print(f"\n{sep}")
    print(f"TEST: {material} / {process} / {waste_type}")
    print(sep)

    # Step 1: Generate queries
    queries = generate_queries(
        industry="",
        material=material,
        process=process,
        waste_type=waste_type,
    )["queries"]
    print(f"\nQueries ({len(queries)}):")
    for i, q in enumerate(queries, 1):
        print(f"  {i}. {q}")

    # Step 2: Fetch from OpenAlex (raw candidates, all queries)
    print(f"\nFetching from OpenAlex…")
    candidates = search_openalex(queries, material, process, waste_type)
    # search_openalex already deduplicates and returns top-10 by relevance score
    print(f"  Candidates after deduplication: {len(candidates)}")

    # Step 3: Rerank
    print(f"\nReranking with BM25 + BGE…")
    query_context = {"material": material, "process": process, "waste_type": waste_type}
    ranked = rerank_candidates(candidates, query_context)

    # Count domain relevance
    domain_ok = [c for c in candidates
                 if any(r["title"] == c["title"] for r in ranked)]
    # Determine domain-filtered count directly from reranker output
    all_scored = []
    # Re-run scoring to get domain relevance on all candidates for reporting
    from backend.app.services.literature_reranker import (
        _paper_text, _tokenize, _build_bm25, _normalize_scores,
        _domain_relevance, _get_bge_model, BM25_WEIGHT, SEMANTIC_WEIGHT
    )
    import numpy as np

    texts = [_paper_text(p) for p in candidates]
    bm25_query = f"{material} {process} {waste_type} recycling regrind reprocessing"
    corpus_tokens = [_tokenize(t) for t in texts]
    score_fn = _build_bm25(corpus_tokens)
    raw_bm25 = score_fn(_tokenize(bm25_query))
    norm_bm25 = _normalize_scores(raw_bm25)

    model = _get_bge_model()
    sem_query = (
        f"Recycling of {material} from {process}: {waste_type}. "
        f"Mechanical reprocessing, regrind, blending, tensile impact properties."
    )
    q_emb = model.encode(sem_query, normalize_embeddings=True)
    d_embs = model.encode(texts, normalize_embeddings=True, batch_size=32, show_progress_bar=False)
    raw_sem = [float(np.dot(q_emb, d)) for d in d_embs]
    norm_sem = _normalize_scores(raw_sem)

    all_scored = []
    for i, p in enumerate(candidates):
        all_scored.append({
            **p,
            "bm25_score": round(norm_bm25[i], 4),
            "semantic_score": round(norm_sem[i], 4),
            "hybrid_score": round(BM25_WEIGHT * norm_bm25[i] + SEMANTIC_WEIGHT * norm_sem[i], 4),
            "domain_relevance": _domain_relevance(p, material, process, waste_type),
        })

    n_domain_ok = sum(1 for p in all_scored if p["domain_relevance"])
    n_domain_flagged = len(all_scored) - n_domain_ok

    print(f"\n{'─'*30} STATISTICS {'─'*27}")
    print(f"  Total candidates (deduplicated): {len(candidates)}")
    print(f"  Domain relevant                : {n_domain_ok}")
    print(f"  Domain flagged (excluded)      : {n_domain_flagged}")
    print(f"  Returned after reranking       : {len(ranked)}")

    print(f"\n{'─'*30} TOP RESULTS {'─'*27}")
    print(f"{'#':<3} {'BM25':>6} {'SEM':>6} {'HYB':>6}  {'DOM':>4}  TITLE")
    print("─" * 70)
    all_scored.sort(key=lambda x: x["hybrid_score"], reverse=True)
    for i, p in enumerate(all_scored[:10], 1):
        dom = "✓" if p["domain_relevance"] else "✗"
        in_final = "→" if any(r["title"] == p["title"] for r in ranked) else " "
        title_short = p["title"][:48] + "…" if len(p["title"]) > 48 else p["title"]
        print(f"{in_final}{i:<2} {p['bm25_score']:>6.3f} {p['semantic_score']:>6.3f} "
              f"{p['hybrid_score']:>6.3f}  {dom:>4}  {title_short}")

    print(f"\n  (→ = selected for Qwen extraction)")

    # Checks
    print(f"\n{'─'*30} CHECKS {'─'*32}")
    check(f"At least 1 candidate returned", len(candidates) >= 1)
    check(f"At least 1 domain-relevant paper", n_domain_ok >= 1)
    check(f"All returned papers are domain-relevant",
          all(p["domain_relevance"] for p in ranked))
    check(f"Results sorted descending by hybrid_score",
          all(ranked[i]["hybrid_score"] >= ranked[i+1]["hybrid_score"]
              for i in range(len(ranked)-1)) if len(ranked) > 1 else True)
    check(f"Scores in [0,1] range",
          all(0.0 <= p["hybrid_score"] <= 1.0 for p in ranked))
    if n_domain_flagged > 0:
        check(f"Domain-flagged papers excluded from output",
              all(not any(r["title"] == p["title"] for r in ranked)
                  for p in all_scored if not p["domain_relevance"]))

    return all_scored


# ── Run all three test cases ───────────────────────────────────────────────────

print(sep)
print("HYBRID RETRIEVAL + RERANKING TEST")
print(sep)

run_test("PP", "Injection Molding", "Sprues, runners and rejected parts")
run_test("HDPE", "Extrusion", "production offcuts and scrap")
run_test("PET", "Blow Molding", "post-consumer bottles")

# ── Summary ───────────────────────────────────────────────────────────────────
print(f"\n{sep}")
print("SUMMARY")
print(sep)
total = pass_count + fail_count
print(f"  {pass_count}/{total} checks passed")
if fail_count == 0:
    print("  ALL CHECKS PASSED")
else:
    print(f"  {fail_count} FAILURE(S)")
print(sep)
