# CivicPulse Phase 1 – Data Foundation and Service Analytics

## Project Overview
CivicPulse is a data analytics project developed for the simulated client Tarang Broadband Private Limited.

It processes 12 months of customer support ticket data from November 2025 to October 2026, performs data validation, analyses duplicate and repeat complaints, and presents insights through a Streamlit dashboard.

## Key Features
- Monthly CSV data loading and validation
- Rejected-record tracking with reason codes
- DuckDB-based data storage
- Data quality analysis
- Duplicate ticket analysis
- Provisional repeat-complaint analysis
- Interactive Streamlit dashboard
- Date, area, and issue-category filters

## Technology Stack
- Python
- Pandas
- DuckDB
- Streamlit
- Pytest
- Git and GitHub

## Data Summary
- Reporting period: November 2025 – October 2026
- Raw records: 34,760
- Loaded records: 34,251
- Rejected records: 509

## Main Project Files
- app.py – Streamlit dashboard
- load_with_rejects.py – Data loading and validation
- repeat_analysis.py – Repeat-complaint analysis
- test_rejects.py – Automated test
- data_quality_findings.md – Data quality findings
- duplicate_analysis_findings.md – Duplicate analysis
- release_notes.md – Release notes and pending decisions

## Setup
Activate the virtual environment using:
source .venv-linux/bin/activate

Install dependencies using:
pip install -r requirements.txt

## Run Dashboard
streamlit run app.py

Open http://localhost:8501 in your browser.

## Run Tests
python -m py_compile app.py load_with_rejects.py repeat_analysis.py
python -m pytest -v

## Limitations
- Repeat-complaint figures are provisional.
- Same-channel duplicate treatment and issue/area aliases require client confirmation.
- Final SLA calculations depend on approved plan mapping and time rules.
- Outage-adjusted performance requires the NOC outage log and boundary-case decisions.
- Final First-Time Resolution figures require validated business rules.

## Data Handling
Original source files are preserved. Rejected records are recorded separately with reason codes. Customer names and phone numbers are excluded from analytical tables and reports.
