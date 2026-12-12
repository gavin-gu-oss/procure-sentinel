import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import recovery_model as rm  # noqa: E402


class RecoveryModelTest(unittest.TestCase):
    def setUp(self):
        self.scn = json.loads((ROOT / "examples" / "sample_recovery_scenario.json").read_text(encoding="utf-8"))
        self.rows = {r["name"]: r for r in rm.run(self.scn)}

    def test_baseline_numbers(self):
        b = self.rows["现行：固定费"]
        self.assertAlmostEqual(b["proceeds"], 200 * 12000 * 0.78)
        self.assertAlmostEqual(b["vendor_fee"], 120000)
        self.assertAlmostEqual(b["delta_net_vs_baseline"], 0)
        self.assertAlmostEqual(b["break_even_recovery_rate"], 0.78)

    def test_option_a_success_fee_above_hurdle(self):
        a = self.rows["方案A：低固定+超额佣金"]
        proceeds = 200 * 12000 * 0.82
        fee = 200 * 250 + 0.10 * (proceeds - 0.75 * 12000 * 200)
        self.assertAlmostEqual(a["vendor_fee"], fee)
        self.assertAlmostEqual(a["delta_net_vs_baseline"], (proceeds - fee) - (200 * 12000 * 0.78 - 120000))

    def test_break_even_reproduces_baseline_net(self):
        base_net = self.rows["现行：固定费"]["net_recovery"]
        for opt in self.scn["options"]:
            r = rm.break_even_rate(opt, 200, 12000, base_net)
            got = rm.option_result(opt, 200, 12000, 15000, rate=r)["net_recovery"]
            self.assertAlmostEqual(got, base_net, places=4)

    def test_needs_alternative(self):
        with self.assertRaises(ValueError):
            rm.run({**self.scn, "options": self.scn["options"][:1]})


if __name__ == "__main__":
    unittest.main()
