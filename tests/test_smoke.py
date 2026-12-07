import tempfile
import unittest
from pathlib import Path

from app import create_app
from features import EXAMPLE


class PredictionSmokeTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_example_prediction(self):
        home = self.client.get("/industry")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Pollutant concentration", home.data)
        response = self.client.post("/predict", json=EXAMPLE)
        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertEqual(result["inputs"], EXAMPLE)
        scores = [entry["score"] for entry in result["scores"]]
        self.assertEqual(len(scores), 5)
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertAlmostEqual(sum(scores), 100, delta=0.3)
        self.assertEqual(result["prediction"], result["scores"][0]["label"])

    def test_portal_navigation_and_area_results(self):
        landing = self.client.get("/")
        self.assertIn(b'href="/industry"', landing.data)
        self.assertIn(b'href="/everyday"', landing.data)
        everyday = self.client.get("/everyday")
        self.assertEqual(everyday.status_code, 200)
        self.assertIn(b'name="suburb"', everyday.data)
        self.assertNotIn(b"South America", everyday.data)
        area = self.client.get("/everyday", query_string={"suburb": " parramatta "})
        self.assertEqual(area.status_code, 200)
        self.assertIn(b"Notified sites in", area.data)
        self.assertIn(b"records in the NSW EPA snapshot", area.data)
        unknown = self.client.get("/everyday", query_string={"suburb": "Not a suburb"})
        self.assertEqual(unknown.status_code, 200)
        self.assertIn(b"No matching notified sites", unknown.data)

    def test_zetland_explains_both_epa_listings(self):
        response = self.client.get("/everyday", query_string={"suburb": "Zetland"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.count(b"What this means"), 2)
        self.assertEqual(response.data.count(b"Contaminated Land Management Act."), 2)
        self.assertEqual(response.data.count(b"Regulation under CLM Act not required"), 2)

    def test_invalid_requests(self):
        for payload in [[], {"region": "Sydney"}, {**EXAMPLE, "Soil_pH": 15},
                        {**EXAMPLE, "Pollutant_Type": "Zinc"}]:
            with self.subTest(payload=payload):
                response = self.client.post("/predict", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    def test_missing_model(self):
        with tempfile.TemporaryDirectory() as directory:
            client = create_app(Path(directory) / "missing.joblib").test_client()
            self.assertEqual(client.get("/").status_code, 200)
            self.assertEqual(client.get("/industry").status_code, 503)
            self.assertEqual(client.post("/predict", json=EXAMPLE).status_code, 503)


if __name__ == "__main__":
    unittest.main()
