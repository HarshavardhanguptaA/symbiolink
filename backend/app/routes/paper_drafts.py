from secrets import token_urlsafe
import sqlite3

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from app.config import settings
from app.models.paper_draft import PaperDraft
from app.services.paper_reviews import (
    SESSION_COOKIE,
    ReviewConflict,
    ReviewStatus,
    load_paper_drafts,
    read_reviews,
    write_review,
)

router = APIRouter()


class ReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    draft_id: str = Field(pattern=r"^[a-z0-9-]+$")
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")
    label: str = Field(min_length=1, max_length=150)
    status: ReviewStatus


@router.get("/evidence/drafts")
def get_paper_drafts() -> list[PaperDraft]:
    try:
        return load_paper_drafts()
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=503, detail="Paper drafts unavailable") from exc


@router.get("/evidence/reviews")
def get_paper_reviews(request: Request, response: Response) -> list[ReviewRequest]:
    response.headers["Cache-Control"] = "no-store"
    try:
        reviews = read_reviews(request.cookies.get(SESSION_COOKIE))
    except (OSError, sqlite3.Error) as exc:
        raise HTTPException(status_code=503, detail="Paper reviews unavailable") from exc
    return [
        ReviewRequest(draft_id=draft_id, revision=revision, label=label, status=status)
        for (draft_id, revision, label), status in reviews.items()
    ]


@router.post("/evidence/reviews")
def set_paper_review(review: ReviewRequest, request: Request, response: Response) -> ReviewRequest:
    origin = request.headers.get("origin")
    local_hosts = {"127.0.0.1", "::1", "localhost"}
    allowed_origins = {
        f"http://{host}:{port}" for host in ("127.0.0.1", "localhost") for port in (5173, 8000)
    }
    if (
        settings.app_env != "development"
        or not request.client
        or request.client.host not in local_hosts
        or (origin is not None and origin not in allowed_origins)
    ):
        raise HTTPException(status_code=403, detail="Review changes require the local development workspace.")

    draft = next((row for row in get_paper_drafts() if row.id == review.draft_id), None)
    if draft is None or not any(finding.label == review.label for finding in draft.findings):
        raise HTTPException(status_code=404, detail="Finding not found")
    if draft.revision != review.revision:
        raise HTTPException(status_code=409, detail="The finding changed. Reload and review the current revision.")

    session = request.cookies.get(SESSION_COOKIE) or token_urlsafe(32)
    try:
        write_review(session, draft.id, draft.revision, review.label, review.status)
    except ReviewConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (OSError, sqlite3.Error) as exc:
        raise HTTPException(status_code=503, detail="Paper reviews unavailable") from exc
    response.set_cookie(SESSION_COOKIE, session, httponly=True, samesite="strict", max_age=60 * 60 * 24 * 30)
    response.headers["Cache-Control"] = "no-store"
    return review
