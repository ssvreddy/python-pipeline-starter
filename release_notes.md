# CivicPulse Phase 1 – Release Notes

## Included in this release
- Loaded and validated 12 monthly ticket files covering November 2025 to October 2026.
- Loaded 34,251 records and set aside 509 rejected records with reason codes.
- Preserved original source records without modifying raw files.
- Built the Streamlit dashboard with date, area, and issue-category filters.
- Added ticket volume, status, monthly trend, issue distribution, area distribution, and data-quality summaries.
- Documented duplicate ticket analysis and provisional repeat-complaint analysis.

## Provisional analysis
- 436 cross-channel duplicate ticket groups meet the client's one-hour rule and validation checks.
- 237 same-channel duplicate groups remain pending client clarification.
- Repeat analysis currently identifies 3,548 repeat tickets among 26,147 included records.
- Repeat figures are provisional pending confirmation of same-channel duplicate treatment, issue aliases, and area aliases.

## Pending client decisions
- Plan-name mapping to home and business customer types.
- Calendar hours versus business hours for SLA calculations.
- Treatment of open and awaiting-customer tickets.
- Same-channel duplicate ticket treatment.
- Issue and area alias mappings.

## Pending outage-related release items
1. NOC outage log integration.
2. Outage-period ticket matching.
3. Boundary-case identification and client approval.
4. Final outage-adjusted performance calculations.

## Outage reporting
- Both views must show every measure with the same filters.
- Main view: figures excluding qualifying outage tickets from area-team performance calculations.
- Comparison view: figures including outage tickets.
- No outage-adjusted figures are final until the NOC log and boundary-case decisions are received.

## Limitations
- Current repeat figures are provisional, not client-approved final figures.
- First-time resolution and final SLA performance require their agreed business rules and validated calculations.
- Missing customer IDs are excluded from customer-based repeat analysis.
