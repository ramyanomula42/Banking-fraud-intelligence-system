import streamlit as st
import pandas as pd

from database import (
    create_table,
    save_investigation,
    get_investigations
)



st.set_page_config(
    page_title="Banking Fraud Intelligence System",
    page_icon="🏦",
    layout="wide"
)

create_table()




if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "activity_log" not in st.session_state:
    st.session_state.activity_log = []




def login_page():

    st.title("🏦 Banking Fraud Intelligence System")
    st.subheader("Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if username == "admin" and password == "admin123":

            st.session_state.logged_in = True
            st.session_state.activity_log.append("Admin logged in")

            st.success("Login successful!")
            st.rerun()

        else:
            st.error("Invalid username or password")


if not st.session_state.logged_in:
    login_page()
    st.stop()




st.title("🏦 Banking Fraud Intelligence System")

st.write(
    "A system to monitor banking transactions, "
    "detect suspicious activities and manage investigations."
)

st.divider()




@st.cache_data
def load_data():

    df = pd.read_csv("data/transaction.csv")

    required_columns = [
        "device_id",
        "transaction_amount",
        "event_type"
    ]

    for column in required_columns:

        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    return df


try:
    df = load_data()

except Exception as error:
    st.error(f"Data loading error: {error}")
    st.stop()




df["is_suspicious"] = (
    (df["device_id"] == "D999") |
    (df["transaction_amount"] > 10000) |
    (df["event_type"] == "PASSWORD_RESET") |
    (df["event_type"] == "BENEFICIARY_ADD")
)

suspicious_transactions = df[df["is_suspicious"]].copy()
safe_transactions = df[~df["is_suspicious"]].copy()




def calculate_risk(row):

    score = 0

    if row["device_id"] == "D999":
        score += 3

    if row["transaction_amount"] > 10000:
        score += 3

    if row["event_type"] == "PASSWORD_RESET":
        score += 2

    if row["event_type"] == "BENEFICIARY_ADD":
        score += 2

    if score >= 5:
        return "High"

    elif score >= 2:
        return "Medium"

    return "Low"


df["risk_level"] = df.apply(calculate_risk, axis=1)




total_transactions = len(df)
total_suspicious = len(suspicious_transactions)
total_safe = len(safe_transactions)

suspicious_percentage = (
    total_suspicious / total_transactions * 100
    if total_transactions > 0
    else 0
)




st.subheader("📊 Transaction Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Transactions", total_transactions)
col2.metric("Suspicious Transactions", total_suspicious)
col3.metric("Safe Transactions", total_safe)
col4.metric("Suspicious Percentage", f"{suspicious_percentage:.2f}%")

st.divider()




st.subheader("🚨 Fraud Alert Center")

alert1, alert2, alert3 = st.columns(3)

alert1.metric(
    "High Value Alerts",
    len(df[df["transaction_amount"] > 10000])
)

alert2.metric(
    "Password Reset Alerts",
    len(df[df["event_type"] == "PASSWORD_RESET"])
)

alert3.metric(
    "Beneficiary Addition Alerts",
    len(df[df["event_type"] == "BENEFICIARY_ADD"])
)

st.divider()



st.subheader("⚠️ Risk Analysis")

risk_counts = (
    df["risk_level"]
    .value_counts()
    .reindex(["High", "Medium", "Low"], fill_value=0)
)

risk1, risk2, risk3 = st.columns(3)

risk1.metric("High Risk", int(risk_counts["High"]))
risk2.metric("Medium Risk", int(risk_counts["Medium"]))
risk3.metric("Low Risk", int(risk_counts["Low"]))

st.bar_chart(risk_counts)

st.divider()



st.subheader("📈 Transaction Analytics")

chart1, chart2 = st.columns(2)

with chart1:

    st.write("Suspicious vs Safe Transactions")

    chart_data = pd.DataFrame({
        "Category": ["Suspicious", "Safe"],
        "Count": [total_suspicious, total_safe]
    })

    st.bar_chart(chart_data.set_index("Category"))


with chart2:

    st.write("Event Type Distribution")

    st.bar_chart(df["event_type"].value_counts())


st.write("Device-wise Transaction Count")

st.bar_chart(df["device_id"].value_counts())

st.divider()




st.subheader("🔎 Transaction Filters")

filter1, filter2, filter3 = st.columns(3)

with filter1:

    selected_device = st.selectbox(
        "Select Device",
        ["All"] + sorted(df["device_id"].dropna().unique().tolist())
    )


with filter2:

    maximum_amount = (
        float(df["transaction_amount"].max())
        if not df.empty else 0.0
    )

    max_amount = st.number_input(
        "Maximum Transaction Amount",
        min_value=0.0,
        value=maximum_amount
    )


with filter3:

    selected_event = st.selectbox(
        "Select Event Type",
        ["All"] + sorted(df["event_type"].dropna().unique().tolist())
    )


filtered_df = df.copy()

if selected_device != "All":
    filtered_df = filtered_df[
        filtered_df["device_id"] == selected_device
    ]

filtered_df = filtered_df[
    filtered_df["transaction_amount"] <= max_amount
]

if selected_event != "All":
    filtered_df = filtered_df[
        filtered_df["event_type"] == selected_event
    ]


st.write("Filtered Transactions")

st.dataframe(filtered_df, use_container_width=True)

st.write(f"Filtered Records: {len(filtered_df)}")

st.divider()



st.subheader("📋 All Transactions")

st.dataframe(df, use_container_width=True)



st.subheader("🚨 Suspicious Transactions")

if not suspicious_transactions.empty:

    st.dataframe(
        suspicious_transactions,
        use_container_width=True
    )

else:

    st.success("No suspicious transactions detected.")



st.subheader("📥 Download Fraud Report")

fraud_report = df[df["is_suspicious"]].copy()

csv_report = fraud_report.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Fraud Report",
    data=csv_report,
    file_name="fraud_report.csv",
    mime="text/csv"
)

