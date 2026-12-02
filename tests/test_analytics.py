"""Tests for business workflow analytics."""

from pathlib import Path

import pytest

from flowintel.analytics import (
    analyze_departments,
    analyze_stages,
    calculate_kpis,
    identify_bottlenecks,
)
from flowintel.data_loader import load_workflow


@pytest.fixture
def workflow_data():
    """Load the sample workflow dataset."""
    path = Path(__file__).resolve().parents[1] / "data" / "sample_workflow.csv"
    return load_workflow(path)


def test_total_requests(workflow_data):
    result = calculate_kpis(workflow_data)
    assert result["total_requests"] == 5
    assert result["total_records"] == 20
    assert result["total_departments"] == 3
    assert result["total_stages"] == 4


def test_duration_metrics(workflow_data):
    result = calculate_kpis(workflow_data)
    assert result["total_duration_hours"] == pytest.approx(138.0)
    assert result["average_stage_hours"] == pytest.approx(6.9)
    assert result["average_request_hours"] == pytest.approx(27.6)
    assert result["median_request_hours"] == pytest.approx(31.0)


def test_sla_metrics(workflow_data):
    result = calculate_kpis(workflow_data)
    assert result["total_sla_breaches"] == 5
    assert result["sla_breach_rate"] == pytest.approx(25.0)
    assert result["sla_compliance_rate"] == pytest.approx(75.0)


def test_stage_analysis(workflow_data):
    result = analyze_stages(workflow_data)
    approval = result.set_index("stage").loc["Approval"]

    assert len(result) == 4
    assert approval["average_hours"] == pytest.approx(19.6)
    assert approval["total_hours"] == pytest.approx(98.0)
    assert approval["sla_breaches"] == 4
    assert approval["sla_breach_rate"] == pytest.approx(80.0)


def test_department_analysis(workflow_data):
    result = analyze_departments(workflow_data)
    departments = result.set_index("department")

    assert len(result) == 3
    assert departments.loc["Finance", "sla_breach_rate"] == pytest.approx(50.0)
    assert departments.loc["IT", "sla_breach_rate"] == pytest.approx(25.0)
    assert departments.loc["HR", "sla_breach_rate"] == pytest.approx(12.5)


def test_primary_bottleneck(workflow_data):
    result = identify_bottlenecks(workflow_data)

    assert result.iloc[0]["stage"] == "Approval"
    assert result.iloc[0]["rank"] == 1
    assert result.iloc[0]["duration_share_pct"] == pytest.approx(98 / 138 * 100)


def test_bottleneck_duration_shares(workflow_data):
    result = identify_bottlenecks(workflow_data)

    assert result["duration_share_pct"].sum() == pytest.approx(100.0)
    assert result["average_hours"].is_monotonic_decreasing


def test_zero_duration_bottlenecks(workflow_data):
    data = workflow_data.copy()
    data["duration_hours"] = 0.0
    data["end_time"] = data["start_time"]
    data["sla_breached"] = False

    result = identify_bottlenecks(data)

    assert (result["duration_share_pct"] == 0).all()
