---
name: procure-sentinel
description: Cross-border indirect procurement vendor qualification workflow (CN QCC/TYC MCP + SG ACRA + Global Sanctions + Bid-Rigging Graph + 5-Agent Zero-Hallucination Document Auditor) paired with standardized global TCO, tax, and audit governance.
---

# ProcureSentinel Agent Skill (v1.1.0)

Use this skill when conducting supplier qualification, RFP shortlist screening, bid-rigging / conflict-of-interest checks, or data room compliance audits across cross-border indirect procurement categories.

## Available Category Profiles

Select the matching profile under `profiles/`:
- `profiles/it_cloud_ai.yaml` — Public Cloud, GPU/AI compute, LLM APIs, SaaS, credit/risk data.
- `profiles/hardware_iot.yaml` — In-vehicle terminals, IoT hardware, enterprise IT hardware & maintenance.
- `profiles/marketing_events.yaml` — Media buying, digital acquisition, international exhibitions, agencies.
- `profiles/bpo_collections_services.yaml` — Multilingual outsourced customer service, licensed collections & regulated BPO.
- `profiles/corporate_operations.yaml` — Multi-entity office leasing/fit-out, corporate travel (TMC), legal/tax consulting.

## Workflow

1. **Batch Screening & Dual-Region Routing**: Run `procure-sentinel screen --input <vendors.csv> --profile profiles/<category>.yaml --watchlist <local_watchlist.csv>`.
2. **Shortlist Data Room Audit**: For vendors passing red-line gates, place their submitted PDFs/TXT documents under `datarooms/<VendorID>/` and run `procure-sentinel audit --dataroom datarooms/<VendorID> --vendor "<Vendor Name>" --profile profiles/<category>.yaml`.
3. **Compile Approval Package & Governance Handoff**: Review generated interactive HTML dashboard (`dashboard.html`), multi-tab Excel matrix (`screening_matrix.xlsx`), and citation-backed Markdown dossier (`approval_dossier.md`), then apply `docs/GLOBAL_GOVERNANCE_PLAYBOOK.md` for CFO Hard Saving sign-off, WHT/GST landed TCO checks, and 5-department joint review.

## Guardrails

- Never upload internal conflict-of-interest watchlists, company-specific rates, or confidential vendor bids to public repositories.
- Always inspect deterministic quote verification status (`VERIFIED` vs `UNVERIFIED`) before citing any document risk in formal procurement approval memos.
