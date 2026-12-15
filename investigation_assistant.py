
def explain_transaction(row):
    reasons = []

    if str(row["device_id"]) == "D999":
        reasons.append("The transaction used a suspicious device.")

    if float(row["transaction_amount"]) > 10000:
        reasons.append("The transaction amount is unusually high.")

    if str(row["event_type"]) == "PASSWORD_RESET":
        reasons.append("A password reset event was detected.")

    if str(row["event_type"]) == "BENEFICIARY_ADD":
        reasons.append("A new beneficiary was added.")

    if int(row["ml_prediction"]) == -1:
        reasons.append("Machine learning identified unusual behaviour.")

    if not reasons:
        return "No major suspicious indicators were detected."

    explanation = "Investigation Findings:\n"

    for number, reason in enumerate(reasons, start=1):
        explanation += f"{number}. {reason}\n"

    explanation += "\nRecommendation: Review this transaction."

    return explanation
