#!/usr/bin/env python3
"""Should-cost calculator for the templates/should-cost.csv layout (playbooks §47, §51).

One CSV row per cost element; rows sharing an item_id form one item.
element cost per unit = driver_qty * rate (or element_cost_per_unit if filled)
subtotal   = sum of element costs
overhead   = subtotal * overhead_pct
profit     = (subtotal + overhead) * profit_pct
should_cost = subtotal + overhead + profit
deviation  = quoted_price_per_unit / should_cost - 1
idiot index = quoted_price_per_unit / material cost (elements whose cost_element starts with "material")
Each step is rounded to 2 decimals, matching the worked example in playbooks §47.3.
Percent columns accept 0.15 or 15.

Usage:
  python3 scripts/should_cost.py examples/sample_should_cost.csv [--threshold 0.30]
Rows whose deviation exceeds the threshold are flagged for review (§47.3: the 30% line is illustrative).
Only the standard library is used; nothing is sent anywhere.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def _num(v: str | None) -> float | None:
    if v is None:
        return None
    v = v.strip().replace(",", "")
    if not v:
        return None
    return float(v)


def _pct(v: str | None) -> float | None:
    x = _num(v)
    if x is None:
        return None
    return x / 100 if x > 1 else x


def load(path: Path) -> dict[str, dict]:
    items: dict[str, dict] = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            iid = (row.get("item_id") or "").strip()
            if not iid:
                continue
            it = items.setdefault(iid, {"item_id": iid, "description": "", "currency": "", "elements": [],
                                        "overhead_pct": None, "profit_pct": None, "quoted": None})
            for key, src in (("description", "description"), ("currency", "rate_currency")):
                if not it[key] and (row.get(src) or "").strip():
                    it[key] = row[src].strip()
            for key, src, fn in (("overhead_pct", "overhead_pct", _pct), ("profit_pct", "profit_pct", _pct),
                                 ("quoted", "quoted_price_per_unit", _num)):
                val = fn(row.get(src))
                if it[key] is None and val is not None:
                    it[key] = val
            name = (row.get("cost_element") or "").strip()
            if not name:
                continue
            cost = _num(row.get("element_cost_per_unit"))
            if cost is None:
                q, r = _num(row.get("driver_qty")), _num(row.get("rate"))
                if q is None or r is None:
                    raise ValueError(f"{iid}/{name}: need driver_qty and rate, or element_cost_per_unit")
                cost = q * r
            it["elements"].append({"name": name, "cost": round(cost, 2)})
    return items


def compute(it: dict, threshold: float = 0.30) -> dict:
    if not it["elements"]:
        raise ValueError(f"{it['item_id']}: no cost elements")
    subtotal = round(sum(e["cost"] for e in it["elements"]), 2)
    overhead = round(subtotal * (it["overhead_pct"] or 0.0), 2)
    profit = round((subtotal + overhead) * (it["profit_pct"] or 0.0), 2)
    should = round(subtotal + overhead + profit, 2)
    material = round(sum(e["cost"] for e in it["elements"] if e["name"].lower().startswith("material")), 2)
    quoted = it["quoted"]
    deviation = None if quoted is None else quoted / should - 1
    idiot = None if (quoted is None or material == 0) else quoted / material
    return {"item_id": it["item_id"], "description": it["description"], "currency": it["currency"],
            "subtotal": subtotal, "overhead": overhead, "profit": profit, "should_cost": should,
            "quoted": quoted, "deviation": deviation, "material": material, "idiot_index": idiot,
            "flag": deviation is not None and deviation > threshold}


def run(path: Path, threshold: float = 0.30) -> list[dict]:
    return [compute(it, threshold) for it in load(path).values()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Should-cost vs quote (playbooks §47)")
    ap.add_argument("csv", type=Path)
    ap.add_argument("--threshold", type=float, default=0.30, help="deviation that triggers review, default 0.30 (illustrative)")
    a = ap.parse_args(argv)
    rows = run(a.csv, a.threshold)
    print(f"{'item':<10}{'应该成本':>10}{'报价':>10}{'偏离':>9}{'白痴指数':>10}  结论")
    for r in rows:
        dev = "-" if r["deviation"] is None else f"{r['deviation']:+.0%}"
        idx = "-" if r["idiot_index"] is None else f"{r['idiot_index']:.1f}"
        q = "-" if r["quoted"] is None else f"{r['quoted']:.2f}"
        verdict = f"超过 {a.threshold:.0%}，要求拆价并升级复核" if r["flag"] else "在阈值内"
        print(f"{r['item_id']:<10}{r['should_cost']:>10.2f}{q:>10}{dev:>9}{idx:>10}  {verdict}")
    print("\n应该成本是谈判依据，不是降本基线（基线按 core §6.2）。阈值为示意，按本公司规则调整。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
