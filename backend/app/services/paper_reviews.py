from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator, Literal

from pydantic import TypeAdapter

from app.models.paper_draft import PaperDraft

ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "data" / "research_drafts" / "pp_papers.json"
REVIEW_DB = ROOT / ".cache" / "paper_reviews.sqlite3"
SESSION_COOKIE = "symbiolink_paper_session"
ReviewStatus = Literal["pending", "checked", "correction", "approved"]
_drafts_adapter = TypeAdapter(list[PaperDraft])


class ReviewConflict(Exception):
    pass


def load_paper_drafts() -> list[PaperDraft]:
    drafts = _drafts_adapter.validate_json(DATASET.read_bytes())
    if len({draft.id for draft in drafts}) != len(drafts):
        raise ValueError("duplicate paper draft ID")
    return drafts


@contextmanager
def _open_reviews() -> Iterator[sqlite3.Connection]:
    REVIEW_DB.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(REVIEW_DB)
    try:
        db.execute("""
            CREATE TABLE IF NOT EXISTS paper_reviews (
                session TEXT NOT NULL,
                draft_id TEXT NOT NULL,
                revision TEXT NOT NULL,
                label TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('checked', 'correction', 'approved')),
                PRIMARY KEY (session, draft_id, revision, label)
            )
        """)
        yield db
    finally:
        db.close()


def read_reviews(session: str | None) -> dict[tuple[str, str, str], ReviewStatus]:
    if not session or not REVIEW_DB.exists():
        return {}
    with _open_reviews() as db:
        rows = db.execute(
            "SELECT draft_id, revision, label, status FROM paper_reviews WHERE session = ?",
            (session,),
        )
        return {(draft_id, revision, label): status for draft_id, revision, label, status in rows}


def write_review(
    session: str, draft_id: str, revision: str, label: str, status: ReviewStatus
) -> None:
    key = (session, draft_id, revision, label)
    with _open_reviews() as db, db:
        db.execute("BEGIN IMMEDIATE")
        if status == "approved":
            row = db.execute(
                "SELECT status FROM paper_reviews WHERE session=? AND draft_id=? AND revision=? AND label=?",
                key,
            ).fetchone()
            if not row or row[0] not in ("checked", "approved"):
                raise ReviewConflict("Check the source for this finding before approving it.")
        if status == "pending":
            db.execute(
                "DELETE FROM paper_reviews WHERE session=? AND draft_id=? AND revision=? AND label=?",
                key,
            )
        else:
            db.execute(
                """INSERT INTO paper_reviews (session, draft_id, revision, label, status)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(session, draft_id, revision, label) DO UPDATE SET status=excluded.status""",
                (*key, status),
            )


def approved_findings(session: str | None) -> list[dict]:
    reviews = read_reviews(session)
    if "approved" not in reviews.values():
        return []
    return [
        {
            "_id": f"{draft.id}:{finding.label}",
            "draft_id": draft.id,
            "revision": draft.revision,
            "label": finding.label,
            "summary": finding.excerpt,
            "title": draft.title,
            "doi": draft.doi,
            "url": str(draft.source),
            "locator": draft.locator,
            "evidence_status": "approved",
            "materials": ["PP"],
            "key_findings": [finding.excerpt],
            "limitations": ["Study conditions require separate validation for the facility and lot."],
        }
        for draft in load_paper_drafts()
        for finding in draft.findings
        if reviews.get((draft.id, draft.revision, finding.label)) == "approved"
    ]
