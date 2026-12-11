from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from procure_sentinel.models import VendorEvaluation


def export_markdown_dossier(
    evaluations: List[VendorEvaluation],
    profile: Dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Compile a printable citation-backed Markdown Approval Dossier."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    lines: List[str] = [
        "# 间接采购供应商资格审查审批档案",
        "",
        f"- **审查品类模板:** {profile.get('name', profile.get('profile_id', ''))} (v{profile.get('version', '1.0')})",
        f"- **生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- **参审总数:** {len(evaluations)} 家 | **通过:** {sum(1 for e in evaluations if e.decision == 'PASS')} 家 | **有条件:** {sum(1 for e in evaluations if e.decision == 'CONDITIONAL')} 家 | **淘汰:** {sum(1 for e in evaluations if e.decision == 'VETOED')} 家",
        "",
        "---",
        "",
        "## 一、全量审查结果总表",
        "",
        "| ID | 供应商名称 | 管辖区 | 加权总分 | 最终结论 | 红线与围标摘要 |",
        "| :--- | :--- | :--- | :---: | :---: | :--- |",
    ]

    for e in evaluations:
        issues = [r.name for r in e.red_lines] + [f"{a.alert_type}:{a.shared_attribute}" for a in e.collusion_alerts]
        issue_str = "; ".join(dict.fromkeys(issues)) if issues else "无红线及关联异常"
        lines.append(
            f"| {e.vendor_input.vendor_id} | {e.vendor_input.vendor_name} | {e.registry.jurisdiction} | "
            f"**{e.weighted_score:.1f}** | **{e.decision}** | {issue_str} |"
        )

    lines.extend(["", "---", "", "## 二、逐家审查留痕与短名单零幻觉复核", ""])

    for e in evaluations:
        lines.append(f"### {e.vendor_input.vendor_id} | {e.vendor_input.vendor_name} ({e.decision} / {e.weighted_score:.1f}分)")
        lines.append(
            f"- **主体信息:** 管辖区 `{e.registry.jurisdiction}` | 注册号 `{e.registry.registration_id or 'N/A'}` | "
            f"状态 `{e.registry.legal_status}` | 运营约 `{e.registry.operating_years}` 年 | 参保/团队 `{e.registry.insured_headcount}` | 数据源 `{e.registry.data_source}`"
        )
        if e.red_lines:
            lines.append("- **触发红线:**")
            for r in e.red_lines:
                lines.append(f"  - `[{r.code}]` **{r.name}** ({r.action}): {r.evidence}")
        if e.collusion_alerts:
            lines.append("- **围标与利益冲突预警:**")
            for a in e.collusion_alerts:
                lines.append(f"  - `[{a.alert_type}/{a.severity}]` {a.detail}")

        lines.append("")
        lines.append("| 评分维度 | 权重 | 得分 | 评估依据 |")
        lines.append("| :--- | :---: | :---: | :--- |")
        for d in e.dimension_scores:
            lines.append(f"| {d.name} | {int(round(d.weight*100))}% | {d.score:.1f} | {d.rationale} |")
        lines.append("")

        if e.audit_findings:
            lines.append(f"#### 短名单资料包审阅（{len(e.audit_findings)} 项，含确定性页码核验）")
            for f in e.audit_findings:
                lines.append(
                    f"- **[{f.agent_role} | {f.severity} | {f.verification_status}] {f.title}** "
                    f"(`{f.source_file}` P.{f.verified_page or f.page_number})"
                )
                lines.append(f"  - 风险说明: {f.summary}")
                lines.append(f'  - 原文溯源: > "{f.exact_quote}"')
                lines.append(f"  - 谈判建议: {f.recommendation}")
            lines.append("")

        if e.osint_items:
            lines.append("#### 公网舆情补全")
            for o in e.osint_items:
                lines.append(f"- `[{o.sentiment}]` [{o.title}]({o.url}) ({o.published_date}) — {o.snippet}")
            lines.append("")

    out.write_text("\n".join(lines), encoding="utf-8")
    return out
