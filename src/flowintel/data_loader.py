"""Load and validate business workflow data."""

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "request_id",
    "department",
    "stage",
    "start_time",
    "end_time",
    "sla_hours",
]


def load_workflow(file_path: str | Path) -> pd.DataFrame:
    """Load workflow records and calculate stage durations."""
    path = Path(file_path)

    if not path.is_file():
        raise ValueError(f"File not found: {path}")

    try:
        data = pd.read_csv(path, dtype="string")
    except (
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
        OSError,
        UnicodeError,
    ) as error:
        raise ValueError(f"Unable to read CSV file: {error}") from error

    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]

    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    if data.empty:
        raise ValueError("The dataset contains no workflow records.")

    data = data[REQUIRED_COLUMNS].copy()

    for column in REQUIRED_COLUMNS:
        data[column] = data[column].str.strip()

    if data.isna().any().any() or data.eq("").any().any():
        raise ValueError("Required fields cannot be empty.")

    data["start_time"] = pd.to_datetime(data["start_time"], errors="coerce", utc=True)
    data["end_time"] = pd.to_datetime(data["end_time"], errors="coerce", utc=True)

    if data[["start_time", "end_time"]].isna().any().any():
        raise ValueError("Invalid date or time detected.")

    if (data["end_time"] < data["start_time"]).any():
        raise ValueError("End time cannot be earlier than start time.")

    data["sla_hours"] = pd.to_numeric(data["sla_hours"], errors="coerce")

    if (
        data["sla_hours"].isna().any()
        or (data["sla_hours"] <= 0).any()
        or data["sla_hours"].isin([float("inf"), float("-inf")]).any()
    ):
        raise ValueError("SLA hours must be finite positive numbers.")

    if data.duplicated().any():
        raise ValueError("Duplicate workflow records detected.")

    data["duration_hours"] = (
        data["end_time"] - data["start_time"]
    ).dt.total_seconds() / 3600

    data["sla_breached"] = data["duration_hours"] > data["sla_hours"]

    return data
