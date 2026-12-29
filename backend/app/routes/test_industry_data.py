import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


class IndustryDataRouteTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_serves_historical_records_with_source_context(self):
        response = self.client.get("/api/industry-data")
        self.assertEqual(response.status_code, 200)
        rows = {row["observation_id"]: row for row in response.json()}
        self.assertEqual(len(rows), 6)
        annual = rows["hk-mueller-annual-recycled"]
        self.assertIsNone(annual["reporting_year"])
        self.assertIsNone(annual["polymer_family"])
        self.assertTrue(annual["explicitly_approximate"])
        converted = rows["tsubaki-2021-generated"]
        self.assertEqual(converted["reported_mass"], "140")
        self.assertEqual(converted["reported_unit"], "t")
        self.assertEqual(converted["mass_kg"], "140000")
        self.assertTrue(converted["source_url"].endswith("#page=40"))

    def test_missing_dataset_returns_generic_unavailable_response(self):
        with patch("app.routes.industry_data.DATASET", Path("missing-observations.csv")):
            response = self.client.get("/api/industry-data")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"detail": "Industry dataset unavailable"})

    def test_post_is_disallowed(self):
        self.assertEqual(self.client.post("/api/industry-data", json={}).status_code, 405)
