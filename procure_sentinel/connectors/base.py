from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import asdict
from pathlib import Path
from typing import Dict, Optional

from procure_sentinel.models import RegistryRecord, SanctionsHit, VendorInput


class CheckpointStore:
    """JSONL-backed breakpoint checkpoint manager (inspired by qcc-mcp-batch).
    Allows safe interruption and resume of large vendor batches without re-spending API credits.
    """

    def __init__(self, checkpoint_path: str | Path | None = None):
        self.path = Path(checkpoint_path) if checkpoint_path else None
        self._cache: Dict[str, RegistryRecord] = {}
        if self.path and self.path.exists():
            self._load()

    def _load(self) -> None:
        assert self.path is not None
        with self.path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                payload = json.loads(line)
                hits = [SanctionsHit(**h) for h in payload.pop("sanctions_hits", [])]
                rec = RegistryRecord(**payload, sanctions_hits=hits)
                self._cache[rec.vendor_id] = rec

    def get(self, vendor_id: str) -> Optional[RegistryRecord]:
        return self._cache.get(vendor_id)

    def put(self, record: RegistryRecord) -> None:
        self._cache[record.vendor_id] = record
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")


class BaseConnector(ABC):
    """Abstract interface for all jurisdiction registry connectors."""

    @abstractmethod
    def fetch_entity(self, vendor: VendorInput) -> RegistryRecord:
        raise NotImplementedError
