import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.services.paper_reviews import DATASET


class PaperDraftsTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_review_collection_returns_attributed_drafts(self):
        response = self.client.get("/api/evidence/drafts")
        self.assertEqual(response.status_code, 200)
        drafts = response.json()
        self.assertEqual(len(drafts), 2)
        self.assertIsNotNone(next(
            (finding for finding in drafts[0]["findings"]
             if finding["label"] == "Preparation" and "80 °C" in finding["excerpt"]),
            None,
        ))
        self.assertRegex(drafts[0]["revision"], r"^[a-f0-9]{64}$")
        self.assertEqual(self.client.post("/api/evidence/drafts", json={}).status_code, 405)

    def test_truncated_source_sentence_is_rejected(self):
        drafts = json.loads(DATASET.read_bytes())
        preparation = next(
            finding for finding in drafts[0]["findings"] if finding["label"] == "Preparation"
        )
        preparation["excerpt"] = preparation["excerpt"].split("80 °C")[0] + "8"
        with TemporaryDirectory() as directory:
            dataset = Path(directory) / "broken.json"
            dataset.write_text(json.dumps(drafts), encoding="utf-8")
            with patch("app.services.paper_reviews.DATASET", dataset):
                response = self.client.get("/api/evidence/drafts")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"detail": "Paper drafts unavailable"})
