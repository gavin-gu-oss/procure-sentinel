import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import should_cost as sc  # noqa: E402


class ShouldCostTest(unittest.TestCase):
    def setUp(self):
        self.rows = {r["item_id"]: r for r in sc.run(ROOT / "examples" / "sample_should_cost.csv")}

    def test_matches_playbooks_example(self):
        r = self.rows["SC-0001"]
        self.assertAlmostEqual(r["subtotal"], 22.02)
        self.assertAlmostEqual(r["overhead"], 3.30)
        self.assertAlmostEqual(r["profit"], 2.53)
        self.assertAlmostEqual(r["should_cost"], 27.85)
        self.assertAlmostEqual(r["deviation"], 48 / 27.85 - 1)
        self.assertAlmostEqual(round(r["idiot_index"], 1), 13.6)
        self.assertTrue(r["flag"])

    def test_service_item_within_threshold(self):
        r = self.rows["SC-0002"]
        self.assertFalse(r["flag"])
        self.assertIsNone(r["idiot_index"])

    def test_threshold_is_configurable(self):
        rows = {r["item_id"]: r for r in sc.run(ROOT / "examples" / "sample_should_cost.csv", threshold=0.80)}
        self.assertFalse(rows["SC-0001"]["flag"])

    def test_template_parses(self):
        rows = sc.run(ROOT / "templates" / "should-cost.csv")
        self.assertEqual(len(rows), 1)


if __name__ == "__main__":
    unittest.main()
