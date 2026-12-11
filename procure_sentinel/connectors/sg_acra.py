from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime
from typing import Any, Dict

from procure_sentinel.config import RuntimeConfig
from procure_sentinel.connectors.base import BaseConnector
from procure_sentinel.models import RegistryRecord, VendorInput


_MOCK_SG_DB: Dict[str, Dict[str, Any]] = {
    "201912345K": {
        "entity_name": "ApexCloud Technologies Pte. Ltd.",
        "uen": "201912345K",
        "entity_status_description": "LIVE",
        "registration_incorporation_date": "2019-06-18",
        "primary_ssic_description": "62011 - Development of software and applications (except games and cybersecurity)",
        "registered_address": "10 Marina Boulevard #18-01, Singapore 018983",
        "directors": ["Tan Wei Ming", "Priya Nair"],
        "ubo_names": ["Tan Wei Ming"],
        "headcount_hint": 84,
    }
}


class SGACRAConnector(BaseConnector):
    """Singapore ACRA Two-Tier Connector:
    - Tier 1 (Free Screening): Data.gov.sg ACRA Registered Entities Open Data (UEN, Live status, SSIC, Address).
      Note: Open Data intentionally omits shareholders/directors.
    - Tier 2 (Shortlist Deep Check): Optional ACRA API Marketplace EIQ endpoint or BizFile+ PDF parsed by doc_auditor.
    """

    DATAGOV_SEARCH_URL = "https://data.gov.sg/api/action/datastore_search"

    def __init__(self, config: RuntimeConfig):
        self.config = config

    def fetch_entity(self, vendor: VendorInput) -> RegistryRecord:
        if self.config.mode == "mock":
            return self._mock_fetch(vendor)
        return self._live_fetch_datagov(vendor)

    def _mock_fetch(self, vendor: VendorInput) -> RegistryRecord:
        data = _MOCK_SG_DB.get(vendor.registration_id.upper())
        if data:
            founded = int(data["registration_incorporation_date"][:4])
            op_years = round(max(0.1, (2026.9 - founded)), 1)
            return RegistryRecord(
                vendor_id=vendor.vendor_id,
                vendor_name=data["entity_name"],
                jurisdiction="SG",
                data_source="SG_ACRA_OPENDATA_MOCK",
                registration_id=data["uen"],
                legal_status=data["entity_status_description"],
                founded_year=founded,
                operating_years=op_years,
                registered_capital="SGD 5,000,000 (via BizFile+)",
                insured_headcount=data["headcount_hint"],
                legal_representative=data["directors"][0],
                ubo_names=list(data["ubo_names"]),
                directors=list(data["directors"]),
                registered_address=data["registered_address"],
                industry_code=data["primary_ssic_description"],
                is_dishonest=False,
                raw_fields={"tier": "open_data_plus_mock_bizfile"},
            )

        return RegistryRecord(
            vendor_id=vendor.vendor_id,
            vendor_name=vendor.vendor_name,
            jurisdiction="SG",
            data_source="SG_ACRA_OPENDATA_MOCK",
            registration_id=vendor.registration_id or "202099999Z",
            legal_status="LIVE",
            founded_year=2020,
            operating_years=6.0,
            registered_address=vendor.submitted_address or "Singapore",
            industry_code="62011 - Software Development",
            raw_fields={"note": "Directors/shareholders require ACRA EIQ API or BizFile+ PDF"},
        )

    def _live_fetch_datagov(self, vendor: VendorInput) -> RegistryRecord:
        query = vendor.registration_id.strip() or vendor.vendor_name.strip()
        params = urllib.parse.urlencode({
            "resource_id": self.config.sg_acra_resource_id,
            "q": query,
            "limit": 5,
        })
        url = f"{self.DATAGOV_SEARCH_URL}?{params}"
        headers = {"Accept": "application/json"}
        if self.config.sg_datagov_api_key:
            headers["x-api-key"] = self.config.sg_datagov_api_key

        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))

        records = payload.get("result", {}).get("records", [])
        if not records:
            return RegistryRecord(
                vendor_id=vendor.vendor_id,
                vendor_name=vendor.vendor_name,
                jurisdiction="SG",
                data_source="SG_ACRA_DATAGOV_LIVE",
                registration_id=vendor.registration_id,
                legal_status="NOT_FOUND",
                raw_fields={"query": query},
            )

        rec = records[0]
        inc_date = rec.get("registration_incorporation_date", "")
        founded_year = None
        op_years = 0.0
        if len(inc_date) >= 4 and inc_date[:4].isdigit():
            founded_year = int(inc_date[:4])
            op_years = round(max(0.0, datetime.now().year - founded_year), 1)

        addr_parts = [
            rec.get("block", ""),
            rec.get("street_name", ""),
            rec.get("level_no", ""),
            rec.get("unit_no", ""),
            rec.get("postal_code", ""),
        ]
        addr = " ".join(p for p in addr_parts if p and p.lower() != "na").strip()

        return RegistryRecord(
            vendor_id=vendor.vendor_id,
            vendor_name=rec.get("entity_name", vendor.vendor_name),
            jurisdiction="SG",
            data_source="SG_ACRA_DATAGOV_LIVE",
            registration_id=rec.get("uen", vendor.registration_id),
            legal_status=rec.get("entity_status_description", "UNKNOWN"),
            founded_year=founded_year,
            operating_years=op_years,
            registered_address=addr or vendor.submitted_address,
            industry_code=rec.get("primary_ssic_description", ""),
            raw_fields=rec,
        )
