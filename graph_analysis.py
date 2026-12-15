
import networkx as nx
import pandas as pd


def build_transaction_graph(df):

    graph = nx.MultiDiGraph()

    if df is None or df.empty:
        return graph

    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()

    account_col = next(
        (c for c in ["account_id", "customer_id"]
         if c in df.columns), None
    )

    beneficiary_col = next(
        (c for c in ["beneficiary_id", "counterparty_id"]
         if c in df.columns), None
    )

    transaction_col = next(
        (c for c in ["transaction_id", "id"]
         if c in df.columns), None
    )

    amount_col = next(
        (c for c in ["transaction_amount", "amount"]
         if c in df.columns), None
    )

    timestamp_col = next(
        (c for c in ["timestamp", "transaction_date"]
         if c in df.columns), None
    )

    if account_col is None or beneficiary_col is None:
        return graph

    for index, row in df.iterrows():

        account_value = row[account_col]
        beneficiary_value = row[beneficiary_col]

        if pd.isna(account_value) or pd.isna(beneficiary_value):
            continue

        account = ("Account", str(account_value).strip())
        beneficiary = ("Beneficiary", str(beneficiary_value).strip())

        if not account[1] or not beneficiary[1]:
            continue

        graph.add_node(
            account,
            node_type="Account",
            label=account[1]
        )

        graph.add_node(
            beneficiary,
            node_type="Beneficiary",
            label=beneficiary[1]
        )

        amount = 0.0

        if amount_col:
            value = pd.to_numeric(
                row[amount_col],
                errors="coerce"
            )

            if pd.notna(value):
                amount = float(value)

        transaction_id = (
            str(row[transaction_col])
            if transaction_col and pd.notna(row[transaction_col])
            else str(index)
        )

        timestamp = (
            str(row[timestamp_col])
            if timestamp_col and pd.notna(row[timestamp_col])
            else "Unknown"
        )

        graph.add_edge(
            account,
            beneficiary,
            transaction_id=transaction_id,
            amount=amount,
            timestamp=timestamp
        )

    return graph


def get_fraud_chains(graph):

    if graph is None or graph.number_of_nodes() == 0:
        return []

    undirected_graph = nx.Graph(graph)

    chains = []

    for component in nx.connected_components(undirected_graph):

        if len(component) < 2:
            continue

        subgraph = graph.subgraph(component)

        accounts = [
            node[1] for node in component
            if node[0] == "Account"
        ]

        beneficiaries = [
            node[1] for node in component
            if node[0] == "Beneficiary"
        ]

        chains.append({
            "nodes": [str(node[1]) for node in component],
            "accounts": accounts,
            "beneficiaries": beneficiaries,
            "number_of_connections": subgraph.number_of_edges(),
            "number_of_accounts": len(accounts),
            "number_of_beneficiaries": len(beneficiaries)
        })

    return sorted(
        chains,
        key=lambda x: x["number_of_connections"],
        reverse=True
    )


def detect_shared_beneficiaries(graph):

    results = []

    if graph is None:
        return results

    for node, data in graph.nodes(data=True):

        if data.get("node_type") != "Beneficiary":
            continue

        accounts = list(graph.predecessors(node))

        if len(accounts) > 1:

            results.append({
                "beneficiary": node[1],
                "connected_accounts": [
                    account[1] for account in accounts
                ],
                "account_count": len(accounts),
                "risk_level": "High"
            })

    return sorted(
        results,
        key=lambda x: x["account_count"],
        reverse=True
    )


def detect_high_connection_accounts(graph, threshold=3):

    results = []

    if graph is None:
        return results

    for node, data in graph.nodes(data=True):

        if data.get("node_type") != "Account":
            continue

        connections = len(set(graph.successors(node)))

        if connections >= threshold:

            results.append({
                "account": node[1],
                "connections": connections,
                "risk_level": "High"
            })

    return sorted(
        results,
        key=lambda x: x["connections"],
        reverse=True
    )


def get_graph_statistics(graph):

    if graph is None:
        graph = nx.MultiDiGraph()

    return {
        "total_nodes": graph.number_of_nodes(),

        "total_connections": graph.number_of_edges(),

        "total_accounts": sum(
            1 for _, data in graph.nodes(data=True)
            if data.get("node_type") == "Account"
        ),

        "total_beneficiaries": sum(
            1 for _, data in graph.nodes(data=True)
            if data.get("node_type") == "Beneficiary"
        )
    }


def analyse_network(graph):

    if graph is None:
        graph = nx.MultiDiGraph()

    return {
        "statistics": get_graph_statistics(graph),

        "fraud_chains": get_fraud_chains(graph),

        "shared_beneficiaries": detect_shared_beneficiaries(graph),

        "high_connection_accounts":
            detect_high_connection_accounts(graph)
    }
