
# FlowIntel Development Guidelines

## Project Purpose

FlowIntel is a Python command-line application for business
workflow analysis, SLA monitoring, bottleneck identification,
statistical anomaly detection, process improvement simulation,
and automated reporting.

Maintain the application as a reliable, modular, and
industry-independent business analytics tool.

## Development Environment

- Python 3.12
- uv for dependency and environment management
- pandas for data processing
- Matplotlib for visualization
- pytest for automated testing
- Ruff for linting and formatting

## Project Setup

Install dependencies:

```bash
uv sync --locked
```

Verify the application:

```bash
uv run flowintel --help
```

## Running the Application

Use the included synthetic dataset for development:

```bash
uv run flowintel validate data/sample_workflow.csv
uv run flowintel analyze data/sample_workflow.csv
uv run flowintel bottlenecks data/sample_workflow.csv
uv run flowintel anomalies data/sample_workflow.csv
uv run flowintel simulate data/sample_workflow.csv --stage Approval --reduction 30
uv run flowintel report data/sample_workflow.csv --output reports
```

## Repository Organization

- `src/flowintel/data_loader.py`: CSV loading and validation.
- `src/flowintel/analytics.py`: Business KPIs, departmental
  analysis, stage analysis, and bottleneck rankings.
- `src/flowintel/anomalies.py`: Statistical anomaly detection.
- `src/flowintel/simulation.py`: What-if improvement scenarios.
- `src/flowintel/reporting.py`: Report and chart generation.
- `src/flowintel/cli.py`: Command-line interface.
- `tests/`: Automated unit and integration tests.
- `data/`: Synthetic demonstration datasets.
- `.github/workflows/ci.yml`: Continuous integration.
- `pyproject.toml`: Project configuration and dependencies.
- `uv.lock`: Locked dependency versions.

## Coding Standards

- Follow PEP 8 and existing project conventions.
- Use descriptive function and variable names.
- Include docstrings for public functions.
- Use type annotations where practical.
- Keep functions focused on a single responsibility.
- Separate analytical logic from command-line presentation.
- Avoid unnecessary dependencies and duplicated code.
- Provide clear and actionable error messages.
- Preserve original input data during analytical operations.

## Testing Requirements

Run all tests before committing changes:

```bash
uv run pytest -v
```

Run linting and formatting checks:

```bash
uv run ruff check .
uv run ruff format --check .
```

Add meaningful tests whenever functionality is introduced
or modified.

Cover normal inputs, invalid inputs, boundary conditions,
and expected error handling.

Use temporary directories for report-generation tests.

Do not remove or weaken existing tests merely to make
continuous integration pass.

## Data and Business Rules

Preserve the required CSV columns:

- request_id
- department
- stage
- start_time
- end_time
- sla_hours

Maintain the following analytical conventions:

- Stage duration is measured in elapsed hours.
- An SLA breach occurs when duration exceeds sla_hours.
- Duration equal to the SLA limit is compliant.
- Bottleneck rankings represent investigation candidates.
- Statistical anomalies are not automatically SLA breaches.
- Simulations represent hypothetical improvements.
- Summed stage durations are not necessarily end-to-end
  request durations.

Do not present simulated improvements as verified
organizational or financial savings.

## Protected Project Behavior

Do not change the following without explicit approval:

- Required input CSV schema.
- Existing command names and required arguments.
- Established KPI calculation definitions.
- SLA breach calculation rules.
- Public report filenames and output formats.
- Dependency management through uv.
- Automated testing and continuous integration requirements.

If a breaking change is necessary, update the relevant tests
and documentation and explain the reason for the change.

## Data Privacy

Use synthetic, public, or properly authorized datasets.

Do not commit confidential business records, personal
information, credentials, or generated reports containing
sensitive information.

The reports directory is excluded from Git by default.

## Git and Documentation

- Make small, meaningful commits.
- Use descriptive commit messages.
- Keep README.md synchronized with application behavior.
- Run tests and quality checks before pushing changes.
- Verify GitHub Actions after pushing to the main branch.
- Document significant assumptions and limitations.

## Definition of Done

A change is complete when:

1. The intended functionality works correctly.
2. Relevant automated tests pass.
3. Ruff linting and formatting checks pass.
4. Existing application behavior remains compatible.
5. Documentation reflects the change.
6. GitHub Actions completes successfully.
