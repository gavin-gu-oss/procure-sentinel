# ProcureSentinel — Open-source supplier qualification engine and spend-management method library for cross-border indirect procurement

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

[中文](README.md) | English

**ProcureSentinel** is a modular, open-source supplier qualification engine for **cross-border indirect procurement** in any company, including fintech and regulated firms. It combines five capabilities: bulk company-registry screening, international sanctions checks, bid-rigging and related-party graph matching, zero-hallucination full-text review of shortlisted data rooms, and open-web reputation checks. Since v1.3.0 it also ships a procurement method library (`skills/`) that can be imported into Claude, ChatGPT and Gemini. The Chinese README is the primary document; this English version covers the same content.

---

## The problem and the design

Supplier qualification is usually split three ways:
1. **Domestic registry tools only** (for example Chinese business registries): they cannot see overseas entities in Singapore, the EU or the US, or the OFAC/EU/UN sanctions lists.
2. **Web search only**: it cannot see mainland Chinese shareholding, insured headcount, or links between bidders in the same batch.
3. **Generic RAG over bids and DPAs**: vector chunks often drop key qualifiers such as liability-cap carve-outs, and the model then makes things up.

**ProcureSentinel uses a layered funnel, onshore/offshore routing and local privacy isolation:**

```text
Bidder CSV ──► [1. Jurisdiction routing] ──► CN: registry MCP connectors (resumable)
                                     ├──► SG: ACRA Open Data (free first pass) + EIQ API
                                     └──► Global: OpenSanctions / Yente sanctions and PEP screening
                          │
                          ▼
               [2. Red-line veto engine] ──► drops sanctioned, dishonest, shell and deregistered entities (saves 60%+ of later cost)
                          │
                          ▼
            [3. In-memory collusion and related-party graph] ──► shared controllers/officers/addresses/phones in the same batch + offline match against a local internal watchlist
                          │
                          ▼ (only the 3-5 shortlisted vendors go to deep review)
         [4. Five expert agents read the full data room] ──► legal / finance / infosec / delivery / compliance-ESG, with deterministic quote and page checks
                          │
                          ▼
         [5. Open-web check + approval pack] ──► interactive HTML dashboard + multi-sheet Excel matrix + Markdown approval record with sources
```

---

## Quick start (full offline loop in 30 seconds)

The built-in `mock` demo needs no paid API keys and runs all five steps (CN/SG/global routing, bid-rigging detection, internal conflict-of-interest alerts, DPA/SOC 2 full-text checks, and HTML/Excel/Markdown outputs):

```bash
# 1. Install (Python 3.10+ recommended)
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# 2. Run the end-to-end demo (writes three reports to outputs/demo/)
procure-sentinel demo --output-dir outputs/demo

# 3. Open the dashboard and the Excel matrix
open outputs/demo/dashboard.html          # macOS
open outputs/demo/screening_matrix.xlsx   # macOS
```

---

## Live mode

1. Copy the environment template and fill in real credentials (`.env` is ignored by `.gitignore`):
   ```bash
   cp .env.example .env
   ```
2. Configure the sources you need:
   * **Mainland China (registry MCP)**: set `QCC_MCP_TOKEN`. Tip: the provider blocks overseas proxy IPs (error `100002`); route `*.qcc.com` as `DIRECT` in your proxy rules.
   * **Mainland China (alternative registry MCP)**: set `TYC_MCP_TOKEN`.
   * **Singapore (ACRA)**: the first pass uses the free Data.gov.sg open data API (UEN, status, address, SSIC). For shortlist ownership detail, use ACRA API Marketplace EIQ, or put the supplier's BizFile+ PDF in `dataroom/` for the local reviewer.
   * **Sanctions (OpenSanctions / Yente)**: set `OPENSANCTIONS_API_KEY` or point to your own Yente container.
   * **Five-expert review and web check**: any OpenAI-compatible LLM endpoint (`LLM_API_BASE` / `LLM_API_KEY` / `LLM_MODEL`) and optional `TAVILY_API_KEY`.
