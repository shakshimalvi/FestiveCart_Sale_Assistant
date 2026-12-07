
# FestiveCart Monitoring Dashboard

import streamlit as st
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"

st.set_page_config(
    page_title="FestiveCart Monitoring",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 FestiveCart Sale-Day Monitoring")
st.caption("Inference Gateway | Rate Limits | Cost Control")

# Load simulation results
results_file = REPORTS_DIR / "load_simulation_results.csv"
queue_file = REPORTS_DIR / "load_queue_history.csv"

if not results_file.exists():
    st.error("Simulation results not found. Run load_simulator.py first.")
    st.stop()

df = pd.read_csv(results_file)

served = df[df["status"] == "served"].copy()
shed = df[df["status"] == "shed"].copy()

total_requests = len(df)
served_count = len(served)
shed_count = len(shed)

served_percentage = (
    served_count / total_requests * 100
    if total_requests else 0
)

average_wait = (
    served["wait_time"].mean()
    if served_count else 0
)

member = served[served["user_tier"] == "member"]

member_p95 = (
    member["wait_time"].quantile(0.95)
    if len(member) else 0
)

protected_cost = served["cost"].sum()
baseline_cost = 0.49

savings = (
    (baseline_cost - protected_cost)
    / baseline_cost * 100
)

# Main metrics
st.header("Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Requests",
    f"{total_requests:,}"
)

col2.metric(
    "Requests Served",
    f"{served_percentage:.1f}%"
)

col3.metric(
    "Member p95 Wait",
    f"{member_p95:.2f} sec"
)

col4.metric(
    "Cost Savings",
    f"{savings:.2f}%"
)

st.divider()

# Performance alerts
st.header("🚨 Monitoring Alerts")

alerts = []

if served_percentage < 90:
    alerts.append("Served requests have fallen below 90%.")

if member_p95 > 20:
    alerts.append("Member p95 waiting time exceeds 20 seconds.")

if savings < 50:
    alerts.append("Cost savings are below the 50% target.")

if shed_count > 0:
    alerts.append(f"{shed_count} requests were shed.")

if alerts:
    for alert in alerts:
        st.error(alert)
else:
    st.success("All configured performance targets are passing.")

st.divider()

# Request routing chart
st.header("Request Routing Distribution")

path_counts = (
    served["actual_path"]
    .value_counts()
    .rename_axis("Processing Path")
    .to_frame("Requests")
)

st.bar_chart(path_counts)

# Cost comparison
st.header("Cost Comparison")

cost_comparison = pd.DataFrame({
    "Cost": [baseline_cost, protected_cost]
}, index=["Baseline", "Protected Gateway"])

st.bar_chart(cost_comparison)

cost_col1, cost_col2 = st.columns(2)

cost_col1.metric(
    "Baseline Cost",
    f"${baseline_cost:.6f}"
)

cost_col2.metric(
    "Protected Cost",
    f"${protected_cost:.6f}"
)

# Waiting time analysis
st.header("Waiting Time Analysis")

wait_col1, wait_col2, wait_col3 = st.columns(3)

wait_col1.metric(
    "Average Wait",
    f"{average_wait:.2f} sec"
)

wait_col2.metric(
    "Overall p95 Wait",
    f"{served['wait_time'].quantile(0.95):.2f} sec"
    if served_count else "0 sec"
)

wait_col3.metric(
    "Shed Requests",
    shed_count
)

tier_wait = (
    served.groupby("user_tier")["wait_time"]
    .mean()
    .to_frame("Average Wait (seconds)")
)

st.subheader("Average Wait by Customer Tier")
st.bar_chart(tier_wait)

# Queue depth
st.header("Queue Monitoring")

if queue_file.exists():

    queue_df = pd.read_csv(queue_file)

    st.line_chart(
        queue_df.set_index("time")["queue_depth"]
    )

    st.metric(
        "Maximum Queue Depth",
        int(queue_df["queue_depth"].max())
    )

else:
    st.warning("Queue history file not found.")

# Detailed request data
st.header("Request-Level Results")

st.dataframe(
    df[
        [
            "request_id",
            "user_tier",
            "prompt_text",
            "actual_path",
            "status",
            "wait_time",
            "cost"
        ]
    ],
    use_container_width=True
)

# Download report
st.download_button(
    label="Download Simulation Results CSV",
    data=df.to_csv(index=False),
    file_name="festivecart_simulation_results.csv",
    mime="text/csv"
)

st.caption(
    "Simulation dashboard. Costs and service times use assignment assumptions; "
    "they are not live provider measurements."
)
