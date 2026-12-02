"""Calculate business workflow performance metrics."""

import pandas as pd


def calculate_kpis(data: pd.DataFrame) -> dict:
    """Calculate overall workflow performance indicators."""
    total_records = len(data)
    total_requests = data["request_id"].nunique()
    total_breaches = int(data["sla_breached"].sum())

    request_durations = data.groupby("request_id")["duration_hours"].sum()

    return {
        "total_requests": int(total_requests),
        "total_records": total_records,
        "total_departments": int(data["department"].nunique()),
        "total_stages": int(data["stage"].nunique()),
        "total_duration_hours": float(data["duration_hours"].sum()),
        "average_stage_hours": float(data["duration_hours"].mean()),
        "average_request_hours": float(request_durations.mean()),
        "median_request_hours": float(request_durations.median()),
        "total_sla_breaches": total_breaches,
        "sla_breach_rate": total_breaches / total_records * 100,
        "sla_compliance_rate": ((total_records - total_breaches) / total_records * 100),
    }


def analyze_stages(data: pd.DataFrame) -> pd.DataFrame:
    """Summarize performance for each workflow stage."""
    summary = (
        data.groupby("stage")
        .agg(
            record_count=("request_id", "size"),
            average_hours=("duration_hours", "mean"),
            median_hours=("duration_hours", "median"),
            total_hours=("duration_hours", "sum"),
            maximum_hours=("duration_hours", "max"),
            sla_breaches=("sla_breached", "sum"),
        )
        .reset_index()
    )

    summary["sla_breach_rate"] = summary["sla_breaches"] / summary["record_count"] * 100

    return summary.sort_values("average_hours", ascending=False).reset_index(drop=True)


def analyze_departments(data: pd.DataFrame) -> pd.DataFrame:
    """Compare workflow performance across departments."""
    summary = (
        data.groupby("department")
        .agg(
            total_requests=("request_id", "nunique"),
            record_count=("request_id", "size"),
            average_hours=("duration_hours", "mean"),
            total_hours=("duration_hours", "sum"),
            sla_breaches=("sla_breached", "sum"),
        )
        .reset_index()
    )

    summary["sla_breach_rate"] = summary["sla_breaches"] / summary["record_count"] * 100

    return summary.sort_values("sla_breach_rate", ascending=False).reset_index(
        drop=True
    )


def identify_bottlenecks(data: pd.DataFrame) -> pd.DataFrame:
    """Rank workflow stages by average duration."""
    stages = analyze_stages(data)

    total_hours = stages["total_hours"].sum()

    if total_hours > 0:
        stages["duration_share_pct"] = stages["total_hours"] / total_hours * 100
    else:
        stages["duration_share_pct"] = 0.0

    stages.insert(0, "rank", range(1, len(stages) + 1))

    return stages
