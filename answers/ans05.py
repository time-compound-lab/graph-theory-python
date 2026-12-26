"""第5章の演習の解答（付録A）

実行：python3 answers/ans05.py
第5章のコード（ch05.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch05.py").read_text(encoding="utf-8"))

count = bad = 0
for G in digraphs(3, [None, -2, -1, 1, 2, 3]):
    late = any(w < 0 and u != 0
               for u, v, w in G.edges(data="weight"))
    if late or negative_cycle(G):
        continue
    count += 1
    bad += dijkstra(G, 0) != brute(G, 0)
print(count, "通りのうち、失敗", bad)


def in_place(G, s):
    memo = {v: INF for v in G}
    memo[s] = 0
    for k in range(len(G)):
        old = dict(memo)
        for u, v, w in G.edges(data="weight"):
            memo[v] = min(memo[v], memo[u] + w)
        if memo == old:
            return memo
    return None


weights = [None, -2, -1, 1, 2, 3]
print(all(in_place(G, 0) == bellman_ford(G, 0)
          for G in digraphs(3, weights)))


def no_skip(G, s):
    memo, heap = {s: 0}, [(0, s)]
    while heap:
        d, v = heapq.heappop(heap)
        for u, e in G[v].items():
            new = d + e["weight"]
            if new < memo.get(u, INF):
                memo[u] = new
                heapq.heappush(heap, (new, u))
    return memo


s = (0, 0)
print(no_skip(city, s) == fast_dijkstra(city, s))
