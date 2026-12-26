"""第6章 2色で塗れないなら、奇数の輪がある

実行：python3 ch06.py
"""
from itertools import product
import networkx as nx
from kensa import ALL, check


def two_colorable(G):
    """2 色の塗り方を総当たり"""
    nodes = list(G)
    for colors in product([0, 1], repeat=len(G)):
        c = dict(zip(nodes, colors))
        if all(c[u] != c[v] for u, v in G.edges):
            return True
    return False


def odd_cycle(G):
    """奇数の長さの閉路があるか（道を総当たり）"""
    for u, v in G.edges:
        for p in nx.all_simple_paths(G, u, v):
            # 道 p に辺 vu を足すと、長さ len(p) の閉路
            if len(p) % 2 == 1:
                return True
    return False


check(lambda G: two_colorable(G) != odd_cycle(G))


def two_color(G):
    """（塗り方, None）か（None, 奇閉路）を返す"""
    color, parent = {}, {}
    for s in G:
        if s in color:
            continue
        color[s], parent[s] = 0, None
        wave = [s]
        for u in wave:
            for v in G[u]:
                if v not in color:
                    color[v] = 1 - color[u]
                    parent[v] = u
                    wave.append(v)
                elif color[v] == color[u]:
                    loop = odd_loop(parent, u, v)
                    return None, loop
    return color, None


def odd_loop(parent, u, v):
    """u と v から親をたどり、出会う所までをつなぐ"""
    def up(x):
        line = [x]
        while parent[line[-1]] is not None:
            line.append(parent[line[-1]])
        return line

    a, b = up(u), up(v)
    w = next(x for x in a if x in b)
    left = a[:a.index(w) + 1]
    right = b[:b.index(w)]
    return left[::-1] + right


cube = nx.Graph([(0, 1), (1, 2), (2, 3), (3, 0),
                 (4, 5), (5, 6), (6, 7), (7, 4),
                 (0, 4), (1, 5), (2, 6), (3, 7)])
print(two_color(cube)[0])
# 立方体の 1 つの面に、対角線を足す
cube.add_edge(0, 2)
print(two_color(cube)[1])


def certified(G):
    color, loop = two_color(G)
    if color is not None:
        return len(color) == len(G) and all(
            color[u] != color[v] for u, v in G.edges)
    ring = zip(loop, loop[1:] + loop[:1])
    return (len(loop) % 2 == 1
            and len(set(loop)) == len(loop)
            and all(G.has_edge(*e) for e in ring))


check(certified)


def no_triangle(G):
    return sum(nx.triangles(G).values()) == 0


def fake(G):
    return not no_triangle(G) or two_colorable(G)


check(fake)
bad = [G for G in ALL if not fake(G)]
sizes = [len(G) for G in bad]
print([sizes.count(n) for n in range(1, 8)])


for n in range(2, 8):
    free = [G for G in ALL if len(G) == n
            and no_triangle(G)]
    most = max(G.number_of_edges() for G in free)
    top = [G for G in free
           if G.number_of_edges() == most]
    print(f"頂点 {n}：最大 {most} 本（{n * n / 4}）",
          f"形は {len(top)} 種類 2 色で塗れる",
          two_colorable(top[0]))


def consistent(claims):
    """「この 2 人は敵どうし」の証言が両立するか"""
    color, loop = two_color(nx.Graph(claims))
    if loop is None:
        side = [v for v in color if color[v] == 0]
        return "両立する。片方の組は " + "・".join(side)
    return "矛盾。輪は " + "・".join(loop)


claims = [("赤井", "青木"), ("青木", "黄川"),
          ("黄川", "緑川"), ("緑川", "黒田")]
print(consistent(claims))
print(consistent(claims + [("黒田", "赤井")]))
