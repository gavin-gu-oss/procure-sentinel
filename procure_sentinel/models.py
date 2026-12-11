from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class VendorInput:
    vendor_id: str
    vendor_name: str
    registration_id: str = ""
    country_hint: str = ""
    category: str = "it_cloud_ai"
    submitted_contact_phone: str = ""
    submitted_contact_email: str = ""
    submitted_address: str = ""
    dataroom_dir: str = ""


@dataclass
class SanctionsHit:
    source_list: str
    matched_name: str
    match_score: float
    entity_type: str = "Company"
    reason: str = ""


@dataclass
class RegistryRecord:
    vendor_id: str
    vendor_name: str
    jurisdiction: str  # CN | SG | GLOBAL
    data_source: str
    registration_id: str = ""
    legal_status: str = "UNKNOWN"  # ACTIVE | INACTIVE | REVOKED | UNKNOWN
    founded_year: Optional[int] = None
    operating_years: float = 0.0
    registered_capital: str = ""
    insured_headcount: Optional[int] = None
    legal_representative: str = ""
    ubo_names: List[str] = field(default_factory=list)
    directors: List[str] = field(default_factory=list)
    registered_address: str = ""
    industry_code: str = ""
    is_dishonest: bool = False
    business_abnormalities: int = 0
    litigation_count: int = 0
    enforcement_count: int = 0
    sanctions_hits: List[SanctionsHit] = field(default_factory=list)
    raw_fields: Dict[str, Any] = field(default_factory=dict)

    @property
    def status_inactive(self) -> bool:
        return self.legal_status.upper() not in {"ACTIVE", "LIVE", "存续", "在业"}


@dataclass
class CollusionAlert:
    alert_type: str  # PEER_COLLUSION | INTERNAL_COI
    severity: str    # HIGH | MEDIUM
    vendor_ids: List[str]
    vendor_names: List[str]
    shared_attribute: str
    shared_value: str
    detail: str


@dataclass
class RedLineTrigger:
    code: str
    name: str
    severity: str
    action: str  # VETO | FLAG_REVIEW
    evidence: str


@dataclass
class DimensionScore:
    key: str
    name: str
    weight: float
    score: float
    rationale: str


@dataclass
class AuditFinding:
    agent_role: str
    category: str
    severity: str  # CRITICAL | HIGH | MEDIUM | LOW | POSITIVE
    title: str
    summary: str
    source_file: str
    page_number: int
    exact_quote: str
    recommendation: str
    verification_status: str = "PENDING"  # VERIFIED | VERIFIED_ADJACENT_PAGE | UNVERIFIED
    verified_page: Optional[int] = None


@dataclass
class OSINTItem:
    query: str
    title: str
    url: str
    snippet: str
    sentiment: str  # NEGATIVE | NEUTRAL | POSITIVE
    published_date: str = ""


@dataclass
class VendorEvaluation:
    vendor_input: VendorInput
    registry: RegistryRecord
    red_lines: List[RedLineTrigger] = field(default_factory=list)
    collusion_alerts: List[CollusionAlert] = field(default_factory=list)
    dimension_scores: List[DimensionScore] = field(default_factory=list)
    weighted_score: float = 0.0
    decision: str = "PENDING"  # PASS | CONDITIONAL | VETOED
    shortlisted: bool = False
    audit_findings: List[AuditFinding] = field(default_factory=list)
    osint_items: List[OSINTItem] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
