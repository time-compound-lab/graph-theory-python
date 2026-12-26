"""第2章 一筆書きは、次数だけで決まる

実行：python3 ch02.py
"""
import networkx as nx
from kensa import ALL, check


def brute_circuit(G):
    """辺の順番を総当たりして、オイラー回路があるか"""
    if G.number_of_edges() == 0:
        return True
    start = next(v for v in G if G.degree(v) > 0)
    # 行き止まりと分かった（場所, 残りの辺）
    dead = set()

    def walk(v, left):
        if not left:
            return v == start
        if (v, left) in dead:
            return False
        for e in left:
            if v in e:
                u, = e - {v}
                if walk(u, left - {e}):
                    return True
        dead.add((v, left))
        return False

    edges = frozenset(frozenset(e) for e in G.edges)
    return walk(start, edges)


def one_piece(G):
    """辺のある所が、一つにつながっているか"""
    H = G.subgraph(v for v in G if G.degree(v) > 0)
    return len(H) == 0 or nx.is_connected(H)


def euler(G):
    even = all(d % 2 == 0 for _, d in G.degree)
    return brute_circuit(G) == (one_piece(G) and even)


small = [G for G in ALL if len(G) <= 6]
check(euler, small)


def tour(left, s):
    """s から進み、s に戻った歩道を返す（証明の 1, 2）"""
    path = [s]
    v = s
    while left[v]:
        u = left[v].pop()
        left[u].remove(v)
        path.append(u)
        v = u
    return path


def euler_circuit(G):
    left = {v: set(G[v]) for v in G}
    s = next(v for v in G if left[v])
    circuit = tour(left, s)
    i = 0
    while i < len(circuit):
        w = circuit[i]
        if left[w]:
            # 証明の 5：w の所に、別の閉じた歩道をはめ込む
            circuit[i:i + 1] = tour(left, w)
        else:
            i += 1
    return circuit


# 五角形の全部の頂点どうしを結んだグラフ（どの次数も 4）
K5 = nx.complete_graph(5)
print(euler_circuit(K5))


def circuit_ok(G):
    even = all(d % 2 == 0 for _, d in G.degree)
    if G.number_of_edges() == 0 or not even:
        return True
    if not one_piece(G):
        return True
    c = euler_circuit(G)
    used = {frozenset(e) for e in zip(c, c[1:])}
    edges = {frozenset(e) for e in G.edges}
    return (used == edges and len(c) == len(edges) + 1
            and c[0] == c[-1])


check(circuit_ok)


def euler_path(G):
    odd = [v for v in G if G.degree(v) % 2]
    if not odd:
        return euler_circuit(G)
    a, b = odd
    H = G.copy()
    # 足す頂点の名前を -1 にする
    H.add_edges_from([(-1, a), (-1, b)])
    c = euler_circuit(H)[:-1]
    i = c.index(-1)
    return c[i + 1:] + c[:i]


# 封筒の形（四角形と 2 本の対角線に、三角の屋根）
house = nx.Graph([(0, 1), (1, 2), (2, 3), (3, 0),
                  (0, 2), (1, 3), (2, 4), (3, 4)])
odd = [v for v in house if house.degree(v) % 2]
print("奇数の頂点", odd)
print(euler_path(house))


from itertools import permutations


def hamilton(G):
    """ハミルトン閉路を総当たりで探す（無ければ None）"""
    if len(G) < 3:
        return None
    first, *rest = G
    for order in permutations(rest):
        c = (first, *order, first)
        if all(G.has_edge(*e) for e in zip(c, c[1:])):
            return c
    return None


def fake(G):
    even = all(d % 2 == 0 for _, d in G.degree)
    if len(G) < 3 or not even:
        return True
    if not nx.is_connected(G):
        return True
    return hamilton(G) is not None


check(fake)


def dirac(G):
    n = len(G)
    least = min(d for _, d in G.degree)
    if n < 3 or least < n / 2:
        return True
    return hamilton(G) is not None


check(dirac)


def weaker(G):
    n = len(G)
    least = min(d for _, d in G.degree)
    if n < 3 or least < (n - 1) / 2:
        return True
    return hamilton(G) is not None


check(weaker)