3. Screen a real batch:
   ```bash
   procure-sentinel screen \
     --input my_rfp_vendors.csv \
     --profile profiles/it_cloud_ai.yaml \
     --watchlist private_config/internal_watchlist.csv \
     --output-dir outputs/rfp_2026_q4 \
     --mode live
   ```
4. Run as a standard MCP server for Claude Desktop / Cursor / Gemini CLI:
   ```bash
   procure-sentinel mcp-server
   ```

---

## Procurement method library and multi-platform import packs

`skills/` holds a cross-border indirect procurement method library written in Chinese, with section numbers unified across files. v1.3.0 shipped four files, v1.4.0 added the spend-management extension (five files, §0–§29), and v1.5.0 adds three more (eight files, §0–§51):

| File | Covers |
| :--- | :--- |
| `skills/indirect-procurement-core.md` | Company profile (fill in first), benchmarks from public rules and common practice, policy and delegation of authority (DOA), skills map, spend analysis and savings sign-off, management reporting and KPIs |
| `skills/procurement-sourcing-methods.md` | Request-to-pay in 12 steps; when to use tenders, RFQs, auctions, competitive negotiation or direct award, with thresholds; mainland China statutory tender rules; controls; evaluation and contract red lines |
| `skills/procurement-vendor-cost.md` | Pre-qualification for seven supplier types, tiering and outsourcing clauses, cross-border tax and landed TCO, cloud and LLM cost, recovery-linked pricing, negotiation in English |
| `skills/procurement-toolkit.md` | Template fields, weekly reports and emails, tender pack and review checklist, Thailand and Japan local rules, P2P/SRM system selection, 90-day plan for a new head of procurement |
| `skills/procurement-spend-management.md` | Spend management as expense management plus cost management, unit-cost view, what counts as a procurement saving, four official third-party risk frameworks (BCBS d605, SR 23-4, CBIRC Circular [2021] 141, DORA) and a seven-step lifecycle, five-level six-dimension maturity model with 20 self-check questions |
| `skills/procurement-industry-packs.md` (v1.5.0) | Industry-neutral category routing; six industry packs (financial services, internet and SaaS, AI, robotics and advanced manufacturing, new energy, retail and consumer goods) with typical categories, savings levers and main risks; three company-size tiers (start-up, mid-size, large) for approval bands, policy depth and staffing |
| `skills/procurement-regional-packs.md` (v1.5.0) | Seven regional packs (mainland China, Singapore, EU, US, Japan, Thailand, Malaysia): third-party and outsourcing risk, data protection and cross-border transfer, procurement procedure, anti-bribery and competition law, e-invoicing and withholding tax. Every row carries an official source, a date and a verification status, plus where each requirement lands in a contract |
| `skills/procurement-playbooks.md` (v1.5.0) | Expense-control rules (driver-based budgets, rolling forecasts, showback/chargeback, policy rules, automation), should-cost models, SRM, QBR and joint savings, BATNA, concession plans and a negotiation debrief library, rate cards and SOW milestone payments, guided buying, shadow-AI check, three questions before a project, cloud committed-use discounts, dynamic discounting |

