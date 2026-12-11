from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from procure_sentinel.models import AuditFinding


@dataclass
class ParsedDocument:
    filename: str
    pages: Dict[int, str]  # 1-indexed page_number -> raw page text


def _normalize_ws(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip().lower()
    text = re.sub(r"[\u201c\u201d\u2018\u2019\"\']", "'", text)
    return text


def parse_document_pages(file_path: Path) -> ParsedDocument:
    """Parse PDF or plain text/Markdown documents into 1-indexed page dictionary without RAG chunking."""
    suffix = file_path.suffix.lower()
    pages: Dict[int, str] = {}

    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(file_path))
        for idx, page in enumerate(reader.pages, start=1):
            pages[idx] = page.extract_text() or ""
    else:
        raw = file_path.read_text(encoding="utf-8", errors="ignore")
        markers = list(re.finditer(r"\[PAGE\s+(\d+)\]", raw, flags=re.IGNORECASE))
        if markers:
            for i, m in enumerate(markers):
                page_num = int(m.group(1))
                start = m.end()
                end = markers[i + 1].start() if i + 1 < len(markers) else len(raw)
                pages[page_num] = raw[start:end].strip()
        else:
            pages[1] = raw.strip()

    return ParsedDocument(filename=file_path.name, pages=pages)


class QuoteVerifier:
    """Deterministic Anti-Hallucination Gate.
    Verifies that every AuditFinding's `exact_quote` genuinely appears on the cited
    `source_file` and `page_number` (with adjacent-page fallback recovery).
    """

    def __init__(self, documents: List[ParsedDocument]):
        self.docs_by_name: Dict[str, ParsedDocument] = {d.filename: d for d in documents}

    def verify_finding(self, finding: AuditFinding) -> AuditFinding:
        doc = self.docs_by_name.get(finding.source_file)
        if not doc or not finding.exact_quote.strip():
            finding.verification_status = "UNVERIFIED"
            finding.verified_page = None
            return finding

        norm_quote = _normalize_ws(finding.exact_quote)
        if len(norm_quote) < 8:
            finding.verification_status = "UNVERIFIED"
            finding.verified_page = None
            return finding

        target_text = doc.pages.get(finding.page_number, "")
        if norm_quote in _normalize_ws(target_text):
            finding.verification_status = "VERIFIED"
            finding.verified_page = finding.page_number
            return finding

        for p_num, p_text in doc.pages.items():
            if norm_quote in _normalize_ws(p_text):
                finding.verification_status = "VERIFIED_ADJACENT_PAGE"
                finding.verified_page = p_num
                return finding

        finding.verification_status = "UNVERIFIED"
        finding.verified_page = None
        return finding

    def verify_all(self, findings: List[AuditFinding]) -> List[AuditFinding]:
        return [self.verify_finding(f) for f in findings]
