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

    # 2. Evidence research pipeline
    log.info("Running evidence research pipeline...")
    research_result = research_manufacturing_context(profile)
    
    queries = research_result.get("queries", [])
    papers = research_result.get("papers", [])
    
    # 3. Filter evidence papers for those that should be attached
    valid_evidence = []
    for p in papers:
        # Must be domain relevant
        if not p.get("domain_relevance"):
            continue
            
        # Must have text
        if not p.get("evidence_text"):
            continue
            
        norm = p.get("normalized_extraction")
        if not norm:
            continue
            
        # Must contain at least one meaningful technical fact (transformation, property changes, constraints, or application)
        has_fact = bool(
            norm.get("transformation") or 
            norm.get("property_changes") or 
            norm.get("constraints") or 
            norm.get("application")
        )
        if not has_fact:
            continue
            
        # Attach evidence status based on extraction success
        status = "extraction_failed" if p.get("extraction_error") else "retrieved_and_extracted"
        
        # Only keep successful ones for supporting recommendations per rules
        if status != "retrieved_and_extracted":
            continue
            
        valid_evidence.append({
            "title": p.get("title"),
            "doi": p.get("doi"),
            "url": p.get("url"),
            "hybrid_score": p.get("hybrid_score"),
            "normalized_extraction": norm,
            "normalization_flags": p.get("normalization_flags", []),
            "evidence_status": status
        })

    # 4. Enrich deterministic candidates with research evidence
    recommendations = []
    for cand in candidates:
        # Determine constraint status from apps
        apps = cand.get("applications", [])
        overall_constraint = "PASS"
        if any(a.get("overall_status") == "FAIL" for a in apps):
            overall_constraint = "FAIL"
        elif any(a.get("overall_status") == "WARNING" for a in apps):
            overall_constraint = "WARNING"

        rec = {
            "pathway_id": cand.get("pathway_id"),
            "output_material": cand.get("output_material"),
            "applications": apps,
            "component_scores": cand.get("component_scores"),
            "total_score": cand.get("total_score"),
            "constraint_status": overall_constraint,
            "firestore_evidence_ids": cand.get("evidence_ids", []),
            "research_evidence": valid_evidence,
            "known_unknowns": known_unknowns,
            "validation_required": cand.get("validation_required", True)
        }
        recommendations.append(rec)

    # 5. Determine conflicts (Placeholder for complex contradiction logic)
    # The pathway is authoritative, so we don't change it, just flag if needed.
    evidence_conflicts = []
    requires_review = False
    
    # Simple check: If any attached evidence has constraints that contradict accepted applications
    for rec in recommendations:
        for ev in rec.get("research_evidence", []):
            cons = ev.get("normalized_extraction", {}).get("constraints", [])
            if cons and rec.get("constraint_status") == "PASS":
                # There might be a conflict since literature reports constraints but our apps say PASS
                # We flag this for review.
                evidence_conflicts.append({
                    "pathway_id": rec["pathway_id"],
                    "description": f"Fresh literature '{ev['title']}' reports constraints which may conflict with approved applications."
                })
                requires_review = True
                break # Just flag the pathway once

    return {
        "input_profile": profile,
        "deterministic_match": {
            "candidates": candidates,
            "excluded_pathways": excluded
        },
        "research": {
            "queries": queries,
            "papers_considered": len(papers),
            "papers_used": len(valid_evidence)
        },
        "recommendations": recommendations,
        "evidence_conflicts": evidence_conflicts,
        "requires_review": requires_review
    }
