import pandas as pd
from property_monitor.loader import load_snapshot
from property_monitor.differ import diff_snapshots


def test_detects_new_and_deleted_parcels(tmp_path):
    old = pd.DataFrame(
        [
            {"parcel_id": "P1", "village": "Bhume", "survey_no": "101", "gat_no": "", "owner_name": "Ram", "area": 1.0, "unit": "acre", "status": "active"},
        ]
    )
    new = pd.DataFrame(
        [
            {"parcel_id": "P2", "village": "Bhume", "survey_no": "102", "gat_no": "", "owner_name": "Shyam", "area": 1.5, "unit": "acre", "status": "active"},
        ]
    )

    changes = diff_snapshots(old, new)
    assert len(changes["new"]) == 1
    assert len(changes["deleted"]) == 1
    assert changes["new"].iloc[0]["parcel_id"] == "P2"
    assert changes["deleted"].iloc[0]["parcel_id"] == "P1"


def test_detects_updated_fields():
    old = pd.DataFrame(
        [
            {"parcel_id": "P1", "village": "Bhume", "survey_no": "101", "gat_no": "", "owner_name": "Ram", "area": 1.0, "unit": "acre", "status": "active"},
        ]
    )
    new = pd.DataFrame(
        [
            {"parcel_id": "P1", "village": "Bhume", "survey_no": "101", "gat_no": "", "owner_name": "Shyam", "area": 1.2, "unit": "acre", "status": "sold"},
        ]
    )

    changes = diff_snapshots(old, new)
    changed = changes["changed"]
    fields = sorted(changed["field_name"].tolist())
    assert fields == ["area", "owner_name", "status"]