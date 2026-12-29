import sqlite3

from fastapi import APIRouter, HTTPException, Request, Response

from app.models.recommendation import RecommendationRequest
from app.services.paper_reviews import SESSION_COOKIE, approved_findings
from app.services.recommendation_orchestrator import generate_recommendation

router = APIRouter()


@router.get("/evidence")
def get_all_evidence(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    try:
        return approved_findings(request.cookies.get(SESSION_COOKIE))
    except (OSError, ValueError, sqlite3.Error) as exc:
        raise HTTPException(status_code=503, detail="Approved paper findings unavailable") from exc


@router.post("/recommend")
def get_recommendation(profile: RecommendationRequest, request: Request, response: Response):
    return generate_recommendation(profile.model_dump(), approved=get_all_evidence(request, response))
