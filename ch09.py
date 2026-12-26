"""第9章 四色定理の、11年ばれなかった証明

実行：python3 ch09.py
"""
import networkx as nx


def chain(G, color, v, a, b):
    """v から、色 a と b の頂点だけをたどって行ける所"""
    found, todo = {v}, [v]
    while todo:
        for u in G[todo.pop()]:
            if u not in found and color[u] in (a, b):
                found.add(u)
                todo.append(u)
    return found


def swap(G, color, v, a, b):
    """v のいる鎖の、色 a と b を入れ替えた塗り方"""
    new = dict(color)
    for u in chain(G, color, v, a, b):
        new[u] = b if color[u] == a else a
    return new


def kempe(G, ring, color):
    """まわりの色を 3 色以下に減らした塗り方を返す"""
    if len({color[u] for u in ring}) < 4:
        return color
    if len(ring) == 4:
        p, q, r, s = ring
        two = color[p], color[r]
        if r in chain(G, color, p, *two):
            p, two = q, (color[q], color[s])
        return swap(G, color, p, *two)
    # 次数 5：赤が 1 番目と 3 番目に来るまで回す
    while color[ring[0]] != color[ring[2]]:
        ring = ring[1:] + ring[:1]
    a, x, b, y, z = ring
    red = color[a]
    # 手順 1 と 2
    for w in (y, z):
        two = color[x], color[w]
        if w not in chain(G, color, x, *two):
            return swap(G, color, x, *two)
    # 手順 3
    color = swap(G, color, b, red, color[z])
    return swap(G, color, a, red, color[y])


def rings(G):
    """頂点 → そのまわりの頂点を時計回りに並べたリスト"""
    ok, emb = nx.check_planarity(G)
    around = emb.neighbors_cw_order
    return {v: list(around(v)) for v in G}


def flips(G):
    """辺を 1 本架け替えてできる地図"""
    ring = rings(G)
    for a, b in G.edges:
        r = ring[a]
        i = r.index(b)
        c, d = r[i - 1], r[(i + 1) % len(r)]
        if not G.has_edge(c, d):
            H = G.copy()
            H.remove_edge(a, b)
            H.add_edge(c, d)
            yield H


def triangulations(n):
    """n 頂点の、三角形に分けきった地図を全部"""
    # 最初の 1 枚：一列の道の全頂点を、2 頂点 s, t につなぐ
    s, t = n - 2, n - 1
    G = nx.path_graph(n - 2)
    G.add_edges_from((v, s) for v in range(n - 2))
    G.add_edges_from((v, t) for v in range(n - 2))
    G.add_edge(s, t)
    found = [G]
    # 見つけた地図を後ろに足しながら、前から順に見ていく
    for G in found:
        for H in flips(G):
            if not any(nx.is_isomorphic(F, H)
                       for F in found):
                found.append(H)
    return found


print([len(triangulations(n)) for n in range(4, 10)])


def colorings(G, k, color={}):
    """G の k 色以下の塗り方を全部（色の名前の違いは無視）"""
    if len(color) == len(G):
        yield color
        return
    v = next(v for v in G if v not in color)
    used = len(set(color.values()))
    # もう使った色か、次の新しい色を 1 つだけ試す
    for c in range(min(used + 1, k)):
        if all(color.get(u) != c for u in G[v]):
            new = {**color, v: c}
            yield from colorings(G, k, new)


def cases(n, k):
    """（地図, 抜く頂点, まわり, 塗り方）を全部"""
    for G in triangulations(n):
        for v, ring in rings(G).items():
            if len(ring) <= 5:
                H = G.subgraph(set(G) - {v})
                for color in colorings(H, k):
                    yield H, v, ring, color


def test(step, n, k):
    """step を全部の場合で試し、失敗した例を返す"""
    count, failed = 0, []
    for H, v, ring, color in cases(n, k):
        count += 1
        new = step(H, ring, color)
        # 隣どうしが同じ色になっていないか、見張る
        for a, b in H.edges:
            assert new[a] != new[b]
        if len({new[u] for u in ring}) == k:
            failed.append((H, v, ring, color))
    print(f"頂点 {n} 個：{count} 通り、"
          f"失敗 {len(failed)}")
    return failed


for n in range(4, 9):
    test(kempe, n, 4)


failed = test(kempe, 9, 4)


NAME = "赤青緑黄"
H, v, ring, color = failed[0]
print("抜いた頂点", v, " まわり", ring)


def show(color):
    print(*(f"{u}{NAME[c]}"
            for u, c in sorted(color.items())))


show(color)
# 手順 3 の、一つ目の入れ替え（頂点 1 から赤と黄）
middle = swap(H, color, 1, 0, 3)
show(middle)
# 二つ目の入れ替え（頂点 3 から赤と緑）
show(swap(H, middle, 3, 0, 2))


G = nx.Graph(H.edges)
G.add_edges_from((v, u) for u in ring)
answers = list(colorings(G, 4))
print(len(answers), "通り")
show(answers[0])


def heawood(G, ring, color):
    """まわりの色を 4 色以下に減らした塗り方を返す"""
    if len({color[u] for u in ring}) < 5:
        return color
    p, q, r, s, t = ring
    two = color[p], color[r]
    if r in chain(G, color, p, *two):
        p, two = q, (color[q], color[s])
    return swap(G, color, p, *two)


for n in range(4, 10):
    test(heawood, n, 5)


def five_color(G):
    """平面グラフを 5 色で塗る（証明の骨組みのまま）"""
    if len(G) == 0:
        return {}
    v = min(G, key=G.degree)
    H = G.subgraph(set(G) - {v})
    color = dict(five_color(H))
    color = heawood(H, rings(G)[v], color)
    around = {color[u] for u in G[v]}
    color[v] = min(set(range(5)) - around)
    return color


# 頂点 60 個の地図（12 角形を 5 重に並べて、斜めの辺を足す）
G = nx.Graph()
for i in range(5):
    for j in range(12):
        G.add_edge((i, j), (i, (j + 1) % 12))
        if i < 4:
            G.add_edge((i, j), (i + 1, j))
            G.add_edge((i, j), (i + 1, (j + 1) % 12))
color = five_color(G)
print(nx.check_planarity(G)[0], len(G), "頂点")
print(all(color[a] != color[b] for a, b in G.edges))


for n in range(4, 10):
    maps = triangulations(n)
    ok = [G for G in maps
          if next(colorings(G, 4), None)]
    print(f"頂点 {n} 個：{len(maps)} 枚のうち、",
          f"塗れた {len(ok)} 枚", sep="")
