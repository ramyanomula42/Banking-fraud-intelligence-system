import pandas as pd
import numpy as np


def build_behavior_profiles(df):

    data = df.copy()

    if data.empty:
        return pd.DataFrame(), pd.DataFrame()

    if "customer_id" not in data.columns:
        raise ValueError("customer_id column is missing")

    if "transaction_amount" not in data.columns:
        raise ValueError("transaction_amount column is missing")

    if "device_id" not in data.columns:
        data["device_id"] = "Unknown"

    if "timestamp" not in data.columns:
        data["timestamp"] = pd.NaT

    if "event_type" not in data.columns:
        data["event_type"] = "Unknown"

    data["transaction_amount"] = pd.to_numeric(
        data["transaction_amount"],
        errors="coerce"
    ).fillna(0)

    data["timestamp"] = pd.to_datetime(
        data["timestamp"],
        errors="coerce"
    )

    profiles = []

    for customer, group in data.groupby("customer_id"):

        average_amount = group["transaction_amount"].mean()
        maximum_amount = group["transaction_amount"].max()
        transaction_count = len(group)

        known_devices = group["device_id"].dropna().unique().tolist()

        profiles.append({
            "customer_id": customer,
            "total_transactions": transaction_count,
            "average_transaction": round(average_amount, 2),
            "maximum_transaction": round(maximum_amount, 2),
            "known_devices": known_devices,
            "device_count": len(known_devices),
            "last_transaction": group["timestamp"].max()
        })

    customer_profiles = pd.DataFrame(profiles)

    data["behaviour_score"] = 0

    for customer, group in data.groupby("customer_id"):

        average = group["transaction_amount"].mean()
        std = group["transaction_amount"].std()

        if pd.isna(std) or std == 0:
            std = max(average * 0.5, 1)

        for index in group.index:

            score = 0

            amount = data.loc[index, "transaction_amount"]

            if amount > average + (2 * std):
                score += 40

            device = data.loc[index, "device_id"]

            previous_devices = group.loc[
                group.index < index,
                "device_id"
            ].dropna().unique()

            if len(previous_devices) > 0 and device not in previous_devices:
                score += 30

            event = data.loc[index, "event_type"]

            if event in ["PASSWORD_RESET", "BENEFICIARY_ADD"]:
                score += 20

            data.loc[index, "behaviour_score"] = min(score, 100)

    data["behaviour_level"] = data["behaviour_score"].apply(
        lambda score:
        "High" if score >= 60
        else "Medium" if score >= 30
        else "Low"
    )

    return data, customer_profiles