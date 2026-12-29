import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.services.paper_reviews import DATASET


PP_REQUEST = {
    "industry": "Plastic Manufacturing",
    "process": "Injection Molding",
    "material": "PP",
    "waste_type": "Scrap",
    "quantity_kg_month": 500,
    "location": "Demo",
}


class PaperApprovalsTest(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.dataset = Path(directory) / "papers.json"
        self.dataset.write_bytes(DATASET.read_bytes())
        self.enterContext(patch("app.services.paper_reviews.DATASET", self.dataset))
        self.enterContext(patch("app.services.paper_reviews.REVIEW_DB", Path(directory) / "reviews.db"))
        self.client = self.enterContext(TestClient(app, client=("127.0.0.1", 55000)))
        self.other = self.enterContext(TestClient(app, client=("127.0.0.1", 55001)))
        draft = self.client.get("/api/evidence/drafts").json()[0]
        self.finding = {
            "draft_id": draft["id"], "revision": draft["revision"], "label": "Reprocessing",
        }

    def set_status(self, status, **overrides):
        return self.client.post("/api/evidence/reviews", json={
            **self.finding, "status": status, **overrides,
        })

    def recommend(self, client=None, **overrides):
        response = (client or self.client).post("/api/recommend", json={**PP_REQUEST, **overrides})
        self.assertEqual(response.status_code, 200)
        return response.json()["recommendations"]

    def test_only_checked_then_approved_findings_can_be_cited(self):
        self.assertEqual(self.recommend(), [])
        self.assertEqual(self.set_status("approved").status_code, 409)
        self.assertEqual(self.set_status("checked").status_code, 200)
        self.assertEqual(self.recommend(), [])
        self.assertEqual(self.set_status("approved").status_code, 200)
        rec, = self.recommend()
        citation, = rec["research_evidence"]
        self.assertEqual(citation["label"], "Reprocessing")
        self.assertEqual(citation["evidence_status"], "approved")
        self.assertEqual(citation["doi"], "10.3390/su131911085")
        self.assertEqual(citation["url"], "https://www.mdpi.com/2071-1050/13/19/11085")
        self.assertTrue(rec["validation_required"])
        self.assertEqual(self.client.get("/api/evidence").json(), [citation])
        self.assertEqual(self.other.get("/api/evidence").json(), [])
        self.assertEqual(self.recommend(self.other), [])
        for change in ({"material": "HDPE"}, {"process": ""}, {"quantity_kg_month": 0}):
            self.assertEqual(self.recommend(**change), [])
        self.assertEqual(self.set_status("correction").status_code, 200)
        self.assertEqual(self.recommend(), [])
        self.assertEqual(self.set_status("approved").status_code, 409)

    def test_unrelated_approved_finding_does_not_unlock_a_pathway(self):
        self.assertEqual(self.set_status("checked", label="Preparation").status_code, 200)
        self.assertEqual(self.set_status("approved", label="Preparation").status_code, 200)
        self.assertEqual(self.recommend(), [])

    def test_changed_revision_needs_a_fresh_check(self):
        self.assertEqual(self.set_status("checked").status_code, 200)
        self.assertEqual(self.set_status("approved").status_code, 200)
        papers = json.loads(self.dataset.read_bytes())
        papers[0]["locator"] += " (revised)"
        self.dataset.write_text(json.dumps(papers), encoding="utf-8")
        self.assertEqual(self.recommend(), [])
        self.assertEqual(self.set_status("approved").status_code, 409)

    def test_remote_origin_and_production_cannot_change_approval(self):
        payload = {**self.finding, "status": "checked"}
        response = self.client.post(
            "/api/evidence/reviews", json=payload, headers={"Origin": "https://example.com"},
        )
        self.assertEqual(response.status_code, 403)
        with patch("app.routes.paper_drafts.settings.app_env", "production"):
            self.assertEqual(self.client.post("/api/evidence/reviews", json=payload).status_code, 403)
