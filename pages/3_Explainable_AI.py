
import streamlit as st
import pandas as pd
import plotly.express as px

from modules.explainability import explain_prediction
from modules.prediction import predict_churn

st.set_page_config(
    page_title="Explainable AI",
    page_icon="🧠",
    layout="wide"
)

st.title("Explainable AI - Customer Churn")
st.write(
    "Understand the factors influencing an individual "
    "customer's churn prediction using SHAP."
)

df = pd.read_csv("data/telco_churn_clean.csv")

customer_options = [
    f"{index} - {row['customerID']}"
    for index, row in df.iterrows()
]

selected_customer = st.selectbox(
    "Select a customer",
    customer_options
)

if st.button("Explain Churn Prediction"):

    index = int(selected_customer.split(" - ")[0])

    customer = df.iloc[[index]]

    prediction = predict_churn(customer)

    probability = prediction["churn_probability"].iloc[0]
    risk = prediction["risk_level"].iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Churn Probability",
        f"{probability * 100:.2f}%"
    )

    col2.metric(
        "Predicted Churn",
        prediction["churn_prediction"].iloc[0]
    )

    col3.metric("Risk Level", risk)

    st.divider()

    st.subheader("SHAP Explanation")

    explanations = explain_prediction(customer, top_n=10)

    explanation_df = pd.DataFrame(explanations)

    st.dataframe(
        explanation_df,
        use_container_width=True
    )

    fig = px.bar(
        explanation_df.sort_values("contribution"),
        x="contribution",
        y="feature",
        color="direction",
        orientation="h",
        title="Top Factors Influencing Churn Prediction",
        labels={
            "contribution": "SHAP Contribution",
            "feature": "Feature"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "Positive SHAP contributions increase the model's "
        "churn score, while negative contributions decrease it. "
        "These explain model behavior, not necessarily causal effects."
    )
