
import pandas as pd
import os
transaction = pd.read_csv("data/transaction.csv")
print("\n===== BANKING TRANSACTIONS =====")
print(transaction)
print("\n===== FRAUD DETECTION REPORT =====")
device_flag = transaction["device_id"] == "D999"
amount_flag = transaction["transaction_amount"] > 10000
password_flag = transaction["event_type"] == "PASSWORD_RESET"
beneficiary_flag = transaction["event_type"] == "BENEFICIARY_ADD"
suspicious_mask = (
    device_flag |
    amount_flag |
    password_flag |
    beneficiary_flag
)
suspicious_transaction = transaction[suspicious_mask].copy()
print("\n===== SUSPICIOUS ACTIVITIES =====")
for index, row in suspicious_transaction.iterrows():
    print("\nTransaction ID:", index)
    if row["device_id"] == "D999":
        print("ALERT: Suspicious device detected!")
    if row["transaction_amount"] > 10000:
        print("ALERT: Unusually high transaction detected!")
    if row["event_type"] == "PASSWORD_RESET":
        print("ALERT: Password reset detected!")
    if row["event_type"] == "BENEFICIARY_ADD":
        print("ALERT: New beneficiary added!")
total_transaction = len(transaction)
total_suspicious = len(suspicious_transaction)
safe_transaction = total_transaction - total_suspicious
print("\n===== FRAUD SUMMARY REPORT =====")
print("Total Transactions:", total_transaction)
print("Suspicious Transactions:", total_suspicious)
print("Safe Transactions:", safe_transaction)
print("\n===== SUSPICIOUS TRANSACTION DETAILS =====")
print(suspicious_transaction)
os.makedirs("data", exist_ok=True)
output_path = os.path.join("data", "fraud_report.csv")
suspicious_transaction.to_csv(output_path, index=False)
print("\n===== REPORT STATUS =====")
print("Fraud report saved successfully!")
print("File location:", os.path.abspath(output_path))
print("\n===== FRAUD ANALYSIS COMPLETED =====")
