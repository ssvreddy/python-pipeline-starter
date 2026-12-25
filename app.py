import streamlit as st
import duckdb
import pandas as pd

st.set_page_config(
    page_title="CivicPulse | Service Analytics",
    page_icon="📊",
    layout="wide"
)

DB_PATH = "tarang_test.duckdb"


@st.cache_data
def load_data():
    con = duckdb.connect(DB_PATH, read_only=True)
    tickets = con.execute("SELECT * FROM loaded_tickets").df()
    rejects = con.execute("SELECT * FROM rejects").df()
    con.close()
    return tickets, rejects


st.title("CivicPulse – Service Analytics Dashboard")
st.caption("Tarang Broadband Private Limited | Phase 1")

try:
    tickets, rejects = load_data()
except Exception as exc:
    st.error(f"Could not load project database: {exc}")
    st.stop()

if tickets.empty:
    st.warning("No ticket records found.")
    st.stop()

tickets["created"] = pd.to_datetime(tickets["created"], errors="coerce")
tickets["state_clean"] = tickets["state"].fillna("").str.strip().str.upper()
tickets["issue_clean"] = tickets["issue"].fillna("Unknown").str.strip().str.upper()
tickets["area_clean"] = tickets["area"].fillna("").str.strip().str.upper()
tickets.loc[tickets["area_clean"] == "", "area_clean"] = "UNALLOCATED"

st.sidebar.header("Dashboard Filters")

months = sorted(tickets["created"].dropna().dt.strftime("%Y-%m").unique())
areas = sorted(tickets["area_clean"].unique())
issues = sorted(tickets["issue_clean"].unique())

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

filtered = tickets[
    tickets["created"].dt.strftime("%Y-%m").isin(effective_months)
    & tickets["area_clean"].isin(effective_areas)
    & tickets["issue_clean"].isin(effective_issues)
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

    total = len(data)
    resolved = (data["state_clean"] == "RESOLVED").sum()
    closed = (data["state_clean"] == "CLOSED").sum()
    opened = (data["state_clean"] == "OPEN").sum()
    awaiting = (data["state_clean"] == "AWAITING CUSTOMER").sum()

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
            data.dropna(subset=["created"])
            .assign(month=lambda x: x["created"].dt.strftime("%Y-%m"))
            .groupby("month")
            .size()
            .reset_index(name="tickets")
            .sort_values("month")
        )
        if not monthly.empty:
            st.bar_chart(monthly.set_index("month"))
        else:
            st.info("No monthly data for the selected filters.")

    with right:
        st.subheader("Issue Category Distribution")
        issue_data = data.groupby("issue_clean").size().sort_values(
            ascending=False
        )
        if not issue_data.empty:
            st.bar_chart(issue_data)
        else:
            st.info("No issue data for the selected filters.")

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("Area-wise Ticket Distribution")
        area_data = data.groupby("area_clean").size().sort_values(
            ascending=False
        )
        if not area_data.empty:
            st.bar_chart(area_data)
        else:
            st.info("No area data for the selected filters.")

    with right:
        st.subheader("Ticket Status Distribution")
        status_data = data.groupby("state_clean").size().sort_values(
            ascending=False
        )
        if not status_data.empty:
            st.bar_chart(status_data)
        else:
            st.info("No status data for the selected filters.")

    st.divider()
    st.subheader("Data Quality Summary")
    d1, d2, d3 = st.columns(3)
    d1.metric("Loaded Records", f"{len(tickets):,}")
    d2.metric("Rejected Records", f"{len(rejects):,}")
    d3.metric("Filtered Records", f"{len(data):,}")

    st.subheader("Ticket Details")
    display_columns = [
        "ticket_id", "created", "closed", "issue",
        "area", "state", "via", "plan"
    ]
    display_columns = [c for c in display_columns if c in data.columns]
    st.dataframe(
        data[display_columns],
        use_container_width=True,
        hide_index=True
    )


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

if not rejects.empty:
    with st.expander("View rejected records"):
        st.dataframe(rejects, use_container_width=True, hide_index=True)

st.caption(
    "Both views currently use the same filters and unadjusted baseline. "
    "The outage-excluded view is not yet calculated. Four outage-related "
    "items remain open pending the NOC log and client decisions. "
    "Raw source records are not modified."
)
