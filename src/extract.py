# Read source CSVs

import csv
from pathlib import Path

from src.config import PROJECT_ROOT


# Original CSV files (read-only sources).
DATASET_DIR = PROJECT_ROOT / "dataset"

DATASETS = {
    "listings": "listings.csv",
    "calendar": "calendar.csv",
    "reviews": "reviews.csv",
    "neighbourhoods": "neighbourhoods.csv",
}



def get_csv_path(dataset_name: str) -> Path:
    """Return the path to an existing source CSV file."""

    if dataset_name not in DATASETS:
        raise ValueError(f"Unknown dataset: {dataset_name}")

    path = DATASET_DIR / DATASETS[dataset_name]

    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    return path


def get_csv_columns(dataset_name: str) -> list[str]:
    """Read the CSV header without loading the dataset."""

    path = get_csv_path(dataset_name)

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        columns = next(reader, None)

    if not columns:
        raise ValueError(f"Empty CSV file: {path}")

    if any(not column.strip() for column in columns):
        raise ValueError(f"Empty column name in: {path}")

    if len(columns) != len(set(columns)):
        raise ValueError(f"Duplicate column names in: {path}")

    return columns





