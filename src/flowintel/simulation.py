"""Simulate potential workflow performance improvements."""

import math

import pandas as pd

from flowintel.analytics import calculate_kpis


def simulate_improvement(
    data: pd.DataFrame,
    stage: str,
    reduction_pct: float,
) -> dict:
    """Estimate the impact of reducing a stage's duration."""
    if not math.isfinite(reduction_pct) or not 0 <= reduction_pct <= 100:
        raise ValueError("Reduction percentage must be between 0 and 100.")

    stage = stage.strip()

    mask = data["stage"].str.casefold() == stage.casefold()

    if not mask.any():
        raise ValueError(f"Unknown workflow stage: {stage}")

    original = calculate_kpis(data)
    simulated = data.copy()

    simulated.loc[mask, "duration_hours"] = simulated.loc[mask, "duration_hours"] * (
        1 - reduction_pct / 100
    )

    simulated["sla_breached"] = simulated["duration_hours"] > simulated["sla_hours"]

    projected = calculate_kpis(simulated)

    hours_saved = original["total_duration_hours"] - projected["total_duration_hours"]

    original_hours = original["total_duration_hours"]

    improvement_pct = hours_saved / original_hours * 100 if original_hours > 0 else 0.0

    return {
        "stage": str(data.loc[mask, "stage"].iloc[0]),
        "reduction_pct": float(reduction_pct),
        "affected_records": int(mask.sum()),
        "original_total_hours": original_hours,
        "projected_total_hours": projected["total_duration_hours"],
        "hours_saved": hours_saved,
        "overall_improvement_pct": improvement_pct,
        "original_average_request_hours": original["average_request_hours"],
        "projected_average_request_hours": projected["average_request_hours"],
        "original_sla_breach_rate": original["sla_breach_rate"],
        "projected_sla_breach_rate": projected["sla_breach_rate"],
        "sla_breaches_prevented": (
            original["total_sla_breaches"] - projected["total_sla_breaches"]
        ),
    }
