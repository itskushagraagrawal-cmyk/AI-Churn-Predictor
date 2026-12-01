
import joblib
import pandas as pd
from pathlib import Path

# Load trained model
MODEL_PATH = Path("models/churn_pipeline.pkl")

model = joblib.load(MODEL_PATH)


def classify_risk(probability):
    """
    Classify customer churn risk.

    Low:    Below 30%
    Medium: 30% to below 70%
    High:   70% or above
    """

    if probability < 0.30:
        return "Low"

    elif probability < 0.70:
        return "Medium"

    else:
        return "High"


def predict_churn(customer_data):
    """
    Predict churn probability for customer records.

    Input:
        Pandas DataFrame

    Output:
        DataFrame containing churn probability,
        prediction and risk level.
    """

    if not isinstance(customer_data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if customer_data.empty:
        raise ValueError("Customer data cannot be empty")

    # Remove customerID if present
    X = customer_data.drop(
        columns=["customerID"],
        errors="ignore"
    )

    # Predict churn probability
    probabilities = model.predict_proba(X)[:, 1]

    # Convert probabilities into predictions
    predictions = (probabilities >= 0.5).astype(int)

    # Generate results
    results = customer_data.copy()

    results["churn_probability"] = probabilities
    results["churn_prediction"] = [
        "Yes" if prediction == 1 else "No"
        for prediction in predictions
    ]

    results["risk_level"] = [
        classify_risk(probability)
        for probability in probabilities
    ]

    return results
