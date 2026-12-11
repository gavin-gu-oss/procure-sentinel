from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List


def _parse_scalar(val: str) -> Any:
    v = val.strip()
    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
        return v[1:-1]
    if v.lower() == "true":
        return True
    if v.lower() == "false":
        return False
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    if re.fullmatch(r"-?\d+\.\d+", v):
        return float(v)
    return v


def _fallback_parse_profile_yaml(text: str) -> Dict[str, Any]:
    """Minimal stdlib YAML parser for ProcureSentinel profile files when PyYAML is absent."""
    root: Dict[str, Any] = {}
    current_key: str | None = None
    current_list_item: Dict[str, Any] | None = None

    for raw_line in text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()

        if indent == 0:
            current_list_item = None
            key, _, rest = line.partition(":")
            key = key.strip()
            rest = rest.strip()
            if rest:
                root[key] = _parse_scalar(rest)
                current_key = None
            else:
                current_key = key
                root[key] = None
        elif indent >= 2 and current_key is not None:
            if line.startswith("- "):
                item_str = line[2:].strip()
                if root[current_key] is None:
                    root[current_key] = []
                if ":" in item_str and not (item_str.startswith('"') or item_str.startswith("'")):
                    k, _, v = item_str.partition(":")
                    obj = {k.strip(): _parse_scalar(v)}
                    root[current_key].append(obj)
                    current_list_item = obj
                else:
                    root[current_key].append(_parse_scalar(item_str))
                    current_list_item = None
            elif ":" in line:
                k, _, v = line.partition(":")
                if current_list_item is not None and indent >= 4:
                    current_list_item[k.strip()] = _parse_scalar(v)
                else:
                    if root[current_key] is None:
                        root[current_key] = {}
                    root[current_key][k.strip()] = _parse_scalar(v)
    return root


@dataclass
class RuntimeConfig:
    mode: str = "mock"
    qcc_mcp_endpoint: str = "https://mcp.qcc.com/mcp"
    qcc_mcp_token: str = ""
    qcc_field_preset: str = "core25"
    tyc_mcp_endpoint: str = "https://mcp.tianyancha.com/mcp"
    tyc_mcp_token: str = ""
    sg_acra_resource_id: str = "d_3f960c10fed6fc854cdafefaa81a9c0d"
    sg_datagov_api_key: str = ""
    sg_acra_eiq_endpoint: str = ""
    sg_acra_eiq_api_key: str = ""
    opensanctions_base_url: str = "https://api.opensanctions.org"
    opensanctions_api_key: str = ""
    llm_api_base: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    tavily_api_key: str = ""
    internal_watchlist_csv: str = ""

    @classmethod
    def from_env(cls, mode_override: str | None = None) -> "RuntimeConfig":
        try:
            from dotenv import load_dotenv
            load_dotenv(override=False)
        except Exception:
            pass

        return cls(
            mode=(mode_override or os.getenv("PROCURE_SENTINEL_MODE", "mock")).lower(),
            qcc_mcp_endpoint=os.getenv("QCC_MCP_ENDPOINT", "https://mcp.qcc.com/mcp"),
            qcc_mcp_token=os.getenv("QCC_MCP_TOKEN", ""),
            qcc_field_preset=os.getenv("QCC_FIELD_PRESET", "core25"),
            tyc_mcp_endpoint=os.getenv("TYC_MCP_ENDPOINT", "https://mcp.tianyancha.com/mcp"),
            tyc_mcp_token=os.getenv("TYC_MCP_TOKEN", ""),
            sg_acra_resource_id=os.getenv(
                "SG_ACRA_DATAGOV_RESOURCE_ID", "d_3f960c10fed6fc854cdafefaa81a9c0d"
            ),
            sg_datagov_api_key=os.getenv("SG_DATAGOV_API_KEY", ""),
            sg_acra_eiq_endpoint=os.getenv("SG_ACRA_EIQ_ENDPOINT", ""),
            sg_acra_eiq_api_key=os.getenv("SG_ACRA_EIQ_API_KEY", ""),
            opensanctions_base_url=os.getenv(
                "OPENSANCTIONS_BASE_URL", "https://api.opensanctions.org"
            ),
            opensanctions_api_key=os.getenv("OPENSANCTIONS_API_KEY", ""),
            llm_api_base=os.getenv("LLM_API_BASE", "https://api.openai.com/v1"),
            llm_api_key=os.getenv("LLM_API_KEY", ""),
            llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            tavily_api_key=os.getenv("TAVILY_API_KEY", ""),
            internal_watchlist_csv=os.getenv("INTERNAL_WATCHLIST_CSV", ""),
        )


def load_profile(profile_path: str | Path) -> Dict[str, Any]:
    path = Path(profile_path)
    if not path.exists():
        raise FileNotFoundError(f"Profile YAML not found: {path}")
    text = path.read_text(encoding="utf-8")
    try:
        import yaml
        data = yaml.safe_load(text)
    except ImportError:
        data = _fallback_parse_profile_yaml(text)

    dims: List[Dict[str, Any]] = data.get("scoring_dimensions", [])
    total_weight = round(sum(float(d["weight"]) for d in dims), 4)
    if abs(total_weight - 1.0) > 1e-3:
        raise ValueError(
            f"Profile '{data.get('profile_id')}' scoring weights must sum to 1.0, got {total_weight}"
        )
    return data
