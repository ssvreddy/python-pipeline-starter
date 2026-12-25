import duckdb
import pandas as pd

con = duckdb.connect("tarang_test.duckdb", read_only=True)

tickets = con.execute("""
    WITH duplicate_stats AS (
        SELECT
            ticket_id,
            COUNT(*) AS row_count,
            COUNT(DISTINCT UPPER(TRIM(via))) AS channel_count
        FROM loaded_tickets
        GROUP BY ticket_id
    ),
    ranked AS (
        SELECT
            t.*,
            d.channel_count,
            ROW_NUMBER() OVER (
                PARTITION BY t.ticket_id
                ORDER BY t.created, t.source_row_number
            ) AS row_num
        FROM loaded_tickets t
        JOIN duplicate_stats d USING (ticket_id)
    )
    SELECT ticket_id, created, issue, cust_id, area
    FROM ranked
    WHERE NOT (
        channel_count > 1
        AND row_num > 1
    )
    AND UPPER(TRIM(issue)) IN (
        'NO INTERNET', 'LINK DOWN', 'ONT FAULT',
        'FREQUENT DISCONNECTION', 'SLOW SPEED', 'WIFI ISSUE'
    )
    AND cust_id IS NOT NULL
    AND TRIM(cust_id) <> ''
    ORDER BY cust_id, created, ticket_id
""").df()

con.close()

issue_groups = {
    "NO INTERNET": "CONNECTIVITY",
    "LINK DOWN": "CONNECTIVITY",
    "ONT FAULT": "CONNECTIVITY",
    "FREQUENT DISCONNECTION": "CONNECTIVITY",
    "SLOW SPEED": "SPEED/WI-FI",
    "WIFI ISSUE": "SPEED/WI-FI"
}

tickets["issue_group"] = (
    tickets["issue"].str.strip().str.upper().map(issue_groups)
)

tickets["is_repeat"] = False

for _, group in tickets.groupby(["cust_id", "issue_group"], sort=False):
    previous_dates = []

    for index, row in group.iterrows():
        cutoff = row["created"] - pd.Timedelta(days=7)
        previous_dates = [d for d in previous_dates if d >= cutoff]

        if previous_dates:
            tickets.at[index, "is_repeat"] = True

        previous_dates.append(row["created"])

print("Tickets included in repeat analysis:", len(tickets))
print("Repeat tickets within 7 days:", int(tickets["is_repeat"].sum()))
print("First-time tickets:", int((~tickets["is_repeat"]).sum()))
print("\nRepeat tickets by issue group:")
print(tickets[tickets["is_repeat"]].groupby("issue_group").size())
print("\nRepeat tickets by area:")
print(tickets[tickets["is_repeat"]].groupby("area").size().sort_values(ascending=False))
