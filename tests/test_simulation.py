"""Tests for workflow improvement simulation."""

from pathlib import Path

import pandas as pd
import pytest

from flowintel.data_loader import load_workflow
from flowintel.simulation import simulate_improvement


@pytest.fixture
def workflow_data():
    """Load the sample workflow dataset."""
    path = Path(__file__).resolve().parents[1] / "data" / "sample_workflow.csv"
    return load_workflow(path)


def test_thirty_percent_reduction(workflow_data):
    result = simulate_improvement(workflow_data, "Approval", 30)

    assert result["affected_records"] == 5
    assert result["original_total_hours"] == pytest.approx(138.0)
    assert result["projected_total_hours"] == pytest.approx(108.6)
    assert result["hours_saved"] == pytest.approx(29.4)
    assert result["overall_improvement_pct"] == pytest.approx(29.4 / 138 * 100)


def test_zero_percent_reduction(workflow_data):
    result = simulate_improvement(workflow_data, "Approval", 0)

    assert result["hours_saved"] == pytest.approx(0)
    assert result["projected_total_hours"] == pytest.approx(138)


def test_full_reduction(workflow_data):
    result = simulate_improvement(workflow_data, "Approval", 100)

    assert result["hours_saved"] == pytest.approx(98)
    assert result["projected_total_hours"] == pytest.approx(40)
    assert result["sla_breaches_prevented"] == 4
    assert result["projected_sla_breach_rate"] == pytest.approx(5)


def test_case_insensitive_stage(workflow_data):
    result = simulate_improvement(workflow_data, "approval", 30)

    assert result["stage"] == "Approval"
    assert result["hours_saved"] == pytest.approx(29.4)


def test_unknown_stage(workflow_data):
    with pytest.raises(ValueError, match="Unknown workflow stage"):
        simulate_improvement(workflow_data, "Unknown", 30)


@pytest.mark.parametrize("reduction", [-10, 101, float("inf"), float("nan")])
def test_invalid_reduction(workflow_data, reduction):
    with pytest.raises(ValueError, match="Reduction percentage must be between"):
        simulate_improvement(workflow_data, "Approval", reduction)


def test_original_data_unchanged(workflow_data):
    original = workflow_data.copy(deep=True)

    simulate_improvement(workflow_data, "Approval", 30)

    pd.testing.assert_frame_equal(workflow_data, original)


def test_sla_breach_reduction(workflow_data):
    result = simulate_improvement(workflow_data, "Approval", 70)

    assert result["sla_breaches_prevented"] == 4
    assert result["projected_sla_breach_rate"] == pytest.approx(5)
