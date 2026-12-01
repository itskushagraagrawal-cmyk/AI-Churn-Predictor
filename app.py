
from modules.database import (
    initialize_database,
    get_retention_history
)

initialize_database()

import streamlit as st
import pandas as pd
import plotly.express as px

from modules.prediction import predict_churn

st.set_page_config(
    page_title="AI Churn Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Customer Churn Intelligence Dashboard")
st.caption(
    "Monitor customer churn, analyze risk, and identify "
    "retention opportunities."
)

DATA_PATH = "data/telco_churn_clean.csv"


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


@st.cache_data
def load_predictions(data):
    return predict_churn(data)


df = load_data()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

contracts = st.sidebar.multiselect(
    "Contract Type",
    options=sorted(df["Contract"].unique()),
    default=sorted(df["Contract"].unique())
)

internet_services = st.sidebar.multiselect(
    "Internet Service",
    options=sorted(df["InternetService"].unique()),
    default=sorted(df["InternetService"].unique())
)

filtered_df = df[
    (df["Contract"].isin(contracts)) &
    (df["InternetService"].isin(internet_services))
].copy()

if filtered_df.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

# Generate predictions for filtered customers
results = load_predictions(filtered_df)

# Business KPIs
total = len(results)
churned = (results["Churn"] == "Yes").sum()
retained = total - churned
churn_rate = (churned / total) * 100

st.subheader("Business Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Customers", f"{total:,}")
c2.metric("Churned Customers", f"{churned:,}")
c3.metric("Retained Customers", f"{retained:,}")
c4.metric("Actual Churn Rate", f"{churn_rate:.2f}%")

st.divider()

# Model risk analysis
st.subheader("AI-Predicted Customer Risk")

low = (results["risk_level"] == "Low").sum()
medium = (results["risk_level"] == "Medium").sum()
high = (results["risk_level"] == "High").sum()

r1, r2, r3 = st.columns(3)

r1.metric("Low Risk", f"{low:,}")
r2.metric("Medium Risk", f"{medium:,}")
r3.metric("High Risk", f"{high:,}")

risk_data = pd.DataFrame({
    "Risk Level": ["Low", "Medium", "High"],
    "Customers": [low, medium, high]
})

risk_chart = px.pie(
    risk_data,
    names="Risk Level",
    values="Customers",
    hole=0.45,
    title="AI-Predicted Risk Distribution"
)

st.plotly_chart(risk_chart, use_container_width=True)

st.divider()

# Churn analytics
st.subheader("Customer Churn Analytics")

col1, col2 = st.columns(2)

with col1:
    churn_data = (
        results.groupby("Churn")
        .size()
        .reset_index(name="Customers")
    )

    fig = px.pie(
        churn_data,
        names="Churn",
        values="Customers",
        hole=0.4,
        title="Actual Churn Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    contract_data = (
        results.groupby(["Contract", "Churn"])
        .size()
        .reset_index(name="Customers")
    )

    fig = px.bar(
        contract_data,
        x="Contract",
        y="Customers",
        color="Churn",
        barmode="group",
        title="Churn by Contract Type"
    )

    st.plotly_chart(fig, use_container_width=True)

# Revenue analysis
st.subheader("Revenue Insights")

revenue_churn = (
    results.groupby("Churn")["MonthlyCharges"]
    .sum()
    .reset_index()
)

revenue_churn.columns = ["Churn Status", "Monthly Charges"]

fig = px.bar(
    revenue_churn,
    x="Churn Status",
    y="Monthly Charges",
    color="Churn Status",
    title="Monthly Charges by Actual Churn Status"
)

st.plotly_chart(fig, use_container_width=True)

# High-risk customer table
st.subheader("High-Risk Customer Identification")

high_risk_customers = results[
    results["risk_level"] == "High"
].sort_values(
    by="churn_probability",
    ascending=False
)

display_columns = [
    "customerID",
    "Contract",
    "tenure",
    "MonthlyCharges",
    "churn_probability",
    "risk_level"
]

if not high_risk_customers.empty:
    display_df = high_risk_customers[display_columns].copy()

    display_df["churn_probability"] = (
        display_df["churn_probability"] * 100
    ).round(2)

    display_df = display_df.rename(
        columns={
            "churn_probability": "Churn Probability (%)"
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True
    )

    csv = high_risk_customers.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download High-Risk Customers",
        data=csv,
        file_name="high_risk_customers.csv",
        mime="text/csv"
    )
else:
    st.success("No high-risk customers found in this selection.")

# Complete prediction dataset
with st.expander("View All Customer Predictions"):
    st.dataframe(results, use_container_width=True)

st.caption(
    "AI-Powered Customer Churn Prediction and Auto-Mitigation Engine"
)


# Retention Management Analytics
st.divider()

st.header("🛡️ Retention Management Analytics")

history = get_retention_history()

if history:

    history_df = pd.DataFrame(history)

    total_strategies = len(history_df)

    pending = (
        history_df["approval_status"] == "Pending Approval"
    ).sum()

    approved = (
        history_df["approval_status"] == "Approved"
    ).sum()

    rejected = (
        history_df["approval_status"] == "Rejected"
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Strategies", total_strategies)
    col2.metric("Pending Approval", pending)
    col3.metric("Approved", approved)
    col4.metric("Rejected", rejected)

    st.subheader("Retention Strategy Status")

    status_data = (
        history_df["approval_status"]
        .value_counts()
        .reset_index()
    )

    status_data.columns = ["Status", "Count"]

    fig = px.pie(
        status_data,
        names="Status",
        values="Count",
        hole=0.4,
        title="Retention Strategy Approval Status"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Recent Retention Strategies")

    st.dataframe(
        history_df,
        use_container_width=True
    )

else:
    st.info(
        "No retention strategies available yet. "
        "Generate strategies from the Auto-Mitigation page."
    )
