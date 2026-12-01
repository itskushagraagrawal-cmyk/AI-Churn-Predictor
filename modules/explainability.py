
import joblib
import shap
import pandas as pd
import numpy as np

from pathlib import Path

# Load trained pipeline
MODEL_PATH = Path("models/churn_pipeline.pkl")

model = joblib.load(MODEL_PATH)

# Extract preprocessing and classifier
preprocessor = model.named_steps["preprocessor"]
classifier = model.named_steps["classifier"]

# Initialize SHAP explainer
explainer = shap.TreeExplainer(classifier)


def explain_prediction(customer_data, top_n=5):
    """
    Explain an individual customer's churn prediction.

    Parameters:
        customer_data: One-row pandas DataFrame
        top_n: Number of important features to return

    Returns:
        List of dictionaries containing feature names,
        SHAP contributions and direction.
    """

    if not isinstance(customer_data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if len(customer_data) != 1:
        raise ValueError("Provide exactly one customer record")

    # Remove customerID if present
    X = customer_data.drop(
        columns=["customerID"],
        errors="ignore"
    )

    # Transform customer data using trained preprocessing
    transformed_data = preprocessor.transform(X)

    # Get transformed feature names
    feature_names = preprocessor.get_feature_names_out()

    # Calculate SHAP values
    shap_values = explainer.shap_values(transformed_data)

    # Handle binary classification output
    if isinstance(shap_values, list):
        values = shap_values[1][0]
    elif len(shap_values.shape) == 3:
        values = shap_values[0, :, 1]
    else:
        values = shap_values[0]

    # Create explanation dataframe
    explanation_df = pd.DataFrame({
        "feature": feature_names,
        "shap_value": values
    })

    # Find most influential features
    explanation_df["importance"] = (
        explanation_df["shap_value"].abs()
    )

    explanation_df = explanation_df.sort_values(
        by="importance",
        ascending=False
    ).head(top_n)

    # Convert to readable output
    results = []

    for _, row in explanation_df.iterrows():

        feature = row["feature"]
        contribution = float(row["shap_value"])

        results.append({
            "feature": feature,
            "contribution": round(contribution, 4),
            "direction": (
                "Increases churn risk"
                if contribution > 0
                else "Decreases churn risk"
            )
        })

    return results
