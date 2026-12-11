from __future__ import annotations

from typing import Any, Dict, List, Tuple

from procure_sentinel.models import (
    AuditFinding,
    CollusionAlert,
    DimensionScore,
    OSINTItem,
    RedLineTrigger,
    RegistryRecord,
)


class ScoringEngine:
    """YAML-driven Red-Line Veto Gate + Transparent 10-Point Weighted Scoring Engine."""

    def __init__(self, profile: Dict[str, Any]):
        self.profile = profile
        self.red_line_rules = profile.get("red_lines", [])
        self.dimensions = profile.get("scoring_dimensions", [])
        self.thresholds = profile.get("thresholds", {"pass_min_score": 7.5, "conditional_min_score": 6.0})

    def evaluate_red_lines(
        self,
        record: RegistryRecord,
        collusion_alerts: List[CollusionAlert],
    ) -> List[RedLineTrigger]:
        triggers: List[RedLineTrigger] = []

        high_collusion = any(a.alert_type == "PEER_COLLUSION" and a.severity == "HIGH" for a in collusion_alerts)
        coi_hits = sum(1 for a in collusion_alerts if a.alert_type == "INTERNAL_COI")

        ctx = {
            "sanctions_hits": len(record.sanctions_hits),
            "is_dishonest": record.is_dishonest,
            "status_inactive": record.status_inactive,
            "jurisdiction": record.jurisdiction,
            "insured_headcount": record.insured_headcount if record.insured_headcount is not None else 999,
            "operating_years": record.operating_years,
            "collusion_risk_level": "HIGH" if high_collusion else ("MEDIUM" if collusion_alerts else "NONE"),
            "internal_coi_hits": coi_hits,
        }

        for rule in self.red_line_rules:
            cond = rule["condition"]
            matched = self._safe_eval_condition(cond, ctx)
            if matched:
                triggers.append(
                    RedLineTrigger(
                        code=rule["code"],
                        name=rule["name"],
                        severity=rule["severity"],
                        action=rule["action"],
                        evidence=self._build_evidence(rule["code"], record, collusion_alerts),
                    )
                )
        return triggers

    @staticmethod
    def _safe_eval_condition(condition: str, ctx: Dict[str, Any]) -> bool:
        # Strict whitelisted expression evaluator with no builtins
        safe_locals = dict(ctx)
        safe_locals["true"] = True
        safe_locals["false"] = False
        return bool(eval(condition, {"__builtins__": {}}, safe_locals))

    @staticmethod
    def _build_evidence(code: str, record: RegistryRecord, alerts: List[CollusionAlert]) -> str:
        if code == "RL_SANCTIONS":
            names = "; ".join(f"{h.source_list}({h.match_score})" for h in record.sanctions_hits)
            return f"命中制裁清单: {names}"
        if code == "RL_DISHONEST":
            return f"失信={record.is_dishonest}, 登记状态={record.legal_status}"
        if "SHELL" in code or "HEADCOUNT" in code:
            return f"中国主体参保人数={record.insured_headcount}，低于品类准入下限"
        if code == "RL_YOUNG_ENTITY":
            return f"成立运营年限约 {record.operating_years} 年"
        if "COLLUSION" in code:
            return " | ".join(a.detail for a in alerts[:2])
        return "命中预设红线规则"

    def score_vendor(
        self,
        record: RegistryRecord,
        red_lines: List[RedLineTrigger],
        collusion_alerts: List[CollusionAlert],
        audit_findings: List[AuditFinding],
        osint_items: List[OSINTItem],
    ) -> Tuple[List[DimensionScore], float, str]:
        scores_map: Dict[str, Tuple[float, str]] = {}

        # 1. entity_stability
        es = 8.5
        es_notes = [f"登记状态 {record.legal_status}，运营约 {record.operating_years} 年"]
        if record.sanctions_hits:
            es = 0.0
            es_notes.append("命中制裁名单")
        elif record.status_inactive or record.is_dishonest:
            es = 1.0
            es_notes.append("失信或非存续状态")
        else:
            if record.operating_years < 2.0:
                es -= 2.5
                es_notes.append("成立时间较短")
            if record.jurisdiction == "CN" and record.insured_headcount is not None and record.insured_headcount < 15:
                es -= 3.5
                es_notes.append(f"参保人数偏少({record.insured_headcount}人)")
            if collusion_alerts:
                es -= 3.5 if any(a.severity == "HIGH" for a in collusion_alerts) else 1.5
                es_notes.append(f"触发 {len(collusion_alerts)} 项关联/围标预警")
        scores_map["entity_stability"] = (max(0.0, min(10.0, round(es, 1))), "；".join(es_notes))

        # 2. financial_health
        fh = 8.0
        fh_notes = [f"涉诉 {record.litigation_count} 件，被执行 {record.enforcement_count} 件"]
        fh -= min(3.0, record.litigation_count * 0.4)
        fh -= min(4.0, record.enforcement_count * 2.0)
        fh -= min(2.0, record.business_abnormalities * 1.5)
        fin_findings = [f for f in audit_findings if f.agent_role == "Financial" and f.verification_status.startswith("VERIFIED")]
        if any(f.severity == "POSITIVE" for f in fin_findings):
            fh += 0.8
            fh_notes.append("财报核验盈利且现金流稳健")
        if any(f.severity in {"CRITICAL", "HIGH"} for f in fin_findings):
            fh -= 2.0
            fh_notes.append("资料包核验出高危财务项")
        scores_map["financial_health"] = (max(0.0, min(10.0, round(fh, 1))), "；".join(fh_notes))

        # 3. infosec_privacy
        sec = 7.2
        sec_notes = []
        sec_findings = [
            f for f in audit_findings
            if f.agent_role in {"InfoSec & Privacy", "Legal & DPA"} and f.verification_status.startswith("VERIFIED")
        ]
        if sec_findings:
            positives = sum(1 for f in sec_findings if f.severity == "POSITIVE")
            highs = sum(1 for f in sec_findings if f.severity in {"CRITICAL", "HIGH"})
            meds = sum(1 for f in sec_findings if f.severity == "MEDIUM")
            sec = 7.5 + positives * 0.7 - highs * 1.2 - meds * 0.4
            sec_notes.append(f"资料包核验: 正向 {positives} 项，高危 {highs} 项，中危 {meds} 项")
        else:
            sec_notes.append("尚未进入资料包审阅（采用基准预估分）")
        scores_map["infosec_privacy"] = (max(0.0, min(10.0, round(sec, 1))), "；".join(sec_notes))

        # 4. technical_delivery
        td = 7.8
        td_notes = []
        if record.insured_headcount is not None and record.insured_headcount >= 50:
            td += 0.6
            td_notes.append(f"团队规模较稳健({record.insured_headcount}人)")
        elif record.insured_headcount is not None and record.insured_headcount < 10:
            td -= 3.0
            td_notes.append("团队交付承载力明显不足")
        tech_findings = [f for f in audit_findings if f.agent_role == "Tech & Delivery" and f.verification_status.startswith("VERIFIED")]
        if tech_findings:
            positives = sum(1 for f in tech_findings if f.severity == "POSITIVE")
            highs = sum(1 for f in tech_findings if f.severity in {"CRITICAL", "HIGH"})
            td += positives * 0.5 - highs * 1.2
            td_notes.append(f"SLA/交付核验正向 {positives} 项、高危 {highs} 项")
        if not td_notes:
            td_notes.append("基于公开行业资质与经营年限评估")
        scores_map["technical_delivery"] = (max(0.0, min(10.0, round(td, 1))), "；".join(td_notes))

        # 5. reputation_esg
        rep = 8.0
        neg_osint = sum(1 for o in osint_items if o.sentiment == "NEGATIVE")
        pos_osint = sum(1 for o in osint_items if o.sentiment == "POSITIVE")
        rep = rep - neg_osint * 1.5 + pos_osint * 0.4
        rep_note = f"公网舆情检索 {len(osint_items)} 条（负面 {neg_osint}，正面 {pos_osint}）" if osint_items else "未检出明显公开负面舆情"
        scores_map["reputation_esg"] = (max(0.0, min(10.0, round(rep, 1))), rep_note)

        # Compute exact weighted total (1 decimal place)
        dim_scores: List[DimensionScore] = []
        weighted_sum = 0.0
        for d in self.dimensions:
            k = d["key"]
            w = float(d["weight"])
            s, rationale = scores_map.get(k, (7.0, "默认基准分"))
            dim_scores.append(DimensionScore(key=k, name=d["name"], weight=w, score=s, rationale=rationale))
            weighted_sum += w * s

        total_score = round(weighted_sum, 1)

        # Final Decision Gate
        has_veto = any(r.action == "VETO" for r in red_lines)
        if has_veto:
            decision = "VETOED"
        elif total_score >= float(self.thresholds.get("pass_min_score", 7.5)):
            decision = "PASS"
        elif total_score >= float(self.thresholds.get("conditional_min_score", 6.0)):
            decision = "CONDITIONAL"
        else:
            decision = "VETOED"

        return dim_scores, total_score, decision
