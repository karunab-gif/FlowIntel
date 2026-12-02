"""Command-line interface for FlowIntel."""

import argparse
import sys

from flowintel.analytics import (
    analyze_departments,
    analyze_stages,
    calculate_kpis,
    identify_bottlenecks,
)
from flowintel.anomalies import detect_anomalies
from flowintel.data_loader import load_workflow
from flowintel.reporting import generate_report
from flowintel.simulation import simulate_improvement


def build_parser() -> argparse.ArgumentParser:
    """Configure available command-line commands."""
    parser = argparse.ArgumentParser(
        prog="flowintel",
        description=("Business process intelligence and optimization tool."),
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    descriptions = {
        "validate": "Validate a workflow CSV dataset.",
        "analyze": "Analyze business workflow performance.",
        "bottlenecks": "Identify workflow bottleneck candidates.",
        "anomalies": "Detect unusually long workflow durations.",
        "simulate": "Simulate potential process improvements.",
        "report": "Generate business reports and visualizations.",
    }

    for name, description in descriptions.items():
        command = commands.add_parser(
            name,
            help=description,
            description=description,
        )

        command.add_argument(
            "file",
            help="Path to the workflow CSV file.",
        )

        if name == "simulate":
            command.add_argument(
                "--stage",
                required=True,
                help="Workflow stage to improve.",
            )
            command.add_argument(
                "--reduction",
                required=True,
                type=float,
                help="Percentage duration reduction (0-100).",
            )

        if name == "report":
            command.add_argument(
                "--output",
                default="reports",
                help="Output directory (default: reports).",
            )

    return parser


def print_metrics(metrics: dict) -> None:
    """Display dictionary values in a readable format."""
    for key, value in metrics.items():
        label = key.replace("_", " ").capitalize()

        if isinstance(value, float):
            print(f"{label}: {value:.2f}")
        else:
            print(f"{label}: {value}")


def main(argv: list[str] | None = None) -> int:
    """Run the FlowIntel command-line application."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        data = load_workflow(args.file)

        if args.command == "validate":
            print("Workflow dataset is valid.")
            print(f"Records: {len(data)}")
            print(f"Requests: {data['request_id'].nunique()}")
            print(f"Departments: {data['department'].nunique()}")
            print(f"Stages: {data['stage'].nunique()}")

        elif args.command == "analyze":
            print("\nFLOWINTEL BUSINESS PERFORMANCE ANALYSIS")
            print("=" * 45)

            print("\nOverall Performance")
            print_metrics(calculate_kpis(data))

            print("\nWorkflow Stage Performance")
            print(analyze_stages(data).round(2).to_string(index=False))

            print("\nDepartment Performance")
            print(analyze_departments(data).round(2).to_string(index=False))

        elif args.command == "bottlenecks":
            print("\nWORKFLOW BOTTLENECK ANALYSIS")
            print("=" * 45)

            result = identify_bottlenecks(data)

            print(result.round(2).to_string(index=False))
            print(f"\nPrimary bottleneck candidate: {result.iloc[0]['stage']}")
            print("Rankings identify investigation candidates, not proven root causes.")

        elif args.command == "anomalies":
            print("\nWORKFLOW ANOMALY DETECTION")
            print("=" * 45)

            result = detect_anomalies(data)

            if result.empty:
                print("No statistical anomalies detected.")
            else:
                columns = [
                    "request_id",
                    "department",
                    "stage",
                    "duration_hours",
                    "anomaly_threshold_hours",
                    "excess_hours",
                ]

                print(result[columns].round(2).to_string(index=False))

            print(f"\nTotal anomalies: {len(result)}")

        elif args.command == "simulate":
            print("\nWORKFLOW IMPROVEMENT SIMULATION")
            print("=" * 45)

            result = simulate_improvement(
                data,
                args.stage,
                args.reduction,
            )

            print_metrics(result)

            print(
                "\nResults are hypothetical projections, "
                "not guaranteed operational savings."
            )

        elif args.command == "report":
            paths = generate_report(data, args.output)

            print("\nBUSINESS REPORT GENERATED")
            print("=" * 45)

            for path in paths:
                print(path)

            print(f"\nTotal files generated: {len(paths)}")

        return 0

    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
