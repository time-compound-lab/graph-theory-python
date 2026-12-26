"""小さいグラフを全部使って、主張を試す"""
import networkx as nx

ALL = [G for G in nx.graph_atlas_g() if len(G) > 0]


def check(claim, graphs=ALL):
    """claim(G) が成り立たない、最初のグラフを探す"""
    count = 0
    for G in graphs:
        count += 1
        if not claim(G):
            edges = [f"{u}-{v}" for u, v in G.edges]
            print(f"{count} 個目で反例：",
                  f"頂点 {len(G)} 個", sep="")
            print("辺", *edges)
            return G
    print(f"{count} 個すべてで成り立つ")
