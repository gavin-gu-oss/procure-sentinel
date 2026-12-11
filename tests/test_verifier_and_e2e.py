from pathlib import Path

from procure_sentinel.config import RuntimeConfig, load_profile
from procure_sentinel.core.router import QualificationPipeline, load_vendors_csv
from procure_sentinel.mcp_server.server import handle_mcp_request
from procure_sentinel.models import AuditFinding
from procure_sentinel.reports import export_excel_matrix, export_html_dashboard, export_markdown_dossier
from procure_sentinel.reviewers.verifier import ParsedDocument, QuoteVerifier

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_quote_verifier_exact_adjacent_and_hallucination():
    doc = ParsedDocument(
        filename="01_MSA.txt",
        pages={
            1: "ApexCloud guarantees a Monthly Uptime Percentage of 99.95% for core GPU endpoints.",
            2: "Aggregate liability shall not exceed fees paid during the six (6) months prior.",
        },
    )
    verifier = QuoteVerifier([doc])

    f_exact = AuditFinding("Legal", "SLA", "LOW", "t", "s", "01_MSA.txt", 1, "Monthly Uptime Percentage of 99.95%", "r")
    f_adj = AuditFinding("Legal", "Cap", "HIGH", "t", "s", "01_MSA.txt", 1, "fees paid during the six (6) months prior", "r")
    f_fake = AuditFinding("Legal", "Fake", "HIGH", "t", "s", "01_MSA.txt", 2, "This completely fabricated clause never existed.", "r")

    verifier.verify_all([f_exact, f_adj, f_fake])
    assert f_exact.verification_status == "VERIFIED" and f_exact.verified_page == 1
    assert f_adj.verification_status == "VERIFIED_ADJACENT_PAGE" and f_adj.verified_page == 2
    assert f_fake.verification_status == "UNVERIFIED" and f_fake.verified_page is None


def test_e2e_demo_pipeline_and_reports(tmp_path: Path):
    config = RuntimeConfig(mode="mock")
    profile = load_profile(REPO_ROOT / "profiles/it_cloud_ai.yaml")
    vendors = load_vendors_csv(REPO_ROOT / "examples/sample_vendors.csv")
    # Resolve relative dataroom_dir against repo root
    for v in vendors:
        if v.dataroom_dir:
            v.dataroom_dir = str(REPO_ROOT / v.dataroom_dir)

    pipe = QualificationPipeline(
        config=config,
        profile=profile,
        watchlist_csv=REPO_ROOT / "examples/sample_internal_watchlist.csv",
        checkpoint_path=tmp_path / "ckpt.jsonl",
    )
    evals = pipe.run(vendors, run_shortlist_audit=True)
    assert len(evals) == 6

    by_id = {e.vendor_input.vendor_id: e for e in evals}
    # V001 (ApexCloud SG) -> PASS with verified data room findings
    assert by_id["V001"].decision in {"PASS", "CONDITIONAL"}
    assert len(by_id["V001"].audit_findings) >= 5
    assert all(f.verification_status.startswith("VERIFIED") for f in by_id["V001"].audit_findings)

    # V002 & V003 -> VETOED due to bid-rigging / internal COI
    assert by_id["V002"].decision == "VETOED"
    assert by_id["V003"].decision == "VETOED"
    # V004 -> VETOED due to shell company headcount < 10
    assert by_id["V004"].decision == "VETOED"
    # V006 -> VETOED due to sanctions hit
    assert by_id["V006"].decision == "VETOED"

    # Generate all 3 deliverables
    html_p = export_html_dashboard(evals, profile, tmp_path / "dashboard.html")
    xlsx_p = export_excel_matrix(evals, profile, tmp_path / "matrix.xlsx")
    md_p = export_markdown_dossier(evals, profile, tmp_path / "dossier.md")

    assert html_p.exists() and html_p.stat().st_size > 2000
    assert xlsx_p.exists() and xlsx_p.stat().st_size > 5000
    assert md_p.exists() and "VERIFIED" in md_p.read_text(encoding="utf-8")


def test_mcp_server_protocol():
    init_resp = handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp["result"]["serverInfo"]["name"] == "procure-sentinel"

    list_resp = handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tool_names = [t["name"] for t in list_resp["result"]["tools"]]
    assert "screen_single_vendor" in tool_names
    assert "audit_vendor_dataroom" in tool_names
