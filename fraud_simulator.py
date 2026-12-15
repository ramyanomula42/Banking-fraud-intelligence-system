def simulate_transaction(
    amount,
    device_id,
    event_type,
    customer_average=1000
):
    alerts = []
    risk_score = 0

    if device_id == "D999":
        alerts.append("Transaction from suspicious device")
        risk_score += 40

    if amount > 10000:
        alerts.append("Transaction amount is unusually high")
        risk_score += 40

    if event_type == "PASSWORD_RESET":
        alerts.append("Password reset detected")
        risk_score += 20

    if event_type == "BENEFICIARY_ADD":
        alerts.append("New beneficiary added")
        risk_score += 20

    if customer_average > 0 and amount > customer_average * 3:
        alerts.append(
            "Amount is unusually high for this customer"
        )
        risk_score += 20

    risk_score = min(risk_score, 100)

    if risk_score >= 60:
        risk_level = "High"
    elif risk_score >= 30:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "alerts": alerts
    }