"""第7章 平面グラフと、オイラーの公式

実行：python3 ch07.py
"""
from itertools import combinations
import networkx as nx
from kensa import ALL, check


def faces(G):
    """面を全部。面は、まわりの頂点を並べたリスト"""
    planar, emb = nx.check_planarity(G)
    left = {(u, v) for u in G for v in G[u]}
    found = []
    while left:
        u, v = start = min(left)
        face = []
        while True:
            face.append(u)
            left.remove((u, v))
            # v に着いたら、u の次に並んでいる頂点へ
            u, v = v, emb[v][u]["ccw"]
            if (u, v) == start:
                break
        found.append(face)
    return found


cube = nx.Graph([(0, 1), (1, 2), (2, 3), (3, 0),
                 (4, 5), (5, 6), (6, 7), (7, 4),
                 (0, 4), (1, 5), (2, 6), (3, 7)])
for face in faces(cube):
    print(face)


def euler(G):
    if not nx.is_connected(G) or len(G) == 1:
        return True
    if not nx.check_planarity(G)[0]:
        return True
    V, E = len(G), G.number_of_edges()
    return V - E + len(faces(G)) == 2


check(euler)


def bounds(G):
    if len(G) < 3 or not nx.check_planarity(G)[0]:
        return True
    few = G.number_of_edges() <= 3 * len(G) - 6
    return few and min(d for _, d in G.degree) <= 5


check(bounds)


def fake(G):
    V, E = len(G), G.number_of_edges()
    if V < 3 or E > 3 * V - 6:
        return True
    return nx.check_planarity(G)[0]


found = check(fake)
houses = nx.complete_bipartite_graph(3, 3)
print("3 軒の家と同じ形か",
      nx.is_isomorphic(found, houses))
sizes = [len(G) for G in ALL if not fake(G)]
print([sizes.count(n) for n in range(1, 8)])


K5 = nx.complete_graph(5)
K33 = nx.complete_bipartite_graph(3, 3)


def contains(G, H):
    """G の辺と頂点を消して、H と同じ形にできるか"""
    m = nx.isomorphism.GraphMatcher(G, H)
    return m.subgraph_is_monomorphic()


def bad_inside(G):
    """辺を縮めながら、K5 か K33 を探す"""
    if len(G) < 5 or G.number_of_edges() < 9:
        return False
    if contains(G, K5) or contains(G, K33):
        return True
    return any(bad_inside(nx.contracted_edge(
        G, e, self_loops=False, copy=True))
        for e in G.edges)


def wagner(G):
    return nx.check_planarity(G)[0] != bad_inside(G)


check(wagner)
print("描けないグラフ",
      [sum(not nx.check_planarity(G)[0]
           for G in ALL if len(G) == n)
       for n in range(1, 8)])


from fractions import Fraction as Q

for p in range(3, 10):
    for q in range(3, 10):
        r = Q(1, p) + Q(1, q) - Q(1, 2)
        if r > 0:
            E = 1 / r
            V, F = 2 * E / q, 2 * E / p
            print(f"{p} 角形が {q} 枚ずつ：",
                  f"頂点 {V} 辺 {E} 面 {F}")
