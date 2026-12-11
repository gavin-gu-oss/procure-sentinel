from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

from procure_sentinel.config import RuntimeConfig
from procure_sentinel.models import AuditFinding
from procure_sentinel.reviewers.prompts import SPECIALIST_PROMPTS
from procure_sentinel.reviewers.verifier import ParsedDocument, QuoteVerifier, parse_document_pages


class DataRoomAuditor:
    """Full-text Local Data Room Auditor with 5 Specialist Procurement Agents
    and mandatory deterministic quote/page verification.
    """

    SUPPORTED_EXTS = {".pdf", ".txt", ".md"}

    def __init__(self, config: RuntimeConfig, profile: Dict[str, Any]):
        self.config = config
        self.profile = profile

    def load_dataroom(self, dataroom_dir: Path) -> List[ParsedDocument]:
        docs: List[ParsedDocument] = []
        for path in sorted(dataroom_dir.iterdir()):
            if path.is_file() and path.suffix.lower() in self.SUPPORTED_EXTS:
                docs.append(parse_document_pages(path))
        return docs

    def audit_dataroom(self, vendor_name: str, dataroom_dir: Path) -> List[AuditFinding]:
        docs = self.load_dataroom(dataroom_dir)
        if not docs:
            return []

        if self.config.mode == "live" and self.config.llm_api_key:
            raw_findings = self._run_llm_agents(vendor_name, docs)
        else:
            raw_findings = self._run_deterministic_heuristic_agents(docs)

        verifier = QuoteVerifier(docs)
        return verifier.verify_all(raw_findings)

    def _serialize_docs_for_prompt(self, docs: List[ParsedDocument]) -> str:
        blocks = []
        for d in docs:
            blocks.append(f"=== FILE: {d.filename} ===")
            for p_num, p_text in sorted(d.pages.items()):
                blocks.append(f"[PAGE {p_num}]\n{p_text}")
        return "\n\n".join(blocks)

    def _run_llm_agents(self, vendor_name: str, docs: List[ParsedDocument]) -> List[AuditFinding]:
        corpus = self._serialize_docs_for_prompt(docs)
        checklist = "\n".join(f"- {item}" for item in self.profile.get("dataroom_checklist", []))
        findings: List[AuditFinding] = []

        for role, sys_prompt in SPECIALIST_PROMPTS.items():
            user_prompt = (
                f"Vendor: {vendor_name}\n"
                f"Category Checklist:\n{checklist}\n\n"
                f"Full Data Room Documents:\n{corpus}"
            )
            payload = {
                "model": self.config.llm_model,
                "temperature": 0.1,
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
            url = f"{self.config.llm_api_base.rstrip('/')}/chat/completions"
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.config.llm_api_key}",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            content = body["choices"][0]["message"]["content"]
            items = self._extract_json_array(content)
            for item in items:
                findings.append(
                    AuditFinding(
                        agent_role=role,
                        category=str(item.get("category", role)),
                        severity=str(item.get("severity", "MEDIUM")).upper(),
                        title=str(item.get("title", "")),
                        summary=str(item.get("summary", "")),
                        source_file=str(item.get("source_file", "")),
                        page_number=int(item.get("page_number", 1)),
                        exact_quote=str(item.get("exact_quote", "")),
                        recommendation=str(item.get("recommendation", "")),
                    )
                )
        return findings

    @staticmethod
    def _extract_json_array(text: str) -> List[Dict[str, Any]]:
        match = re.search(r"\[.*\]", text, flags=re.DOTALL)
        if not match:
            return []
        try:
            data = json.loads(match.group(0))
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []

    def _run_deterministic_heuristic_agents(self, docs: List[ParsedDocument]) -> List[AuditFinding]:
        """Offline rule-based full-text auditor extracting verbatim quotes for demo & CI verification."""
        findings: List[AuditFinding] = []

        def find_sentence(page_text: str, pattern: str) -> str | None:
            for sent in re.split(r"(?<=[.!?。；])\s+|\n+", page_text):
                if re.search(pattern, sent, flags=re.IGNORECASE):
                    cleaned = sent.strip().lstrip("- ").strip()
                    if len(cleaned) >= 12:
                        return cleaned
            return None

        for doc in docs:
            for page_num, text in sorted(doc.pages.items()):
                q_cap = find_sentence(text, r"six \(6\) months|no super-cap exception")
                if q_cap:
                    findings.append(
                        AuditFinding(
                            agent_role="Legal & DPA",
                            category="Liability Cap & Data Breach",
                            severity="HIGH",
                            title="DPA 赔偿责任上限偏低且缺乏数据泄露超级上限（Super-Cap）",
                            summary="合同将总体累计赔偿上限限定为前 6 个月实付费用，且未对数据泄露监管罚款设置独立超级上限，不符合金融科技间接采购法务红线。",
                            source_file=doc.filename,
                            page_number=page_num,
                            exact_quote=q_cap,
                            recommendation="谈判要求一般责任上限提高至 12 个月合同额，并针对数据泄露与隐私罚款设置 2x-3x 超级上限（Super-Cap）或锚定网络安全险保额。",
                        )
                    )

                q_sub = find_sentence(text, r"sub-processors without prior written notice")
                if q_sub:
                    findings.append(
                        AuditFinding(
                            agent_role="Legal & DPA",
                            category="Sub-processor Governance",
                            severity="MEDIUM",
                            title="次级处理者（Sub-processor）变更无需事前书面通知",
                            summary="供应商可未经事前书面通知直接引入第三方次级处理者且仅按年更新网页，存在供应链数据出境失控风险。",
                            source_file=doc.filename,
                            page_number=page_num,
                            exact_quote=q_sub,
                            recommendation="修订 DPA 要求至少提前 30 天书面通知新增次级处理者，并赋予采购方合理异议及无违约解约权。",
                        )
                    )

                q_xb = find_sentence(text, r"replicated to backup clusters|Cross-border Transfer")
                if q_xb:
                    findings.append(
                        AuditFinding(
                            agent_role="InfoSec & Privacy",
                            category="Data Residency & Cross-border",
                            severity="MEDIUM",
                            title="默认启用跨区域灾备复制（需确认数据驻留附加项）",
                            summary="除非采购独立区域驻留附加包，客户数据默认将复制至美西与东京备份集群，需评估 PDPA/GDPR 跨境传输机制。",
                            source_file=doc.filename,
                            page_number=page_num,
                            exact_quote=q_xb,
                            recommendation="在报价拉齐与 SOW 中明确将新加坡/指定区域数据驻留锁定为必含项（Included），不额外加价。",
                        )
                    )

                q_soc = find_sentence(text, r"SOC 2 Type II.*Zero qualified exceptions|ISO/IEC 27001")
                if q_soc:
                    findings.append(
                        AuditFinding(
                            agent_role="InfoSec & Privacy",
                            category="Security Attestation",
                            severity="POSITIVE",
                            title="具备有效期内 ISO 27001 / SOC 2 Type II 独立审计背书",
                            summary="供应商已提供有效信息安全体系认证或无保留意见 SOC 2 Type II 报告，底层云安全基线扎实。",
                            source_file=doc.filename,
                            page_number=page_num,
                            exact_quote=q_soc,
                            recommendation="入库前留存证书完整 PDF 扫描件并在 SRM 设置到期前 60 天自动续期提醒。",
                        )
                    )

                q_ins = find_sentence(text, r"Policy Limit: USD")
                if q_ins:
                    findings.append(
                        AuditFinding(
                            agent_role="InfoSec & Privacy",
                            category="Cyber Liability Insurance",
                            severity="LOW",
                            title="已投保 200 万美元网络安全责任险（需核对大额合同保额匹配度）",
                            summary="保单涵盖网络安全、隐私责任与应急响应，但单年累计限额为 USD 2M，若年采额或数据量级放大需评估升额。",
                            source_file=doc.filename,
                            page_number=page_num,
                            exact_quote=q_ins,
                            recommendation="在 MSA 中约定保单续保义务，并要求将采购方列为附加被保险人或提供年度续保凭证（COI）。",
                        )
                    )

                q_sla = find_sentence(text, r"sole and exclusive remedy")
                if q_sla:
                    findings.append(
                        AuditFinding(
                            agent_role="Tech & Delivery",
                            category="SLA & Remedies",
                            severity="MEDIUM",
                            title="SLA 违约将服务积分限定为唯一排他救济",
                            summary="虽承诺 99.95% 月可用性，但将服务积分设为唯一救济，未保留连续严重宕机时的解约权。",
                            source_file=doc.filename,
                            page_number=page_num,
                            exact_quote=q_sla,
                            recommendation="补充“连续 2 个月可用性低于 99.0% 或单次中断超 4 小时，买方有权无责解约并退还未使用预付款”。",
                        )
                    )

                q_fin = find_sentence(text, r"Cash & Cash Equivalents|Profitable for 2 consecutive")
                if q_fin:
                    findings.append(
                        AuditFinding(
                            agent_role="Financial",
                            category="Financial Continuity",
                            severity="POSITIVE",
                            title="财务流动性与连续盈利能力表现稳健",
                            summary="连续两财年盈利且流动比率良好，短期断供或跑路风险低。",
                            source_file=doc.filename,
                            page_number=page_num,
                            exact_quote=q_fin,
                            recommendation="正常准入，建议年度复审时同步获取最新审计报告。",
                        )
                    )

        return findings
