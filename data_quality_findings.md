# CivicPulse – Data Quality Findings

## Dataset
- Source period: November 2025 to October 2026
- Total raw records: 34,760
- Monthly CSV files: 12

## Date validation
- Missing CREATED dates: 0
- Unsupported CREATED formats: 0
- Unsupported populated CLOSED formats: 0
- CLOSED earlier than CREATED: 360

## Special records
- TEST records: 149
- Missing AREA: 1,386
- Missing CUST_ID: 566
- Missing TICKET_ID: 0

## Area and issue categories
- Distinct AREA values: 22, including blank
- Distinct ISSUE values: 17

## Duplicate analysis
- Rows excluding TEST: 34,611
- Unique TICKET_ID values: 33,931
- Excess duplicate rows: 680
- Repeated ID groups with different channels: 441
- Different-channel groups within one hour: 441
- Same-channel groups with identical details: 239
- Same-channel groups with differing details: 0

## Pending clarification
- Confirm handling of same-channel duplicate records.
- Confirm area aliases and unknown area values.
- Resolve AREA_MISSING versus Unallocated rule.
- Confirm issue-category mappings.
- Confirm treatment of missing CUST_ID in repeat analysis.
