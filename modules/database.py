
import sqlite3
from pathlib import Path
from datetime import datetime

DATABASE_PATH = Path("data/churn_history.db")


def get_connection():
    """Create and return a database connection."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create the retention history table if it doesn't exist."""

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS retention_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            churn_probability REAL NOT NULL,
            risk_level TEXT NOT NULL,
            recommendations TEXT NOT NULL,
            message TEXT NOT NULL,
            approval_status TEXT DEFAULT 'Pending Approval',
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_retention_strategy(strategy):
    """Save a generated retention strategy."""

    connection = get_connection()

    connection.execute("""
        INSERT INTO retention_history (
            customer_id,
            churn_probability,
            risk_level,
            recommendations,
            message,
            approval_status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        strategy["customer_id"],
        strategy["churn_probability"],
        strategy["risk_level"],
        strategy["recommendations"],
        strategy["message"],
        strategy.get("approval_status", "Pending Approval"),
        datetime.now().isoformat(timespec="seconds")
    ))

    connection.commit()
    connection.close()


def get_retention_history():
    """Retrieve all saved retention strategies."""

    connection = get_connection()

    records = connection.execute("""
        SELECT * FROM retention_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(record) for record in records]


def update_approval_status(record_id, status):
    """Update the approval status of a retention strategy."""

    allowed_statuses = [
        "Pending Approval",
        "Approved",
        "Rejected"
    ]

    if status not in allowed_statuses:
        raise ValueError("Invalid approval status")

    connection = get_connection()

    connection.execute("""
        UPDATE retention_history
        SET approval_status = ?
        WHERE id = ?
    """, (status, record_id))

    connection.commit()
    connection.close()
