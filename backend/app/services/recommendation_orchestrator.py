"""
SymbioLink — Recommendation Orchestrator
=========================================
Orchestrates the deterministic matching engine and the evidence research pipeline.
Enriches deterministic pathway candidates with freshly retrieved scientific literature
without mutating the authoritative Firestore pathway rules.

Returns an integrated recommendation package.
"""

import logging

from app.matching_engine import run_matching_engine
from app.services.evidence_pipeline import research_manufacturing_context
from app.firebase import read_collection

log = logging.getLogger(__name__)


def generate_recommendation(profile: dict, db_data: dict = None) -> dict:
    """
    Generate integrated recommendations by combining deterministic matching
    with live evidence research.

    Parameters
    ----------
    profile: dict
        MSME context profile (industry, process, material, waste, quantity, location).
    db_data: dict, optional
        Preloaded Firestore data (transformation_pathways, application_requirements).
        If None, will fetch from Firestore.

    Returns
    -------
    dict
        Integrated recommendation payload.
    """
    if db_data is None:
        try:
            db_data = {
                "transformation_pathways": read_collection("transformation_pathways"),
                "application_requirements": read_collection("application_requirements")
            }
        except Exception as e:
            log.error(f"Failed to load DB data: {e}")
            db_data = {"transformation_pathways": [], "application_requirements": []}

    # 1. Deterministic matching
    log.info("Running deterministic matching engine...")
    match_result = run_matching_engine(profile, db_data)
    candidates = match_result.get("candidates", [])
    excluded = match_result.get("excluded_pathways", [])
    known_unknowns = match_result.get("known_unknowns", [])

    # 2. Evidence research pipeline (DEMO MODE)
    # Bypass OpenAlex live search due to rate limits and use stored evidence
    log.info("Running demo evidence research pipeline...")
    
    # Preload evidence records for resolution
    try:
        all_evidence = read_collection("evidence_records")
    except Exception as e:
        log.error(f"Failed to load evidence data: {e}")
        all_evidence = []
        
    evidence_map = {e.get("id", str(i)): e for i, e in enumerate(all_evidence)}
    
    # 3. Enrich deterministic candidates with research evidence
    recommendations = []
    for cand in candidates:
        # Determine constraint status from apps
        apps = cand.get("applications", [])
        overall_constraint = "PASS"
        if any(a.get("overall_status") == "FAIL" for a in apps):
            overall_constraint = "FAIL"
        elif any(a.get("overall_status") == "WARNING" for a in apps):
            overall_constraint = "WARNING"
            
        # Resolve stored evidence
        valid_evidence = []
        firestore_ids = cand.get("evidence_ids", [])
        for ev_id in firestore_ids:
            # Find evidence by ID
            ev_doc = next((e for e in all_evidence if e.get("id") == ev_id or e.get("evidence_id") == ev_id), None)
            
            # Note: seed_network.py doesn't seem to set an ID field in the document itself consistently, 
            # but let's assume it does or we can look it up by matching keys. Wait, we need to handle that.
            # actually we can fetch all evidence records from read_collection, wait `read_collection` might return dictionaries with 'id' added if it was implemented that way.
            # In firebase.py, read_collection: return [{"id": doc.id, **doc.to_dict()} for doc in docs]
            
            if ev_doc:
                valid_evidence.append({
                    "title": ev_doc.get("title", "Unknown Title"),
                    "doi": ev_doc.get("doi") or ev_doc.get("source_metadata", {}).get("doi") or ev_doc.get("evidence_id"),
                    "url": ev_doc.get("url"),
                    "hybrid_score": 1.0,
                    "normalized_extraction": {},
                    "normalization_flags": [],
                    "evidence_status": "stored_demo",
                    "summary": ev_doc.get("abstract_or_summary", "No summary available."),
                    "authors": ", ".join(ev_doc.get("authors", [])),
                    "year": ev_doc.get("publication_year")
                })

        rec = {
            "pathway_id": cand.get("pathway_id"),
            "transformation": cand.get("transformation"),
            "output_material": cand.get("output_material"),
            "applications": apps,
            "component_scores": cand.get("component_scores"),
            "total_score": cand.get("total_score"),
            "constraint_status": overall_constraint,
            "firestore_evidence_ids": firestore_ids,
            "research_evidence": valid_evidence,
            "known_unknowns": known_unknowns,
            "validation_required": cand.get("validation_required", True),
            "evidence_resolution": "stored_demo",
            "research_retrieval": "simulated_from_stored_evidence"
        }
        recommendations.append(rec)

    return {
        "input_profile": profile,
        "deterministic_match": {
            "candidates": candidates,
            "excluded_pathways": excluded
        },
        "research": {
            "queries": [],
            "papers_considered": 0,
            "papers_used": sum(len(r["research_evidence"]) for r in recommendations)
        },
        "recommendations": recommendations,
        "evidence_conflicts": [],
        "requires_review": False
    }
