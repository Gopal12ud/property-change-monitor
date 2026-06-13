import pandas as pd
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter


def _format_sheet(ws):
    # bold header
    for cell in ws[1]:
        cell.font = Font(bold=True)
    # auto width
    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        max_len = 0
        for cell in ws[col_letter]:
            value = "" if cell.value is None else str(cell.value)
            max_len = max(max_len, len(value))
        ws.column_dimensions[col_letter].width = min(max_len + 2, 40)
    # enable filter
    ws.auto_filter.ref = ws.dimensions


def _build_summary(changes: dict, old_name: str, new_name: str) -> pd.DataFrame:
    new_df = changes["new"]
    deleted_df = changes["deleted"]
    changed_df = changes["changed"]

    new_count = len(new_df)
    deleted_count = len(deleted_df)
    updated_fields = len(changed_df)
    updated_parcels = changed_df["parcel_id"].nunique() if not changed_df.empty else 0

    total_old = new_count + deleted_count + updated_parcels  # rough estimate
    total_new = new_count + updated_parcels  # rough estimate

    return pd.DataFrame(
        [
            {
                "old_snapshot": old_name,
                "new_snapshot": new_name,
                "total_old_rows_est": total_old,
                "total_new_rows_est": total_new,
                "new_parcels": new_count,
                "deleted_parcels": deleted_count,
                "updated_parcels": updated_parcels,
                "updated_fields": updated_fields,
            }
        ]
    )


def _build_village_summary(changes: dict) -> pd.DataFrame:
    new_df = changes["new"]
    deleted_df = changes["deleted"]
    changed_df = changes["changed"]

    # base empty frame
    cols = ["village", "new_parcels", "deleted_parcels", "updated_parcels"]
    if new_df.empty and deleted_df.empty and changed_df.empty:
        return pd.DataFrame(columns=cols)

    # new parcels per village
    new_counts = (
        new_df.groupby("village")["parcel_id"].nunique().rename("new_parcels") if not new_df.empty else None
    )
    # deleted parcels per village
    deleted_counts = (
        deleted_df.groupby("village")["parcel_id"].nunique().rename("deleted_parcels")
        if not deleted_df.empty
        else None
    )
    # updated parcels per village (unique parcel_id in changed)
    if not changed_df.empty:
        updated_counts = (
            changed_df.groupby("village")["parcel_id"].nunique().rename("updated_parcels")
        )
    else:
        updated_counts = None

    # combine
    frames = []
    for series in [new_counts, deleted_counts, updated_counts]:
        if series is not None:
            frames.append(series)

    summary = pd.concat(frames, axis=1).fillna(0)
    summary = summary.reset_index()

    # ensure integer counts
    for col in ["new_parcels", "deleted_parcels", "updated_parcels"]:
        if col in summary.columns:
            summary[col] = summary[col].astype(int)
        else:
            summary[col] = 0

    return summary[cols]


def write_report(changes: dict, output_path: str, old_name: str = "", new_name: str = "") -> None:
    """
    Write new/deleted/changed dataframes to a multi-sheet Excel report.

    Sheets:
      - summary
      - village_summary
      - new_parcels
      - deleted_parcels
      - updated_fields
    """
    summary_df = _build_summary(changes, old_name, new_name)
    village_df = _build_village_summary(changes)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        # summary
        summary_df.to_excel(writer, index=False, sheet_name="summary")
        _format_sheet(writer.book["summary"])

        # village summary
        village_df.to_excel(writer, index=False, sheet_name="village_summary")
        _format_sheet(writer.book["village_summary"])

        # new parcels
        if not changes["new"].empty:
            changes["new"].to_excel(writer, index=False, sheet_name="new_parcels")
            _format_sheet(writer.book["new_parcels"])

        # deleted parcels
        if not changes["deleted"].empty:
            changes["deleted"].to_excel(writer, index=False, sheet_name="deleted_parcels")
            _format_sheet(writer.book["deleted_parcels"])

        # updated fields
        if not changes["changed"].empty:
            changes["changed"].to_excel(writer, index=False, sheet_name="updated_fields")
            _format_sheet(writer.book["updated_fields"])