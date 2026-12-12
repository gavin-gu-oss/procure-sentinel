#!/usr/bin/env python3
"""Spend-management maturity self-check (spend §21.1: five levels x six dimensions + 20 questions).

Input JSON:
  {"organisation": "...",
   "dimensions": {"governance": 1-5, "expense": 1-5, "cost": 1-5,
                  "execution": 1-5, "third_party_risk": 1-5, "data_tools": 1-5},
   "answers": {"1": true, "2": false, ... "20": false}}
Either block may be omitted.

Rules (spend §21.1):
- Dimension level = average of the six scores; any dimension 2 or more below the average is fixed first.
- Next year's target: one level up.
- 20 questions, 1 point each: 0-5 L1, 6-10 L2, 11-15 L3, 16-18 L4, 19-20 L5.
- Questions 10 and 16 go first among open questions: they cost the most when they fail.

Usage:
  python3 scripts/maturity_check.py examples/sample_maturity_answers.json
Standard library only; runs locally.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DIMENSIONS = {
    "governance": "治理与授权",
    "expense": "费用管理",
    "cost": "成本管理",
    "execution": "采购执行",
    "third_party_risk": "第三方风险",
    "data_tools": "数据与工具",
}

QUESTIONS = {
    1: "有 CFO 或总经理签发的采购章程，写明覆盖范围",
    2: "有按金额分档的审批授权表，且近一年更新过",
    3: "新需求有书面需求单，写明用途、数量、预算科目",
    4: "执行无订单不付款，例外须单独审批",
    5: "预算科目能对应到采购品类",
    6: "每月能按品类、主体、成本中心看到实际支出",
    7: "降本按五栏分开报，Hard Saving 有财务签字",
    8: "降本基线规则写成文字（实付价优先，不用首轮报价）",
    9: "公司卡和报销有品类白名单与限额",
    10: "不相容岗位分离：提需求、定供应商、验收、付款不是同一人",
    11: "有全量合同台账，到期前 90 天自动提醒",
    12: "超过档位的采购有竞争性寻源记录",
    13: "主要品类有框架合同或费率卡",
    14: "评标使用 TCO 或拆价，不只比报价",
    15: "云、SaaS、大模型按单位成本看",
    16: "处理个人数据或关键服务的供应商先准入、后开工",
    17: "关键供应商有分级清单、年度复核和退出预案",
    18: "外包合同含审计权、分包同意、事件通知时限、数据返还销毁",
    19: "能识别关键供应商背后的分包商和云（第四方）",
    20: "采购数据与 AP 付款、云账单能对上账",
}

# (low, high, level, focus questions) from the spend §21.1 score table
BANDS = [
    (0, 5, "L1", [1, 2, 11]),
    (6, 10, "L2", [4, 7, 8]),
    (11, 15, "L3", [13, 14, 17]),
    (16, 18, "L4", [19, 20]),
    (19, 20, "L5", []),
]
PRIORITY = [10, 16]


def dimension_result(dims: dict) -> dict:
    missing = [k for k in DIMENSIONS if k not in dims]
    if missing:
        raise ValueError(f"missing dimensions: {', '.join(missing)}")
    for k, v in dims.items():
        if k not in DIMENSIONS:
            raise ValueError(f"unknown dimension: {k}")
        if not (isinstance(v, int) and 1 <= v <= 5):
            raise ValueError(f"{k}: level must be an integer 1-5")
    avg = sum(dims[k] for k in DIMENSIONS) / len(DIMENSIONS)
    weak = [k for k in DIMENSIONS if avg - dims[k] >= 2]
    return {"average": avg, "overall": f"L{int(avg)}", "target": f"L{min(5, int(avg) + 1)}", "fix_first": weak}


def question_result(answers: dict) -> dict:
    yes = set()
    for k, v in answers.items():
        q = int(k)
        if q not in QUESTIONS:
            raise ValueError(f"unknown question {k}")
        if v is True:
            yes.add(q)
        elif v is not False:
            raise ValueError(f"question {k}: answer must be true or false")
    score = len(yes)
    for low, high, level, focus in BANDS:
        if low <= score <= high:
            break
    open_q = [q for q in QUESTIONS if q not in yes]
    order = [q for q in PRIORITY if q in open_q] + [q for q in focus if q in open_q and q not in PRIORITY]
    order += [q for q in open_q if q not in order]
    return {"score": score, "level": level, "band_focus": focus, "next": order[:5], "open": open_q}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    data = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    print(f"组织：{data.get('organisation', '未命名')}")
    if "dimensions" in data:
        d = data["dimensions"]
        r = dimension_result(d)
        print("\n六维自评：")
        for k, label in DIMENSIONS.items():
            mark = "  ← 先补" if k in r["fix_first"] else ""
            print(f"  {label:<8} L{d[k]}{mark}")
        print(f"  平均 {r['average']:.1f}，总级 {r['overall']}；明年目标 {r['target']}（只升一级）")
    if "answers" in data:
        r = question_result(data["answers"])
        print(f"\n20 题得分：{r['score']} 分 → {r['level']}")
        print("下一步先做（题 10、16 优先，其次本级重点题）：")
        for q in r["next"]:
            print(f"  题 {q}：{QUESTIONS[q]}")
    print("\n过关标准写成数字（受管支出占比、PO 覆盖率等，core §7.5）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
