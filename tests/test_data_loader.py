"""Tests for workflow data loading and validation."""

import pandas as pd
import pytest

from flowintel.data_loader import load_workflow


@pytest.fixture
def valid_data():
    """Create a valid workflow record for testing."""
    return pd.DataFrame(
        {
            "request_id": ["REQ001"],
            "department": ["IT"],
            "stage": ["Approval"],
            "start_time": ["2026-11-02 08:00"],
            "end_time": ["2026-11-02 18:00"],
            "sla_hours": [8],
        }
    )


def save_csv(tmp_path, data):
    """Save test data to a temporary CSV file."""
    path = tmp_path / "workflow.csv"
    data.to_csv(path, index=False)
    return path


def test_load_valid_workflow(tmp_path, valid_data):
    result = load_workflow(save_csv(tmp_path, valid_data))
    assert len(result) == 1
    assert result.loc[0, "request_id"] == "REQ001"


def test_duration_calculation(tmp_path, valid_data):
    result = load_workflow(save_csv(tmp_path, valid_data))
    assert result.loc[0, "duration_hours"] == pytest.approx(10.0)


def test_sla_breach(tmp_path, valid_data):
    result = load_workflow(save_csv(tmp_path, valid_data))
    assert bool(result.loc[0, "sla_breached"])


def test_sla_exact_limit(tmp_path, valid_data):
    valid_data["sla_hours"] = 10
    result = load_workflow(save_csv(tmp_path, valid_data))
    assert not bool(result.loc[0, "sla_breached"])


def test_missing_column(tmp_path, valid_data):
    data = valid_data.drop(columns=["department"])
    with pytest.raises(ValueError, match="Missing required columns"):
        load_workflow(save_csv(tmp_path, data))


def test_invalid_timestamp(tmp_path, valid_data):
    valid_data["start_time"] = "invalid-date"
    with pytest.raises(ValueError, match="Invalid date or time"):
        load_workflow(save_csv(tmp_path, valid_data))


def test_negative_duration(tmp_path, valid_data):
    valid_data["end_time"] = "2026-11-02 07:00"
    with pytest.raises(ValueError, match="End time cannot be earlier"):
        load_workflow(save_csv(tmp_path, valid_data))


@pytest.mark.parametrize("invalid_sla", [0, -5, "invalid", "inf"])
def test_invalid_sla(tmp_path, valid_data, invalid_sla):
    valid_data["sla_hours"] = invalid_sla
    with pytest.raises(ValueError, match="finite positive numbers"):
        load_workflow(save_csv(tmp_path, valid_data))


def test_duplicate_records(tmp_path, valid_data):
    data = pd.concat([valid_data, valid_data], ignore_index=True)
    with pytest.raises(ValueError, match="Duplicate workflow records"):
        load_workflow(save_csv(tmp_path, data))


def test_missing_file(tmp_path):
    with pytest.raises(ValueError, match="File not found"):
        load_workflow(tmp_path / "missing.csv")


def test_empty_dataset(tmp_path, valid_data):
    data = valid_data.iloc[0:0]
    with pytest.raises(ValueError, match="no workflow records"):
        load_workflow(save_csv(tmp_path, data))


def test_empty_required_field(tmp_path, valid_data):
    valid_data["department"] = ""
    with pytest.raises(ValueError, match="Required fields cannot be empty"):
        load_workflow(save_csv(tmp_path, valid_data))
