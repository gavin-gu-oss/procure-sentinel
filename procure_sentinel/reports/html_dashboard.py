from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from procure_sentinel.models import VendorEvaluation


def export_html_dashboard(
    evaluations: List[VendorEvaluation],
    profile: Dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Generate a standalone offline interactive HTML Qualification Dashboard
    in a low-saturation slate-blue visual palette with filter controls and expandable
    deterministic quote verification trails.
    """
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    total = len(evaluations)
    passed = sum(1 for e in evaluations if e.decision == "PASS")
    conditional = sum(1 for e in evaluations if e.decision == "CONDITIONAL")
    vetoed = sum(1 for e in evaluations if e.decision == "VETOED")
    collusion_count = sum(len(e.collusion_alerts) for e in evaluations)

    cards_html = []
    for e in evaluations:
        badge_cls = {
            "PASS": "badge-pass",
            "CONDITIONAL": "badge-cond",
            "VETOED": "badge-veto",
        }.get(e.decision, "badge-cond")

        redline_html = ""
        if e.red_lines:
            items = "".join(
                f"<li><strong>[{html.escape(r.code)}] {html.escape(r.name)}</strong> ({html.escape(r.action)}): {html.escape(r.evidence)}</li>"
                for r in e.red_lines
            )
            redline_html = f"<div class='alert-box alert-danger'><div class='box-title'>红线触发明细</div><ul>{items}</ul></div>"

        collusion_html = ""
        if e.collusion_alerts:
            items = "".join(
                f"<li><strong>[{html.escape(a.alert_type)} / {html.escape(a.severity)}]</strong> {html.escape(a.detail)}</li>"
                for a in e.collusion_alerts
            )
            collusion_html = f"<div class='alert-box alert-warn'><div class='box-title'>围标与利益冲突图谱预警</div><ul>{items}</ul></div>"

        dims_rows = "".join(
            f"<tr><td>{html.escape(d.name)}</td><td>{int(round(d.weight*100))}%</td><td><strong>{d.score:.1f}</strong></td><td>{html.escape(d.rationale)}</td></tr>"
            for d in e.dimension_scores
        )

        findings_html = ""
        if e.audit_findings:
            f_rows = []
            for f in e.audit_findings:
                v_badge = "v-ok" if f.verification_status.startswith("VERIFIED") else "v-fail"
                page_txt = f"P.{f.verified_page or f.page_number}"
                f_rows.append(
                    f"""
                    <div class="finding-card sev-{f.severity.lower()}">
                      <div class="finding-head">
                        <span class="pill">{html.escape(f.agent_role)}</span>
                        <span class="pill sev-pill-{f.severity.lower()}">{html.escape(f.severity)}</span>
                        <span class="finding-title">{html.escape(f.title)}</span>
                        <span class="verify-tag {v_badge}">{html.escape(f.verification_status)} | {html.escape(f.source_file)} {page_txt}</span>
                      </div>
                      <p class="finding-summary">{html.escape(f.summary)}</p>
                      <blockquote class="quote-box">原文溯源: "{html.escape(f.exact_quote)}"</blockquote>
                      <div class="finding-rec"><strong>谈判/风控建议:</strong> {html.escape(f.recommendation)}</div>
                    </div>
                    """
                )
            findings_html = f"<div class='section-block'><div class='sub-title'>短名单资料包零幻觉审阅 ({len(e.audit_findings)} 项)</div>{''.join(f_rows)}</div>"

        osint_html = ""
        if e.osint_items:
            o_items = "".join(
                f"<li><strong>[{html.escape(o.sentiment)}]</strong> <a href='{html.escape(o.url)}' target='_blank' rel='noopener'>{html.escape(o.title)}</a> ({html.escape(o.published_date)}) - {html.escape(o.snippet)}</li>"
                for o in e.osint_items
            )
            osint_html = f"<div class='section-block'><div class='sub-title'>公网舆情补全</div><ul class='osint-list'>{o_items}</ul></div>"

        headcount_str = str(e.registry.insured_headcount) if e.registry.insured_headcount is not None else "N/A"
        open_attr = "open" if e.shortlisted else ""
        cards_html.append(
            f"""
            <article class="vendor-card" data-decision="{html.escape(e.decision)}" data-jur="{html.escape(e.registry.jurisdiction)}">
              <div class="card-header">
                <div>
                  <span class="vendor-id">{html.escape(e.vendor_input.vendor_id)}</span>
                  <span class="jur-tag">{html.escape(e.registry.jurisdiction)}</span>
                  <h3 class="vendor-name">{html.escape(e.vendor_input.vendor_name)}</h3>
                  <div class="meta-line">
                    注册号: {html.escape(e.registry.registration_id or 'N/A')} | 状态: {html.escape(e.registry.legal_status)} | 运营: {e.registry.operating_years}年 | 参保/团队: {headcount_str} | 数据源: {html.escape(e.registry.data_source)}
                  </div>
                </div>
                <div class="score-cluster">
                  <div class="score-num">{e.weighted_score:.1f}<span>/10</span></div>
                  <span class="decision-badge {badge_cls}">{html.escape(e.decision)}</span>
                </div>
              </div>
              {redline_html}
              {collusion_html}
              <details {open_attr}>
                <summary>查看 10 分制加权评分明细与深度审阅溯源</summary>
                <table class="dim-table">
                  <thead><tr><th>评估维度</th><th>权重</th><th>得分</th><th>核验依据</th></tr></thead>
                  <tbody>{dims_rows}</tbody>
                </table>
                {findings_html}
                {osint_html}
              </details>
            </article>
            """
        )

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    profile_name = html.escape(profile.get("name", profile.get("profile_id", "")))
    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ProcureSentinel 供应商资格审查看板</title>
  <style>
    :root {{
      --bg: #f4f6f9;
      --surface: #ffffff;
      --surface-soft: #eef2f7;
      --navy: #1e3a5f;
      --slate: #475569;
      --muted: #64748b;
      --border: #dce3ec;
      --accent: #3b6ea5;
      --pass-bg: #e6f0f8;
      --pass-fg: #1d4e78;
      --cond-bg: #fef5e7;
      --cond-fg: #9a5b13;
      --veto-bg: #fdecec;
      --veto-fg: #9b2226;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      background: var(--bg); color: #1e293b; line-height: 1.55;
    }}
    header {{
      background: linear-gradient(135deg, #1b3252 0%, #2b4c76 100%);
      color: #fff; padding: 28px 36px; border-bottom: 1px solid rgba(255,255,255,0.12);
    }}
    header h1 {{ margin: 0 0 6px 0; font-size: 22px; font-weight: 600; letter-spacing: 0.2px; }}
    header .subtitle {{ font-size: 13px; opacity: 0.85; }}
    main {{ max-width: 1180px; margin: 24px auto 48px; padding: 0 20px; }}
    .kpi-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-bottom: 20px;
    }}
    .kpi-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }}
    .kpi-label {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.4px; }}
    .kpi-val {{ font-size: 26px; font-weight: 700; color: var(--navy); margin-top: 4px; }}
    .toolbar {{
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 18px;
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px 16px;
    }}
    .toolbar label {{ font-size: 13px; color: var(--slate); font-weight: 600; }}
    .toolbar select {{
      padding: 6px 10px; border: 1px solid var(--border); border-radius: 6px; background: #fff; color: #1e293b; font-size: 13px;
    }}
    .vendor-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 20px 22px;
      margin-bottom: 16px; box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }}
    .card-header {{ display: flex; justify-content: space-between; gap: 16px; align-items: flex-start; flex-wrap: wrap; }}
    .vendor-id {{ font-size: 12px; font-weight: 700; color: var(--accent); margin-right: 6px; }}
    .jur-tag {{
      font-size: 11px; font-weight: 600; background: var(--surface-soft); color: var(--navy);
      padding: 2px 8px; border-radius: 99px; border: 1px solid var(--border);
    }}
    .vendor-name {{ margin: 6px 0 4px 0; font-size: 18px; color: #0f172a; }}
    .meta-line {{ font-size: 12.5px; color: var(--muted); }}
    .score-cluster {{ text-align: right; min-width: 110px; }}
    .score-num {{ font-size: 26px; font-weight: 700; color: var(--navy); line-height: 1.1; }}
    .score-num span {{ font-size: 13px; font-weight: 500; color: var(--muted); }}
    .decision-badge {{
      display: inline-block; margin-top: 6px; padding: 3px 10px; border-radius: 6px; font-size: 12px; font-weight: 700;
    }}
    .badge-pass {{ background: var(--pass-bg); color: var(--pass-fg); }}
    .badge-cond {{ background: var(--cond-bg); color: var(--cond-fg); }}
    .badge-veto {{ background: var(--veto-bg); color: var(--veto-fg); }}
    .alert-box {{ margin-top: 12px; padding: 10px 14px; border-radius: 8px; font-size: 13px; }}
    .alert-danger {{ background: #fdf2f2; border-left: 4px solid #b91c1c; color: #7f1d1d; }}
    .alert-warn {{ background: #fffbeb; border-left: 4px solid #b45309; color: #78350f; }}
    .box-title {{ font-weight: 700; margin-bottom: 4px; }}
    .alert-box ul {{ margin: 4px 0 0 18px; padding: 0; }}
    details {{ margin-top: 14px; border-top: 1px solid var(--border); padding-top: 12px; }}
    summary {{ cursor: pointer; font-size: 13px; font-weight: 600; color: var(--accent); user-select: none; }}
    .dim-table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 13px; }}
    .dim-table th, .dim-table td {{ border: 1px solid var(--border); padding: 8px 10px; text-align: left; }}
    .dim-table th {{ background: var(--surface-soft); color: var(--navy); font-weight: 600; }}
    .section-block {{ margin-top: 16px; }}
    .sub-title {{ font-size: 14px; font-weight: 700; color: var(--navy); margin-bottom: 8px; }}
    .finding-card {{
      border: 1px solid var(--border); border-radius: 8px; padding: 12px 14px; margin-bottom: 10px; background: #fafbfd;
    }}
    .finding-head {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 6px; }}
    .pill {{ font-size: 11px; padding: 2px 7px; border-radius: 4px; background: var(--surface-soft); color: var(--navy); font-weight: 600; }}
    .sev-pill-critical, .sev-pill-high {{ background: #fdecec; color: #9b2226; }}
    .sev-pill-medium {{ background: #fef5e7; color: #9a5b13; }}
    .sev-pill-positive {{ background: #e6f0f8; color: #1d4e78; }}
    .finding-title {{ font-weight: 700; font-size: 13.5px; color: #0f172a; }}
    .verify-tag {{ margin-left: auto; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 4px; }}
    .v-ok {{ background: #e6f0f8; color: #1d4e78; }}
    .v-fail {{ background: #fdecec; color: #9b2226; }}
    .finding-summary {{ margin: 4px 0 8px; font-size: 13px; color: #334155; }}
    .quote-box {{
      margin: 0 0 8px 0; padding: 8px 12px; background: #fff; border-left: 3px solid var(--accent);
      font-size: 12.5px; color: #475569; font-style: italic;
    }}
    .finding-rec {{ font-size: 12.5px; color: #1e3a5f; }}
    .osint-list {{ margin: 0; padding-left: 18px; font-size: 13px; }}
    .osint-list li {{ margin-bottom: 6px; }}
    .osint-list a {{ color: var(--accent); text-decoration: none; font-weight: 600; }}
  </style>
</head>
<body>
  <header>
    <h1>ProcureSentinel — 跨境间接采购供应商资格审查看板</h1>
    <div class="subtitle">审查模板: {profile_name} | 生成时间: {generated_at}</div>
  </header>
  <main>
    <section class="kpi-grid">
      <div class="kpi-card"><div class="kpi-label">参审供应商总数</div><div class="kpi-val">{total}</div></div>
      <div class="kpi-card"><div class="kpi-label">通过 (PASS)</div><div class="kpi-val">{passed}</div></div>
      <div class="kpi-card"><div class="kpi-label">有条件准入 (CONDITIONAL)</div><div class="kpi-val">{conditional}</div></div>
      <div class="kpi-card"><div class="kpi-label">红线淘汰 (VETOED)</div><div class="kpi-val">{vetoed}</div></div>
      <div class="kpi-card"><div class="kpi-label">围标/利益冲突预警数</div><div class="kpi-val">{collusion_count}</div></div>
    </section>

    <section class="toolbar">
      <label for="f-decision">结论筛选:</label>
      <select id="f-decision" onchange="applyFilters()">
        <option value="ALL">全部状态</option>
        <option value="PASS">PASS (通过)</option>
        <option value="CONDITIONAL">CONDITIONAL (有条件)</option>
        <option value="VETOED">VETOED (淘汰)</option>
      </select>
      <label for="f-jur">管辖区:</label>
      <select id="f-jur" onchange="applyFilters()">
        <option value="ALL">全部区域</option>
        <option value="CN">CN (中国内地)</option>
        <option value="SG">SG (新加坡)</option>
        <option value="GLOBAL">GLOBAL (海外其他)</option>
      </select>
    </section>

    <section id="cards-container">
      {''.join(cards_html)}
    </section>
  </main>
  <script>
    function applyFilters() {{
      const dec = document.getElementById('f-decision').value;
      const jur = document.getElementById('f-jur').value;
      document.querySelectorAll('.vendor-card').forEach(card => {{
        const okDec = (dec === 'ALL' || card.dataset.decision === dec);
        const okJur = (jur === 'ALL' || card.dataset.jur === jur);
        card.style.display = (okDec && okJur) ? 'block' : 'none';
      }});
    }}
  </script>
</body>
</html>
"""
    out.write_text(html_doc, encoding="utf-8")
    return out
