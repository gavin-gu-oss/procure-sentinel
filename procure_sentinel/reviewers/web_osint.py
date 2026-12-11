from __future__ import annotations

import json
import urllib.request
from typing import List

from procure_sentinel.config import RuntimeConfig
from procure_sentinel.models import OSINTItem


class OSINTResearcher:
    """On-demand Bilingual Public OSINT Enricher (Shortlist Stage Only)."""

    TAVILY_URL = "https://api.tavily.com/search"

    def __init__(self, config: RuntimeConfig):
        self.config = config

    def research_vendor(self, vendor_name: str, jurisdiction: str) -> List[OSINTItem]:
        if self.config.mode == "mock" or not self.config.tavily_api_key:
            return self._mock_research(vendor_name, jurisdiction)
        return self._live_tavily_search(vendor_name, jurisdiction)

    def _mock_research(self, vendor_name: str, jurisdiction: str) -> List[OSINTItem]:
        if "ApexCloud" in vendor_name:
            return [
                OSINTItem(
                    query=f'"{vendor_name}" outage OR breach OR litigation',
                    title="ApexCloud Expands Singapore GPU Cluster for Regional Fintech Clients",
                    url="https://news.example.sg/apexcloud-gpu-expansion-2026",
                    snippet="Independent industry brief notes stable enterprise adoption in ASEAN financial services with zero reported security breaches in 2025-2026.",
                    sentiment="POSITIVE",
                    published_date="2026-08-12",
                )
            ]
        if "Meridian" in vendor_name:
            return [
                OSINTItem(
                    query=f'"{vendor_name}" outage OR layoff OR compliance',
                    title="Meridian Global AI Announces Enterprise SOC2 Renewal and API Rate Adjustments",
                    url="https://techbrief.example.com/meridian-ai-update-2026",
                    snippet="Strong model reliability reported by enterprise buyers; minor pricing tier restructuring introduced in Q3 2026.",
                    sentiment="NEUTRAL",
                    published_date="2026-09-20",
                )
            ]
        return [
            OSINTItem(
                query=f'"{vendor_name}" 舆情 OR 违约 OR 数据泄露',
                title=f"{vendor_name} 公开舆情快速排查（离线模拟）",
                url="https://osint.example.local/mock-check",
                snippet="未检索到重大公开数据泄露、批量欠薪或重大交付违约负面报道。",
                sentiment="NEUTRAL",
                published_date="2026-12-01",
            )
        ]

    def _live_tavily_search(self, vendor_name: str, jurisdiction: str) -> List[OSINTItem]:
        query = (
            f'"{vendor_name}" (数据泄露 OR 违约 OR 裁员 OR 欠薪 OR 处罚)'
            if jurisdiction == "CN"
            else f'"{vendor_name}" ("data breach" OR outage OR lawsuit OR layoff OR sanction)'
        )
        payload = {
            "api_key": self.config.tavily_api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": 4,
        }
        req = urllib.request.Request(
            self.TAVILY_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        neg_keywords = ("breach", "lawsuit", "fine", "outage", "sanction", "泄露", "违约", "欠薪", "处罚", "被执行")
        items: List[OSINTItem] = []
        for r in data.get("results", []):
            text_blob = f"{r.get('title', '')} {r.get('content', '')}".lower()
            sentiment = "NEGATIVE" if any(k in text_blob for k in neg_keywords) else "NEUTRAL"
            items.append(
                OSINTItem(
                    query=query,
                    title=r.get("title", ""),
                    url=r.get("url", ""),
                    snippet=r.get("content", "")[:260],
                    sentiment=sentiment,
                    published_date=r.get("published_date", ""),
                )
            )
        return items