* **Fill in the company profile first**: write the twelve items in core §1 (nine items, plus industry, size tier and operating regions since v1.5.0) to `private_config/company-profile.md` (ignored by `.gitignore`) and give it to the assistant. All approval amounts in the handbook are examples; replace them with your own DOA.
* **Pick packs (v1.5.0)**: choose an industry pack with industry §30.5 and a size tier with §37, then decide which regions apply with regional §38.1. Content originally written with a financial services company as the example (vehicle and asset services, collections, recovery-linked pricing) now belongs to the financial services pack; the original text is kept.
* **Import packs for three platforms**: `skills/platforms/` holds Claude skills, a ChatGPT custom GPT and Gemini skills/Gem files, generated by `python3 scripts/build_platforms.py --zip outputs/skill-zips`. Import steps are in each platform's `导入步骤.md`.
* **Ledger templates**: 17 CSV files in `templates/` (demand request, sourcing strategy, exception request, spend cube, savings pipeline, savings sign-off, renewal ledger, related-party cap tracker, vendor longlist, supplier scorecard, watchlist; v1.5.0 adds should-cost, rate card, SOW milestones, QBR scorecard, negotiation debrief, cost allocation). All example rows are fictional.
* **Recovery-linked pricing model**: `python3 scripts/recovery_model.py examples/sample_recovery_scenario.json` compares fixed fee, low fixed fee plus success fee, and pure success fee for repossession and disposal vendors, with net recovery and break-even recovery rates.
* **Should-cost model (v1.5.0)**: `python3 scripts/should_cost.py examples/sample_should_cost.csv` builds the cost bottom-up (materials, labour, overhead, profit) and prints quote deviation and the idiot index; items above the threshold (30% by default, illustrative) are flagged for review.
* **Maturity self-check (v1.5.0)**: `python3 scripts/maturity_check.py examples/sample_maturity_answers.json` scores the five-level, six-dimension model and the 20 questions in spend §21.1, and prints the overall level, next year's target, the dimension to fix first and the questions to tackle first.
* **Company-information scan**: `tests/test_no_company_info.py` always checks that only example email addresses appear and that private folders are not committed. With your own term list in `private_config/sensitive_terms.txt` (ignored by `.gitignore`), it also scans all repository text and paths and fails on any hit. The list itself never enters the repository.

---

## Compliance and licensing (important)

1. **Company data stays local**: the engine is fully separated from company configuration. Keep real internal watchlists, confidential bids and custom thresholds in `private_config/`, `datarooms/` or `outputs/`, which `.gitignore` blocks by default. Never commit them to a public repository.
2. **Third-party data licences**:
   * The code is under the **MIT License**.
   * The aggregated **OpenSanctions** dataset is licensed `CC BY-NC 4.0` (non-commercial) by default. For commercial production use, buy an OpenSanctions commercial licence or connect directly to the free official lists (OFAC SDN / EU / UN XML).
   * Registry MCP connectors need a lawfully licensed company token and must follow each platform's data terms.
3. **Not legal or tax advice**: the regional packs record official sources and dates, but laws change. Confirm with local legal and tax advisers for each entity before relying on them.

---

## Repository layout

* `docs/PRD.md` — product requirements and the qualification funnel design
* `docs/ARCHITECTURE.md` — architecture, onshore/offshore routing and deterministic page checks
* `profiles/` — anonymised YAML category rules (IT cloud and AI, vehicle hardware and IoT, marketing and events, outsourced customer service and collections, vehicle and asset services, corporate operations; 6 in total)
* `docs/GLOBAL_GOVERNANCE_PLAYBOOK.md` — company-neutral savings sign-off, cross-border tax TCO, listed-company controls and joint review
* `procure_sentinel/core/` — jurisdiction router, in-memory collusion and related-party graph, red-line and 10-point scoring engines
* `procure_sentinel/connectors/` — registry MCP, Singapore ACRA and OpenSanctions adapters, JSONL resume manager
* `procure_sentinel/reviewers/` — five procurement expert prompts, deterministic quote/page verifier, local data-room reviewer, bilingual OSINT search
* `procure_sentinel/reports/` — interactive HTML risk dashboard, styled multi-sheet Excel export, Markdown approval record compiler
* `procure_sentinel/mcp_server/` — standard stdio JSON-RPC 2.0 MCP server
* `skill/SKILL.md` — agent skill manifest
* `skills/` — eight procurement handbooks (since v1.5.0) and the import packs in `skills/platforms/`
* `templates/` — 17 CSV ledger templates (fictional example rows)
* `scripts/build_platforms.py`, `scripts/recovery_model.py`, `scripts/should_cost.py`, `scripts/maturity_check.py` — import pack builder, recovery-linked pricing model, should-cost model, maturity self-check
* `scripts/push_to_github.sh` — one-step push script with a privacy self-check and tests
* `CONTRIBUTING.md` — how to contribute (Chinese, with an English summary)
* `CHANGELOG.md` — version history
