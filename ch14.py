"""第14章 試すことと、証明すること

実行：python3 ch14.py
"""
from itertools import permutations
import networkx as nx
from kensa import ALL, check


def omega(G):
    return max(len(c) for c in nx.find_cliques(G))


def alpha(G):
    return omega(nx.complement(G))


def chi(G):
    vs = list(G)

    def fits(i, color, k):
        if i == len(vs):
            return True
        near = {color.get(u) for u in G[vs[i]]}
        new = max(color.values(), default=-1) + 1
        return any(fits(i + 1, {**color, vs[i]: c}, k)
                   for c in range(min(new + 1, k))
                   if c not in near)

    k = 1
    while not fits(0, {}, k):
        k += 1
    return k


VALUES = {
    "χ": chi, "ω": omega, "α": alpha,
    "Δ": lambda G: max(d for _, d in G.degree),
    "ν": lambda G: len(nx.max_weight_matching(
        G, maxcardinality=True)),
}

table = [{x: f(G) for x, f in VALUES.items()}
         for G in ALL]
guesses = []
for a, b in permutations(VALUES, 2):
    k = max(row[a] - row[b] for row in table)
    if k <= 2:
        guesses.append((a, b, k))
        print(f"{a} ≤ {b} + {k}")


def grotzsch():
    """五角形にミチェルスキの作り方を 1 回（第8章）"""
    C = nx.cycle_graph(5)
    H = C.copy()
    for u, v in C.edges:
        H.add_edges_from([(u + 5, v), (v + 5, u)])
    H.add_edges_from((10, v + 5) for v in range(5))
    return H


outside = {
    "4 組のペア": nx.Graph(
        [(0, 1), (2, 3), (4, 5), (6, 7)]),
    "K8": nx.complete_graph(8),
    "グレッチュ": grotzsch(),
}
for a, b, k in guesses:
    broken = [name for name, G in outside.items()
              if VALUES[a](G) > VALUES[b](G) + k]
    print(f"{a} ≤ {b} + {k}：", *broken or ["壊れない"])


known = {7: 1044, 8: 12346, 9: 274668, 10: 12005168,
         11: 1018997864, 12: 165091172592}
for n, count in known.items():
    print(f"{n:2} 頂点 {count:>13,} 種類")


from collections import defaultdict


def looks(G):
    """同型なら必ず同じになる、安い目印"""
    return len(G), tuple(sorted(
        (d, *sorted(G.degree(u) for u in G[v]))
        for v, d in G.degree))


groups = defaultdict(list)
for i, G in enumerate(ALL):
    groups[looks(G)].append((i, G))


def number(G):
    """G が ALL の何番目と同型か"""
    return next(i for i, H in groups[looks(G)]
                if nx.is_isomorphic(G, H))


decks = defaultdict(list)
for i, G in enumerate(ALL):
    if len(G) >= 2:
        cards = [number(G.subgraph(set(G) - {v}))
                 for v in G]
        decks[tuple(sorted(cards))].append(i)

for same in decks.values():
    if len(same) > 1:
        for i in same:
            G = ALL[i]
            print(len(G), "頂点", list(G.edges))
print("札の束", len(decks), "種類")


from math import log2, log10

print("   頂点 ElogV  V×V  V×E   2^V")
for V in (10, 100, 1000, 10000):
    E = 4 * V
    steps = [E * log2(V), V * V, V * E, 2 ** V]
    powers = [round(log10(x)) for x in steps]
    print(f"{V:7}", *(f"{p:4}" for p in powers))
