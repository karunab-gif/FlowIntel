"""Tests for business report generation."""

import json
from pathlib import Path

import pandas as pd
import pytest

from flowintel.data_loader import load_workflow
from flowintel.reporting import generate_charts, generate_report


@pytest.fixture
def workflow_data():
    """Load the sample workflow dataset."""
    path = Path(__file__).resolve().parents[1] / "data" / "sample_workflow.csv"
    return load_workflow(path)


@pytest.fixture
def report_dir(workflow_data, tmp_path):
    """Generate reports in a temporary directory."""
    output = tmp_path / "reports"
    generate_report(workflow_data, output)
    return output


def test_generate_all_report_files(report_dir):
    expected = {
        "kpis.json",
        "stage_analysis.csv",
        "department_analysis.csv",
        "bottlenecks.csv",
        "anomalies.csv",
        "stage_duration.png",
        "sla_compliance.png",
        "department_performance.png",
        "executive_summary.md",
    }

    actual = {path.name for path in report_dir.iterdir()}

    assert actual == expected


def test_kpi_json_content(report_dir):
    path = report_dir / "kpis.json"
    result = json.loads(path.read_text(encoding="utf-8"))

    assert result["total_requests"] == 5
    assert result["total_records"] == 20
    assert result["sla_compliance_rate"] == pytest.approx(75.0)
    assert result["total_duration_hours"] == pytest.approx(138.0)


def test_stage_csv_content(report_dir):
    result = pd.read_csv(report_dir / "stage_analysis.csv")

    assert len(result) == 4
    assert result.iloc[0]["stage"] == "Approval"
    assert result.iloc[0]["average_hours"] == pytest.approx(19.6)


def test_anomaly_csv_content(report_dir):
    result = pd.read_csv(report_dir / "anomalies.csv")

    assert len(result) == 1
    assert result.iloc[0]["request_id"] == "REQ002"
    assert result.iloc[0]["stage"] == "Intake"


def test_executive_summary_content(report_dir):
    summary = (report_dir / "executive_summary.md").read_text(encoding="utf-8")

    assert "FlowIntel Business Performance Report" in summary
    assert "Executive Summary" in summary
    assert "Approval" in summary
    assert "75.00%" in summary
    assert "Limitations" in summary


def test_generate_charts(workflow_data, tmp_path):
    paths = generate_charts(workflow_data, tmp_path)

    assert len(paths) == 3

    for path in paths:
        assert path.exists()
        assert path.suffix == ".png"
        assert path.stat().st_size > 0
        assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_report_files_not_empty(report_dir):
    for path in report_dir.iterdir():
        assert path.stat().st_size > 0


def test_report_preserves_original_data(workflow_data, tmp_path):
    original = workflow_data.copy(deep=True)

    generate_report(workflow_data, tmp_path)

    pd.testing.assert_frame_equal(workflow_data, original)