st.divider()



st.subheader("🕵️ Investigation Management")

if not suspicious_transactions.empty:

    selected_transaction = st.selectbox(
        "Select Transaction",
        suspicious_transactions.index.tolist(),
        format_func=lambda x: (
            f"Row {x} | "
            f"Device: {df.loc[x, 'device_id']} | "
            f"Amount: ₹{df.loc[x, 'transaction_amount']}"
        )
    )

    selected_row = df.loc[selected_transaction]

    st.write("### Transaction Details")

    detail1, detail2, detail3 = st.columns(3)

    detail1.metric("Device ID", selected_row["device_id"])

    detail2.metric(
        "Transaction Amount",
        f"₹{selected_row['transaction_amount']:,.2f}"
    )

    detail3.metric("Risk Level", selected_row["risk_level"])

    st.write("Event Type:", selected_row["event_type"])

    saved_records = get_investigations()

    previous_status = "Pending Investigation"

    if not saved_records.empty:

        matching_record = saved_records[
            saved_records["transaction_id"] == selected_transaction
        ]

        if not matching_record.empty:

            previous_status = matching_record.iloc[0][
                "investigation_status"
            ]

    status_options = [
        "Pending Investigation",
        "Under Review",
        "Resolved"
    ]

    selected_status = st.selectbox(
        "Investigation Status",
        status_options,
        index=(
            status_options.index(previous_status)
            if previous_status in status_options
            else 0
        )
    )

    if st.button("💾 Save Investigation"):

        investigation_data = {
            "transaction_id": int(selected_transaction),
            "device_id": str(selected_row["device_id"]),
            "transaction_amount": float(
                selected_row["transaction_amount"]
            ),
            "event_type": str(selected_row["event_type"]),
            "risk_level": str(selected_row["risk_level"]),
            "investigation_status": selected_status
        }

        try:

            save_investigation(investigation_data)

            st.session_state.activity_log.append(
                f"Investigation saved for row {selected_transaction}"
            )

            st.success("Investigation saved successfully!")

            st.rerun()

        except Exception as error:

            st.error(f"Database error: {error}")

else:

    st.info("No suspicious transactions available for investigation.")




st.divider()

st.subheader("🗂️ Saved Investigation Records")

try:

    saved_investigations = get_investigations()

    if not saved_investigations.empty:

        st.dataframe(
            saved_investigations,
            use_container_width=True
        )

        st.metric(
            "Total Saved Investigations",
            len(saved_investigations)
        )

    else:

        st.info("No investigation records saved yet.")

except Exception as error:

    st.error(f"Error loading investigation records: {error}")




st.divider()

st.subheader("📝 Admin Activity Log")

if st.session_state.activity_log:

    for activity in reversed(st.session_state.activity_log):
        st.write("•", activity)

else:

    st.info("No admin activity recorded.")




st.divider()

if st.button("Logout"):

    st.session_state.activity_log.append("Admin logged out")

    st.session_state.logged_in = False

    st.rerun()