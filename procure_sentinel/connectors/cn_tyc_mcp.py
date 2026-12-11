from __future__ import annotations

import json
import urllib.request

from procure_sentinel.config import RuntimeConfig
from procure_sentinel.connectors.base import BaseConnector
from procure_sentinel.connectors.cn_qcc_mcp import QCCMCPConnector
from procure_sentinel.models import RegistryRecord, VendorInput


class TYCMCPConnector(BaseConnector):
    """Tianyancha Official MCP Connector (alternative CN registry backend)."""

    def __init__(self, config: RuntimeConfig):
        self.config = config
        self._fallback = QCCMCPConnector(config)

    def fetch_entity(self, vendor: VendorInput) -> RegistryRecord:
        if self.config.mode == "mock" or not self.config.tyc_mcp_token:
            rec = self._fallback._mock_fetch(vendor)
            rec.data_source = "TYC_MCP_MOCK"
            return rec

        payload = {
            "jsonrpc": "2.0",
            "id": vendor.vendor_id,
            "method": "tools/call",
            "params": {
                "name": "supply_chain_entity_check",
                "arguments": {"keyword": vendor.registration_id or vendor.vendor_name},
            },
        }
        req = urllib.request.Request(
            self.config.tyc_mcp_endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config.tyc_mcp_token}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))

        result = body.get("result", {})
        return RegistryRecord(
            vendor_id=vendor.vendor_id,
            vendor_name=result.get("name", vendor.vendor_name),
            jurisdiction="CN",
            data_source="TYC_MCP_LIVE",
            registration_id=result.get("credit_code", vendor.registration_id),
            legal_status=result.get("status", "UNKNOWN"),
            operating_years=float(result.get("operating_years", 0.0)),
            insured_headcount=result.get("insured_headcount"),
            legal_representative=result.get("legal_representative", ""),
            ubo_names=list(result.get("ubo_names", [])),
            directors=list(result.get("directors", [])),
            registered_address=result.get("address", vendor.submitted_address),
            is_dishonest=bool(result.get("is_dishonest", False)),
            raw_fields=result,
        )
