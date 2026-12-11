---
name: procure-sentinel
description: Cross-border indirect procurement vendor qualification workflow (CN QCC/TYC MCP + SG ACRA + Global Sanctions + Bid-Rigging Graph + 5-Agent Zero-Hallucination Document Auditor).
---

# ProcureSentinel Agent Skill

Use this skill when conducting supplier qualification, RFP shortlist screening, bid-rigging / conflict-of-interest checks, or data room compliance audits for indirect procurement categories (IT/Cloud/AI, Hardware/IoT, Marketing/Events).

## Workflow

1. **Batch Screening & Dual-Region Routing**: Run `procure-sentinel screen --input <vendors.csv> --profile profiles/it_cloud_ai.yaml --watchlist <local_watchlist.csv>`.
2. **Shortlist Data Room Audit**: For vendors passing red-line gates, place their submitted PDFs/TXT documents under `datarooms/<VendorID>/` and run `procure-sentinel audit --dataroom datarooms/<VendorID> --vendor "<Vendor Name>" --profile profiles/it_cloud_ai.yaml`.
3. **Compile Approval Package**: Review generated interactive HTML dashboard (`dashboard.html`), multi-tab Excel matrix (`screening_matrix.xlsx`), and citation-backed Markdown dossier (`approval_dossier.md`).

## Guardrails

- Never upload internal conflict-of-interest watchlists or confidential vendor bids to public repositories.
- Always inspect deterministic quote verification status (`VERIFIED` vs `UNVERIFIED`) before citing any document risk in formal procurement approval memos.
