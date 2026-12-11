from __future__ import annotations

import os
import urllib.request
import json
from typing import Dict, Any

from procure_sentinel.config import RuntimeConfig
from procure_sentinel.connectors.base import BaseConnector
from procure_sentinel.models import RegistryRecord, VendorInput


# Curated mock records for offline zero-cost demonstration & CI tests
_MOCK_CN_DB: Dict[str, Dict[str, Any]] = {
    "上海云擎智算科技有限公司": {
        "registration_id": "91310115MA1K4001XX",
        "legal_status": "存续",
        "founded_year": 2020,
        "operating_years": 6.4,
        "registered_capital": "5000万元人民币",
        "insured_headcount": 128,
        "legal_representative": "陈明宇",
        "ubo_names": ["陈明宇", "张维康"],
        "directors": ["陈明宇", "张维康", "赵晴"],
        "registered_address": "上海市浦东新区张江高科技园区科苑路88号3楼",
        "industry_code": "软件和信息技术服务业",
        "is_dishonest": False,
        "business_abnormalities": 0,
        "litigation_count": 1,
        "enforcement_count": 0,
    },
    "上海星澜数科有限公司": {
        "registration_id": "91310115MA1K4002YY",
        "legal_status": "存续",
        "founded_year": 2022,
        "operating_years": 4.1,
        "registered_capital": "1000万元人民币",
        "insured_headcount": 32,
        "legal_representative": "林志远",
        "ubo_names": ["张维康", "林志远"],  # Deliberate overlap with 云擎智算 & internal watchlist
        "directors": ["林志远", "张维康"],
        "registered_address": "上海市浦东新区张江高科技园区科苑路88号3楼",
        "industry_code": "软件和信息技术服务业",
        "is_dishonest": False,
        "business_abnormalities": 0,
        "litigation_count": 2,
        "enforcement_count": 0,
    },
    "杭州极速微链咨询工作室": {
        "registration_id": "91330106MA2H9999ZZ",
        "legal_status": "存续",
        "founded_year": 2025,
        "operating_years": 0.8,
        "registered_capital": "50万元人民币",
        "insured_headcount": 2,  # Deliberate shell-company red-line trigger
        "legal_representative": "周凯",
        "ubo_names": ["周凯"],
        "directors": ["周凯"],
        "registered_address": "杭州市西湖区文三路100号",
        "industry_code": "商务服务业",
        "is_dishonest": False,
        "business_abnormalities": 1,
        "litigation_count": 0,
        "enforcement_count": 0,
    },
}


class QCCMCPConnector(BaseConnector):
    """Qichacha Official MCP Connector (Streamable HTTP JSON-RPC 2.0).

    Operational Note:
      Qichacha blocks non-Mainland China proxy IPs with error code 100002.
      Always bypass proxies (NO_PROXY=*.qcc.com) when running in live mode.
    """

    def __init__(self, config: RuntimeConfig):
        self.config = config

    def _warn_if_proxy_active(self) -> bool:
        proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy") or os.getenv("ALL_PROXY")
        no_proxy = os.getenv("NO_PROXY") or os.getenv("no_proxy") or ""
        return bool(proxy) and ("qcc.com" not in no_proxy)

    def fetch_entity(self, vendor: VendorInput) -> RegistryRecord:
        if self.config.mode == "mock" or not self.config.qcc_mcp_token:
            return self._mock_fetch(vendor)
        return self._live_fetch(vendor)

    def _mock_fetch(self, vendor: VendorInput) -> RegistryRecord:
        data = _MOCK_CN_DB.get(vendor.vendor_name)
        if data:
            return RegistryRecord(
                vendor_id=vendor.vendor_id,
                vendor_name=vendor.vendor_name,
                jurisdiction="CN",
                data_source=f"QCC_MCP_MOCK({self.config.qcc_field_preset})",
                registration_id=data["registration_id"],
                legal_status=data["legal_status"],
                founded_year=data["founded_year"],
                operating_years=data["operating_years"],
                registered_capital=data["registered_capital"],
                insured_headcount=data["insured_headcount"],
                legal_representative=data["legal_representative"],
                ubo_names=list(data["ubo_names"]),
                directors=list(data["directors"]),
                registered_address=data["registered_address"],
                industry_code=data["industry_code"],
                is_dishonest=data["is_dishonest"],
                business_abnormalities=data["business_abnormalities"],
                litigation_count=data["litigation_count"],
                enforcement_count=data["enforcement_count"],
                raw_fields={"preset": self.config.qcc_field_preset, "proxy_warning": self._warn_if_proxy_active()},
            )

        # Generic fallback for arbitrary CN vendor names in mock mode
        return RegistryRecord(
            vendor_id=vendor.vendor_id,
            vendor_name=vendor.vendor_name,
            jurisdiction="CN",
            data_source=f"QCC_MCP_MOCK({self.config.qcc_field_preset})",
            registration_id=vendor.registration_id or "91000000MA00000000",
            legal_status="存续",
            founded_year=2021,
            operating_years=5.0,
            registered_capital="1000万元人民币",
            insured_headcount=45,
            legal_representative="王华",
            ubo_names=["王华"],
            directors=["王华"],
            registered_address=vendor.submitted_address or "上海市静安区示例路1号",
            industry_code="信息传输、软件和信息技术服务业",
            is_dishonest=False,
            business_abnormalities=0,
            litigation_count=0,
            enforcement_count=0,
        )

    def _live_fetch(self, vendor: VendorInput) -> RegistryRecord:
        if self._warn_if_proxy_active():
            raise RuntimeError(
                "Detected active HTTPS/ALL proxy without 'qcc.com' in NO_PROXY. "
                "Qichacha MCP rejects non-CN IPs (Error 100002). Add '*.qcc.com' to DIRECT/NO_PROXY."
            )

        payload = {
            "jsonrpc": "2.0",
            "id": vendor.vendor_id,
            "method": "tools/call",
            "params": {
                "name": "get_company_profile",
                "arguments": {
                    "keyword": vendor.registration_id or vendor.vendor_name,
                    "preset": self.config.qcc_field_preset,
                },
            },
        }
        req = urllib.request.Request(
            self.config.qcc_mcp_endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config.qcc_mcp_token}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))

        if "error" in body:
            raise RuntimeError(f"QCC MCP error for {vendor.vendor_name}: {body['error']}")

        result = body.get("result", {})
        return RegistryRecord(
            vendor_id=vendor.vendor_id,
            vendor_name=result.get("name", vendor.vendor_name),
            jurisdiction="CN",
            data_source=f"QCC_MCP_LIVE({self.config.qcc_field_preset})",
            registration_id=result.get("credit_code", vendor.registration_id),
            legal_status=result.get("status", "UNKNOWN"),
            founded_year=result.get("founded_year"),
            operating_years=float(result.get("operating_years", 0.0)),
            registered_capital=str(result.get("registered_capital", "")),
            insured_headcount=result.get("insured_headcount"),
            legal_representative=result.get("legal_representative", ""),
            ubo_names=list(result.get("ubo_names", [])),
            directors=list(result.get("directors", [])),
            registered_address=result.get("address", vendor.submitted_address),
            industry_code=result.get("industry", ""),
            is_dishonest=bool(result.get("is_dishonest", False)),
            business_abnormalities=int(result.get("business_abnormalities", 0)),
            litigation_count=int(result.get("litigation_count", 0)),
            enforcement_count=int(result.get("enforcement_count", 0)),
            raw_fields=result,
        )
