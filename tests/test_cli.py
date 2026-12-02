"""Integration tests for the FlowIntel command-line interface."""

import subprocess
import sys
from pathlib import Path

import pytest

from flowintel.cli import main


@pytest.fixture
def sample_file():
    """Return the sample workflow dataset path."""
    return str(Path(__file__).resolve().parents[1] / "data" / "sample_workflow.csv")


def test_help_menu(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--help"])

    assert error.value.code == 0

    output = capsys.readouterr().out

    for command in [
        "validate",
        "analyze",
        "bottlenecks",
        "anomalies",
        "simulate",
        "report",
    ]:
        assert command in output


def test_validate_command(sample_file, capsys):
    result = main(["validate", sample_file])
    output = capsys.readouterr().out

    assert result == 0
    assert "Workflow dataset is valid." in output
    assert "Records: 20" in output
    assert "Requests: 5" in output


def test_analyze_command(sample_file, capsys):
    result = main(["analyze", sample_file])
    output = capsys.readouterr().out

    assert result == 0
    assert "Total duration hours: 138.00" in output
    assert "Sla compliance rate: 75.00" in output
    assert "Department Performance" in output


def test_bottlenecks_command(sample_file, capsys):
    result = main(["bottlenecks", sample_file])
    output = capsys.readouterr().out

    assert result == 0
    assert "Primary bottleneck candidate: Approval" in output


def test_anomalies_command(sample_file, capsys):
    result = main(["anomalies", sample_file])
    output = capsys.readouterr().out

    assert result == 0
    assert "REQ002" in output
    assert "Total anomalies: 1" in output


def test_simulate_command(sample_file, capsys):
    result = main(
        [
            "simulate",
            sample_file,
            "--stage",
            "Approval",
            "--reduction",
            "30",
        ]
    )
    output = capsys.readouterr().out

    assert result == 0
    assert "Hours saved: 29.40" in output
    assert "Overall improvement pct: 21.30" in output
    assert "Projected total hours: 108.60" in output


def test_report_command(sample_file, tmp_path, capsys):
    output_dir = tmp_path / "reports"

    result = main(
        [
            "report",
            sample_file,
            "--output",
            str(output_dir),
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Total files generated: 9" in output
    assert len(list(output_dir.iterdir())) == 9
    assert (output_dir / "executive_summary.md").exists()


def test_missing_file(tmp_path, capsys):
    missing = tmp_path / "missing.csv"

    result = main(["validate", str(missing)])
    output = capsys.readouterr().err

    assert result == 1
    assert "Error:" in output
    assert "File not found" in output


def test_invalid_reduction(sample_file, capsys):
    result = main(
        [
            "simulate",
            sample_file,
            "--stage",
            "Approval",
            "--reduction",
            "150",
        ]
    )

    output = capsys.readouterr().err

    assert result == 1
    assert "Reduction percentage must be between" in output


def test_unknown_stage(sample_file, capsys):
    result = main(
        [
            "simulate",
            sample_file,
            "--stage",
            "Unknown",
            "--reduction",
            "30",
        ]
    )

    output = capsys.readouterr().err

    assert result == 1
    assert "Unknown workflow stage" in output


def test_missing_required_arguments(sample_file):
    with pytest.raises(SystemExit) as error:
        main(["simulate", sample_file])

    assert error.value.code == 2


def test_invalid_command():
    with pytest.raises(SystemExit) as error:
        main(["unknown"])

    assert error.value.code == 2


def test_cli_subprocess(sample_file):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "flowintel.cli",
            "validate",
            sample_file,
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )

    assert result.returncode == 0
    assert "Workflow dataset is valid." in result.stdout
    assert result.stderr == ""
