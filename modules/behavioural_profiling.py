


import pandas as pd

def build_behavior_profiles(transactions):

    empty_insights = {
        "total_accounts": 0,
        "high_risk_accounts": 0,
        "medium_risk_accounts": 0,
        "low_risk_accounts": 0,
        "average_risk_score": 0,
        "total_transactions": 0
    }

    if transactions is None or not isinstance(transactions, pd.DataFrame) or transactions.empty:
        return pd.DataFrame(), empty_insights.copy()

    df = transactions.copy()

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
    )

    if "customer_id" not in df.columns:
        if "account_id" in df.columns:
            df["customer_id"] = df["account_id"]
        else:
            raise ValueError(
                "Transactions must contain account_id or customer_id"
            )

    if "transaction_amount" not in df.columns:
        raise ValueError("Missing transaction_amount column")

    df["customer_id"] = df["customer_id"].astype(str).str.strip()

    df["transaction_amount"] = pd.to_numeric(
        df["transaction_amount"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["customer_id", "transaction_amount"]
    )

    df = df[df["customer_id"] != ""]

    if df.empty:
        return pd.DataFrame(), empty_insights.copy()

    profiles = df.groupby("customer_id").agg(
        total_transactions=("transaction_amount", "count"),
        total_amount=("transaction_amount", "sum"),
        average_amount=("transaction_amount", "mean"),
        median_amount=("transaction_amount", "median"),
        maximum_amount=("transaction_amount", "max"),
        minimum_amount=("transaction_amount", "min"),
        transaction_std=("transaction_amount", "std")
    ).reset_index()

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        )

        df["transaction_hour"] = df["timestamp"].dt.hour
        df["transaction_date"] = df["timestamp"].dt.date

        time_profiles = df.groupby("customer_id").agg(
            average_transaction_hour=("transaction_hour", "mean"),
            unique_transaction_days=("transaction_date", "nunique")
        ).reset_index()

        profiles = profiles.merge(
            time_profiles,
            on="customer_id",
            how="left"
        )

    optional_columns = {
        "device_id": "unique_devices",
        "ip_address": "unique_ip_addresses",
        "location": "unique_locations",
        "beneficiary_id": "unique_beneficiaries",
        "event_type": "unique_event_types"
    }

    for source_column, output_column in optional_columns.items():

        if source_column in df.columns:

            counts = (
                df.groupby("customer_id")[source_column]
                .nunique()
                .reset_index(name=output_column)
            )

            profiles = profiles.merge(
                counts,
                on="customer_id",
                how="left"
            )

    profiles["transaction_std"] = (
        profiles["transaction_std"].fillna(0)
    )

    profiles["amount_deviation"] = (
        profiles["maximum_amount"] -
        profiles["average_amount"]
    )

    profiles["high_value_transactions"] = (
        profiles["maximum_amount"] >
        profiles["average_amount"] * 2
    )

    profiles["behavior_risk_score"] = 0

    profiles.loc[
        profiles["high_value_transactions"],
        "behavior_risk_score"
    ] += 30

    risk_rules = {
        "unique_devices": (2, 20),
        "unique_ip_addresses": (2, 20),
        "unique_locations": (2, 15),
        "unique_beneficiaries": (3, 15)
    }

    for column, (threshold, points) in risk_rules.items():

        if column in profiles.columns:

            profiles.loc[
                profiles[column] > threshold,
                "behavior_risk_score"
            ] += points

    profiles["behavior_risk_score"] = (
        profiles["behavior_risk_score"].clip(0, 100)
    )

    profiles["behavior_risk_level"] = pd.cut(
        profiles["behavior_risk_score"],
        bins=[-1, 30, 60, 100],
        labels=["Low", "Medium", "High"]
    )

    insights = {
        "total_accounts": int(len(profiles)),
        "high_risk_accounts": int(
            (profiles["behavior_risk_level"] == "High").sum()
        ),
        "medium_risk_accounts": int(
            (profiles["behavior_risk_level"] == "Medium").sum()
        ),
        "low_risk_accounts": int(
            (profiles["behavior_risk_level"] == "Low").sum()
        ),
        "average_risk_score": round(
            float(profiles["behavior_risk_score"].mean()), 2
        ),
        "total_transactions": int(len(df))
    }

    return profiles, insights
