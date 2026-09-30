import unittest
from app.services.query_generator import generate_queries

class TestQueryGenerator(unittest.TestCase):

    def test_pp_injection_molding(self):
        result = generate_queries(
            industry="Plastic manufacturing",
            process="Injection molding",
            material="PP",
            waste_type="Sprues, runners and rejected parts"
        )
        self.assertEqual(len(result["queries"]), 5)
        self.assertEqual(result["queries"][0], "pp injection molding sprues runners and rejected parts recycling")
        self.assertEqual(result["queries"][1], "pp injection molding regrind mechanical properties")
        self.assertEqual(result["queries"][2], "post-industrial pp scrap reprocessing")
        self.assertEqual(result["queries"][3], "recycled pp injection molding tensile impact properties")
        self.assertEqual(result["queries"][4], "pp regrind virgin resin blending injection molding")

    def test_hdpe_extrusion(self):
        result = generate_queries(
            industry="Plastic manufacturing",
            process="Extrusion",
            material="HDPE",
            waste_type="Offcuts"
        )
        self.assertEqual(len(result["queries"]), 5)
        self.assertEqual(result["queries"][0], "hdpe extrusion offcuts recycling")

    def test_pet_blow_molding(self):
        result = generate_queries(
            industry="Plastic manufacturing",
            process="Blow molding",
            material="PET",
            waste_type="Defective bottles"
        )
        self.assertEqual(len(result["queries"]), 5)
        self.assertEqual(result["queries"][0], "pet blow molding defective bottles recycling")

if __name__ == '__main__':
    unittest.main()
