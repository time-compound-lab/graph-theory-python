"""第1章 頂点7個までのグラフは、1252種類しかない

実行：python3 ch01.py
"""
import networkx as nx

G = nx.Graph()
G.add_nodes_from([0, 1, 2, 3, 4])
G.add_edges_from([(0, 1), (0, 2), (1, 2), (2, 3)])

print("頂点の数", len(G))
print("辺の数", G.number_of_edges())
print("2 の隣", list(G[2]))
print("次数", dict(G.degree))


from itertools import combinations


def grow(graphs):
    """頂点が 1 つ多いグラフを全部作る（同型は 1 つだけ）"""
    n = len(graphs[0])
    found = {}
    for G in graphs:
        for k in range(n + 1):
            for friends in combinations(range(n), k):
                H = G.copy()
                H.add_node(n)
                for u in friends:
                    H.add_edge(n, u)
                # 次数の並びが同じものどうしだけを比べる
                ds = [d for _, d in H.degree]
                key = str(sorted(ds))
                same = found.setdefault(key, [])
                if not any(nx.is_isomorphic(H, F)
                           for F in same):
                    same.append(H)
    return sum(found.values(), [])


one = nx.Graph()
one.add_node(0)
level = [one]
for n in range(1, 7):
    print(f"頂点 {n}：{2 ** (n * (n - 1) // 2):6} 個 →",
          f"{len(level):4} 種類")
    level = grow(level)
print("頂点 7：", len(level), "種類")


atlas = [G for G in nx.graph_atlas_g() if len(G) == 7]
print(len(atlas), "種類")
rest = list(atlas)
for G in level:
    for H in rest:
        if nx.is_isomorphic(G, H):
            rest.remove(H)
            break
print("相手の見つからないグラフ：", len(rest))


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


def handshake(G):
    total = sum(d for _, d in G.degree)
    return total == 2 * G.number_of_edges()


check(handshake)


def twins(G):
    """次数が同じ 2 頂点があるか（1 頂点なら問わない）"""
    degrees = [d for _, d in G.degree]
    return len(G) < 2 or len(set(degrees)) < len(G)


check(twins)


from collections import defaultdict

for n in range(1, 8):
    groups = defaultdict(list)
    for G in ALL:
        if len(G) == n:
            key = [d for _, d in G.degree]
            key.sort(reverse=True)
            groups[tuple(key)].append(G)
    pairs = [k for k in groups if len(groups[k]) > 1]
    print(f"頂点 {n}：重なる並び {len(pairs)}")
    if n == 5:
        for key in pairs:
            print(key)
            for G in groups[key]:
                print("  ", list(G.edges))
