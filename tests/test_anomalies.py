"""Tests for statistical workflow anomaly detection."""

import pandas as pd
import pytest

from flowintel.anomalies import detect_anomalies


def make_data(durations):
    """Create workflow records with specified durations."""
    return pd.DataFrame(
        {
            "request_id": [f"REQ{i:03d}" for i in range(len(durations))],
            "stage": ["Approval"] * len(durations),
            "duration_hours": durations,
        }
    )


def test_detect_long_duration():
    data = make_data([2, 3, 3, 4, 25])
    result = detect_anomalies(data)

    assert len(result) == 1
    assert result.iloc[0]["duration_hours"] == 25
    assert result.iloc[0]["anomaly_threshold_hours"] == pytest.approx(5.5)
    assert result.iloc[0]["excess_hours"] == pytest.approx(19.5)


def test_no_anomalies():
    data = make_data([2, 3, 3, 4, 5])
    result = detect_anomalies(data)

    assert result.empty
    assert "anomaly_reason" in result.columns


def test_insufficient_records():
    data = make_data([2, 3, 100])
    result = detect_anomalies(data)

    assert result.empty


def test_identical_durations():
    data = make_data([5, 5, 5, 5, 5])
    result = detect_anomalies(data)

    assert result.empty


def test_zero_iqr_with_outlier():
    data = make_data([1, 1, 1, 1, 2])
    result = detect_anomalies(data)

    assert len(result) == 1
    assert result.iloc[0]["duration_hours"] == 2


def test_original_data_unchanged():
    data = make_data([2, 3, 3, 4, 25])
    original = data.copy(deep=True)

    detect_anomalies(data)

    pd.testing.assert_frame_equal(data, original)
