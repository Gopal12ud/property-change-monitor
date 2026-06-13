import pandas as pd


def _change_category(field_name: str) -> str:
    if field_name == "owner_name":
        return "ownership_change"
    if field_name == "status":
        return "status_change"
    if field_name == "area":
        return "area_change"
    return "other_change"


def _changed_fields(old_row: pd.Series, new_row: pd.Series) -> list[dict]:
    changes = []
    for col in ["village", "survey_no", "gat_no", "owner_name", "area", "unit", "status"]:
        old_val = old_row.get(col)
        new_val = new_row.get(col)
        # avoid NaN != NaN noise
        if pd.isna(old_val) and pd.isna(new_val):
            continue
        if old_val != new_val:
            changes.append(
                {
                    "parcel_id": old_row["parcel_id"],
                    "field_name": col,
                    "old_value": old_val,
                    "new_value": new_val,
                    "change_category": _change_category(col),
                    # keep village for easier grouping later
                    "village": old_row.get("village", None),
                }
            )
    return changes


def diff_snapshots(old_df: pd.DataFrame, new_df: pd.DataFrame) -> dict:
    """
    Return dict with new, deleted, and changed entries between two snapshots.

    Keys:
      - "new":     rows present only in new_df
      - "deleted": rows present only in old_df
      - "changed": row-per-field changes for common parcel_ids
    """
    old_df = old_df.set_index("parcel_id", drop=False)
    new_df = new_df.set_index("parcel_id", drop=False)

    old_ids = set(old_df.index)
    new_ids = set(new_df.index)

    new_only_ids = new_ids - old_ids
    deleted_only_ids = old_ids - new_ids
    common_ids = old_ids & new_ids

    new_rows = (
        new_df.loc[list(new_only_ids)].reset_index(drop=True)
        if new_only_ids
        else pd.DataFrame(columns=old_df.columns)
    )
    deleted_rows = (
        old_df.loc[list(deleted_only_ids)].reset_index(drop=True)
        if deleted_only_ids
        else pd.DataFrame(columns=old_df.columns)
    )

    changed_records = []
    for pid in common_ids:
        old_row = old_df.loc[pid]
        new_row = new_df.loc[pid]
        changed_records.extend(_changed_fields(old_row, new_row))

    changed_df = pd.DataFrame(
        changed_records,
        columns=["parcel_id", "village", "field_name", "old_value", "new_value", "change_category"],
    )

    return {
        "new": new_rows,
        "deleted": deleted_rows,
        "changed": changed_df,
    }