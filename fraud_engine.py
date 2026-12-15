

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import IsolationForest


# Get the project folder automatically
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "transactions.csv"


def load_transactions():
    """Load and clean transaction data from CSV."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Transaction file not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    # Clean column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
    )

    # Map account_id to customer_id
    if "customer_id" not in df.columns:
        if "account_id" in df.columns:
            df["customer_id"] = df["account_id"]
        else:
            raise ValueError(
                "CSV must contain account_id or customer_id"
            )

    # Check required columns
    required_columns = [
        "timestamp",
        "transaction_amount",
        "customer_id",
        "device_id",
        "event_type"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing CSV columns: {missing_columns}"
        )

    # Clean data types
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    df["transaction_amount"] = pd.to_numeric(
        df["transaction_amount"],
        errors="coerce"
    )

    df["device_id"] = (
        df["device_id"].astype(str).str.strip()
    )

    df["event_type"] = (
        df["event_type"].astype(str).str.strip().str.upper()
    )

    df["customer_id"] = df["customer_id"].astype(str)

    df = df.dropna(
        subset=[
            "timestamp",
            "transaction_amount",
            "customer_id"
        ]
    )

    if df.empty:
        raise ValueError(
            "No valid transaction records found in CSV."
        )

    return df


def analyse_transactions(df):
    """Detect unusual transactions using ML and rules."""

    df = df.copy()

    # Customer behavioural profiling
    customer_average = df.groupby(
        "customer_id"
    )["transaction_amount"].transform("median")

    customer_average = customer_average.replace(0, 1)

    df["customer_average"] = customer_average

    df["amount_ratio"] = (
        df["transaction_amount"] / customer_average
    )

    # Extract transaction hour
    df["transaction_hour"] = df["timestamp"].dt.hour

    # Prepare machine learning features
    features = df[
        [
            "transaction_amount",
            "amount_ratio",
            "transaction_hour"
        ]
    ].copy()

    features = features.replace(
        [np.inf, -np.inf],
        np.nan
    ).fillna(0)

    features = np.log1p(
        features.clip(lower=0)
    )

    model = IsolationForest(
        contamination=0.20,
        random_state=42
    )

    df["ml_prediction"] = model.fit_predict(features)

    df["rule_alert"] = (
        (df["device_id"] == "D999")
        | (df["transaction_amount"] > 10000)
        | (df["event_type"] == "PASSWORD_RESET")
        | (df["event_type"] == "BENEFICIARY_ADD")
    )

    df["risk_score"] = (
        (df["ml_prediction"] == -1).astype(int) * 40
        + df["rule_alert"].astype(int) * 60
    )

    df["risk_score"] = df["risk_score"].clip(0, 100)

    df["risk_level"] = pd.cut(
        df["risk_score"],
        bins=[-1, 30, 60, 100],
        labels=["Low", "Medium", "High"]
    )

    return df

   
   
    
