# Task 4 — Validate Dashboard

## Project purpose
This task validates a dashboard for a **simulated IoT energy-monitoring project**. It compares displayed dashboard values with the supplied source data and checks whether old readings are identified as stale. The supplied records are fictional practice data, not readings from physical sensors or a real customer.

## Input files
- `practice-data.csv` — supplied 160-row source dataset.
- `data-dictionary.csv` — definitions and units for the five fields.
- `mock-input.json` — supplied JSON-form copy of the practice readings.
- `validation-template.csv` — supplied validation record template.

Fields retained without renaming: `timestamp`, `sensor_id`, `watts`, `voltage`, `status`.

## Tools
- Python 3 (standard library only)
- Python IDLE
- A web browser to open `dashboard.html`

## Setup and run (Python IDLE)
1. Extract the complete Task 4 folder.
2. Open `src/build_dashboard.py` in IDLE.
3. Choose **Run → Run Module** (or press F5). This creates `dashboard_data.csv` and `dashboard.html` in the project folder.
4. Open `dashboard.html` in Chrome or another browser.
5. To run QA tests, open `tests/test_dashboard_qa.py` in IDLE and press F5. The tests require the dashboard data created in step 3.
6. Save screenshots of the dashboard and the test output in `evidence/`.

## Dashboard QA rules
- **Value comparison:** timestamp, sensor ID, watts and voltage displayed by the dashboard must match the corresponding source row.
- **Stale reading:** a reading is labelled STALE when it is more than 2 hours older than the newest timestamp in this fixed practice dataset. This uses the dataset's newest timestamp as a fixed reference time so results are repeatable; it does not use the computer's live clock.
- **Constraint for negative test:** watts must be zero or greater. Negative watts are rejected as an invalid test input.

## Validation cases
See `validation-template.csv`. The automated tests cover:
1. Normal case — displayed values match source data.
2. Empty input — empty readings are rejected.
3. Constraint violation — negative watts violate the documented non-negative watts rule.
4. Stale reading — an old timestamp is flagged; a recent timestamp is not.

Record actual observed results and screenshot filenames after running the tests. Do not claim a test passed unless the IDLE output confirms it.

## Original-to-output workflow
`practice-data.csv` → `src/build_dashboard.py` → `dashboard_data.csv` + `dashboard.html` → browser review + `tests/test_dashboard_qa.py` → evidence.

## Assumptions and limitations
- All inputs are synthetic educational practice data.
- The 2-hour stale threshold is a documented QA assumption for this exercise; it was not supplied as a business requirement.
- The reference time is the newest timestamp in the static dataset. A live system should use a trusted current time and account for clock/time-zone differences.
- This is a local static HTML dashboard, not a live IoT feed. No hardware, production systems, external accounts, APIs or notifications are used.
- The HTML file displays data embedded when the Python build script runs. Re-run the script after changing the source CSV.

## Submission checklist
- [ ] Run the build script successfully.
- [ ] Open the dashboard in a browser and compare several displayed rows against `practice-data.csv`.
- [ ] Run all QA tests in IDLE and capture readable evidence.
- [ ] Update `validation-template.csv` with actual observed results and evidence filenames.
- [ ] Keep the original input, output CSV, dashboard, source code, README and evidence together.
