"""第10章 6人いれば、必ず

実行：python3 ch10.py
"""
from itertools import combinations, product
from collections import Counter
from math import comb
import random
import networkx as nx
from kensa import ALL, check


def mono(G, k):
    """たがいに結ばれた、または結ばれていない k 人の組の数"""
    count = 0
    for group in combinations(G, k):
        pairs = list(combinations(group, 2))
        links = sum(v in G[u] for u, v in pairs)
        if links == 0 or links == len(pairs):
            count += 1
    return count


six = [G for G in ALL if len(G) == 6]
check(lambda G: mono(G, 3) > 0, six)
five = [G for G in ALL if len(G) == 5]
check(lambda G: mono(G, 3) > 0, five)
print("5 人の例外", sum(mono(G, 3) == 0 for G in five),
      "種類")


count = Counter(mono(G, 3) for G in six)
for k in sorted(count):
    print(f"{k:2} 組：{count[k]:3} 種類")


def bound(s, t):
    if s == 2:
        return t
    if t == 2:
        return s
    return bound(s - 1, t) + bound(s, t - 1)


for s, t in [(3, 3), (3, 4), (4, 4), (5, 5)]:
    print(f"R({s},{t}) は {bound(s, t)} 以下")


def circulant(n, steps):
    """円に並べた n 人。steps だけ離れた 2 人を結ぶ"""
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from((i, (i + d) % n)
                     for i in range(n) for d in steps)
    return G


def escape(n, s, t):
    """s 人の知り合いも、t 人の知らない組も無い並べ方"""
    half = range(1, n // 2 + 1)
    for k in range(len(half) + 1):
        for steps in combinations(half, k):
            G = circulant(n, steps)
            C = nx.complement(G)
            if (clique(G) < s and clique(C) < t):
                return steps


def clique(G):
    return max(len(c) for c in nx.find_cliques(G))


for n, s, t in [(5, 3, 3), (8, 3, 4), (17, 4, 4),
                (18, 4, 4)]:
    print(f"{n} 人で R({s},{t}) の例外：",
          escape(n, s, t))


for n in (6, 17, 43):
    m = comb(n, 2)
    print(f"{n} 人：2 の {m} 乗は、",
          f"{len(str(2 ** m))} 桁の数")


for p in (5, 13, 17, 29, 37, 41):
    squares = {x * x % p for x in range(1, p)}
    G = circulant(p, squares)
    C = nx.complement(G)
    print(f"{p} 人：知り合いの最大 {clique(G)} 人、",
          f"知らない組の最大 {clique(C)} 人", sep="")


def average(n, k):
    return comb(n, k) * 2 / 2 ** comb(k, 2)


for k in (4, 5, 10, 20):
    n = k
    while average(n + 1, k) < 1:
        n += 1
    print(f"{n} 人の集まりに、{k} 人組の例外がある")

rng = random.Random(1)
hits = [mono(nx.gnp_random_graph(8, 0.5, seed=rng), 4)
        for _ in range(4000)]
print("8 人・4 人組：平均", sum(hits) / len(hits),
      "計算", average(8, 4))
print("1 組も無かった回数", hits.count(0))
