
# FlowIntel — Business Process Intelligence & Optimization

[![FlowIntel CI](https://github.com/karunab-gif/FlowIntel/actions/workflows/ci.yml/badge.svg)](https://github.com/karunab-gif/FlowIntel/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

FlowIntel is a Python-based command-line application designed to help organizations analyze operational workflows, identify potential bottlenecks, monitor service-level agreement (SLA) compliance, and evaluate process improvement opportunities.

The application transforms workflow CSV data into actionable business insights through performance metrics, departmental comparisons, statistical anomaly detection, what-if simulation, and automated reporting. Its flexible input structure supports use cases across IT service management, human resources, finance, customer support, and other business operations.

## Key Features

- Workflow data validation and error handling
- Business key performance indicator (KPI) analysis
- Department and workflow stage performance comparisons
- Bottleneck candidate identification
- SLA compliance and breach monitoring
- Statistical anomaly detection using the IQR method
- What-if process improvement simulation
- Automated business reports and visualizations
- CSV, JSON, Markdown, and PNG exports
- 61 automated tests and continuous integration

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| pandas | Data processing and analytics |
| Matplotlib | Data visualization |
| argparse | Command-line interface |
| pytest | Automated testing |
| Ruff | Code quality and formatting |
| uv | Dependency and environment management |
| GitHub Actions | Continuous integration |

## Installation

### Prerequisites

- Git
- Python 3.12 or a compatible Python version
- uv package manager

Install uv using the instructions at:
https://docs.astral.sh/uv/getting-started/installation/

Clone the repository:

```bash
git clone https://github.com/karunab-gif/FlowIntel.git
cd FlowIntel
```

Install project dependencies:

```bash
uv sync --locked
```

Verify the installation:

```bash
uv run flowintel --help
```

## Available Commands

| Command | Description |
|---|---|
| validate | Validate workflow input data |
| analyze | Calculate business performance metrics |
| bottlenecks | Rank potential workflow bottlenecks |
| anomalies | Detect unusually long stage durations |
| simulate | Evaluate hypothetical process improvements |
| report | Generate reports and visualizations |

## Input Data Format

FlowIntel accepts CSV files containing the following columns:

| Column | Description |
|---|---|
| request_id | Unique identifier for a business request |
| department | Department responsible for the record |
| stage | Workflow stage name |
| start_time | Stage start timestamp |
| end_time | Stage end timestamp |
| sla_hours | Maximum permitted stage duration in hours |

Example:

```csv
request_id,department,stage,start_time,end_time,sla_hours
REQ001,IT,Intake,2026-11-02 08:00,2026-11-02 09:00,2
REQ001,IT,Review,2026-11-02 09:00,2026-11-02 12:00,4
REQ001,IT,Approval,2026-11-02 12:00,2026-11-03 08:00,8
```

The repository includes a synthetic demonstration dataset at
`data/sample_workflow.csv`.

It contains 20 workflow records, five requests, three departments,
and four workflow stages. It does not contain confidential
organizational information.

## Usage Examples

### Example 1: Analyze Business Performance

A business analyst wants to evaluate operational efficiency
and SLA compliance.

```bash
uv run flowintel validate data/sample_workflow.csv
uv run flowintel analyze data/sample_workflow.csv
```

Selected expected results:

```text
Total requests: 5
Total records: 20
Total departments: 3
Total stages: 4
Total duration hours: 138.00
Average request hours: 27.60
Total sla breaches: 5
Sla breach rate: 25.00
Sla compliance rate: 75.00
```

### Example 2: Investigate Operational Bottlenecks

An operations manager wants to identify slow workflow stages
and unusual records.

```bash
uv run flowintel bottlenecks data/sample_workflow.csv
uv run flowintel anomalies data/sample_workflow.csv
```

Selected expected results:

```text
Primary bottleneck candidate: Approval
Total anomalies: 1
```

The Approval stage averages 19.60 hours and accounts for
71.01% of total recorded stage duration.

### Example 3: Evaluate Process Improvements

A process improvement team wants to estimate the impact
of reducing approval durations by 30%.

```bash
uv run flowintel simulate data/sample_workflow.csv --stage Approval --reduction 30
```

Selected expected results:

```text
Original total hours: 138.00
Projected total hours: 108.60
Hours saved: 29.40
Overall improvement pct: 21.30
```

Generate a complete business report:

```bash
uv run flowintel report data/sample_workflow.csv --output reports
```

Expected result:

```text
Total files generated: 9
```

## Report Outputs

| File | Description |
|---|---|
| executive_summary.md | Business performance summary |
| kpis.json | Machine-readable performance metrics |
| stage_analysis.csv | Workflow stage analysis |
| department_analysis.csv | Department performance |
| bottlenecks.csv | Bottleneck rankings |
| anomalies.csv | Statistical anomalies |
| stage_duration.png | Average stage duration chart |
| sla_compliance.png | SLA compliance chart |
| department_performance.png | Department breach rate chart |

Generated reports are excluded from Git version control by
default to reduce the risk of publishing confidential data.

Existing report files with matching names are overwritten
when reports are regenerated.

## Sample Business Insights

The synthetic demonstration dataset produces the following results:

| Performance Indicator | Result |
|---|---:|
| Total requests | 5 |
| Total workflow records | 20 |
| Total recorded stage duration | 138 hours |
| Average summed request duration | 27.60 hours |
| SLA compliance rate | 75% |
| Primary bottleneck candidate | Approval |
| Approval share of total duration | 71.01% |
| Statistical anomalies | 1 |
| Projected duration reduction in the 30% approval scenario | 21.30% |

These results demonstrate how workflow analytics can support
operational investigation and process improvement decisions.

## Project Structure

```text
FlowIntel/
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   └── sample_workflow.csv
├── src/
│   └── flowintel/
│       ├── __init__.py
│       ├── analytics.py
│       ├── anomalies.py
│       ├── cli.py
│       ├── data_loader.py
│       ├── reporting.py
│       └── simulation.py
├── tests/
│   ├── test_analytics.py
│   ├── test_anomalies.py
│   ├── test_cli.py
│   ├── test_data_loader.py
│   ├── test_reporting.py
│   └── test_simulation.py
├── .gitignore
├── pyproject.toml
├── uv.lock
├── LICENSE
├── AGENTS.md
├── AI_USAGE.md
└── README.md
```

## Testing and Code Quality

Run all automated tests:

```bash
uv run pytest -v
```

Run code quality checks:

```bash
uv run ruff check .
```

Verify code formatting:

```bash
uv run ruff format --check .
```

The project includes 61 automated tests covering data
validation, analytics, anomaly detection, simulation,
report generation, and CLI integration.

GitHub Actions automatically runs tests and code quality
checks on pushes and pull requests targeting the main branch.

## Limitations

- The demonstration dataset is synthetic and does not establish
  real-world organizational performance.
- Durations represent elapsed stage time rather than employee
  labor hours or business operating hours.
- Summed stage durations may differ from end-to-end request
  durations when stages overlap or contain gaps.
- Timestamps without timezone information are treated as UTC.
- Bottleneck rankings identify investigation candidates rather
  than proven root causes.
- IQR-based anomaly detection may be unreliable with small
  datasets. Groups with fewer than four records are excluded.
- What-if simulations assume proportional duration reductions
  without modeling implementation costs or downstream dependencies.
- Projected time reductions are not guaranteed financial savings.

## Future Enhancements

- Interactive business intelligence dashboards
- Database integration
- Larger workflow datasets
- Advanced process mining capabilities
- Predictive workflow analytics

## Author

Karuna Bhattarai

University of Cincinnati

## License

This project is licensed under the MIT License.
See the LICENSE file for details.
