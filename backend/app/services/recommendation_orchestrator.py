"""Generate a conditional pilot pathway from released paper findings."""

METHODS_PAPER = "huang-peng-2021-material-preparation"
PILOT_PAPERS = {METHODS_PAPER, "zheng-et-al-2025-flow-results"}


def generate_recommendation(
    profile: dict, db_data: dict | None = None, *, approved: list[dict] | None = None
) -> dict:
    """Keep the legacy caller signature. Approval supersedes seeded evidence links."""
    process = " ".join(profile["process"].lower().replace("_", " ").replace("-", " ").split())
    material = profile["material"].strip().lower()
    sources = [
        finding for finding in (approved or [])
        if finding["draft_id"] in PILOT_PAPERS and finding["evidence_status"] == "approved"
    ]
    eligible = (
        material in {"pp", "polypropylene"}
        and process in {"injection molding", "injection moulding"}
        and profile["quantity_kg_month"] > 0
    )
    has_process_evidence = any(
        finding["draft_id"] == METHODS_PAPER and finding["label"] == "Reprocessing"
        for finding in sources
    )
    recommendations = []
    reason = None
    if not eligible:
        reason = "The pilot requires a recorded polypropylene injection-molding stream and a positive monthly quantity."
    elif not has_process_evidence:
        reason = "Approve the Reprocessing finding from Huang and Peng before evaluating this pathway."
    else:
        recommendations.append({
            "pathway_id": "pp-injection-molding-trial",
            "pathway_name": "Evaluate a controlled PP regrind trial",
            "compatibility_status": "Conditional · engineering validation required",
            "constraint_status": "WARNING",
            "validation_required": True,
            "explanation": (
                "An approved study documents polypropylene reprocessing by injection molding. "
                "Before a facility trial, confirm the lot grade, contamination, thermal history, "
                "equipment capability and product acceptance criteria."
            ),
            "applications": [],
            "research_evidence": sources,
            "evidence_ids": [finding["_id"] for finding in sources],
            "evidence_resolution": "approved_publications",
        })
    papers = len({finding["doi"] for finding in sources}) if recommendations else 0
    return {
        "input_profile": profile,
        "outcome": "results" if recommendations else "insufficient_data",
        "reason": reason,
        "deterministic_match": {"candidates": recommendations, "excluded_pathways": []},
        "research": {
            "queries": [],
            "papers_considered": papers,
            "papers_used": papers,
            "research_available": bool(papers),
            "status": "approved_findings" if papers else "no_applicable_approved_findings",
        },
        "recommendations": recommendations,
        "evidence_conflicts": [],
        "requires_review": True,
    }
