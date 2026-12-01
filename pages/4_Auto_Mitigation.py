from modules.database import (
    initialize_database,
    save_retention_strategy,
    get_retention_history,
    update_approval_status
)
initialize_database()

import streamlit as st
import pandas as pd

from modules.prediction import predict_churn
from modules.explainability import explain_prediction
from modules.mitigation import generate_recommendation

st.set_page_config(
    page_title="Auto Mitigation",
    page_icon="🛡️",
    layout="wide"
)

st.title("AI-Powered Auto-Mitigation Engine")

st.write(
    "Generate personalized customer retention strategies "
    "based on predicted churn risk."
)

df = pd.read_csv("data/telco_churn_clean.csv")

customer_options = [
    f"{index} - {row['customerID']}"
    for index, row in df.iterrows()
]

selected_customer = st.selectbox(
    "Select a customer for retention analysis",
    customer_options
)

if st.button("Generate Retention Strategy"):

    index = int(selected_customer.split(" - ")[0])

    customer = df.iloc[[index]]

    prediction = predict_churn(customer)

    probability = prediction["churn_probability"].iloc[0]
    risk = prediction["risk_level"].iloc[0]

    st.subheader("Customer Risk Assessment")

    col1, col2 = st.columns(2)

    col1.metric(
        "Churn Probability",
        f"{probability * 100:.2f}%"
    )

    col2.metric("Risk Level", risk)

    reasons = explain_prediction(customer, top_n=5)

    customer_details = customer.iloc[0].to_dict()

    strategy = generate_recommendation(
        customer_details,
        risk,
        reasons
    )

    st.divider()

    st.subheader("Recommended Retention Actions")

    for i, recommendation in enumerate(
        strategy["recommendations"], start=1
    ):
        st.write(f"**{i}.** {recommendation}")

    st.subheader("Personalized Customer Message")

    st.info(strategy["message"])

    st.subheader("Approval Status")

    st.warning(strategy["status"])

    st.caption(
        "Recommendations are generated for review. "
        "No customer communication or intervention is "
        "automatically sent."
    )

    report = {
        "customerID": customer_details.get("customerID", ""),
        "churn_probability": round(float(probability), 4),
        "risk_level": risk,
        "recommendations": " | ".join(
            strategy["recommendations"]
        ),
        "message": strategy["message"],
        "status": strategy["status"]
    }

    save_retention_strategy({
    "customer_id": str(report["customerID"]),
    "churn_probability": report["churn_probability"],
    "risk_level": report["risk_level"],
    "recommendations": report["recommendations"],
    "message": report["message"],
    "approval_status": report["status"]
    })

    st.success("Retention strategy saved to database!")

    report_df = pd.DataFrame([report])

    st.download_button(
        "Download Retention Strategy",
        data=report_df.to_csv(index=False).encode("utf-8"),
        file_name="retention_strategy.csv",
        mime="text/csv"
    )


st.divider()

st.subheader("Retention Strategy History")

history = get_retention_history()

if history:
    history_df = pd.DataFrame(history)

    st.dataframe(
        history_df,
        use_container_width=True
    )

    st.subheader("Manage Approval Status")

    record_options = {
        f"ID: {record['id']} | Customer: {record['customer_id']} | Status: {record['approval_status']}":
        record["id"]
        for record in history
    }

    selected_record = st.selectbox(
        "Select a retention strategy",
        options=list(record_options.keys())
    )

    record_id = record_options[selected_record]

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Approve Strategy"):
            update_approval_status(record_id, "Approved")
            st.success("Strategy approved successfully!")
            st.rerun()

    with col2:
        if st.button("Reject Strategy"):
            update_approval_status(record_id, "Rejected")
            st.warning("Strategy rejected.")
            st.rerun()

else:
    st.info("No retention strategies saved yet.")
