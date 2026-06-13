import argparse
import os
from .loader import load_snapshot
from .differ import diff_snapshots
from .report import write_report


def main():
    parser = argparse.ArgumentParser(description="Property Change Monitor")
    parser.add_argument("--old", required=True, help="Path to older snapshot CSV")
    parser.add_argument("--new", required=True, help="Path to newer snapshot CSV")
    parser.add_argument("--output", required=True, help="Path to Excel change report")
    args = parser.parse_args()

    old_df = load_snapshot(args.old)
    new_df = load_snapshot(args.new)

    changes = diff_snapshots(old_df, new_df)

    old_name = os.path.basename(args.old)
    new_name = os.path.basename(args.new)

    write_report(changes, args.output, old_name=old_name, new_name=new_name)

    new_count = len(changes["new"])
    deleted_count = len(changes["deleted"])
    updated_fields = len(changes["changed"])
    updated_parcels = changes["changed"]["parcel_id"].nunique() if not changes["changed"].empty else 0

    print(f"New parcels: {new_count}")
    print(f"Deleted parcels: {deleted_count}")
    print(f"Updated parcels: {updated_parcels}")
    print(f"Updated fields: {updated_fields}")
    print(f"Report written to: {args.output}")


if __name__ == "__main__":
    main()