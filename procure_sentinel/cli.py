from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from procure_sentinel.config import RuntimeConfig, load_profile
from procure_sentinel.core.router import QualificationPipeline, load_vendors_csv
from procure_sentinel.reports import export_excel_matrix, export_html_dashboard, export_markdown_dossier
from procure_sentinel.reviewers.doc_auditor import DataRoomAuditor


def _run_batch(
    input_csv: Path,
    profile_path: Path,
    output_dir: Path,
    mode: str,
    watchlist_csv: Path | None,
    cn_backend: str,
    checkpoint_path: Path | None,
) -> None:
    config = RuntimeConfig.from_env(mode_override=mode)
    profile = load_profile(profile_path)
    vendors = load_vendors_csv(input_csv)

    pipeline = QualificationPipeline(
        config=config,
        profile=profile,
        watchlist_csv=watchlist_csv,
        checkpoint_path=checkpoint_path,
        cn_backend=cn_backend,
    )
    evaluations = pipeline.run(vendors, run_shortlist_audit=True)

    output_dir.mkdir(parents=True, exist_ok=True)
    html_path = export_html_dashboard(evaluations, profile, output_dir / "dashboard.html")
    xlsx_path = export_excel_matrix(evaluations, profile, output_dir / "screening_matrix.xlsx")
    md_path = export_markdown_dossier(evaluations, profile, output_dir / "approval_dossier.md")
    json_path = output_dir / "results.json"
    json_path.write_text(
        json.dumps([e.to_dict() for e in evaluations], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"\n[ProcureSentinel] Completed qualification for {len(evaluations)} vendors (mode={mode}).")
    for e in evaluations:
        rl_cnt = len(e.red_lines)
        coi_cnt = len(e.collusion_alerts)
        ver_cnt = sum(1 for f in e.audit_findings if f.verification_status.startswith("VERIFIED"))
        print(
            f"  - {e.vendor_input.vendor_id} | {e.vendor_input.vendor_name} [{e.registry.jurisdiction}] "
            f"=> {e.decision:11s} | Score: {e.weighted_score:4.1f}/10 | RedLines: {rl_cnt} | Collusion/COI: {coi_cnt} | VerifiedDocs: {ver_cnt}"
        )
    print("\nGenerated deliverables:")
    print(f"  1. Interactive HTML Dashboard : {html_path}")
    print(f"  2. Multi-Tab Excel Matrix     : {xlsx_path}")
    print(f"  3. Approval Markdown Dossier  : {md_path}")
    print(f"  4. Structured JSON Archive    : {json_path}")


def main(argv: List[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="procure-sentinel",
        description="ProcureSentinel: Cross-border indirect procurement vendor qualification engine.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="Run zero-cost offline end-to-end demo with sample CN/SG/Global vendors.")
    p_demo.add_argument("--output-dir", default="outputs/demo", help="Directory to export reports.")
    p_demo.add_argument("--profile", default="profiles/it_cloud_ai.yaml", help="YAML category profile.")

    p_screen = sub.add_parser("screen", help="Run batch vendor screening, collusion graph, and shortlist audit.")
    p_screen.add_argument("--input", required=True, help="Input vendor list CSV path.")
    p_screen.add_argument("--profile", default="profiles/it_cloud_ai.yaml", help="YAML category profile path.")
    p_screen.add_argument("--watchlist", default="", help="Optional local internal conflict-of-interest CSV.")
    p_screen.add_argument("--output-dir", default="outputs/run", help="Directory to export HTML/Excel/MD reports.")
    p_screen.add_argument("--mode", choices=["mock", "live"], default="mock", help="Execution mode.")
    p_screen.add_argument("--cn-backend", choices=["qcc", "tyc"], default="qcc", help="China MCP connector.")
    p_screen.add_argument("--checkpoint", default="", help="Optional JSONL checkpoint file for resume.")

    p_audit = sub.add_parser("audit", help="Run standalone 5-agent zero-hallucination audit on a local Data Room.")
    p_audit.add_argument("--vendor", required=True, help="Vendor name.")
    p_audit.add_argument("--dataroom", required=True, help="Local directory containing vendor PDF/TXT/MD docs.")
    p_audit.add_argument("--profile", default="profiles/it_cloud_ai.yaml", help="YAML category profile path.")
    p_audit.add_argument("--mode", choices=["mock", "live"], default="mock", help="Execution mode.")

    sub.add_parser("mcp-server", help="Start stdio JSON-RPC 2.0 MCP server for AI clients.")

    args = parser.parse_args(argv)

    if args.command == "demo":
        repo_root = Path.cwd()
        _run_batch(
            input_csv=repo_root / "examples/sample_vendors.csv",
            profile_path=repo_root / args.profile,
            output_dir=Path(args.output_dir),
            mode="mock",
            watchlist_csv=repo_root / "examples/sample_internal_watchlist.csv",
            cn_backend="qcc",
            checkpoint_path=Path(args.output_dir) / "checkpoint.jsonl",
        )
    elif args.command == "screen":
        _run_batch(
            input_csv=Path(args.input),
            profile_path=Path(args.profile),
            output_dir=Path(args.output_dir),
            mode=args.mode,
            watchlist_csv=Path(args.watchlist) if args.watchlist else None,
            cn_backend=args.cn_backend,
            checkpoint_path=Path(args.checkpoint) if args.checkpoint else None,
        )
    elif args.command == "audit":
        config = RuntimeConfig.from_env(mode_override=args.mode)
        profile = load_profile(args.profile)
        auditor = DataRoomAuditor(config=config, profile=profile)
        findings = auditor.audit_dataroom(args.vendor, Path(args.dataroom))
        print(json.dumps([f.__dict__ for f in findings], ensure_ascii=False, indent=2))
    elif args.command == "mcp-server":
        from procure_sentinel.mcp_server.server import serve_stdio
        serve_stdio()


if __name__ == "__main__":
    main()
