from __future__ import annotations

import csv
import re
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

from procure_sentinel.models import CollusionAlert, RegistryRecord, VendorInput


def _norm_text(val: str) -> str:
    if not val:
        return ""
    cleaned = re.sub(r"[\s\-_,，。.;；()（）]+", "", val.strip().lower())
    return cleaned


def _norm_phone(val: str) -> str:
    return re.sub(r"\D+", "", val or "")


class CollusionGraphEngine:
    """Pure in-memory relationship graph for detecting:
    1. Peer-to-peer bid-rigging / collusion across vendors in the same RFP batch
       (shared UBO, director/legal rep, phone number, or normalized address).
    2. Internal Conflict of Interest (COI) & related-party collisions against a
       strictly local, git-ignored internal watchlist CSV.
    """

    def __init__(self, internal_watchlist_csv: str | Path | None = None):
        self.watchlist_persons: Dict[str, str] = {}
        self.watchlist_companies: Dict[str, str] = {}
        self.watchlist_ids: Dict[str, str] = {}
        if internal_watchlist_csv:
            self._load_watchlist(Path(internal_watchlist_csv))

    def _load_watchlist(self, path: Path) -> None:
        if not path.exists():
            return
        with path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                etype = (row.get("entity_type") or "").strip().upper()
                name = _norm_text(row.get("name", ""))
                ident = _norm_text(row.get("identifier", ""))
                note = (row.get("relationship_note") or "Internal watchlist match").strip()
                if etype == "PERSON" and name:
                    self.watchlist_persons[name] = note
                elif etype == "COMPANY" and name:
                    self.watchlist_companies[name] = note
                if ident:
                    self.watchlist_ids[ident] = note

    def analyze_batch(
        self,
        inputs: List[VendorInput],
        records: Dict[str, RegistryRecord],
    ) -> Dict[str, List[CollusionAlert]]:
        alerts_by_vendor: Dict[str, List[CollusionAlert]] = defaultdict(list)

        # Indexing maps for O(N) pairwise collision detection
        person_to_vendors: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)
        phone_to_vendors: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)
        addr_to_vendors: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)

        for v in inputs:
            rec = records[v.vendor_id]

            # 1) Gather key people (UBO, Legal Rep, Directors)
            people_raw: Set[str] = set()
            if rec.legal_representative:
                people_raw.add(rec.legal_representative.strip())
            for p in rec.ubo_names + rec.directors:
                if p and p.strip():
                    people_raw.add(p.strip())

            for p in people_raw:
                np = _norm_text(p)
                if np and "nominee" not in np:
                    person_to_vendors[np].append((v.vendor_id, v.vendor_name, p))
                    # Check internal COI watchlist (Person)
                    if np in self.watchlist_persons:
                        alerts_by_vendor[v.vendor_id].append(
                            CollusionAlert(
                                alert_type="INTERNAL_COI",
                                severity="HIGH",
                                vendor_ids=[v.vendor_id],
                                vendor_names=[v.vendor_name],
                                shared_attribute="internal_watchlist_person",
                                shared_value=p,
                                detail=f"关键自然人 '{p}' 命中本地内部回避/利益冲突名单: {self.watchlist_persons[np]}",
                            )
                        )

            # Check internal COI watchlist (Company / Credit Code)
            nv = _norm_text(v.vendor_name)
            nid = _norm_text(rec.registration_id or v.registration_id)
            if nv in self.watchlist_companies:
                alerts_by_vendor[v.vendor_id].append(
                    CollusionAlert(
                        alert_type="INTERNAL_COI",
                        severity="HIGH",
                        vendor_ids=[v.vendor_id],
                        vendor_names=[v.vendor_name],
                        shared_attribute="internal_watchlist_company",
                        shared_value=v.vendor_name,
                        detail=f"供应商主体命中本地关联方名单: {self.watchlist_companies[nv]}",
                    )
                )
            elif nid and nid in self.watchlist_ids:
                alerts_by_vendor[v.vendor_id].append(
                    CollusionAlert(
                        alert_type="INTERNAL_COI",
                        severity="HIGH",
                        vendor_ids=[v.vendor_id],
                        vendor_names=[v.vendor_name],
                        shared_attribute="internal_watchlist_id",
                        shared_value=rec.registration_id or v.registration_id,
                        detail=f"主体注册号命中本地关联方名单: {self.watchlist_ids[nid]}",
                    )
                )

            # 2) Index phone numbers
            phone = _norm_phone(v.submitted_contact_phone)
            if len(phone) >= 7:
                phone_to_vendors[phone].append((v.vendor_id, v.vendor_name, v.submitted_contact_phone))

            # 3) Index addresses (submitted + registered)
            addrs = {a.strip() for a in (v.submitted_address, rec.registered_address) if a and len(a.strip()) >= 8}
            for a in addrs:
                na = _norm_text(a)
                if len(na) >= 8:
                    addr_to_vendors[na].append((v.vendor_id, v.vendor_name, a))

        # Emit Peer-to-Peer Collusion Edges
        def emit_peer_alerts(index_map: Dict[str, List[Tuple[str, str, str]]], attr: str, severity: str, label: str):
            for _, entries in index_map.items():
                unique_ids = list(dict.fromkeys(e[0] for e in entries))
                if len(unique_ids) < 2:
                    continue
                unique_names = list(dict.fromkeys(e[1] for e in entries))
                display_val = entries[0][2]
                alert = CollusionAlert(
                    alert_type="PEER_COLLUSION",
                    severity=severity,
                    vendor_ids=unique_ids,
                    vendor_names=unique_names,
                    shared_attribute=attr,
                    shared_value=display_val,
                    detail=f"同批次 {len(unique_ids)} 家投标单位共用{label} ({display_val}): {' / '.join(unique_names)}",
                )
                for vid in unique_ids:
                    alerts_by_vendor[vid].append(alert)

        emit_peer_alerts(person_to_vendors, "shared_key_person", "HIGH", "实控人/高管")
        emit_peer_alerts(phone_to_vendors, "shared_contact_phone", "HIGH", "投标联系电话")
        emit_peer_alerts(addr_to_vendors, "shared_address", "MEDIUM", "注册或办公地址")

        return dict(alerts_by_vendor)
