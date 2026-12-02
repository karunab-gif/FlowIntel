"""Generate business workflow reports and visualizations."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from flowintel.analytics import (
    analyze_departments,
    analyze_stages,
    calculate_kpis,
    identify_bottlenecks,
)
from flowintel.anomalies import detect_anomalies


def generate_charts(
    data: pd.DataFrame,
    output_dir: str | Path,
) -> list[Path]:
    """Generate workflow performance charts."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    stages = analyze_stages(data)
    departments = analyze_departments(data)
    kpis = calculate_kpis(data)

    paths = []

    # Chart 1: Average duration by stage
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.barh(
        stages["stage"],
        stages["average_hours"],
        color="#2563EB",
    )
    ax.invert_yaxis()
    ax.set_title("Average Workflow Stage Duration")
    ax.set_xlabel("Average duration (hours)")
    ax.grid(axis="x", alpha=0.2)

    fig.tight_layout()

    path = output / "stage_duration.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    paths.append(path)

    # Chart 2: SLA compliance
    fig, ax = plt.subplots(figsize=(7, 7))

    breaches = kpis["total_sla_breaches"]
    compliant = kpis["total_records"] - breaches

    ax.pie(
        [compliant, breaches],
        labels=["Compliant", "Breached"],
        autopct="%1.1f%%",
        colors=["#16A34A", "#DC2626"],
        startangle=90,
        wedgeprops={"width": 0.45},
    )
    ax.set_title("Workflow SLA Compliance")

    fig.tight_layout()

    path = output / "sla_compliance.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    paths.append(path)

    # Chart 3: Department SLA breach rates
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.bar(
        departments["department"],
        departments["sla_breach_rate"],
        color="#D97706",
    )
    ax.set_title("SLA Breach Rate by Department")
    ax.set_ylabel("SLA breach rate (%)")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", alpha=0.2)

    plt.setp(
        ax.get_xticklabels(),
        rotation=30,
        ha="right",
    )

    fig.tight_layout()

    path = output / "department_performance.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    paths.append(path)

    return paths


def generate_report(
    data: pd.DataFrame,
    output_dir: str | Path,
) -> list[Path]:
    """Export workflow analytics and business reports."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    kpis = calculate_kpis(data)
    stages = analyze_stages(data)
    departments = analyze_departments(data)
    bottlenecks = identify_bottlenecks(data)
    anomalies = detect_anomalies(data)

    paths = []

    # Export machine-readable KPI results
    path = output / "kpis.json"
    path.write_text(
        json.dumps(kpis, indent=4),
        encoding="utf-8",
    )
    paths.append(path)

    # Export detailed analytical tables
    tables = {
        "stage_analysis.csv": stages,
        "department_analysis.csv": departments,
        "bottlenecks.csv": bottlenecks,
        "anomalies.csv": anomalies,
    }

    for filename, table in tables.items():
        path = output / filename
        table.to_csv(path, index=False)
        paths.append(path)

    # Generate visualizations
    paths.extend(generate_charts(data, output))

    # Generate executive summary
    primary = bottlenecks.iloc[0]

    summary = f"""# FlowIntel Business Performance Report

## Executive Summary

- Total requests: {kpis["total_requests"]}
- Total workflow records: {kpis["total_records"]}
- Departments analyzed: {kpis["total_departments"]}
- Workflow stages: {kpis["total_stages"]}
- Total recorded stage duration: {kpis["total_duration_hours"]:.2f} hours
- Average summed request duration: {kpis["average_request_hours"]:.2f} hours
- SLA compliance rate: {kpis["sla_compliance_rate"]:.2f}%
- SLA breach rate: {kpis["sla_breach_rate"]:.2f}%
- Statistical anomalies: {len(anomalies)}

## Primary Bottleneck Candidate

- Stage: {primary["stage"]}
- Average duration: {primary["average_hours"]:.2f} hours
- Share of total duration: {primary["duration_share_pct"]:.2f}%
- SLA breach rate: {primary["sla_breach_rate"]:.2f}%

## Recommended Actions

1. Investigate the highest-duration workflow stage.
2. Review departments with elevated SLA breach rates.
3. Examine flagged anomalies for potential operational issues.
4. Evaluate process improvements using what-if simulation.

## Visualizations

![Stage Duration](stage_duration.png)

![SLA Compliance](sla_compliance.png)

![Department Performance](department_performance.png)

## Limitations

- Bottleneck rankings identify investigation candidates, not proven causes.
- Durations represent elapsed stage time, not employee labor hours.
- Summed request durations may differ from end-to-end elapsed time.
- Statistical anomalies require further investigation.
- Results depend on the accuracy and completeness of the input data.
"""

    path = output / "executive_summary.md"
    path.write_text(summary, encoding="utf-8")
    paths.append(path)

    return paths
