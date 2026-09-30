"""
SymbioLink — Evidence Research Pipeline
=========================================
Standalone end-to-end evidence discovery and extraction pipeline.
Combines:
  1. Deterministic query generation
  2. OpenAlex literature retrieval
  3. Hybrid BM25+BGE reranking
  4. Qwen structured evidence extraction
  5. Deterministic evidence normalization

Usage:
    result = research_manufacturing_context(profile)
"""

import logging

from app.services.query_generator import generate_queries
from app.services.literature_search import search_openalex
from app.services.literature_reranker import rerank_candidates
from app.services.evidence_extractor import extract_evidence
from app.services.evidence_normalizer import normalize_evidence

log = logging.getLogger(__name__)


def research_manufacturing_context(profile: dict) -> dict:
    """
    Execute the full evidence research pipeline.

    Parameters
    ----------
    profile: dict
        {
          "industry": str,
          "process": str,
          "material": str,
          "waste_type": str
        }

    Returns
    -------
    dict:
        {
          "status": "success" | "partial" | "error",
          "input_profile": dict,
          "queries": list[str],
          "papers": list[dict]
        }
    """
    industry = profile.get("industry", "")
    process = profile.get("process", "")
    material = profile.get("material", "")
    waste_type = profile.get("waste_type", "")

    # 1. Generate queries
    queries_result = generate_queries(
        industry=industry,
        material=material,
        process=process,
        waste_type=waste_type,
    )
    queries = queries_result.get("queries", [])
    log.info(f"Generated {len(queries)} queries for {material} / {process}.")

    if not queries:
        return {
            "status": "error",
            "input_profile": profile,
            "queries": [],
            "papers": [],
        }

    # 2. OpenAlex retrieval
    candidates = search_openalex(queries, material, process, waste_type)
    log.info(f"Retrieved {len(candidates)} deduplicated candidates from OpenAlex.")

    if not candidates:
        return {
            "status": "success",
            "input_profile": profile,
            "queries": queries,
            "papers": [],
        }

    # 3. Hybrid reranking & Domain filtering
    query_context = {
        "material": material,
        "process": process,
        "waste_type": waste_type,
    }
    ranked = rerank_candidates(candidates, query_context)
    log.info(f"Reranked and selected {len(ranked)} domain-relevant papers.")

    # 4 & 5. Qwen Extraction + Normalization
    processed_papers = []
    has_errors = False

    for paper in ranked:
        # Never process papers flagged as domain_relevance=False
        # (Though rerank_candidates already filters them, checking again for safety)
        if not paper.get("domain_relevance"):
            continue

        ev_text = paper.get("evidence_text")
        if not ev_text:
            log.warning(f"Paper '{paper.get('title')}' has no evidence_text. Skipping extraction.")
            # Still return the paper metadata
            processed_papers.append({
                **paper,
                "raw_extraction": None,
                "normalized_extraction": None,
                "normalization_flags": [],
                "extraction_error": "No evidence_text available",
            })
            continue

        log.info(f"Extracting evidence for: {paper.get('title')}")
        try:
            # Qwen extraction
            # extraction prompt defaults: think=False, temp=0 are built-in
            result = extract_evidence(
                material=material,
                process=process,
                waste_type=waste_type,
                evidence_text=ev_text,
            )
            raw_extraction = result.get("parsed_json")
            extraction_error = result.get("error")

            if extraction_error or raw_extraction is None:
                log.error(f"Extraction failed for '{paper.get('title')}': {extraction_error}")
                has_errors = True
                processed_papers.append({
                    **paper,
                    "raw_extraction": None,
                    "normalized_extraction": None,
                    "normalization_flags": [],
                    "extraction_error": extraction_error,
                })
                continue

            # Deterministic normalization
            norm_result = normalize_evidence(
                raw_extraction=raw_extraction,
                evidence_text=ev_text,
            )

            processed_papers.append({
                **paper,
                "raw_extraction": raw_extraction,
                "normalized_extraction": norm_result["normalized_extraction"],
                "normalization_flags": norm_result["normalization_flags"],
                "extraction_error": None,
            })

        except Exception as e:
            log.exception(f"Unexpected error extracting evidence for '{paper.get('title')}'.")
            has_errors = True
            processed_papers.append({
                **paper,
                "raw_extraction": None,
                "normalized_extraction": None,
                "normalization_flags": [],
                "extraction_error": str(e),
            })

    # Determine status
    if not processed_papers:
        status = "success"  # Empty results, but not an error
    elif has_errors:
        status = "partial"
    else:
        status = "success"

    return {
        "status": status,
        "input_profile": profile,
        "queries": queries,
        "papers": processed_papers,
    }
