import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="CivicPulse | Service Analytics",
    page_icon="📊",
    layout="wide"
)

SUMMARY_PATH = "dashboard_summary.csv"
REJECTED_RECORDS = 509


@st.cache_data
def load_data():
    return pd.read_csv(SUMMARY_PATH)


st.title("CivicPulse – Service Analytics Dashboard")
st.caption("Tarang Broadband Private Limited | Phase 1")

try:
    summary = load_data()
except Exception as exc:
    st.error(f"Could not load dashboard summary: {exc}")
    st.stop()

if summary.empty:
    st.warning("No summary records found.")
    st.stop()

required_columns = {
    "month", "area_clean", "issue_clean", "state_clean", "ticket_count"
}

if not required_columns.issubset(summary.columns):
    st.error("The dashboard summary file has an unexpected structure.")
    st.stop()

summary["ticket_count"] = pd.to_numeric(
    summary["ticket_count"], errors="coerce"
).fillna(0).astype(int)

total_loaded = int(summary["ticket_count"].sum())

st.sidebar.header("Dashboard Filters")

months = sorted(summary["month"].dropna().unique())
areas = sorted(summary["area_clean"].dropna().unique())
issues = sorted(summary["issue_clean"].dropna().unique())

selected_months = st.sidebar.multiselect(
    "Created month", months, default=months
)
selected_areas = st.sidebar.multiselect(
    "Area", areas, default=areas
)
selected_issues = st.sidebar.multiselect(
    "Issue category", issues, default=issues
)

effective_months = selected_months if selected_months else months
effective_areas = selected_areas if selected_areas else areas
effective_issues = selected_issues if selected_issues else issues

filtered = summary[
    summary["month"].isin(effective_months)
    & summary["area_clean"].isin(effective_areas)
    & summary["issue_clean"].isin(effective_issues)
].copy()


def render_view(data, title, description, pending=False):
    st.header(title)
    st.caption(description)

    if pending:
        st.warning(
            "Outage adjustment is pending. The NOC outage log and "
            "client approval of boundary cases are required. "
            "Figures below are the unadjusted baseline, not confirmed "
            "outage-excluded results."
        )
    else:
        st.info(
            "These are the original ticket figures, including any "
            "tickets that may fall within outage periods."
        )

    total = int(data["ticket_count"].sum())

    status_counts = (
        data.groupby("state_clean")["ticket_count"].sum()
    )

    resolved = int(status_counts.get("RESOLVED", 0))
    closed = int(status_counts.get("CLOSED", 0))
    opened = int(status_counts.get("OPEN", 0))
    awaiting = int(status_counts.get("AWAITING CUSTOMER", 0))

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Tickets", f"{total:,}")
    c2.metric("Resolved", f"{resolved:,}")
    c3.metric("Closed", f"{closed:,}")
    c4.metric("Open", f"{opened:,}")
    c5.metric("Awaiting Customer", f"{awaiting:,}")

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("Monthly Ticket Trend")
        monthly = (
            data.groupby("month")["ticket_count"]
            .sum()
            .sort_index()
        )
        if not monthly.empty:
            st.bar_chart(monthly)
        else:
            st.info("No monthly data for the selected filters.")

    with right:
        st.subheader("Issue Category Distribution")
        issue_data = (
            data.groupby("issue_clean")["ticket_count"]
            .sum()
            .sort_values(ascending=False)
        )
        if not issue_data.empty:
            st.bar_chart(issue_data)
        else:
            st.info("No issue data for the selected filters.")

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("Area-wise Ticket Distribution")
        area_data = (
            data.groupby("area_clean")["ticket_count"]
            .sum()
            .sort_values(ascending=False)
        )
        if not area_data.empty:
            st.bar_chart(area_data)
        else:
            st.info("No area data for the selected filters.")

    with right:
        st.subheader("Ticket Status Distribution")
        status_data = (
            data.groupby("state_clean")["ticket_count"]
            .sum()
            .sort_values(ascending=False)
        )
        if not status_data.empty:
            st.bar_chart(status_data)
        else:
            st.info("No status data for the selected filters.")

    st.divider()
    st.subheader("Data Quality Summary")
    d1, d2, d3 = st.columns(3)
    d1.metric("Loaded Records", f"{total_loaded:,}")
    d2.metric("Rejected Records", f"{REJECTED_RECORDS:,}")
    d3.metric("Filtered Records", f"{total:,}")


tab_with, tab_without = st.tabs([
    "View A – Including Outage Tickets",
    "View B – Excluding Outage Tickets"
])

with tab_with:
    render_view(
        filtered,
        "View A – Including Outage Tickets",
        "Original performance view using all filtered ticket records."
    )

with tab_without:
    render_view(
        filtered,
        "View B – Excluding Outage Tickets",
        "Intended outage-adjusted performance view. It will be calculated "
        "after NOC log integration and client boundary-case approval.",
        pending=True
    )

st.caption(
    "Both views currently use the same filters and unadjusted baseline. "
    "The outage-excluded view is not yet calculated. Four outage-related "
    "items remain open pending the NOC log and client decisions. "
    "The dashboard uses aggregated data; raw source records are not modified."
)
