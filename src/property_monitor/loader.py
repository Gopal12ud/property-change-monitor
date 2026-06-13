import pandas as pd

REQUIRED_COLUMNS = [
    "parcel_id",
    "village",
    "survey_no",
    "gat_no",
    "owner_name",
    "area",
    "unit",
    "status",
]


def load_snapshot(path: str) -> pd.DataFrame:
    """Load and normalize a land parcel snapshot CSV."""
    df = pd.read_csv(path)

    # normalize column names
    df.columns = [c.strip().lower() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in {path}: {missing}")

    # normalize key
    df["parcel_id"] = df["parcel_id"].astype(str).str.strip()

    # normalize text fields
    for col in ["village", "survey_no", "gat_no", "owner_name", "status", "unit"]:
        df[col] = df[col].astype(str).str.strip()

    # numeric area
    df["area"] = pd.to_numeric(df["area"], errors="coerce")

    return df