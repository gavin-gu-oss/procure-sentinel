from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

from procure_sentinel.config import RuntimeConfig, load_profile
from procure_sentinel.core.router import QualificationPipeline, load_vendors_csv
from procure_sentinel.models import VendorInput
from procure_sentinel.reviewers.doc_auditor import DataRoomAuditor


TOOLS_SPEC = [
    {
        "name": "screen_single_vendor",
        "description": "Screen a single CN/SG/Global vendor across registry, sanctions, red lines, and 10-point weighted score.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vendor_name": {"type": "string"},
                "registration_id": {"type": "string"},
                "country_hint": {"type": "string", "description": "CN, SG, or GLOBAL"},
                "profile_path": {"type": "string", "default": "profiles/it_cloud_ai.yaml"},
            },
            "required": ["vendor_name"],
        },
    },
    {
        "name": "audit_vendor_dataroom",
        "description": "Run the 5-agent zero-hallucination local data room audit with deterministic exact-quote & page verification.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vendor_name": {"type": "string"},
                "dataroom_dir": {"type": "string"},
                "profile_path": {"type": "string", "default": "profiles/it_cloud_ai.yaml"},
            },
            "required": ["vendor_name", "dataroom_dir"],
        },
    },
    {
        "name": "screen_batch_csv",
        "description": "Run batch screening + bid-rigging / internal COI graph detection on a vendor CSV list.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "csv_path": {"type": "string"},
                "profile_path": {"type": "string", "default": "profiles/it_cloud_ai.yaml"},
                "watchlist_csv": {"type": "string"},
            },
            "required": ["csv_path"],
        },
    },
]


def handle_mcp_request(req: Dict[str, Any]) -> Dict[str, Any]:
    req_id = req.get("id")
    method = req.get("method", "")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "procure-sentinel", "version": "1.5.0"},
                "capabilities": {"tools": {}},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}

    if method == "tools/call":
        params = req.get("params", {})
        name = params.get("name")
        args = params.get("arguments", {})
        config = RuntimeConfig.from_env()

        try:
            if name == "screen_single_vendor":
                profile = load_profile(args.get("profile_path", "profiles/it_cloud_ai.yaml"))
                pipe = QualificationPipeline(config=config, profile=profile)
                v = VendorInput(
                    vendor_id="MCP-001",
                    vendor_name=args["vendor_name"],
                    registration_id=args.get("registration_id", ""),
                    country_hint=args.get("country_hint", ""),
                )
                res = pipe.run([v])[0].to_dict()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]},
                }

            if name == "audit_vendor_dataroom":
                profile = load_profile(args.get("profile_path", "profiles/it_cloud_ai.yaml"))
                auditor = DataRoomAuditor(config=config, profile=profile)
                findings = auditor.audit_dataroom(args["vendor_name"], Path(args["dataroom_dir"]))
                payload = [f.__dict__ for f in findings]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}]},
                }

            if name == "screen_batch_csv":
                profile = load_profile(args.get("profile_path", "profiles/it_cloud_ai.yaml"))
                vendors = load_vendors_csv(args["csv_path"])
                pipe = QualificationPipeline(config=config, profile=profile, watchlist_csv=args.get("watchlist_csv"))
                results = [e.to_dict() for e in pipe.run(vendors)]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps(results, ensure_ascii=False, indent=2)}]},
                }

            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(exc)}}

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def serve_stdio() -> None:
    """Run line-delimited JSON-RPC 2.0 MCP server over stdin/stdout."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = handle_mcp_request(req)
        except Exception as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()
