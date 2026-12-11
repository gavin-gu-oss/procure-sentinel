from pathlib import Path

from procure_sentinel.config import load_profile
from procure_sentinel.core.router import JurisdictionRouter
from procure_sentinel.core.scoring_engine import ScoringEngine
from procure_sentinel.models import RegistryRecord, SanctionsHit, VendorInput

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_jurisdiction_routing():
    assert JurisdictionRouter.detect(VendorInput("1", "测试科技有限公司", "91310115MA1K4001XX")) == "CN"
    assert JurisdictionRouter.detect(VendorInput("2", "ApexCloud Technologies Pte. Ltd.", "201912345K")) == "SG"
    assert JurisdictionRouter.detect(VendorInput("3", "Meridian AI Inc.", "US-DE-12345", country_hint="US")) == "GLOBAL"


def test_all_yaml_profiles_load_and_sum_to_one():
    profile_paths = sorted((REPO_ROOT / "profiles").glob("*.yaml"))
    assert len(profile_paths) >= 6
    for path in profile_paths:
        profile = load_profile(path)
        assert profile["profile_id"] == path.stem
        total_w = round(sum(d["weight"] for d in profile["scoring_dimensions"]), 4)
        assert total_w == 1.0


def test_sanctions_redline_triggers_veto():
    profile = load_profile(REPO_ROOT / "profiles/it_cloud_ai.yaml")
    engine = ScoringEngine(profile)
    rec = RegistryRecord(
        vendor_id="V_SAN",
        vendor_name="Sanctioned Corp",
        jurisdiction="GLOBAL",
        data_source="MOCK",
        legal_status="ACTIVE",
        operating_years=5.0,
        sanctions_hits=[SanctionsHit("OFAC_SDN", "Sanctioned Corp", 0.98)],
    )
    red_lines = engine.evaluate_red_lines(rec, [])
    assert any(r.code == "RL_SANCTIONS" and r.action == "VETO" for r in red_lines)
    _, _, decision = engine.score_vendor(rec, red_lines, [], [], [])
    assert decision == "VETOED"
