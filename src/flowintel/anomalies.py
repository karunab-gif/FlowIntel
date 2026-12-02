"""Detect unusually long workflow stage durations."""

import pandas as pd


def detect_anomalies(data: pd.DataFrame) -> pd.DataFrame:
    """Detect unusually long durations using the IQR method."""
    results = []

    for stage, group in data.groupby("stage"):
        if len(group) < 4:
            continue

        q1 = group["duration_hours"].quantile(0.25)
        q3 = group["duration_hours"].quantile(0.75)

        iqr = q3 - q1
        upper_bound = q3 + 1.5 * iqr

        anomalies = group[group["duration_hours"] > upper_bound].copy()

        if anomalies.empty:
            continue

        anomalies["anomaly_threshold_hours"] = float(upper_bound)
        anomalies["excess_hours"] = anomalies["duration_hours"] - upper_bound
        anomalies["anomaly_reason"] = f"Unusually long duration for {stage}"

        results.append(anomalies)

    if not results:
        return data.iloc[0:0].assign(
            anomaly_threshold_hours=pd.Series(dtype="float64"),
            excess_hours=pd.Series(dtype="float64"),
            anomaly_reason=pd.Series(dtype="string"),
        )

    return (
        pd.concat(results, ignore_index=True)
        .sort_values("excess_hours", ascending=False)
        .reset_index(drop=True)
    )
