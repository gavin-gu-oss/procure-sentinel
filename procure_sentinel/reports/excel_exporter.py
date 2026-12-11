from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from procure_sentinel.models import VendorEvaluation


def export_excel_matrix(
    evaluations: List[VendorEvaluation],
    profile: Dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Export a polished multi-tab Excel Qualification Matrix (.xlsx)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()

    header_fill = PatternFill("solid", fgColor="1E3A5F")
    zebra_fill = PatternFill("solid", fgColor="F7F9FC")
    pass_fill = PatternFill("solid", fgColor="E6F0F8")
    cond_fill = PatternFill("solid", fgColor="FEF5E7")
    veto_fill = PatternFill("solid", fgColor="FDECEC")

    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10.5, bold=True, color="1E293B")
    body_font = Font(name="Calibri", size=10, color="1E293B")
    thin_side = Side(style="thin", color="D5DEE8")
    border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    def style_header_row(ws, row_idx: int, col_count: int):
        for c in range(1, col_count + 1):
            cell = ws.cell(row=row_idx, column=c)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border
        ws.row_dimensions[row_idx].height = 24

    def auto_width(ws, max_w: int = 44):
        for col in ws.columns:
            col_letter = get_column_letter(col[0].column)
            best = 12
            for cell in col:
                val = str(cell.value or "")
                best = max(best, min(max_w, len(val) + 4))
            ws.column_dimensions[col_letter].width = best

    # Sheet 1: Executive Summary
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    ws1["A1"] = f"ProcureSentinel 供应商资格审查总览 — {profile.get('name', profile.get('profile_id', ''))}"
    ws1["A1"].font = Font(name="Calibri", size=14, bold=True, color="1E3A5F")
    ws1.merge_cells("A1:G1")

    headers1 = ["Vendor ID", "供应商名称", "管辖区", "加权总分 (10分制)", "最终结论", "红线触发数", "围标/COI预警数"]
    for idx, h in enumerate(headers1, start=1):
        ws1.cell(row=3, column=idx, value=h)
    style_header_row(ws1, 3, len(headers1))

    for r_idx, e in enumerate(evaluations, start=4):
        row_vals = [
            e.vendor_input.vendor_id,
            e.vendor_input.vendor_name,
            e.registry.jurisdiction,
            e.weighted_score,
            e.decision,
            len(e.red_lines),
            len(e.collusion_alerts),
        ]
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws1.cell(row=r_idx, column=c_idx, value=val)
            cell.font = body_font
            cell.border = border
            cell.alignment = Alignment(vertical="center", horizontal="center" if c_idx != 2 else "left")
            if r_idx % 2 == 1:
                cell.fill = zebra_fill
            if c_idx == 4:
                cell.number_format = "0.0"
                cell.font = bold_font
            if c_idx == 5:
                cell.font = bold_font
                cell.fill = pass_fill if val == "PASS" else (cond_fill if val == "CONDITIONAL" else veto_fill)

    last_row = 3 + len(evaluations)
    kpi_row = last_row + 2
    ws1.cell(row=kpi_row, column=1, value="总计参审数").font = bold_font
    ws1.cell(row=kpi_row, column=2, value=f"=COUNTA(A4:A{last_row})").font = bold_font
    ws1.cell(row=kpi_row, column=3, value="平均分").font = bold_font
    avg_cell = ws1.cell(row=kpi_row, column=4, value=f"=AVERAGE(D4:D{last_row})")
    avg_cell.number_format = "0.0"
    avg_cell.font = bold_font
    ws1.cell(row=kpi_row, column=5, value="淘汰数").font = bold_font
    ws1.cell(row=kpi_row, column=6, value=f'=COUNTIF(E4:E{last_row},"VETOED")').font = bold_font

    if evaluations:
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "参审供应商 10 分制加权得分对比"
        chart.y_axis.title = "加权得分"
        chart.y_axis.scaling.min = 0
        chart.y_axis.scaling.max = 10
        data_ref = Reference(ws1, min_col=4, min_row=3, max_row=last_row)
        cats_ref = Reference(ws1, min_col=2, min_row=4, max_row=last_row)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        chart.legend = None
        chart.width = 18
        chart.height = 10
        ws1.add_chart(chart, f"A{kpi_row + 2}")

    ws1.freeze_panes = "A4"
    auto_width(ws1)

    # Sheet 2: Screening Matrix
    ws2 = wb.create_sheet("Screening_Matrix")
    dim_names = [d["name"] for d in profile.get("scoring_dimensions", [])]
    headers2 = [
        "Vendor ID", "供应商名称", "管辖区", "注册号/UEN", "登记状态", "运营年限",
        "参保/团队规模", "实控人/高管", "制裁命中数", "失信标记", "涉诉数",
    ] + dim_names + ["加权总分", "结论", "红线详情"]

    for idx, h in enumerate(headers2, start=1):
        ws2.cell(row=1, column=idx, value=h)
    style_header_row(ws2, 1, len(headers2))

    for r_idx, e in enumerate(evaluations, start=2):
        dim_map = {d.name: d.score for d in e.dimension_scores}
        people = ", ".join(dict.fromkeys([p for p in [e.registry.legal_representative] + e.registry.ubo_names if p]))
        rl_text = "; ".join(f"[{r.code}] {r.evidence}" for r in e.red_lines) or "无"
        row_vals = [
            e.vendor_input.vendor_id,
            e.vendor_input.vendor_name,
            e.registry.jurisdiction,
            e.registry.registration_id,
            e.registry.legal_status,
            e.registry.operating_years,
            e.registry.insured_headcount if e.registry.insured_headcount is not None else "N/A",
            people,
            len(e.registry.sanctions_hits),
            "是" if e.registry.is_dishonest else "否",
            e.registry.litigation_count,
        ] + [dim_map.get(dn, 0.0) for dn in dim_names] + [e.weighted_score, e.decision, rl_text]

        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws2.cell(row=r_idx, column=c_idx, value=val)
            cell.font = body_font
            cell.border = border
            cell.alignment = Alignment(vertical="center", wrap_text=(c_idx == len(row_vals)))
            if r_idx % 2 == 1:
                cell.fill = zebra_fill

    ws2.freeze_panes = "C2"
    ws2.auto_filter.ref = f"A1:{get_column_letter(len(headers2))}{len(evaluations) + 1}"
    auto_width(ws2)

    # Sheet 3: Collusion & Internal COI Alerts
    ws3 = wb.create_sheet("Collusion_and_COI")
    headers3 = ["预警类型", "严重等级", "涉及供应商 ID", "涉及供应商名称", "碰撞属性", "碰撞值", "风险说明"]
    for idx, h in enumerate(headers3, start=1):
        ws3.cell(row=1, column=idx, value=h)
    style_header_row(ws3, 1, len(headers3))

    seen_alerts = set()
    r3 = 2
    for e in evaluations:
        for a in e.collusion_alerts:
            sig = (a.alert_type, tuple(a.vendor_ids), a.shared_attribute, a.shared_value)
            if sig in seen_alerts:
                continue
            seen_alerts.add(sig)
            vals = [
                a.alert_type,
                a.severity,
                ", ".join(a.vendor_ids),
                " / ".join(a.vendor_names),
                a.shared_attribute,
                a.shared_value,
                a.detail,
            ]
            for c_idx, val in enumerate(vals, start=1):
                cell = ws3.cell(row=r3, column=c_idx, value=val)
                cell.font = body_font
                cell.border = border
                cell.alignment = Alignment(vertical="center", wrap_text=True)
                if c_idx == 2 and val == "HIGH":
                    cell.fill = veto_fill
                    cell.font = bold_font
            r3 += 1
    ws3.freeze_panes = "A2"
    auto_width(ws3)

    # Sheet 4: Shortlist Verified Findings
    ws4 = wb.create_sheet("Shortlist_Audit_Findings")
    headers4 = ["供应商名称", "专家角色", "严重等级", "核验状态", "来源文件", "页码", "风险/亮点标题", "原文精确引用", "谈判与风控建议"]
    for idx, h in enumerate(headers4, start=1):
        ws4.cell(row=1, column=idx, value=h)
    style_header_row(ws4, 1, len(headers4))

    r4 = 2
    for e in evaluations:
        for f in e.audit_findings:
            vals = [
                e.vendor_input.vendor_name,
                f.agent_role,
                f.severity,
                f.verification_status,
                f.source_file,
                f.verified_page or f.page_number,
                f.title,
                f.exact_quote,
                f.recommendation,
            ]
            for c_idx, val in enumerate(vals, start=1):
                cell = ws4.cell(row=r4, column=c_idx, value=val)
                cell.font = body_font
                cell.border = border
                cell.alignment = Alignment(vertical="center", wrap_text=True)
                if c_idx == 4:
                    cell.fill = pass_fill if str(val).startswith("VERIFIED") else veto_fill
                    cell.font = bold_font
            r4 += 1
    ws4.freeze_panes = "A2"
    auto_width(ws4, max_w=50)

    wb.save(out)
    return out
