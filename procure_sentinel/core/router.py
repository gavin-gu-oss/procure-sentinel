from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Dict, List

from procure_sentinel.config import RuntimeConfig
from procure_sentinel.connectors import (
    CheckpointStore,
    OpenSanctionsConnector,
    QCCMCPConnector,
    SGACRAConnector,
    TYCMCPConnector,
)
from procure_sentinel.core.graph_check import CollusionGraphEngine
from procure_sentinel.core.scoring_engine import ScoringEngine
from procure_sentinel.models import RegistryRecord, VendorEvaluation, VendorInput


_CN_USCC_RE = re.compile(r"^[0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10}$")
_SG_UEN_RE = re.compile(r"^(\d{8}[A-Z]|\d{9}[A-Z]|[TSR]\d{2}[A-Z]{2}\d{4}[A-Z])$")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


class JurisdictionRouter:
    """Classifies each vendor into CN / SG / GLOBAL based on registration ID patterns,
    explicit country hints, and legal suffixes.
    """

    @staticmethod
    def detect(vendor: VendorInput) -> str:
        hint = (vendor.country_hint or "").strip().upper()
        reg = (vendor.registration_id or "").strip().upper()
        name_upper = vendor.vendor_name.upper()

        if hint in {"CN", "CHINA", "PRC"} or _CN_USCC_RE.match(reg):
            return "CN"
        if hint in {"SG", "SGP", "SINGAPORE"} or _SG_UEN_RE.match(reg) or "PTE. LTD" in name_upper or "PTE LTD" in name_upper:
            return "SG"
        if _CJK_RE.search(vendor.vendor_name) and hint not in {"SG", "HK", "TW"}:
            return "CN"
        return "GLOBAL"


def load_vendors_csv(csv_path: str | Path) -> List[VendorInput]:
    vendors: List[VendorInput] = []
    with Path(csv_path).open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            vendors.append(
                VendorInput(
                    vendor_id=(row.get("vendor_id") or f"V{idx:03d}").strip(),
                    vendor_name=(row.get("vendor_name") or "").strip(),
                    registration_id=(row.get("registration_id") or "").strip(),
                    country_hint=(row.get("country_hint") or "").strip(),
                    category=(row.get("category") or "it_cloud_ai").strip(),
                    submitted_contact_phone=(row.get("submitted_contact_phone") or "").strip(),
                    submitted_contact_email=(row.get("submitted_contact_email") or "").strip(),
                    submitted_address=(row.get("submitted_address") or "").strip(),
                    dataroom_dir=(row.get("dataroom_dir") or "").strip(),
                )
            )
    return vendors


class QualificationPipeline:
    """End-to-end 5-Stage Cross-Border Procurement Qualification Funnel."""

    def __init__(
        self,
        config: RuntimeConfig,
        profile: Dict[str, Any],
        watchlist_csv: str | Path | None = None,
        checkpoint_path: str | Path | None = None,
        cn_backend: str = "qcc",
    ):
        self.config = config
        self.profile = profile
        self.checkpoint = CheckpointStore(checkpoint_path)
        self.cn_connector = TYCMCPConnector(config) if cn_backend == "tyc" else QCCMCPConnector(config)
        self.sg_connector = SGACRAConnector(config)
        self.sanctions_connector = OpenSanctionsConnector(config)
        self.graph_engine = CollusionGraphEngine(watchlist_csv or config.internal_watchlist_csv or None)
        self.scoring_engine = ScoringEngine(profile)

    def run(self, vendors: List[VendorInput], run_shortlist_audit: bool = True) -> List[VendorEvaluation]:
        # Stage 1 & 2: Dual-region registry fetch + Global Sanctions screening (with breakpoint resume)
        records: Dict[str, RegistryRecord] = {}
        for v in vendors:
            cached = self.checkpoint.get(v.vendor_id)
            if cached:
                records[v.vendor_id] = cached
                continue

            jur = JurisdictionRouter.detect(v)
            if jur == "CN":
                rec = self.cn_connector.fetch_entity(v)
            elif jur == "SG":
                rec = self.sg_connector.fetch_entity(v)
            else:
                rec = self.sanctions_connector.fetch_global_entity_fallback(v)

            # Universal Sanctions & PEP check across ALL jurisdictions
            persons = list(dict.fromkeys([p for p in [rec.legal_representative] + rec.ubo_names + rec.directors if p]))
            rec.sanctions_hits = self.sanctions_connector.screen_entity(v.vendor_name, rec.registration_id, persons)

            self.checkpoint.put(rec)
            records[v.vendor_id] = rec

        # Stage 3: In-memory Peer Bid-Rigging & Local Internal COI Graph Collision
        collusion_map = self.graph_engine.analyze_batch(vendors, records)

        # Stage 4 & 5: Red-Line Gate -> Shortlist 5-Agent Data Room Audit + OSINT -> Final 10-Point Scoring
        from procure_sentinel.reviewers.doc_auditor import DataRoomAuditor
        from procure_sentinel.reviewers.web_osint import OSINTResearcher

        auditor = DataRoomAuditor(self.config, self.profile)
        osint = OSINTResearcher(self.config)

        evaluations: List[VendorEvaluation] = []
        for v in vendors:
            rec = records[v.vendor_id]
            alerts = collusion_map.get(v.vendor_id, [])
            red_lines = self.scoring_engine.evaluate_red_lines(rec, alerts)
            vetoed = any(r.action == "VETO" for r in red_lines)
            shortlisted = not vetoed

            findings = []
            osint_items = []
            if run_shortlist_audit and shortlisted:
                if v.dataroom_dir and Path(v.dataroom_dir).exists():
                    findings = auditor.audit_dataroom(v.vendor_name, Path(v.dataroom_dir))
                osint_items = osint.research_vendor(v.vendor_name, rec.jurisdiction)

            dim_scores, total_score, decision = self.scoring_engine.score_vendor(
                record=rec,
                red_lines=red_lines,
                collusion_alerts=alerts,
                audit_findings=findings,
                osint_items=osint_items,
            )

            evaluations.append(
                VendorEvaluation(
                    vendor_input=v,
                    registry=rec,
                    red_lines=red_lines,
                    collusion_alerts=alerts,
                    dimension_scores=dim_scores,
                    weighted_score=total_score,
                    decision=decision,
                    shortlisted=shortlisted,
                    audit_findings=findings,
                    osint_items=osint_items,
                )
            )

        # Sort by decision priority (PASS > CONDITIONAL > VETOED), then weighted score descending
        order = {"PASS": 0, "CONDITIONAL": 1, "VETOED": 2}
        evaluations.sort(key=lambda e: (order.get(e.decision, 9), -e.weighted_score))
        return evaluations
