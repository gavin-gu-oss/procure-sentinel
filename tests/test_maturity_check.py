import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import maturity_check as mc  # noqa: E402


class MaturityCheckTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples" / "sample_maturity_answers.json").read_text(encoding="utf-8"))

    def test_sample_matches_spend_example(self):
        r = mc.dimension_result(self.data["dimensions"])
        self.assertAlmostEqual(round(r["average"], 1), 1.3)
        self.assertEqual(r["overall"], "L1")
        self.assertEqual(r["target"], "L2")
        self.assertEqual(r["fix_first"], [])

    def test_weak_dimension_flagged(self):
        d = {"governance": 5, "expense": 5, "cost": 5, "execution": 5, "third_party_risk": 2, "data_tools": 5}
        self.assertEqual(mc.dimension_result(d)["fix_first"], ["third_party_risk"])

    def test_score_bands(self):
        def level(n):
            return mc.question_result({str(i): i <= n for i in range(1, 21)})["level"]
        self.assertEqual([level(n) for n in (0, 5, 6, 10, 11, 15, 16, 18, 19, 20)],
                         ["L1", "L1", "L2", "L2", "L3", "L3", "L4", "L4", "L5", "L5"])

    def test_priority_questions_first(self):
        r = mc.question_result(self.data["answers"])
        self.assertEqual(r["score"], 5)
        self.assertEqual(r["next"][0], 10)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            mc.dimension_result({"governance": 6})
        with self.assertRaises(ValueError):
            mc.question_result({"21": True})


if __name__ == "__main__":
    unittest.main()
