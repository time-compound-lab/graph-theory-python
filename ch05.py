"""第5章 最短路：証明の一行が、負の重みで破れる

実行：python3 ch05.py
"""
from itertools import permutations, product
import heapq
import networkx as nx
from kensa import ALL, check


def bfs(G, s):
    """s から各頂点への、最短の辺の本数"""
    dist = {s: 0}
    wave = [s]
    while wave:
        new = []
        for v in wave:
            for u in G[v]:
                if u not in dist:
                    dist[u] = dist[v] + 1
                    new.append(u)
        wave = new
    return dist


def bfs_ok(G):
    for s in G:
        # 総当たり：同じ頂点を通らない道を全部見る
        best = {s: 0}
        for v in G:
            if v != s:
                ps = nx.all_simple_paths(G, s, v)
                n = [len(p) - 1 for p in ps]
                if n:
                    best[v] = min(n)
        if bfs(G, s) != best:
            return False
    return True


check(bfs_ok, [G for G in ALL if len(G) <= 6])


INF = float("inf")

def dijkstra(G, s, show=False):
    memo = {v: INF for v in G}
    memo[s] = 0
    done = set()
    while len(done) < len(G):
        rest = [v for v in G if v not in done]
        # 手順 1：メモが最小の v
        v = min(rest, key=memo.get)
        # 手順 2：v を決まりにする
        done.add(v)
        # 手順 3：v から出る辺を調べる
        for u in G[v]:
            new = memo[v] + G[v][u]["weight"]
            if u not in done and new < memo[u]:
                memo[u] = new
        if show:
            print(v, "を決める", memo)
    return memo

road = nx.DiGraph()
road.add_weighted_edges_from([
    ("S", "A", 7), ("S", "B", 2), ("B", "A", 3),
    ("B", "C", 8), ("A", "C", 1), ("A", "D", 5),
    ("C", "D", 2)])
d = dijkstra(road, "S", show=True)


def length(G, path):
    return sum(G[a][b]["weight"]
               for a, b in zip(path, path[1:]))


def brute(G, s):
    """総当たりの最短の長さ（負の閉路が無いとき）"""
    best = {v: INF for v in G}
    for k in range(len(G)):
        for p in permutations(set(G) - {s}, k):
            path = (s, *p)
            if nx.is_path(G, path):
                v, d = path[-1], length(G, path)
                best[v] = min(best[v], d)
    return best


def digraphs(n, weights):
    """重みの付け方を全部。None は「辺が無い」"""
    places = list(permutations(range(n), 2))
    for ws in product(weights, repeat=len(places)):
        G = nx.DiGraph()
        G.add_nodes_from(range(n))
        for (u, v), w in zip(places, ws):
            if w is not None:
                G.add_edge(u, v, weight=w)
        yield G


def negative_cycle(G):
    return any(length(G, (*c, c[0])) < 0
               for c in nx.simple_cycles(G))


def trial(step, weights):
    """3 頂点の全部で step を試し、失敗を数える"""
    count, bad = 0, []
    for G in digraphs(3, weights):
        if negative_cycle(G):
            continue
        count += 1
        if step(G, 0) != brute(G, 0):
            bad.append(G)
    print(count, "通りのうち、失敗", len(bad))
    return bad


trial(dijkstra, [None, 0, 1, 2, 3])
bad = trial(dijkstra, [None, -2, -1, 1, 2, 3])


def simple(G):
    ws = [w for *_, w in G.edges(data="weight")]
    return (len(ws), sum(w < 0 for w in ws),
            len(ws) - len(set(ws)), -min(ws))


G = min(bad, key=simple)
print(list(G.edges(data="weight")))
print("ダイクストラ", dijkstra(G, 0))
print("正しい答え　", brute(G, 0))


def shifted(G, s):
    """重みを 0 以上にずらして道を選び、もとの長さで測る"""
    ws = [w for *_, w in G.edges(data="weight")]
    c = -min(ws + [0])
    H = nx.DiGraph()
    H.add_nodes_from(G)
    for u, v, w in G.edges(data="weight"):
        H.add_edge(u, v, weight=w + c)
    answer = {v: INF for v in G}
    routes = nx.single_source_dijkstra_path(H, s)
    for v, p in routes.items():
        answer[v] = length(G, p)
    return answer


bad = trial(shifted, [None, -2, -1, 1, 2, 3])

G = nx.DiGraph()
G.add_weighted_edges_from(
    [(0, 1, -2), (1, 2, 2), (0, 2, 1)])
print("ずらす方法", shifted(G, 0))
print("正しい答え", brute(G, 0))


def bellman_ford(G, s):
    """最短の長さ。s から負の閉路へ行けるなら None"""
    memo = {v: INF for v in G}
    memo[s] = 0
    for k in range(len(G)):
        old = dict(memo)
        for u, v, w in G.edges(data="weight"):
            memo[v] = min(memo[v], old[u] + w)
        if memo == old:
            return memo
    return None


trial(bellman_ford, [None, -2, -1, 1, 2, 3])

# 負の閉路の判定も、全部で突き合わせる
wrong = 0
for G in digraphs(3, [None, -2, -1, 1, 2, 3]):
    H = G.subgraph(nx.descendants(G, 0) | {0})
    answer = bellman_ford(G, 0)
    wrong += (answer is None) != negative_cycle(H)
print("負の閉路の判定の間違い", wrong)


def fast_dijkstra(G, s):
    memo, done = {s: 0}, set()
    heap = [(0, s)]
    while heap:
        d, v = heapq.heappop(heap)
        if v in done:
            continue
        done.add(v)
        for u, e in G[v].items():
            new = d + e["weight"]
            if new < memo.get(u, INF):
                memo[u] = new
                heapq.heappush(heap, (new, u))
    return memo


# 100 × 100 の碁盤の町。道の長さは 1〜9 を決まった式で
city = nx.DiGraph()
for x in range(100):
    for y in range(100):
        for a, b in [(x + 1, y), (x, y + 1)]:
            if a < 100 and b < 100:
                w = (x * 7 + y * 11 + a * b) % 9 + 1
                p, q = (x, y), (a, b)
                city.add_edge(p, q, weight=w)
                city.add_edge(q, p, weight=w)
d = fast_dijkstra(city, (0, 0))
print(len(d), "地点、角から角まで", d[99, 99])
answer = nx.single_source_dijkstra_path_length(
    city, (0, 0))
print("networkx と同じ", d == dict(answer))
