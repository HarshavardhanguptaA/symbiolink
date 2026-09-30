"""
SymbioLink — Literature Search Service
======================================
Retrieves scientific literature from OpenAlex for a given
material / process / waste_type combination.

Public API
----------
retrieve_and_extract(material, process, waste_type) -> list[dict]
    Full pipeline: query generation → OpenAlex search → evidence extraction.

search_openalex(queries, material, process, waste_type) -> list[dict]
    Raw OpenAlex search + deduplication. Returns top-10 by relevance score.
"""

import urllib.parse
import urllib.request
import json
import logging
import time

log = logging.getLogger(__name__)


# ── Abstract reconstruction ────────────────────────────────────────────────────

def reconstruct_abstract(inverted_index: dict) -> str:
    """Reconstruct plain-text abstract from OpenAlex abstract_inverted_index."""
    if not inverted_index:
        return None
    try:
        max_idx = max(idx for indices in inverted_index.values() for idx in indices)
        words = [""] * (max_idx + 1)
        for word, indices in inverted_index.items():
            for idx in indices:
                words[idx] = word
        return " ".join(words)
    except Exception:
        return None


# ── Relevance scoring ──────────────────────────────────────────────────────────

def calculate_relevance(text: str, material: str, process: str, waste_type: str) -> int:
    """Simple keyword-based relevance score against title+abstract."""
    if not text:
        return 0
    text_lower = text.lower()
    score = 0

    if material.lower() in text_lower:
        score += 10
    if process.lower() in text_lower:
        score += 5
    if waste_type.lower() in text_lower:
        score += 5

    recycling_terms = ['recycled', 'recycling', 'regrind', 'reprocessing', 'scrap', 'waste']
    for term in recycling_terms:
        if term in text_lower:
            score += 2

    return score


# ── OpenAlex search ────────────────────────────────────────────────────────────

def search_openalex(queries: list, material: str, process: str, waste_type: str) -> list:
    """
    Run all queries against OpenAlex, deduplicate by work ID, score, return top 10.

    Returns list of dicts with:
      title, authors, year, doi, url, evidence_text, relevance_score
    """
    results_map = {}

    for query in queries:
        encoded_query = urllib.parse.quote(query)
        url = f"https://api.openalex.org/works?search={encoded_query}&per-page=10"

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "SymbioLink/1.0 (mailto:test@example.com)"}
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))

                for work in data.get("results", []):
                    work_id = work.get("id")
                    if not work_id or work_id in results_map:
                        continue

                    title = work.get("title")
                    if not title:
                        continue

                    year = work.get("publication_year")
                    doi = work.get("doi")
                    url_field = (
                        work.get("primary_location", {}).get("landing_page_url")
                        if work.get("primary_location") else None
                    )
                    authors = [
                        a.get("author", {}).get("display_name")
                        for a in work.get("authorships", [])
                        if a.get("author")
                    ]

                    abstract_index = work.get("abstract_inverted_index")
                    evidence_text = reconstruct_abstract(abstract_index)

                    combined_text = f"{title} {evidence_text or ''}"
                    relevance_score = calculate_relevance(combined_text, material, process, waste_type)

                    results_map[work_id] = {
                        "title": title,
                        "authors": authors,
                        "year": year,
                        "doi": doi,
                        "url": url_field,
                        "evidence_text": evidence_text,
                        "relevance_score": relevance_score,
                    }

        except Exception as e:
            log.warning("Error querying OpenAlex for '%s': %s", query, e)

        time.sleep(0.1)  # polite rate-limiting

    sorted_results = sorted(results_map.values(), key=lambda x: x["relevance_score"], reverse=True)
    return sorted_results[:10]


# ── Full pipeline ──────────────────────────────────────────────────────────────

def retrieve_and_extract(material: str, process: str, waste_type: str) -> list:
    """
    Full retrieval + extraction pipeline.

    Steps:
      1. Generate 5 deterministic queries via query_generator.
      2. Search OpenAlex for all queries, deduplicate, take top 10 by relevance.
      3. For each paper that has evidence_text, call evidence_extractor.
      4. Return enriched results.

    Each returned item contains:
      title, authors, year, doi, url, evidence_text, relevance_score,
      extraction (dict | None), extraction_error (str | None)
    """
    from app.services.query_generator import generate_queries
    from app.services.evidence_extractor import extract_evidence

    queries = generate_queries(material=material, process=process, waste_type=waste_type)
    log.info(
        "Generated %d queries for material=%s process=%s waste=%s",
        len(queries), material, process, waste_type
    )

    papers = search_openalex(queries, material, process, waste_type)
    log.info("Retrieved %d deduplicated papers from OpenAlex", len(papers))

    enriched = []
    for paper in papers:
        ev_text = paper.get("evidence_text")

        if ev_text:
            log.info("Extracting evidence for: %s", paper["title"])
            result = extract_evidence(
                material=material,
                process=process,
                waste_type=waste_type,
                evidence_text=ev_text,
            )
            extraction = result.get("parsed_json")
            extraction_error = result.get("error")
        else:
            extraction = None
            extraction_error = "No abstract available"

        enriched.append({
            "title": paper["title"],
            "authors": paper["authors"],
            "year": paper["year"],
            "doi": paper["doi"],
            "url": paper["url"],
            "evidence_text": ev_text,
            "relevance_score": paper["relevance_score"],
            "extraction": extraction,
            "extraction_error": extraction_error,
        })

    return enriched
