
import streamlit as st
import pandas as pd
from modules.prediction import predict_churn

st.set_page_config(
    page_title="Churn Prediction",
    page_icon="🔮",
    layout="wide"
)

st.title("Customer Churn Prediction")
st.write(
    "Upload customer records to predict churn probability "
    "and identify high-risk customers."
)

uploaded_file = st.file_uploader(
    "Upload customer CSV file",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        customer_df = pd.read_csv(uploaded_file)

        st.subheader("Uploaded Customer Data")
        st.dataframe(customer_df.head(), use_container_width=True)

        required_columns = [
            "gender", "SeniorCitizen", "Partner", "Dependents",
            "tenure", "PhoneService", "MultipleLines",
            "InternetService", "OnlineSecurity", "OnlineBackup",
            "DeviceProtection", "TechSupport", "StreamingTV",
            "StreamingMovies", "Contract", "PaperlessBilling",
            "PaymentMethod", "MonthlyCharges", "TotalCharges"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in customer_df.columns
        ]

        if missing_columns:
            st.error(
                f"Missing required columns: {missing_columns}"
            )
        else:
            if st.button("Predict Customer Churn"):
                results = predict_churn(customer_df)

                st.subheader("Prediction Results")

                display_columns = [
                    col for col in [
                        "customerID",
                        "churn_probability",
                        "churn_prediction",
                        "risk_level"
                    ]
                    if col in results.columns
                ]

                st.dataframe(
                    results[display_columns],
                    use_container_width=True
                )

                high_risk = (
                    results["risk_level"] == "High"
                ).sum()

                st.metric("High-Risk Customers", high_risk)

                csv = results.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "Download Prediction Results",
                    data=csv,
                    file_name="churn_predictions.csv",
                    mime="text/csv"
                )

    except Exception as e:
        st.error(f"An error occurred: {e}")
