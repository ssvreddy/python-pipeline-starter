# CivicPulse – Duplicate Ticket Analysis

## Dataset
- Loaded source rows: 34,251
- Unique ticket IDs: 33,578
- Duplicate ticket ID groups: 673
- Extra rows associated with duplicate IDs: 673

## Duplicate classification
| Type | Ticket ID groups | Extra rows |
|---|---:|---:|
| Different channels | 436 | 436 |
| Same channel | 237 | 237 |
| Total | 673 | 673 |

## Cross-channel validation
All 436 cross-channel groups:
- Have the same issue.
- Have the same area.
- Were created within 60 minutes.

## Customer ID validation
- Consistent customer ID: 429 groups
- Customer ID missing: 7 groups
- Conflicting customer IDs: 0 groups

## Reporting treatment
- Retain all original source records.
- Consolidate the 436 validated cross-channel groups into one logical ticket for reporting.
- Retain the 237 same-channel duplicate groups separately pending client clarification.
- The 7 cross-channel groups without customer IDs cannot contribute to customer-based repeat analysis.
- Do not physically delete or alter raw source records.

## Pending clarification
Confirm the treatment of same-channel duplicate ticket IDs with the client.

## Same-channel duplicate validation
- Same-channel duplicate groups: 237
- Same issue across both records: 237
- One consistent customer ID: 233
- Missing customer ID: 4

## Repeat-analysis status
- Repeat tickets after cross-channel consolidation: 3,548
- Tickets included in repeat analysis: 26,147
- First-time tickets: 22,599
- These figures remain provisional pending client clarification on same-channel duplicates, issue mappings, and area aliases.
