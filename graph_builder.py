import networkx as nx
import matplotlib.pyplot as plt

def build_graph(df):
    G = nx.DiGraph()

    for _, row in df.iterrows():
        G.add_edge(row["sender"], row["receiver"])

    plt.figure(figsize=(8, 6))

    pos = nx.spring_layout(G)

    nx.draw(
        G,
        pos,
        with_labels=True,
        node_size=3000,
        font_size=10
    )

    return plt