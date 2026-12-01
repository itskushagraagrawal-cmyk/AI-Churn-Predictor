
def generate_recommendation(customer, risk, reasons=None):
    """
    Generate personalized customer retention recommendations.

    Parameters:
        customer: Dictionary containing customer details
        risk: Low, Medium or High
        reasons: SHAP explanation results (optional)

    Returns:
        Dictionary containing recommendations and message
    """

    recommendations = []

    contract = customer.get("Contract", "")
    tenure = customer.get("tenure", 0)
    monthly_charges = customer.get("MonthlyCharges", 0)
    tech_support = customer.get("TechSupport", "")

    # High-risk customer
    if risk == "High":
        recommendations.append(
            "Schedule a priority customer retention call."
        )

    # Medium-risk customer
    elif risk == "Medium":
        recommendations.append(
            "Send a personalized engagement message."
        )

    # Low-risk customer
    else:
        recommendations.append(
            "Continue regular customer engagement."
        )

    # Contract-based recommendation
    if contract == "Month-to-month":
        recommendations.append(
            "Offer a discount or benefit for switching "
            "to a long-term contract."
        )

    # New customer recommendation
    if tenure <= 6:
        recommendations.append(
            "Provide an onboarding assistance program "
            "to improve customer engagement."
        )

    # Technical support recommendation
    if tech_support == "No":
        recommendations.append(
            "Offer a technical support benefit or "
            "a free support trial."
        )

    # Pricing recommendation
    if monthly_charges > 100:
        recommendations.append(
            "Review the customer's plan and offer "
            "a suitable personalized pricing option."
        )

    # Generate customer message
    if risk == "High":
        message = (
            "We value your relationship with us. "
            "We would love to understand your experience "
            "and help you find a plan that better suits "
            "your needs."
        )

    elif risk == "Medium":
        message = (
            "Thank you for being our customer. "
            "Explore our available benefits and support "
            "options to get more value from your service."
        )

    else:
        message = (
            "Thank you for choosing our service. "
            "We appreciate your continued trust."
        )

    return {
        "risk_level": risk,
        "recommendations": recommendations,
        "message": message,
        "status": "Pending Approval"
    }
