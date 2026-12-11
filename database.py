import sqlite3
import pandas as pd
import os

DB_PATH = "data/fraud_database.db"



def create_table():

    os.makedirs("data", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS investigations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT,
            transaction_amount REAL,
            event_type TEXT,
            risk_level TEXT,
            investigation_status TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(investigations)")
    columns = [row[1] for row in cursor.fetchall()]

    required_columns = {
        "transaction_id": "INTEGER",
        "device_id": "TEXT",
        "transaction_amount": "REAL",
        "event_type": "TEXT",
        "risk_level": "TEXT",
        "investigation_status": "TEXT"
    }

    for column, data_type in required_columns.items():

        if column not in columns:
            cursor.execute(
                f"ALTER TABLE investigations ADD COLUMN {column} {data_type}"
            )

    cursor.execute("""
        UPDATE investigations
        SET transaction_id = rowid
        WHERE transaction_id IS NULL
    """)

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_transaction_id
        ON investigations(transaction_id)
    """)

    conn.commit()
    conn.close()



def save_investigation(data):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO investigations (
            transaction_id,
            device_id,
            transaction_amount,
            event_type,
            risk_level,
            investigation_status
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data["transaction_id"],
        data["device_id"],
        data["transaction_amount"],
        data["event_type"],
        data["risk_level"],
        data["investigation_status"]
    ))

    conn.commit()
    conn.close()



def get_investigations():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM investigations",
        conn
    )

    conn.close()

    return df