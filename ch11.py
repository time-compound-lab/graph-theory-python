"""第11章 マッチング：足りないのは、だれのせいか

実行：python3 ch11.py
"""
from itertools import combinations, permutations
from itertools import product
import random
import networkx as nx
from kensa import ALL, check


def tables(n, m):
    """n 人と m 個の仕事の、できる・できないを全部"""
    jobs = [frozenset(c) for k in range(m + 1)
            for c in combinations(range(m), k)]
    return product(jobs, repeat=n)


def everyone(can, m):
    """全員に違う仕事を付けられるか（総当たり）"""
    ways = permutations(range(m), len(can))
    return any(all(j in s for j, s in zip(p, can))
               for p in ways)


def hall(can):
    """どの人の集まり S でも、できる仕事が |S| 以上か"""
    return all(len(frozenset().union(*S)) >= len(S)
               for k in range(1, len(can) + 1)
               for S in combinations(can, k))


for n, m in [(2, 2), (3, 3), (3, 4), (4, 4)]:
    count = same = 0
    for can in tables(n, m):
        count += 1
        same += everyone(can, m) == hall(can)
    print(f"{n} 人 {m} 仕事：{count} 通り中、",
          f"一致 {same} 通り", sep="")


def match(can):
    """can[人] = できる仕事。（組, 足りない人たち）を返す"""
    # 仕事 → 付いている人
    owner = {}

    def move(person, seen):
        """person に仕事を付ける。必要ならだれかを動かす"""
        for job in sorted(can[person]):
            if job in seen:
                continue
            seen.add(job)
            now = owner.get(job)
            if now is None or move(now, seen):
                owner[job] = person
                return True
        return False

    short = None
    for person in can:
        seen = set()
        if not move(person, seen) and short is None:
            short = {owner[j] for j in seen}
            short.add(person)
    return {p: j for j, p in owner.items()}, short


can = {"阿部": {"受付", "会計"}, "伊藤": {"受付"},
       "上田": {"会計"}, "江口": {"受付", "会計", "司会"}}
pairs, short = match(can)
print(pairs)
print("足りないのは", sorted(short))


def right(can, m):
    pairs, short = match(dict(enumerate(can)))
    if any(j not in can[p] for p, j in pairs.items()):
        return False
    if len(set(pairs.values())) != len(pairs):
        return False
    if short is None:
        return len(pairs) == len(can)
    jobs = frozenset().union(*(can[p] for p in short))
    # 足りない証拠が正しく、組の数は総当たりの最大と同じ
    best = max(k for k in range(len(can) + 1)
               for S in combinations(can, k)
               if everyone(S, m))
    return (len(jobs) < len(short)
            and len(pairs) == best)


print(all(right(can, 3) for can in tables(3, 3)),
      all(right(can, 4) for can in tables(4, 4)))


rng = random.Random(7)
deck = [n for n in range(1, 14) for _ in range(4)]
perfect = lucky = 0
for _ in range(1000):
    rng.shuffle(deck)
    piles = {i: set(deck[4 * i:4 * i + 4])
             for i in range(13)}
    pairs, short = match(piles)
    perfect += len(pairs) == 13
    # 選び直しなし：前の山から、空いた数字を取るだけ
    used = set()
    for pile in piles.values():
        free = pile - used
        if free:
            used.add(min(free))
    lucky += len(used) == 13
print("選び直しあり", perfect, "回")
print("選び直しなし", lucky, "回")


def first_failure():
    for n in range(1, 5):
        for can in tables(n, n):
            enough = all(len(s) >= 2 for s in can)
            if enough and not everyone(can, n):
                return can


for i, s in enumerate(first_failure() or ()):
    print(f"人 {i}：仕事 {sorted(s)}")


def cover(G):
    """辺を全部見張るのに要る、頂点の最小の数"""
    for k in range(len(G) + 1):
        for S in combinations(G, k):
            if all(u in S or v in S
                   for u, v in G.edges):
                return k


def biggest(G):
    return len(nx.max_weight_matching(
        G, maxcardinality=True))


check(lambda G: biggest(G) == cover(G))
check(lambda G: not nx.is_bipartite(G)
      or biggest(G) == cover(G))
