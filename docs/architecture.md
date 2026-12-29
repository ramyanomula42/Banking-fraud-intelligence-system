 Fraud Nexa – System Architecture
 Overview:
Fraud Nexa is a Python-based behavioural fraud intelligence prototype that analyses transaction patterns, identifies suspicious activities and supports investigation workflows.
Main Application:
app21.py
The main Streamlit application that provides the user interface and application workflows.
Supporting Modules:
fraud_engine.py
Provides fraud detection and anomaly scoring functionality.
database.py
Contains database operations for application records.
graph_analysis.py
Provides graph-based account relationship analysis.
investigation_assistant.py
Provides investigation explanation functionality.
fraud_simulator.py
Generates simulated transaction data for demonstration and testing.
Processing Workflow:
1. Transaction data is loaded.
2. Customer behavioural features are calculated.
3. Unusual transaction patterns are identified.
4. Risk indicators are generated.
5. Related accounts and entities are analysed.
6. Investigators review suspicious activities.
7. Investigator feedback is recorded.
Technology:
Python, Streamlit, Pandas, NumPy, Scikit-learn, NetworkX, SQLite and Plotly.
Architecture Limitations:
The main application contains multiple responsibilities, including UI rendering, fraud scoring and investigation workflows.
Some supporting modules may operate independently from the main application.
Further modularization and integration testing are recommended.
Application Entry Point:
Run the application using: streamlit run app21.py
