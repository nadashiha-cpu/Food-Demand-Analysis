
import argparse
from pathlib import Path
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("data_dir", type=Path)
args = parser.parse_args()

def read_file(name):
    file_path = args.data_dir / f"{name}.csv"

    if not file_path.exists():
        raise FileNotFoundError(f"Missing file: {file_path}")

    return pd.read_csv(file_path)

train = read_file("train")
merged = train.copy()

for name, key in [
    ("meal_info", "meal_id"),
    ("fulfilment_center_info", "center_id")
]:
    lookup = read_file(name)

    merged = merged.merge(
        lookup,
        on=key,
        how="left",
        validate="many_to_one",
        indicator=True
    )

    unmatched = (merged["_merge"] != "both").sum()

    if unmatched > 0:
        raise ValueError(
            f"Unmatched rows in {name}: {unmatched}"
        )

    merged = merged.drop(columns="_merge")

    if len(merged) != len(train):
        raise ValueError(f"Row count changed after merging {name}")

    if merged["num_orders"].sum() != train["num_orders"].sum():
        raise ValueError(f"Order total changed after merging {name}")

    print(
        f"{name}: rows={len(merged)}, "
        f"total_orders={merged['num_orders'].sum()}"
    )

print("Missing values:", merged.isna().sum().sum())

print(
    "Duplicate records:",
    merged.duplicated(
        ["week", "center_id", "meal_id"]
    ).sum()
)

print(
    "Checkout above base:",
    (merged["checkout_price"] > merged["base_price"]).sum()
)

print("Data validation completed successfully.")
