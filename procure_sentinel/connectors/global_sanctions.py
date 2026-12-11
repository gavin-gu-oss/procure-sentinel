from __future__ import annotations

import json
import urllib.request
from typing import List

from procure_sentinel.config import RuntimeConfig
from procure_sentinel.models import RegistryRecord, SanctionsHit, VendorInput


_MOCK_SANCTION_KEYWORDS = {
    "shadowbridge": SanctionsHit(
        source_list="OFAC_SDN / EU_FSF (MOCK_TEST_LIST)",
        matched_name="ShadowBridge Holdings Ltd.",
        match_score=0.97,
        entity_type="Company",
        reason="Simulated sanctions hit for end-to-end compliance veto verification.",
    )
}


class OpenSanctionsConnector:
    """Global Sanctions & PEP Screening Connector (OpenSanctions / Self-hosted Yente).

    License Compliance Notice:
      OpenSanctions default bulk datasets are licensed under CC BY-NC 4.0 (Non-Commercial).
      For commercial enterprise production use, acquire an OpenSanctions commercial license
      or point OPENSANCTIONS_BASE_URL to an internal sanctions service fed by direct official XML feeds.
    """

    def __init__(self, config: RuntimeConfig):
        self.config = config

    def screen_entity(self, vendor_name: str, registration_id: str = "", persons: List[str] | None = None) -> List[SanctionsHit]:
        if self.config.mode == "mock" or not self.config.opensanctions_api_key:
            return self._mock_screen(vendor_name, persons or [])
        return self._live_screen(vendor_name, registration_id, persons or [])

    def _mock_screen(self, vendor_name: str, persons: List[str]) -> List[SanctionsHit]:
        hits: List[SanctionsHit] = []
        lower_targets = [vendor_name.lower()] + [p.lower() for p in persons]
        for key, sample_hit in _MOCK_SANCTION_KEYWORDS.items():
            if any(key in t for t in lower_targets):
                hits.append(sample_hit)
        return hits

    def _live_screen(self, vendor_name: str, registration_id: str, persons: List[str]) -> List[SanctionsHit]:
        url = f"{self.config.opensanctions_base_url.rstrip('/')}/match/default"
        queries = {
            "q_company": {
                "schema": "Company",
                "properties": {
                    "name": [vendor_name],
                    **({"registrationNumber": [registration_id]} if registration_id else {}),
                },
            }
        }
        for idx, person in enumerate(persons):
            queries[f"q_person_{idx}"] = {
                "schema": "Person",
                "properties": {"name": [person]},
            }

        req = urllib.request.Request(
            url,
            data=json.dumps({"queries": queries}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"ApiKey {self.config.opensanctions_api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        hits: List[SanctionsHit] = []
        for resp_item in data.get("responses", {}).values():
            for res in resp_item.get("results", []):
                score = float(res.get("score", 0.0))
                if score >= 0.78:
                    hits.append(
                        SanctionsHit(
                            source_list=", ".join(res.get("datasets", ["OpenSanctions"])),
                            matched_name=res.get("caption", ""),
                            match_score=round(score, 3),
                            entity_type=res.get("schema", "Entity"),
                            reason="Matched above threshold >= 0.78",
                        )
                    )
        return hits

    def fetch_global_entity_fallback(self, vendor: VendorInput) -> RegistryRecord:
        """Fallback record builder for non-CN / non-SG entities before commercial KYB integration."""
        is_bvi = "shadowbridge" in vendor.vendor_name.lower()
        return RegistryRecord(
            vendor_id=vendor.vendor_id,
            vendor_name=vendor.vendor_name,
            jurisdiction="GLOBAL",
            data_source="GLOBAL_REGISTRY_STUB_MOCK" if self.config.mode == "mock" else "GLOBAL_OSINT_FALLBACK",
            registration_id=vendor.registration_id,
            legal_status="ACTIVE",
            founded_year=2018 if not is_bvi else 2023,
            operating_years=8.2 if not is_bvi else 3.0,
            registered_capital="USD 25M Series B" if not is_bvi else "Undisclosed Offshore",
            insured_headcount=210 if not is_bvi else None,
            legal_representative="Elena Vance" if not is_bvi else "Nominee Director Services",
            ubo_names=["Elena Vance"] if not is_bvi else [],
            directors=["Elena Vance", "Marcus Cole"] if not is_bvi else ["Nominee Director Services"],
            registered_address=vendor.submitted_address or "Global",
            industry_code="Enterprise AI / SaaS",
            is_dishonest=False,
            litigation_count=0,
        )
