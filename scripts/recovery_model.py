#!/usr/bin/env python3
"""Recovery-linked fee model for repossession / auction / collection vendors.

Compares fee options on what the buyer actually keeps after vendor fees, and
shows the recovery rate each option needs to break even with the current one.

recovery_rate = gross sale proceeds / appraised value (both per unit, average)
vendor fee    = units * fixed_fee_per_unit
                + success_fee_pct * max(0, proceeds - hurdle_rate * appraised value * units)
net_recovery  = proceeds - vendor fee
shortfall     = units * avg_outstanding - net_recovery   (before other recovery costs)

Usage:
  python3 scripts/recovery_model.py examples/sample_recovery_scenario.json
The first option is the baseline (current contract). Expected recovery rates
for new options are assumptions; the break-even column shows how much uplift
each option needs before it pays off.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def option_result(opt: dict, units: int, valuation: float, outstanding: float, rate: float | None = None) -> dict:
    r = opt["expected_recovery_rate"] if rate is None else rate
    if not 0 < r <= 1.5:
        raise ValueError(f"{opt['name']}: recovery rate {r} out of range")
    proceeds = units * valuation * r
    fixed = units * opt.get("fixed_fee_per_unit", 0.0)
    pct, hurdle = opt.get("success_fee_pct", 0.0), opt.get("hurdle_rate", 0.0)
    success = pct * max(0.0, proceeds - hurdle * valuation * units)
    fee = fixed + success
    net = proceeds - fee
    return {"name": opt["name"], "recovery_rate": r, "proceeds": proceeds, "vendor_fee": fee,
            "fee_pct_of_proceeds": fee / proceeds, "net_recovery": net,
            "shortfall": units * outstanding - net}


def break_even_rate(opt: dict, units: int, valuation: float, target_net: float) -> float:
    uv = units * valuation
    f = units * opt.get("fixed_fee_per_unit", 0.0)
    p, h = opt.get("success_fee_pct", 0.0), opt.get("hurdle_rate", 0.0)
    r_below = (target_net + f) / uv
    if p == 0 or r_below <= h:
        return r_below
    return (target_net + f - p * uv * h) / (uv * (1 - p))


def run(scenario: dict) -> list[dict]:
    units, val, out = scenario["units"], scenario["avg_appraised_value"], scenario["avg_outstanding"]
    opts = scenario["options"]
    if len(opts) < 2:
        raise ValueError("need a baseline option plus at least one alternative")
    base = option_result(opts[0], units, val, out)
    rows = []
    for opt in opts:
        res = option_result(opt, units, val, out)
        res["delta_net_vs_baseline"] = res["net_recovery"] - base["net_recovery"]
        res["break_even_recovery_rate"] = break_even_rate(opt, units, val, base["net_recovery"])
        rows.append(res)
    return rows


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    scenario = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    cur = scenario.get("currency", "")
    print(f"{'方案':<20}{'回收率':>8}{'服务费':>14}{'费率':>8}{'净回收':>16}{'较现行':>14}{'盈亏平衡回收率':>16}")
    for r in run(scenario):
        print(f"{r['name']:<20}{r['recovery_rate']:>8.1%}{r['vendor_fee']:>14,.0f}{r['fee_pct_of_proceeds']:>8.1%}"
              f"{r['net_recovery']:>16,.0f}{r['delta_net_vs_baseline']:>+14,.0f}{r['break_even_recovery_rate']:>16.1%}")
    print(f"\n金额单位：{cur}；预期回收率为假设值，试点后用实际数据替换。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
