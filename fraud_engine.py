import pandas as pd
import numpy as np

from sklearn.ensemble import IsolationForest


def load_transactions():
    """Load and clean transaction data from CSV."""

    file_path = "data/transactions.csv"

    df = pd.read_csv(file_path)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    df["transaction_amount"] = pd.to_numeric(
        df["transaction_amount"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["timestamp", "transaction_amount"]
    )

    return df


def analyse_transactions(df):
    """Detect unusual transactions using ML and rules."""

    df = df.copy()

    customer_average = df.groupby(
        "customer_id"
    )["transaction_amount"].transform("median")

    customer_average = customer_average.replace(0, 1)

    df["customer_average"] = customer_average

    df["amount_ratio"] = (
        df["transaction_amount"] / customer_average
    )

    df["transaction_hour"] = df["timestamp"].dt.hour

    features = df[
        [
            "transaction_amount",
            "amount_ratio",
            "transaction_hour"
        ]
    ].copy()

    features = np.log1p(features.clip(lower=0))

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