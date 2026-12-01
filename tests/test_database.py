
from modules.database import (
    initialize_database,
    save_retention_strategy,
    get_retention_history,
    update_approval_status
)


def test_database_operations():
    initialize_database()

    test_strategy = {
        "customer_id": "TEST_CUSTOMER_001",
        "churn_probability": 0.85,
        "risk_level": "High",
        "recommendations": "Priority retention call",
        "message": "We value your relationship.",
        "approval_status": "Pending Approval"
    }

    save_retention_strategy(test_strategy)

    history = get_retention_history()

    saved_record = next(
        record for record in history
        if record["customer_id"] == "TEST_CUSTOMER_001"
    )

    assert saved_record["risk_level"] == "High"
    assert saved_record["approval_status"] == "Pending Approval"

    update_approval_status(saved_record["id"], "Approved")

    updated_history = get_retention_history()

    updated_record = next(
        record for record in updated_history
        if record["id"] == saved_record["id"]
    )

    assert updated_record["approval_status"] == "Approved"
