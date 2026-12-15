import io
from datetime import datetime

import pandas as pd
import streamlit as st

from fraud_engine import load_transactions, analyse_transactions
from graph_analysis import build_transaction_graph, analyse_network
from fraud_simulator import simulate_transaction
from investigation_assistant import explain_transaction

try:
    from modules.behavioural_profiling import build_behavior_profiles
    BEHAVIOUR_AVAILABLE = True
except ImportError:
    BEHAVIOUR_AVAILABLE = False


st.set_page_config(
    page_title="Banking Fraud Intelligence",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


DEMO_USERNAME = "admin"
DEMO_PASSWORD = "admin123"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.markdown(
        "<h1 style='text-align:center;'>🔐 Banking Fraud Intelligence</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align:center;'>Secure dashboard login</p>",
        unsafe_allow_html=True
    )
    _, login_col, _ = st.columns([1, 1.2, 1])
    with login_col:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted:
            if username == DEMO_USERNAME and password == DEMO_PASSWORD:
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Incorrect username or password.")
    st.stop()

if st.sidebar.button("Logout", use_container_width=True):
    st.session_state.logged_in = False
    st.rerun()


def first_existing_column(frame, candidates):
    """Return the first candidate column present in a DataFrame."""
    for name in candidates:
        if name in frame.columns:
            return name
    return None


def safe_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def risk_counts(frame):
    if "risk_level" not in frame.columns:
        return 0, 0, 0
    levels = frame["risk_level"].astype(str).str.lower()
    high = int(levels.str.contains("high|critical", regex=True).sum())
    medium = int(levels.str.contains("medium|moderate", regex=True).sum())
    low = int(levels.str.contains("low", regex=True).sum())
    return high, medium, low


def make_pdf_report(title, summary, table_frame):
    """Create a compact PDF report using ReportLab."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    )

    buffer = io.BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=24,
        leftMargin=24,
        topMargin=24,
        bottomMargin=24
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph(title, styles["Title"]),
        Paragraph(
            f"Generated: {datetime.now().strftime('%d-%b-%Y %H:%M:%S')}",
            styles["Normal"]
        ),
        Spacer(1, 12)
    ]
    for line in summary:
        story.append(Paragraph(str(line), styles["Normal"]))
    story.append(Spacer(1, 12))

    report_frame = table_frame.copy().head(35).fillna("")
    if report_frame.empty:
        data = [["No records available"]]
    else:
        data = [list(map(str, report_frame.columns))]
        data.extend(report_frame.astype(str).values.tolist())

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F2F5F8")])
    ]))
    story.append(table)
    document.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def add_customer_risk_scores(frame):
    """Aggregate transaction risk by customer when a customer field exists."""
    customer_col = first_existing_column(
        frame, ["customer_id", "customer", "user_id", "account_id"]
    )
    if not customer_col:
        return pd.DataFrame()

    temp = frame.copy()
    score_col = first_existing_column(
        temp, ["risk_score", "fraud_score", "anomaly_score"]
    )
    if score_col:
        temp["_score"] = safe_numeric(temp[score_col]).fillna(0)
    elif "risk_level" in temp.columns:
        level_map = {
            "low": 15, "medium": 50, "high": 85, "critical": 100
        }
        temp["_score"] = (
            temp["risk_level"].astype(str).str.lower().map(level_map).fillna(0)
        )
    else:
        temp["_score"] = 0

    output = temp.groupby(customer_col, dropna=False).agg(
        transactions=("_score", "size"),
        average_risk=("_score", "mean"),
        maximum_risk=("_score", "max")
    ).reset_index()
    output["average_risk"] = output["average_risk"].round(2)
    output["maximum_risk"] = output["maximum_risk"].round(2)
    output["customer_risk_band"] = pd.cut(
        output["average_risk"],
        bins=[-1, 30, 60, 1000],
        labels=["Low", "Medium", "High"]
    ).astype(str)
    return output.sort_values("average_risk", ascending=False)



@st.cache_data
def load_dashboard_data():
    tx = load_transactions()
    analysed = analyse_transactions(tx)
    if not isinstance(tx, pd.DataFrame):
        tx = pd.DataFrame(tx)
    if not isinstance(analysed, pd.DataFrame):
        analysed = pd.DataFrame(analysed)
    return tx, analysed


st.title("🔍 Banking Fraud Intelligence System")
st.caption(
    "Transaction Monitoring • Explainable AI • Network Intelligence • "
    "Behavioural Profiling • Investigation Management"
)

try:
    transactions, results = load_dashboard_data()
    if transactions.empty:
        st.error("The transaction dataset is empty.")
        st.stop()
except Exception as exc:
    st.error(f"Unable to load transaction data: {exc}")
    st.stop()


if len(results) == len(transactions):
    display_data = results.copy()
    for column in transactions.columns:
        if column not in display_data.columns:
            display_data[column] = transactions[column].values
else:
    display_data = results.copy()

high_count, medium_count, low_count = risk_counts(display_data)
risk_score_col = first_existing_column(
    display_data, ["risk_score", "fraud_score", "anomaly_score"]
)
if risk_score_col:
    display_data["_dashboard_risk_score"] = safe_numeric(
        display_data[risk_score_col]
    )
else:
    level_scores = {"low": 15, "medium": 50, "high": 85, "critical": 100}
    if "risk_level" in display_data.columns:
        display_data["_dashboard_risk_score"] = (
            display_data["risk_level"].astype(str).str.lower()
            .map(level_scores).fillna(0)
        )
    else:
        display_data["_dashboard_risk_score"] = 0


behavioural_results = pd.DataFrame()
customer_profiles = pd.DataFrame()
behaviour_error = None
if BEHAVIOUR_AVAILABLE:
    try:
        behavioural_results, customer_profiles = build_behavior_profiles(
            transactions
        )
        if not isinstance(behavioural_results, pd.DataFrame):
            behavioural_results = pd.DataFrame(behavioural_results)
        if not isinstance(customer_profiles, pd.DataFrame):
            customer_profiles = pd.DataFrame(customer_profiles)
    except Exception as exc:
        behaviour_error = str(exc)

if "fraud_cases" not in st.session_state:
    st.session_state.fraud_cases = []


pages = [
    "Overview",
    "Transaction Analysis",
    "Machine Learning",
    "Graph Analysis",
    "Behavioural Profiling",
    "Fraud Simulator",
    "Investigation Assistant",
    "Advanced Risk Analytics",
    "Real-Time Fraud Alerts",
    "Device & IP Intelligence",
    "Geographical Fraud Analysis",
    "Customer Risk Scoring",
    "Fraud Case Management",
    "Reports & Data Export"
]

st.sidebar.title("🔍 Dashboard Navigation")
st.sidebar.success("ADVANCED DASHBOARD LOADED")
st.sidebar.caption(f"{len(pages)} dashboard pages available")

page = st.sidebar.radio(
    "Choose a feature",
    options=pages,
    index=0,
    key="main_dashboard_navigation"
)

st.sidebar.divider()
st.sidebar.caption(f"Loaded transactions: {len(transactions):,}")
st.sidebar.caption("Banking Fraud Intelligence Prototype")


if page == "Overview":
    st.header("Fraud Monitoring Overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Transactions", f"{len(display_data):,}")
    c2.metric("High / Critical Risk", f"{high_count:,}")
    c3.metric("Medium Risk", f"{medium_count:,}")
    c4.metric("Low Risk", f"{low_count:,}")

    st.subheader("Transaction Risk Distribution")
    if "risk_level" in display_data.columns:
        risk_distribution = (
            display_data["risk_level"].fillna("Unknown")
            .astype(str).value_counts()
        )
        st.bar_chart(risk_distribution)
    else:
        st.info("Risk-level field is not available in the analysis output.")

    amount_col = first_existing_column(
        display_data,
        ["transaction_amount", "amount", "txn_amount", "value"]
    )
    if amount_col:
        amount_data = safe_numeric(display_data[amount_col])
        st.metric(
            "Total Transaction Value",
            f"{amount_data.sum():,.2f}"
        )

    st.subheader("Recent Transactions")
    st.dataframe(display_data.tail(20), use_container_width=True)

    st.subheader("High-Risk Transactions")
    if "risk_level" in display_data.columns:
        high_rows = display_data[
            display_data["risk_level"].astype(str).str.lower()
            .isin(["high", "critical"])
        ]
        st.dataframe(high_rows, use_container_width=True)
    else:
        st.info("No risk_level field is available.")


elif page == "Transaction Analysis":
    st.header("Transaction Analysis & Advanced Search")

    search_text = st.text_input(
        "Search transaction, customer, account, beneficiary or device"
    )
    filtered = display_data.copy()

    if "risk_level" in filtered.columns:
        levels = sorted(filtered["risk_level"].dropna().astype(str).unique())
        chosen_levels = st.multiselect(
            "Risk level", levels, default=levels
        )
        filtered = filtered[
            filtered["risk_level"].astype(str).isin(chosen_levels)
        ]

    if search_text.strip():
        searchable = filtered.astype(str).apply(
            lambda col: col.str.contains(
                search_text, case=False, na=False, regex=False
            )
        ).any(axis=1)
        filtered = filtered[searchable]

    date_col = first_existing_column(
        filtered, ["transaction_date", "timestamp", "date", "created_at"]
    )
    if date_col:
        parsed_dates = pd.to_datetime(filtered[date_col], errors="coerce")
        valid_dates = parsed_dates.dropna()
        if not valid_dates.empty:
            start_date, end_date = st.date_input(
                "Transaction date range",
                value=(valid_dates.min().date(), valid_dates.max().date())
            )
            filtered = filtered[
                (parsed_dates.dt.date >= start_date)
                & (parsed_dates.dt.date <= end_date)
            ]

    st.write(f"Showing **{len(filtered):,}** matching transactions.")
    st.dataframe(filtered, use_container_width=True)

    st.subheader("High-Risk Transactions")
    if "risk_level" in display_data.columns:
        high_rows = display_data[
            display_data["risk_level"].astype(str).str.lower()
            .isin(["high", "critical"])
        ]
        st.metric("High-risk records", len(high_rows))
        st.dataframe(high_rows, use_container_width=True)

# =========================================================
# PAGE 3: MACHINE LEARNING + XAI
# =========================================================
elif page == "Machine Learning":
    st.header("Machine Learning Anomaly Detection")

    if "ml_prediction" in display_data.columns:
        unusual = display_data[
            pd.to_numeric(display_data["ml_prediction"], errors="coerce") == -1
        ]
        normal = display_data[
            pd.to_numeric(display_data["ml_prediction"], errors="coerce") == 1
        ]
        a, b = st.columns(2)
        a.metric("Unusual Transactions", len(unusual))
        b.metric("Normal Transactions", len(normal))
        st.subheader("Detected Anomalies")
        st.dataframe(unusual, use_container_width=True)
    else:
        st.warning(
            "ml_prediction is not present in the analysis results. "
            "The dashboard will not invent ML predictions."
        )

    st.divider()
    st.subheader("Explainable AI — Why was this transaction flagged?")
    if display_data.empty:
        st.info("No transaction records available.")
    else:
        id_col = first_existing_column(
            display_data, ["transaction_id", "txn_id", "id"]
        )
        if id_col:
            choices = display_data[id_col].astype(str).tolist()
            selected_id = st.selectbox("Choose transaction", choices)
            selected_row = display_data[
                display_data[id_col].astype(str) == selected_id
            ].iloc[0]
        else:
            selected_index = st.number_input(
                "Select row number",
                min_value=0,
                max_value=max(0, len(display_data) - 1),
                value=0,
                step=1
            )
            selected_row = display_data.iloc[int(selected_index)]

        st.json(selected_row.drop(labels=["_dashboard_risk_score"],
                                  errors="ignore").to_dict())
        try:
            explanation = explain_transaction(selected_row)
            st.write(explanation)
        except Exception as exc:
            st.warning(
                f"The investigation explanation function could not explain "
                f"this record: {exc}"
            )


elif page == "Graph Analysis":
    st.header("Transaction Network & Graph Intelligence")
    try:
        graph = build_transaction_graph(transactions)
        network = analyse_network(graph)
        stats = network.get("statistics", {})

        a, b, c, d = st.columns(4)
        a.metric("Total Nodes", stats.get("total_nodes", 0))
        b.metric("Connections", stats.get("total_connections", 0))
        c.metric("Accounts", stats.get("total_accounts", 0))
        d.metric("Beneficiaries", stats.get("total_beneficiaries", 0))

        st.subheader("Connected Network Groups")
        chains = network.get("fraud_chains", [])
        if chains:
            st.dataframe(pd.DataFrame(chains), use_container_width=True)
        else:
            st.info("No connected network groups returned.")

        st.subheader("Shared Beneficiaries")
        shared = network.get("shared_beneficiaries", [])
        if shared:
            st.dataframe(pd.DataFrame(shared), use_container_width=True)
        else:
            st.info("No shared beneficiaries returned.")

        st.subheader("High-Connection Accounts")
        connected = network.get("high_connection_accounts", [])
        if connected:
            st.dataframe(pd.DataFrame(connected), use_container_width=True)
        else:
            st.info("No high-connection accounts returned.")

        st.caption(
            "Network connections are investigative indicators, not proof "
            "that an account or customer committed fraud."
        )
    except Exception as exc:
        st.error(f"Graph analysis error: {exc}")


elif page == "Behavioural Profiling":
    st.header("Customer Behavioural Profiling")
    if not BEHAVIOUR_AVAILABLE:
        st.error(
            "Could not import modules.behavioural_profiling."
        )
        st.code(
            "Check that modules/behavioural_profiling.py exists "
            "and defines build_behavior_profiles(transactions)."
        )
    elif behaviour_error:
        st.error(f"Behavioural profiling failed: {behaviour_error}")
    else:
        st.subheader("Customer Profiles")
        if not customer_profiles.empty:
            st.metric("Customers Profiled", len(customer_profiles))
            st.dataframe(customer_profiles, use_container_width=True)
        else:
            st.info("No customer profiles were returned.")

        st.subheader("Behavioural Anomaly Alerts")
        if not behavioural_results.empty:
            behaviour_score_col = first_existing_column(
                behavioural_results,
                ["behaviour_score", "behavior_score", "anomaly_score"]
            )
            if behaviour_score_col:
                scores = safe_numeric(
                    behavioural_results[behaviour_score_col]
                )
                threshold = st.slider(
                    "Behaviour alert threshold",
                    min_value=0, max_value=100, value=30
                )
                alerts = behavioural_results[scores >= threshold]
                st.metric("Behavioural Alerts", len(alerts))
                st.dataframe(alerts, use_container_width=True)
            else:
                st.dataframe(
                    behavioural_results, use_container_width=True
                )
                st.warning(
                    "No recognised behaviour score column was found."
                )
        else:
            st.info("No behavioural results were returned.")


elif page == "Fraud Simulator":
    st.header("Fraud What-If Simulator")
    with st.form("fraud_simulator_form"):
        amount = st.number_input(
            "Transaction Amount", min_value=0.0, value=15000.0
        )
        device = st.text_input("Device ID", value="D999")
        event = st.selectbox(
            "Event Type",
            ["TRANSFER", "PURCHASE", "PASSWORD_RESET", "BENEFICIARY_ADD"]
        )
        average = st.number_input(
            "Customer Average Transaction Amount",
            min_value=1.0, value=1000.0
        )
        run_simulation = st.form_submit_button("Analyse Simulated Transaction")

    if run_simulation:
        try:
            simulated = simulate_transaction(
                amount, device, event, average
            )
            if isinstance(simulated, dict):
                if "risk_score" in simulated:
                    st.metric("Risk Score", simulated["risk_score"])
                if "risk_level" in simulated:
                    st.subheader(f"Risk Level: {simulated['risk_level']}")
                for alert in simulated.get("alerts", []):
                    st.warning(str(alert))
                if not simulated.get("alerts"):
                    st.info("No simulator alerts were returned.")
                st.json(simulated)
            else:
                st.write(simulated)
        except Exception as exc:
            st.error(f"Simulation error: {exc}")


elif page == "Investigation Assistant":
    st.header("Fraud Investigation Assistant")
    id_col = first_existing_column(
        display_data, ["transaction_id", "txn_id", "id"]
    )
    if display_data.empty:
        st.warning("No transactions available.")
    else:
        if id_col:
            selected_id = st.selectbox(
                "Select Transaction",
                display_data[id_col].astype(str).tolist()
            )
            selected = display_data[
                display_data[id_col].astype(str) == selected_id
            ].iloc[0]
        else:
            row_number = st.number_input(
                "Select transaction row",
                min_value=0,
                max_value=len(display_data) - 1,
                value=0
            )
            selected = display_data.iloc[int(row_number)]

        st.subheader("Transaction Details")
        st.json(selected.to_dict())
        st.subheader("Investigation Explanation")
        try:
            st.write(explain_transaction(selected))
        except Exception as exc:
            st.error(f"Investigation explanation error: {exc}")

        if st.button("Create Investigation Case"):
            case_id = f"CASE-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            st.session_state.fraud_cases.append({
                "case_id": case_id,
                "transaction_id": str(
                    selected.get(id_col, "Row") if id_col else "Row"
                ),
                "status": "Open",
                "priority": str(selected.get("risk_level", "Review")),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "notes": "Created from Investigation Assistant"
            })
            st.success(f"Created {case_id}")


elif page == "Advanced Risk Analytics":
    st.header("Advanced Risk Analytics")
    a, b, c, d = st.columns(4)
    a.metric("Transactions", len(display_data))
    b.metric("High / Critical", high_count)
    c.metric("Medium", medium_count)
    d.metric("Low", low_count)

    score_col = first_existing_column(
        display_data, ["risk_score", "fraud_score", "anomaly_score"]
    )
    if score_col:
        scores = safe_numeric(display_data[score_col]).dropna()
        st.subheader("Risk Score Distribution")
        if not scores.empty:
            st.line_chart(scores.reset_index(drop=True))
            st.write(scores.describe().to_frame("Risk score statistics"))
    else:
        st.info(
            "A numeric risk_score/fraud_score/anomaly_score column is "
            "needed for a score distribution."
        )

    date_col = first_existing_column(
        display_data, ["transaction_date", "timestamp", "date", "created_at"]
    )
    if date_col and "risk_level" in display_data.columns:
        trend = display_data[[date_col, "risk_level"]].copy()
        trend[date_col] = pd.to_datetime(trend[date_col], errors="coerce")
        trend = trend.dropna(subset=[date_col])
        if not trend.empty:
            trend["day"] = trend[date_col].dt.date
            trend["is_high_risk"] = (
                trend["risk_level"].astype(str).str.lower()
                .isin(["high", "critical"]).astype(int)
            )
            daily = trend.groupby("day")["is_high_risk"].sum()
            st.subheader("Daily High-Risk Transaction Trend")
            st.line_chart(daily)
    else:
        st.info("Date and risk_level fields are required for trend analysis.")

    amount_col = first_existing_column(
        display_data, ["transaction_amount", "amount", "txn_amount", "value"]
    )
    if amount_col and "risk_level" in display_data.columns:
        amount_risk = display_data[[amount_col, "risk_level"]].copy()
        amount_risk[amount_col] = safe_numeric(amount_risk[amount_col])
        st.subheader("Transaction Amount by Risk Level")
        st.bar_chart(
            amount_risk.groupby("risk_level")[amount_col].mean().dropna()
        )


elif page == "Real-Time Fraud Alerts":
    st.header("Fraud Alerts & Monitoring")
    st.caption(
        "This page evaluates the currently loaded dataset on each Streamlit "
        "rerun; it is not a live bank transaction feed."
    )
    if "risk_level" in display_data.columns:
        alerts = display_data[
            display_data["risk_level"].astype(str).str.lower()
            .isin(["high", "critical"])
        ].copy()
        st.metric("High / Critical Alerts", len(alerts))
        st.dataframe(alerts, use_container_width=True)
        if not alerts.empty:
            st.download_button(
                "Download alerts as CSV",
                alerts.to_csv(index=False).encode("utf-8"),
                file_name="fraud_alerts.csv",
                mime="text/csv"
            )
    else:
        st.warning("No risk_level field exists in the analysis results.")


elif page == "Device & IP Intelligence":
    st.header("Device & IP Intelligence")
    device_col = first_existing_column(
        display_data, ["device_id", "device", "device_fingerprint"]
    )
    ip_col = first_existing_column(
        display_data, ["ip_address", "ip", "source_ip", "ip_addr"]
    )
    account_col = first_existing_column(
        display_data, ["account_id", "customer_id", "user_id"]
    )

    if not device_col and not ip_col:
        st.warning(
            "Device/IP analysis requires a device_id or IP address column. "
            "No such column was found in your current dataset."
        )
    else:
        for label, col in [("Device", device_col), ("IP address", ip_col)]:
            if col:
                st.subheader(f"{label} reuse patterns")
                group_cols = [col]
                if account_col:
                    grouped = display_data.groupby(col, dropna=True).agg(
                        transaction_count=(col, "size"),
                        unique_accounts=(account_col, "nunique")
                    ).reset_index()
                    grouped = grouped.sort_values(
                        ["unique_accounts", "transaction_count"],
                        ascending=False
                    )
                    st.dataframe(grouped.head(50), use_container_width=True)
                    shared = grouped[grouped["unique_accounts"] > 1]
                    st.metric(
                        f"{label}s linked to multiple accounts",
                        len(shared)
                    )
                else:
                    grouped = (
                        display_data[col].value_counts(dropna=True)
                        .rename_axis(label).reset_index(name="transaction_count")
                    )
                    st.dataframe(grouped.head(50), use_container_width=True)


elif page == "Geographical Fraud Analysis":
    st.header("Geographical Fraud Analysis")
    lat_col = first_existing_column(
        display_data, ["latitude", "lat", "txn_latitude"]
    )
    lon_col = first_existing_column(
        display_data, ["longitude", "lon", "lng", "txn_longitude"]
    )
    location_col = first_existing_column(
        display_data, ["location", "city", "transaction_city", "country"]
    )

    if lat_col and lon_col:
        geo = display_data.copy()
        geo[lat_col] = safe_numeric(geo[lat_col])
        geo[lon_col] = safe_numeric(geo[lon_col])
        geo = geo.dropna(subset=[lat_col, lon_col])
        if not geo.empty:
            map_data = geo.rename(
                columns={lat_col: "latitude", lon_col: "longitude"}
            )
            st.map(map_data[["latitude", "longitude"]])
            st.dataframe(geo, use_container_width=True)
        else:
            st.warning("Latitude/longitude fields contain no valid coordinates.")
    elif location_col:
        st.subheader("Transactions by Location")
        location_summary = (
            display_data[location_col].fillna("Unknown")
            .value_counts().rename_axis("Location")
            .reset_index(name="Transactions")
        )
        st.bar_chart(location_summary.set_index("Location"))
        st.dataframe(location_summary, use_container_width=True)
        st.info(
            "A map requires latitude and longitude columns. "
            "Location names alone are shown as a summary."
        )
    else:
        st.warning(
            "No location, latitude or longitude fields were found in the "
            "current dataset."
        )


elif page == "Customer Risk Scoring":
    st.header("Customer-Level Risk Scoring")
    customer_scores = add_customer_risk_scores(display_data)
    if customer_scores.empty:
        st.warning(
            "Customer risk scoring requires customer_id, customer, user_id "
            "or account_id in the dataset."
        )
    else:
        st.metric("Customers Scored", len(customer_scores))
        st.dataframe(customer_scores, use_container_width=True)
        st.subheader("Customer Risk Band Distribution")
        st.bar_chart(
            customer_scores["customer_risk_band"].value_counts()
        )
        st.download_button(
            "Download customer risk scores",
            customer_scores.to_csv(index=False).encode("utf-8"),
            file_name="customer_risk_scores.csv",
            mime="text/csv"
        )
        st.caption(
            "Customer scores are aggregated indicators from the available "
            "transaction risk fields, not a verified credit or fraud decision."
        )


elif page == "Fraud Case Management":
    st.header("Fraud Investigation Case Management")
    cases = st.session_state.fraud_cases

    if cases:
        cases_frame = pd.DataFrame(cases)
        st.dataframe(cases_frame, use_container_width=True)
        selected_case_id = st.selectbox(
            "Select case to update",
            cases_frame["case_id"].tolist()
        )
        selected_index = next(
            i for i, case in enumerate(cases)
            if case["case_id"] == selected_case_id
        )
        with st.form("update_case_form"):
            new_status = st.selectbox(
                "Case status",
                ["Open", "Under Review", "Escalated", "Closed"],
                index=["Open", "Under Review", "Escalated", "Closed"].index(
                    cases[selected_index].get("status", "Open")
                )
            )
            new_priority = st.selectbox(
                "Priority", ["Low", "Medium", "High", "Critical"],
                index=(
                    ["Low", "Medium", "High", "Critical"].index(
                        cases[selected_index].get("priority", "Medium")
                    )
                    if cases[selected_index].get("priority") in
                    ["Low", "Medium", "High", "Critical"] else 1
                )
            )
            new_notes = st.text_area(
                "Investigation notes",
                value=cases[selected_index].get("notes", "")
            )
            update_case = st.form_submit_button("Update Case")
        if update_case:
            cases[selected_index]["status"] = new_status
            cases[selected_index]["priority"] = new_priority
            cases[selected_index]["notes"] = new_notes
            st.session_state.fraud_cases = cases
            st.success("Case updated.")
            st.rerun()

        st.download_button(
            "Export case register",
            cases_frame.to_csv(index=False).encode("utf-8"),
            file_name="fraud_case_register.csv",
            mime="text/csv"
        )
    else:
        st.info(
            "No cases have been created in this session. "
            "Create a case from the Investigation Assistant page."
        )


elif page == "Reports & Data Export":
    st.header("Investigation Reports & Data Export")

    st.subheader("Export transaction data")
    export_frame = display_data.copy()
    if "risk_level" in export_frame.columns:
        export_levels = sorted(
            export_frame["risk_level"].dropna().astype(str).unique()
        )
        selected_export_levels = st.multiselect(
            "Risk levels to include",
            export_levels,
            default=export_levels,
            key="export_risk_levels"
        )
        export_frame = export_frame[
            export_frame["risk_level"].astype(str).isin(
                selected_export_levels
            )
        ]

    st.write(f"Records ready for export: {len(export_frame):,}")
    st.download_button(
        "Download filtered transactions (CSV)",
        export_frame.to_csv(index=False).encode("utf-8"),
        file_name="banking_fraud_transactions.csv",
        mime="text/csv"
    )

    try:
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            export_frame.to_excel(
                writer, index=False, sheet_name="Transactions"
            )
            add_customer_risk_scores(export_frame).to_excel(
                writer, index=False, sheet_name="Customer Risk"
            )
            if st.session_state.fraud_cases:
                pd.DataFrame(st.session_state.fraud_cases).to_excel(
                    writer, index=False, sheet_name="Cases"
                )
        st.download_button(
            "Download Excel workbook",
            excel_buffer.getvalue(),
            file_name="banking_fraud_report.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )
    except Exception as exc:
        st.info(
            f"Excel export is unavailable ({exc}). CSV export still works."
        )

    st.subheader("PDF Investigation Summary")
    if st.button("Generate PDF report"):
        try:
            summary = [
                f"Total transactions: {len(display_data)}",
                f"High / critical risk: {high_count}",
                f"Medium risk: {medium_count}",
                f"Low risk: {low_count}",
                f"Investigation cases in this session: "
                f"{len(st.session_state.fraud_cases)}"
            ]
            pdf_bytes = make_pdf_report(
                "Banking Fraud Intelligence Report",
                summary,
                export_frame
            )
            st.download_button(
                "Download PDF report",
                pdf_bytes,
                file_name="banking_fraud_investigation_report.pdf",
                mime="application/pdf"
            )
        except ImportError:
            st.error(
                "PDF export requires ReportLab. Install it using: "
                "pip install reportlab"
            )
        except Exception as exc:
            st.error(f"Could not generate PDF report: {exc}")


st.sidebar.divider()
st.sidebar.caption("Banking Fraud Intelligence System")
st.sidebar.caption("Academic / Demonstration Prototype")
