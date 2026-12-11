from pathlib import Path

from procure_sentinel.core.graph_check import CollusionGraphEngine
from procure_sentinel.models import RegistryRecord, VendorInput

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_peer_collusion_and_internal_coi():
    engine = CollusionGraphEngine(REPO_ROOT / "examples/sample_internal_watchlist.csv")
    v1 = VendorInput(
        vendor_id="V002",
        vendor_name="上海云擎智算科技有限公司",
        submitted_contact_phone="021-50881234",
        submitted_address="上海市浦东新区张江高科技园区科苑路88号3楼",
    )
    v2 = VendorInput(
        vendor_id="V003",
        vendor_name="上海星澜数科有限公司",
        submitted_contact_phone="021-50881234",
        submitted_address="上海市浦东新区张江高科技园区科苑路88号3楼",
    )
    records = {
        "V002": RegistryRecord("V002", v1.vendor_name, "CN", "MOCK", legal_representative="陈明宇", ubo_names=["张维康"]),
        "V003": RegistryRecord("V003", v2.vendor_name, "CN", "MOCK", legal_representative="林志远", ubo_names=["张维康", "林志远"]),
    }

    alerts = engine.analyze_batch([v1, v2], records)
    # Peer collusion detected on both vendors (shared UBO, phone, address)
    assert any(a.alert_type == "PEER_COLLUSION" and a.shared_attribute == "shared_key_person" for a in alerts["V002"])
    assert any(a.alert_type == "PEER_COLLUSION" and a.shared_attribute == "shared_contact_phone" for a in alerts["V002"])
    # Internal COI detected on V003 (林志远 + 上海星澜数科有限公司)
    assert any(a.alert_type == "INTERNAL_COI" for a in alerts["V003"])
