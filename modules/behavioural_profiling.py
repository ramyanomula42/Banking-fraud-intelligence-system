
import pandas as pd


def build_behavior_profiles(transactions):

    if transactions is None or transactions.empty:
        return pd.DataFrame()

    df = transactions.copy()

    if "customer_id" not in df.columns:
        if "account_id" in df.columns:
            df["customer_id"] = df["account_id"]
        else:
            raise ValueError(
                "Transactions must contain account_id or customer_id"
            )

    required_columns = ["transaction_amount"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["transaction_amount"] = pd.to_numeric(
        df["transaction_amount"],
        errors="coerce"
    )

    df = df.dropna(subset=["transaction_amount"])

    if df.empty:
        return pd.DataFrame()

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

    if "device_id" in df.columns:
        device_profiles = df.groupby("customer_id").agg(
            unique_devices=("device_id", "nunique")
        ).reset_index()

        profiles = profiles.merge(
            device_profiles,
            on="customer_id",
            how="left"
        )

    if "ip_address" in df.columns:
        ip_profiles = df.groupby("customer_id").agg(
            unique_ip_addresses=("ip_address", "nunique")
        ).reset_index()

        profiles = profiles.merge(
            ip_profiles,
            on="customer_id",
            how="left"
        )

    if "location" in df.columns:
        location_profiles = df.groupby("customer_id").agg(
            unique_locations=("location", "nunique")
        ).reset_index()

        profiles = profiles.merge(
            location_profiles,
            on="customer_id",
            how="left"
        )

    if "beneficiary_id" in df.columns:
        beneficiary_profiles = df.groupby("customer_id").agg(
            unique_beneficiaries=("beneficiary_id", "nunique")
        ).reset_index()

        profiles = profiles.merge(
            beneficiary_profiles,
            on="customer_id",
            how="left"
        )

    if "event_type" in df.columns:
        event_profiles = df.groupby("customer_id").agg(
            unique_event_types=("event_type", "nunique")
        ).reset_index()

        profiles = profiles.merge(
            event_profiles,
            on="customer_id",
            how="left"
        )

    profiles["transaction_std"] = profiles[
        "transaction_std"
    ].fillna(0)

    profiles["amount_deviation"] = (
        profiles["maximum_amount"] - profiles["average_amount"]
    )

    profiles["high_value_transactions"] = profiles[
        "maximum_amount"
    ] > profiles["average_amount"] * 2

    profiles["behavior_risk_score"] = 0

    profiles.loc[
        profiles["high_value_transactions"],
        "behavior_risk_score"
    ] += 30

    if "unique_devices" in profiles.columns:
        profiles.loc[
            profiles["unique_devices"] > 2,
            "behavior_risk_score"
        ] += 20

    if "unique_ip_addresses" in profiles.columns:
        profiles.loc[
            profiles["unique_ip_addresses"] > 2,
            "behavior_risk_score"
        ] += 20

    if "unique_locations" in profiles.columns:
        profiles.loc[
            profiles["unique_locations"] > 2,
            "behavior_risk_score"
        ] += 15

    if "unique_beneficiaries" in profiles.columns:
        profiles.loc[
            profiles["unique_beneficiaries"] > 3,
            "behavior_risk_score"
        ] += 15

    profiles["behavior_risk_score"] = profiles[
        "behavior_risk_score"
    ].clip(0, 100)

    profiles["behavior_risk_level"] = pd.cut(
        profiles["behavior_risk_score"],
        bins=[-1, 30, 60, 100],
        labels=["Low", "Medium", "High"]
    )

    return profiles

    

      
             
