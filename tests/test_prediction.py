
import pandas as pd

from modules.prediction import (
    predict_churn,
    classify_risk
)


def test_risk_classification():

    assert classify_risk(0.20) == "Low"
    assert classify_risk(0.50) == "Medium"
    assert classify_risk(0.80) == "High"


def test_prediction_output():

    customer = pd.DataFrame([{
        "gender": "Female",
        "SeniorCitizen": 0,
        "Partner": "Yes",
        "Dependents": "No",
        "tenure": 2,
        "PhoneService": "Yes",
        "MultipleLines": "No",
        "InternetService": "DSL",
        "OnlineSecurity": "No",
        "OnlineBackup": "Yes",
        "DeviceProtection": "No",
        "TechSupport": "No",
        "StreamingTV": "No",
        "StreamingMovies": "No",
        "Contract": "Month-to-month",
        "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check",
        "MonthlyCharges": 70.50,
        "TotalCharges": 141.00
    }])

    result = predict_churn(customer)

    assert "churn_probability" in result.columns
    assert "churn_prediction" in result.columns
    assert "risk_level" in result.columns

    assert 0 <= result.iloc[0]["churn_probability"] <= 1


from modules.explainability import explain_prediction


def test_explain_prediction():

    customer = pd.DataFrame([{
        "gender": "Female",
        "SeniorCitizen": 0,
        "Partner": "Yes",
        "Dependents": "No",
        "tenure": 2,
        "PhoneService": "Yes",
        "MultipleLines": "No",
        "InternetService": "DSL",
        "OnlineSecurity": "No",
        "OnlineBackup": "Yes",
        "DeviceProtection": "No",
        "TechSupport": "No",
        "StreamingTV": "No",
        "StreamingMovies": "No",
        "Contract": "Month-to-month",
        "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check",
        "MonthlyCharges": 70.50,
        "TotalCharges": 141.00
    }])

    explanations = explain_prediction(customer)

    assert isinstance(explanations, list)
    assert len(explanations) > 0
    assert "feature" in explanations[0]
    assert "contribution" in explanations[0]
    assert "direction" in explanations[0]


from modules.mitigation import generate_recommendation


def test_generate_recommendation():

    customer = {
        "Contract": "Month-to-month",
        "tenure": 2,
        "MonthlyCharges": 110,
        "TechSupport": "No"
    }

    result = generate_recommendation(
        customer,
        "High"
    )

    assert result["risk_level"] == "High"

    assert len(result["recommendations"]) >= 4

    assert result["status"] == "Pending Approval"

    assert isinstance(result["message"], str)
