"""Run live extraction and the review API with an isolated demo database."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.evaluation.stage_paper_drafts import regenerate_drafts
from app.main import app
from app.services.paper_reviews import load_paper_drafts


SAMPLE_LOT = {
    "industry": "Plastic Manufacturing",
    "process": "Injection Molding",
    "material": "PP",
    "waste_type": "Scrap",
    "quantity_kg_month": 500,
    "location": "College demonstration",
}


def check(condition: bool, description: str) -> None:
    if not condition:
        raise RuntimeError(description)
    print(f"PASS  {description}", flush=True)


def run() -> None:
    staged = {draft.id: draft.revision for draft in load_paper_drafts()}
    drafts = regenerate_drafts()
    check({draft.id: draft.revision for draft in drafts} == staged,
          "Live extraction reproduced the staged findings and provenance for both papers.")

    with TemporaryDirectory() as directory:
        dataset = Path(directory) / "drafts.json"
        dataset.write_text(json.dumps([
            draft.model_dump(mode="json", exclude={"revision"}) for draft in drafts
        ]), encoding="utf-8")
        with (
            patch("app.services.paper_reviews.DATASET", dataset),
            patch("app.services.paper_reviews.REVIEW_DB", Path(directory) / "reviews.sqlite3"),
            patch("app.config.settings.app_env", "development"),
            patch("app.config.settings.offline_demo", True),
            TestClient(app, client=("127.0.0.1", 55000)) as client,
            TestClient(app, client=("127.0.0.1", 55001)) as other,
        ):
            check(client.get("/api/network/demands").json() == [],
                  "Offline demo starts without receiver data or Firebase access.")
            draft_rows = client.get("/api/evidence/drafts").json()
            methods, results = draft_rows

            def review(draft, label, status):
                return client.post("/api/evidence/reviews", json={
                    "draft_id": draft["id"], "revision": draft["revision"],
                    "label": label, "status": status,
                })

            def analyze(browser=client, **changes):
                response = browser.post("/api/recommend", json={**SAMPLE_LOT, **changes})
                response.raise_for_status()
                return response.json()["recommendations"]

            check(analyze() == [] and review(methods, "Reprocessing", "approved").status_code == 409,
                  "Pending findings cannot be approved directly or produce a recommendation.")
            review(methods, "Reprocessing", "checked").raise_for_status()
            check(analyze() == [], "Source checked alone leaves the recommendation withheld.")
            review(methods, "Reprocessing", "approved").raise_for_status()
            review(results, "Melt flow index", "checked").raise_for_status()
            review(results, "Melt flow index", "approved").raise_for_status()

            candidate, = analyze()
            citations = candidate["research_evidence"]
            check(candidate["validation_required"] and len(citations) == 2
                  and {(row["label"], row["url"]) for row in citations} == {
                      ("Reprocessing", methods["source"]), ("Melt flow index", results["source"]),
                  },
                  "The conditional trial links exactly the two approved findings to their papers.")
            check(analyze(other) == [] and analyze(material="HDPE") == [],
                  "Other browser sessions and materials do not inherit this recommendation.")
            review(methods, "Reprocessing", "checked").raise_for_status()
            check(analyze() == [], "Withdrawing the required approval removes the recommendation.")


if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, RuntimeError) as exc:
        raise SystemExit(f"FAIL  {exc}") from exc
