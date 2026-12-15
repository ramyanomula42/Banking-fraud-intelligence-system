



import pandas as pd
import numpy as np


def build_behavior_profiles(transactions):

    if not isinstance(transactions, pd.DataFrame):
        raise TypeError("transactions must be a pandas DataFrame")

    if transactions.empty:
        return pd.DataFrame(), pd.DataFrame()

    df = transactions.copy()
    df.columns = df.columns.astype(str).str.strip().str.lower()

    if "customer_id" not in df.columns:
        if "account_id" in df.columns:
            df["customer_id"] = df["account_id"]
        else:
            raise ValueError("Missing account_id or customer_id column")

    if "transaction_amount" not in df.columns:
        raise ValueError("Missing transaction_amount column")

    df["customer_id"] = df["customer_id"].fillna("Unknown").astype(str)
    df["transaction_amount"] = pd.to_numeric(
        df["transaction_amount"], errors="coerce"
    )

    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna(subset=["transaction_amount"])

    if df.empty:
        return pd.DataFrame(), pd.DataFrame()

    df["behavior_score"] = 0

    median_amount = df.groupby("customer_id")[
        "transaction_amount"
    ].transform("median")

    median_amount = median_amount.replace(0, np.nan)

    df["amount_ratio"] = (
        df["transaction_amount"] / median_amount
    ).replace([np.inf, -np.inf], np.nan).fillna(1)

    df.loc[df["amount_ratio"] >= 3, "behavior_score"] += 40
    df.loc[df["amount_ratio"] >= 5, "behavior_score"] += 20

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(
            df["timestamp"], errors="coerce"
        )
        hours = df["timestamp"].dt.hour
        df.loc[hours.between(0, 5), "behavior_score"] += 10
        df["transaction_hour"] = hours

    unique_columns = [
        "device_id",
        "ip_address",
        "location",
        "beneficiary_id",
        "event_type"
    ]

    for column in unique_columns:
        if column in df.columns:
            df[column] = df[column].fillna("").astype(str).str.strip()

            counts = df.groupby("customer_id")[column].transform(
                lambda x: x[x != ""].nunique()
            )

            output_column = "unique_" + column + "s"
            df[output_column] = counts

            if column == "device_id":
                df.loc[counts > 2, "behavior_score"] += 15
            elif column == "ip_address":
                df.loc[counts > 2, "behavior_score"] += 10
            elif column == "location":
                df.loc[counts > 2, "behavior_score"] += 10
            elif column == "beneficiary_id":
                df.loc[counts > 3, "behavior_score"] += 15

    df["behavior_score"] = df["behavior_score"].clip(0, 100).astype(int)

    df["behavior_risk_level"] = pd.cut(
        df["behavior_score"],
        bins=[-1, 30, 60, 100],
        labels=["Low", "Medium", "High"]
    ).astype(str)

    aggregation = {
        "total_transactions": ("transaction_amount", "count"),
        "total_amount": ("transaction_amount", "sum"),
        "average_amount": ("transaction_amount", "mean"),
        "median_amount": ("transaction_amount", "median"),
        "maximum_amount": ("transaction_amount", "max"),
        "minimum_amount": ("transaction_amount", "min"),
        "average_behavior_score": ("behavior_score", "mean"),
        "maximum_behavior_score": ("behavior_score", "max")
    }

    for column in unique_columns:
        if column in df.columns:
            output_column = "unique_" + column + "s"
            aggregation[output_column] = (column, "nunique")

    if "timestamp" in df.columns:
        aggregation["first_transaction"] = ("timestamp", "min")
        aggregation["last_transaction"] = ("timestamp", "max")

    customer_profiles = (
        df.groupby("customer_id")
        .agg(**aggregation)
        .reset_index()
    )

    customer_profiles["behavior_risk_level"] = pd.cut(
        customer_profiles["maximum_behavior_score"],
        bins=[-1, 30, 60, 100],
        labels=["Low", "Medium", "High"]
    ).astype(str)

    customer_profiles["average_behavior_score"] = (
        customer_profiles["average_behavior_score"].round(2)
    )

    return df, customer_profiles

