import csv
import unittest
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse


DATASET = (
    Path(__file__).resolve().parents[1]
    / "public_observations"
    / "injection_molding_v1.csv"
)


class PublicObservations(unittest.TestCase):
    def test_rows_preserve_provenance_and_measurement_context(self):
        with DATASET.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))

        self.assertEqual(len(rows), 6)
        self.assertEqual(len({row["manufacturer"] for row in rows}), 3)
        self.assertEqual(len({row["observation_id"] for row in rows}), len(rows))
        metrics = {
            "plastic_waste_reused",
            "plastic_waste_recycled",
            "injection_molding_scrap_generated",
            "regranulate_used",
        }

        for row in rows:
            with self.subTest(observation=row["observation_id"]):
                self.assertNotIn(None, row)
                self.assertNotIn(None, row.values())
                for field in ("observation_id", "manufacturer", "city", "country_code",
                              "source_locator", "notes"):
                    self.assertTrue(row[field].strip(), field)
                source_url = urlparse(row["source_url"])
                self.assertEqual(source_url.scheme, "https")
                self.assertTrue(source_url.hostname)
                self.assertEqual(row["process"], "injection_molding")
                self.assertIn(row["metric"], metrics)

                reported = Decimal(row["reported_mass"])
                self.assertTrue(reported.is_finite() and reported > 0)
                unit_factors = {"kg": 1, "t": 1000}
                self.assertEqual(
                    Decimal(row["mass_kg"]), reported * unit_factors[row["reported_unit"]]
                )
                self.assertIn(row["explicitly_approximate"], {"true", "false"})
                self.assertIn(row["period_basis"], {"reporting_year", "annual_year_unspecified"})
                if row["period_basis"] == "reporting_year":
                    self.assertRegex(row["reporting_year"], r"^[0-9]{4}$")
                else:
                    self.assertEqual(row["reporting_year"], "")
                self.assertEqual(row["polymer_family"], "")
                self.assertEqual(row["contamination"], "")
