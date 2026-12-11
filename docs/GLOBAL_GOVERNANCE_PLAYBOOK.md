# Cross-Border Indirect Procurement Governance & TCO Playbook

This document provides **vendor-neutral, company-agnostic standards** for multinational indirect procurement teams pairing `ProcureSentinel` screening outputs with CFO-grade commercial, tax, and audit governance.

---

## 1. CFO Cost Saving Accounting & FP&A Budget Clawback

To ensure procurement savings translate cleanly to audited P&L statements and incentive accounting, separate all financial outcomes into three strict buckets:

| Bucket | Financial Definition | P&L Impact | Verification Rule |
| :--- | :--- | :--- | :--- |
| **Hard Saving** | Auditable unit-price reduction vs. historical 12M actual paid price, approved budget baseline, or validated market index | Direct OpEx reduction | `(Baseline Unit Price - Negotiated Price) x Verified 12M Volume` converted at fixed Finance budget FX rate |
| **Cost Avoidance** | Blocking supplier price hikes, removing auto-renewal escalations, or capping CPI uplifts | Prevents budget overrun (no baseline drop) | Reported strictly separate from Hard Saving |
| **Working Capital (DPO)** | Extending payment terms (e.g., Net 15 -> Net 45/60) or cutting upfront prepayments | Improves Operating Cash Flow | Quantified via annualized cash-flow release |

**Baseline and calculation rules:**
- Baseline priority: last 12 months' actual paid unit price for the same scope > approved budget price > documented market benchmark. Record which one was used and attach the evidence.
- Split every change into price effect and volume effect; only the price effect at the same scope counts as Hard Saving. Demand cuts are reported separately as demand management.
- Recurring savings are counted for 12 months from the contract effective date; one-time savings are counted once in the month realised. Do not annualise a one-time saving.
- Scope changes (fewer features, lower SLA, shorter warranty) must be priced back into the baseline before claiming a saving.

**FP&A Budget Clawback Rule:** Require Finance BP sign-off on every Hard Saving certificate and claw back verified savings from department OpEx budgets into a central reserve so savings are not silently re-spent before year-end. Never use inflated first-round supplier quotes as a saving baseline.

---

## 2. Cross-Border Tax, FX & Landed TCO Normalization

Never compare cross-border supplier bids on headline price alone. Normalize all quotes to **Landed After-Tax TCO**:

1. **Withholding Tax (WHT) & Gross-Up Rejection:** Cross-border software licences, royalties, technical services and consulting may trigger WHT in the payer's country. Rates depend on the payment type, the payer country and any Double Taxation Agreement (DTA), so there is no single range to plan with. Example (Malaysia, per LHDN: royalties 10%, special classes of income such as services 10%, non-resident contract payments 10% + 3%; DTAs can reduce these). Reject vendor `Gross-up` clauses that shift the tax onto the buyer unless Tax has priced it into the bid comparison; obtain the vendor's tax residency certificate to claim DTA rates; lock tax-inclusive or statutory withholding terms. Confirm every rate with local Tax before quoting it in a contract or memo.
2. **GST / VAT Entity Matching:** Ensure the contracting legal entity matches the beneficiary entity and is registered for the tax, so local input tax (e.g., SG GST 9%, AU GST 10%, CN VAT 6%/9%/13% by item) remains recoverable. Where input tax is not recoverable (unregistered entity, exempt financial-services supplies, or a mismatched invoice header), the full tax becomes cost and must be added to landed TCO. Financial-services businesses often recover only part of their input tax, so ask Tax for each entity's recovery ratio.
3. **Multi-Currency Settlement & FX Bands:** Settle major multi-year frameworks in major reserve currencies (USD/SGD/EUR) or natural-hedge revenue currencies, adding bilateral `+/-5%` FX adjustment triggers instead of unilateral vendor markups.
4. **Master MSA + Local PO/SOW Structure:** Negotiate global volume discounts under a Group Master MSA while executing local call-off POs/SOWs through local legal entities to maintain foreign-exchange and transfer-pricing compliance.

---

## 3. Listed-Company Audit Trail & Internal Controls

- **5-Document Audit Trail:** Maintain end-to-end traceability for every non-trivial spend: `Approved PR -> >=3 Comparable Quotes (or Executive-Approved Sole-Source Justification) -> Executed PO/Contract -> Formal Acceptance Proof -> Tax Invoice`.
- **No PO, No Pay Gate:** Enforce AP invoice blocking for spend lacking a prior approved PO, with escalating review for repeat maverick spend.
- **DOA Tiers & 90-Day Anti-Splitting:** Aggregate cumulative spend per vendor across a rolling 90-day window to detect and block split POs attempting to bypass Delegation of Authority (DOA) thresholds.
- **Arm's-Length Related-Party Governance:** Mandate at least 2-3 independent third-party comparable quotes and real-time annual cap tracking for any affiliate or related-party vendor.

---

## 4. Group Contract Renewal Ledger & 5-Department Joint Review

### Centralized Renewal Ledger Minimum Fields
`Contract ID` | `Legal Entity` | `Category` | `Parent Vendor` | `Related Party (Y/N)` | `Expiry Date` | `Auto-Renewal (Y/N)` | `Opt-Out Notice Deadline (90/60/30d Alerts)` | `Annualized Value` | `Price Escalation Cap` | `Min-Commitment True-Up Date` | `DPO Terms` | `DPA Signed (Y/N)` | `Owner`

### Cross-Functional Joint Demand Review Matrix

| Function | Core Review Scope | Required Clearance |
| :--- | :--- | :--- |
| **Finance** | Budget availability, OpEx/CapEx classification, WHT/GST impact, DPO, Hard Saving baseline | Budget & tax clearance |
| **Legal** | Liability cap (>=12M general + 2x-3x data/IP Super-Cap), termination/exit rights, governing law | Redline & DPA approval |
| **IT / InfoSec** | Architecture fit, ISO 27001/SOC 2, data residency, <=72h breach SLA, exit data migration | Security sign-off |
| **Risk / Compliance** | KYB/UBO/sanctions, related-party arm's-length proof, local industry licensing | Compliance & COI sign-off |
| **Local Operations** | Validated demand volume, local SLA acceptance criteria, rollout ownership | Demand & acceptance sign-off |
