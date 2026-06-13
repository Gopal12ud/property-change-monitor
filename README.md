Property Change Monitor
A Python tool for comparing two land parcel “snapshot” CSVs (7/12-style data) and generating a structured change report highlighting new, deleted, and updated parcels.

Overview
Land parcel records are often exported periodically as CSV snapshots from government portals or internal systems. Manually checking what changed between two dates (new plots, deleted plots, ownership/status changes) is slow and error-prone. This project implements a repeatable “snapshot diff” pipeline for land records.

Overview
snapshot_2024-01.csv:
P001, owner=Ram, status=active

snapshot_2024-03.csv:
P001, owner=Shyam, status=sold

=> updated_fields:
parcel_id=P001, owner_name: Ram -> Shyam
parcel_id=P001, status: active -> sold 


Given an old and a new snapshot, the tool:

Identifies parcels that were added, removed, or updated.

Produces an Excel report with separate sheets for new, deleted, and updated fields.

Adds a summary sheet and village-wise change statistics for quick review.

It is intentionally small and focused so it can serve as:

A portfolio project for data engineering / backend roles.

A prototype for land-tech / infra-tech change monitoring.

A teaching example for pandas + Excel + pytest.

Features
Loads two CSV snapshots of land parcels with a stable parcel_id key.

Normalizes columns like village, survey_no, gat_no, owner_name, area, unit, status.

Detects three types of differences:

New parcels – present only in the new snapshot.

Deleted parcels – present only in the old snapshot.

Updated parcels – same parcel_id but one or more fields changed.

Classifies field-level updates into change categories:

ownership_change (owner_name changed)

status_change (status changed)

area_change (area changed)

other_change (any other field change)

Generates an Excel report with:

summary sheet (global counts).

village_summary sheet (per-village change counts).

new_parcels, deleted_parcels, updated_fields sheets.

Includes pytest tests for core diff logic.

Tech Stack
Python 3.10+

pandas – CSV loading and diff logic.

openpyxl – Excel export and formatting.

pytest – automated tests.

Data Model
The sample snapshots follow a simplified 7/12-style schema:

parcel_id – synthetic unique ID (primary key).

village – village name.

survey_no – survey number.

gat_no – gat number (optional).

owner_name – owner or primary holder name.

area – land area (numeric).

unit – unit of area (acre or guntha in the generator).

status – state of the parcel (e.g. active, disputed, sold, under_acquisition).

The tool can be adapted to more complex schemas by extending the loader and differ logic.

Project Structure
text
Property Change Monitor/
├── README.md
├── requirements.txt
├── snapshot_generator.py
├── snapshot_2024-01.csv          # generated
├── snapshot_2024-03.csv          # generated
├── snapshot_2024-06.csv          # generated
├── changes_2024-03_vs_2024-01.xlsx   # generated
├── src/
│   ├── __init__.py
│   └── property_monitor/
│       ├── __init__.py
│       ├── loader.py
│       ├── differ.py
│       ├── report.py
│       └── main.py
└── tests/
    └── test_differ.py
Workflow
1. Generate synthetic snapshots
The repository includes a snapshot generator that creates three CSV files simulating different export dates.

bash
python snapshot_generator.py
This produces:

snapshot_2024-01.csv

snapshot_2024-03.csv

snapshot_2024-06.csv

Each successive snapshot adds new parcels, removes some parcels, and mutates ownership/status/area on a subset of existing parcels.

2. Load and normalize snapshots
loader.py is responsible for:

Loading CSVs with pandas.

Normalizing column names to lowercase.

Ensuring required columns exist.

Cleaning text fields (strip, string coercion).

Coercing area to numeric and parcel_id to a clean string key.

3. Diff logic
differ.py implements the core diff algorithm:

Build sets of parcel_id in old and new snapshots.

Determine:

new_only = new_ids − old_ids

deleted_only = old_ids − new_ids

common_ids = old_ids ∩ new_ids

For each common id, compare fields and emit one row per changed field with:

parcel_id

village

field_name

old_value

new_value

change_category (ownership_change, status_change, area_change, other_change).

The function returns a dictionary:

python
{
    "new":     <DataFrame of new parcels>,
    "deleted": <DataFrame of deleted parcels>,
    "changed": <DataFrame of field-level changes>,
}
4. Reporting
report.py turns the diff into a multi-sheet Excel file.

Sheets:

summary – one-row overview:

old_snapshot, new_snapshot (filenames)

Estimated total_old_rows_est, total_new_rows_est

new_parcels, deleted_parcels, updated_parcels, updated_fields

village_summary – per-village change counts:

village

new_parcels

deleted_parcels

updated_parcels

new_parcels – full rows present only in new snapshot.

deleted_parcels – full rows present only in old snapshot.

updated_fields – field-level change records including change_category.

Each sheet has bold headers, auto-sized columns, and filters enabled to make review easier.

Installation
Create and activate a virtual environment, then install dependencies.

bash
python -m venv .venv
Windows PowerShell:

powershell
.venv\Scripts\Activate
Install required packages:

bash
pip install -r requirements.txt
Running the Monitor
Using the generated snapshots:

bash
python -m src.property_monitor.main \
  --old snapshot_2024-01.csv \
  --new snapshot_2024-03.csv \
  --output changes_2024-03_vs_2024-01.xlsx
Example console output:

text
New parcels: 20
Deleted parcels: 10
Updated parcels: 14
Updated fields: 20
Report written to: changes_2024-03_vs_2024-01.xlsx
Open the Excel file to explore:

High-level change summary.

Village-wise change distribution.

Row-level and field-level differences.

You can point --old and --new to any real snapshot CSVs that follow the expected schema.

Running Tests
Tests are written with pytest for the core diff logic.

Set PYTHONPATH and run:

powershell
$env:PYTHONPATH="src"
pytest
Expected output on the current version:

text
collected 2 items

tests\test_differ.py ..                            [100%]

2 passed in ~0.5s
Tests currently cover:

New vs deleted parcel detection.

Field-level updates across owner, area, and status.

Use Cases
This tool is designed for land / infra domains where periodic data exports are common:

Monitoring ownership or status changes between two 7/12-style snapshots.

Tracking progress of land acquisition or mutation updates.

Detecting unexpected deletions or sudden area changes that may indicate data issues.

Because the output is Excel, non-technical users (operations, legal, land teams) can filter and review changes without touching code.

Possible Extensions
Some ideas for future work and discussion:

Configurable key column (or composite key using village + survey_no + gat_no).

YAML/JSON configuration for which fields to watch vs. ignore.

Scheduled execution (cron / Task Scheduler) with daily/weekly snapshot diffs.

Email or messaging alerts when certain change types appear (e.g. ownership + area change together).

Additional tests and coverage reporting (pytest-cov).

About this project
This project was built as a practical companion to a Land Records Reconciliation Tool, focusing specifically on change detection over time instead of cross-source matching. It demonstrates:

Snapshot diff patterns for tabular data.

Practical use of pandas for comparison logic.

Excel-based reporting for non-technical consumers.

Test-driven development for data tools.

You can explore the code, run it on your own sample snapshots, or adapt it to other domains where “what changed between these two files?” is an important question.

