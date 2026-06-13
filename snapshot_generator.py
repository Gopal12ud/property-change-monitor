import random
import pandas as pd

VILLAGES = ["Bhume", "Kharde", "Pimpalgaon", "Nighoje"]
OWNERS = ["Ram Patil", "Shyam Patil", "Suresh More", "Vilas Jadhav", "Ganesh Shinde"]
STATUSES = ["active", "disputed", "sold", "under_acquisition"]
UNITS = ["acre", "guntha"]


def base_area():
    return round(random.uniform(0.5, 3.0), 2)


def to_guntha(acres: float) -> float:
    return round(acres * 40, 1)


def make_base_snapshot(n: int, seed: int = 42) -> pd.DataFrame:
    random.seed(seed)
    rows = []
    for i in range(1, n + 1):
        village = random.choice(VILLAGES)
        survey_no = str(100 + i)
        gat_no = str(200 + i) if i % 3 == 0 else ""
        owner = random.choice(OWNERS)
        acres = base_area()
        unit = random.choice(UNITS)
        area = acres if unit == "acre" else to_guntha(acres)
        status = random.choice(STATUSES[:-1])  # exclude under_acquisition initially
        rows.append(
            {
                "parcel_id": f"P{i:04d}",
                "village": village,
                "survey_no": survey_no,
                "gat_no": gat_no,
                "owner_name": owner,
                "area": area,
                "unit": unit,
                "status": status,
            }
        )
    return pd.DataFrame(rows)


def mutate_snapshot(df: pd.DataFrame, seed: int = 100) -> pd.DataFrame:
    """Create a changed snapshot: some new, some deleted, some updated."""
    random.seed(seed)
    df = df.copy()

    # randomly drop some parcels (simulate deletions)
    to_drop = df.sample(frac=0.05, random_state=seed).index  # 5% deletions
    df = df.drop(to_drop)

    # randomly update some parcels
    for idx in df.sample(frac=0.1, random_state=seed + 1).index:  # 10% updates
        if random.random() < 0.5:
            df.at[idx, "owner_name"] = random.choice(OWNERS)
        if random.random() < 0.5:
            df.at[idx, "status"] = random.choice(STATUSES)
        if random.random() < 0.3:
            # small area adjustment
            current = float(df.at[idx, "area"])
            df.at[idx, "area"] = round(current + random.uniform(-0.2, 0.5), 2)

    # add some completely new parcels
    start = int(df["parcel_id"].str[1:].astype(int).max()) + 1
    new_rows = []
    for i in range(start, start + 20):  # 20 new parcels
        village = random.choice(VILLAGES)
        survey_no = str(100 + i)
        gat_no = str(200 + i) if i % 3 == 0 else ""
        owner = random.choice(OWNERS)
        acres = base_area()
        unit = random.choice(UNITS)
        area = acres if unit == "acre" else to_guntha(acres)
        status = random.choice(STATUSES)
        new_rows.append(
            {
                "parcel_id": f"P{i:04d}",
                "village": village,
                "survey_no": survey_no,
                "gat_no": gat_no,
                "owner_name": owner,
                "area": area,
                "unit": unit,
                "status": status,
            }
        )

    df = pd.concat([df, pd.DataFrame(new_rows)], ignore_index=True)
    return df


if __name__ == "__main__":
    base = make_base_snapshot(200)
    snap1 = base
    snap2 = mutate_snapshot(snap1, seed=101)
    snap3 = mutate_snapshot(snap2, seed=202)

    snap1.to_csv("snapshot_2024-01.csv", index=False)
    snap2.to_csv("snapshot_2024-03.csv", index=False)
    snap3.to_csv("snapshot_2024-06.csv", index=False)

    print("Generated snapshot_2024-01.csv, snapshot_2024-03.csv, snapshot_2024-06.csv")