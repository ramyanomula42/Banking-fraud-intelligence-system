import pandas as pd

from graph_analysis import (
    build_transaction_graph,
    analyse_network
)

df = pd.read_csv("transactions.csv")

graph = build_transaction_graph(df)

results = analyse_network(graph)

print("Graph Statistics:")
print(results["statistics"])

print("\nFraud Chains:")
print(results["fraud_chains"])

print("\nShared Beneficiaries:")
print(results["shared_beneficiaries"])

print("\nHigh Connection Accounts:")
print(results["high_connection_accounts"])