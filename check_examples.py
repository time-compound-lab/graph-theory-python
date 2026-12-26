"""本文と図に手で書いた数・色が、本のコードの答えと合っているかを照らす。

使い方: python code/check_examples.py [本の場所]（cli.py validate が動かす）
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
sys.dont_write_bytecode = True
import networkx as nx  # noqa: E402

import fig_ch04  # noqa: E402
import fig_ch06  # noqa: E402
import fig_ch09  # noqa: E402
from kensa import ALL  # noqa: E402
from pastetest import chapter  # noqa: E402

bad = []


def same(name, book, real):
    if book != real:
        bad.append(f"{name}：本 {book}／計算 {real}")


def text(n):
    f, = (ROOT / "manuscript").glob(f"*_ch{n:02d}.md")
    return f.read_text(encoding="utf-8")


def has(n, *phrases):
    for p in phrases:
        if p not in text(n):
            bad.append(f"第{n}章に「{p}」が無い（本文を直したら、この検査も直す）")


edges = lambda es: {frozenset(e[:2]) for e in es}

# 第1章：種類の数
same("1252 種類", 1252, len(ALL))
same("頂点ごと", [1, 2, 4, 11, 34, 156, 1044], [sum(len(G) == n for G in ALL) for n in range(1, 8)])

# 第4章：図4-1 の辺・重みと、最小全域木
c4 = chapter(4)
same("図4-1 の辺", {(frozenset(e[:2]), e[2]) for e in fig_ch04.TOWN},
     {(frozenset((u, v)), w) for u, v, w in c4["town"].edges(data="weight")})
same("図4-1 の木", edges(fig_ch04.TREE), edges(c4["kruskal"](c4["town"])))

# 第5章：手計算の表の最後と、図5-1 の辺
c5 = chapter(5)
same("第5章の答え", {"S": 0, "A": 5, "B": 2, "C": 6, "D": 8}, c5["dijkstra"](c5["road"], "S"))
src = (ROOT / "code/fig_ch05.py").read_text(encoding="utf-8")
fig = set(re.findall(r'\("(\w)", "(\w)", (\d+)\)', src))
same("図5-1 の辺", fig, {(u, v, str(w)) for u, v, w in c5["road"].edges(data="weight")})

# 第5章 5.4 節・図5-3：同点の選び方に頼らずに間違える例。5.7 節の版は 3 頂点では正しく、1 の先に 1 本足すと間違える
sys.path.insert(0, str(ROOT / "code"))
G = nx.DiGraph()
G.add_weighted_edges_from([(0, 1, 1), (0, 2, 2), (2, 1, -2)])
same("図5-3 の例", ({0: 0, 1: 1, 2: 2}, {0: 0, 1: 0, 2: 2}), (c5["dijkstra"](G, 0), c5["brute"](G, 0)))
same("図5-3 の数", True, 'es = [(0, 1, 1), (0, 2, 2), (2, 1, "−2")]' in src)
same("5.7 節の版（3 頂点）", True, c5["fast_dijkstra"](G, 0) == c5["brute"](G, 0))
G.add_edge(1, 3, weight=1)
same("5.7 節の版（4 頂点）", False, c5["fast_dijkstra"](G, 0) == c5["brute"](G, 0))

# 第6章：立方体の色
c6 = chapter(6)
same("図6-1 の辺", edges(fig_ch06.CUBE), edges(c6["cube"].edges) - {frozenset((0, 2))})
same("図6-1 の色", True, all(fig_ch06.SIDE[u] != fig_ch06.SIDE[v] for u, v in fig_ch06.CUBE))
sizes = [len(G) for G in ALL if not c6["fake"](G)]
same("三角形なしで 2 色にならない", [1, 3, 19], [sizes.count(n) for n in (5, 6, 7)])
has(6, "6 頂点では 3 種類、7 頂点では 19 種類")
# 証拠を返すアルゴリズムは、全部のグラフで本当の証拠を返す（輪のつなぎ順が逆で、五角形から先が輪でなかった）
same("奇閉路の証拠が正しい", [], [i for i, G in enumerate(ALL) if not c6["certified"](G)])

# 第8章：グレッチュのグラフの形
c8 = chapter(8)
G = c8["mycielski"](nx.cycle_graph(5))
same("グレッチュ", (11, 20, 4), (len(G), G.number_of_edges(), c8["chi"](G)))
crown = c8["crown"](4)
same("左右の線", 12, crown.number_of_edges())

# 第9章：図9-4〜9-6 の地図と色、本文の数
c9 = chapter(9)
H, v, around, color = c9["failed"][0]
same("失敗の数", 12, len(c9["failed"]))
same("図9-4 の地図", edges(fig_ch09.EDGES), edges(H.edges) | {frozenset((v, u)) for u in around})
same("図9-4 の色", fig_ch09.BEFORE, dict(color))
same("図9-5 の色", fig_ch09.MIDDLE, dict(c9["middle"]))
same("図9-6 の色", fig_ch09.AFTER, dict(c9["kempe"](H, around, color)))
forms = []
for K, w, r, _ in c9["failed"]:
    M = nx.Graph(K.edges)
    M.add_edges_from((w, u) for u in r)
    if not any(nx.is_isomorphic(M, F) for F in forms):
        forms.append(M)
same("落ちた地図の種類", 1, len(forms))
F = nx.fritsch_graph() if hasattr(nx, "fritsch_graph") else None
if F is not None:
    same("フリッチュのグラフ", True, nx.is_isomorphic(F, forms[0]))
total = sum(1 for n in range(4, 9) for _ in c9["cases"](n, 4))
same("8 頂点以下の通り数", 510, total)
has(9, "510 通り", "1576 通り")

# 第10章：37 人の例外（形の上での検算）
c10 = chapter(10)
P = c10["circulant"](17, (1, 2, 4, 8))
same("17 人の例外", (3, 3), (c10["clique"](P), c10["clique"](nx.complement(P))))

# 第12章：図12-1 の容量とカット
c12 = chapter(12)
src = (ROOT / "code/fig_ch12.py").read_text(encoding="utf-8")
same("図12-1 の容量", {(a, b): int(w) for a, b, w in re.findall(r'\("([A-Z])", "([A-Z])", (\d+)\)', src)}, c12["example"])
same("例題の最大", (12, {"S", "A", "B", "D"}), c12["max_flow"](c12["example"], "S", "T"))

# 第13章：表と図13-3 の数
c13 = chapter(13)
wins, games = c13["wins"], c13["games"]
left = {x: sum(k for g, k in games.items() if x in g) for x in wins}
rows = re.findall(r"^\| ([赤青緑黒]) \| (\d+) \| (\d+) \|$", text(13), re.M)
same("勝ち・残りの表", {(x, str(wins[x]), str(left[x])) for x in wins}, set(rows))
same("図13-3 の余り", {"赤": 0, "緑": 4, "黒": 7}, {x: wins["青"] + left["青"] - wins[x] for x in "赤緑黒"})

same("図13-3 の試合", {"赤–緑": 5, "赤–黒": 1, "緑–黒": 1}, {"–".join(g): k for g, k in games.items() if "青" not in g})
has(13, "合わせて 138", "少なくとも 143", "平均は 71.5 勝", "黒は、残りを全部勝っても 69 勝")
same("13.5 節の本文の数", (138, 143, 69, 71), (wins["赤"] + wins["緑"], wins["赤"] + wins["緑"] + games["赤", "緑"],
                                      wins["黒"] + left["黒"], wins["青"] + left["青"]))
# 13.5 節の頭「残り試合が 4 つあるチームが、首位まであと 4 勝」
same("章の頭の数", (4, 4), (left["青"], wins["赤"] - wins["青"]))

# 第14章 14.3 節の表：うその定理の、最小の反例の大きさ（本の fake・first_failure から数え直す）
c2, c3, c7, c11 = chapter(2), chapter(3), chapter(7), chapter(11)
small = lambda claim: min(len(G) for G in ALL if not claim(G))
people = len(c11["first_failure"]())
table = {(int(a), b): int(n) for a, b, n in re.findall(r"^\| (\d+) \| (.+?) \| (\d+) 頂点 \|$", text(14), re.M)}
for n, word, real in [(2, "ハミルトン", small(c2["fake"])), (3, "木", small(c3["fake"])),
                      (6, "2 色", small(c6["fake"])), (7, "平面", small(c7["fake"])),
                      (13, "最短の道", small(c13["fake"])), (11, "2 つずつ", 2 * people)]:
    same(f"14.3 節の表（第{n}章）", [v for (a, b), v in table.items() if a == n and word in b], [real])
has(11, f"最小の反例は {people} 人")
# 14.2 節：五角形 2 つを全部結んだ 10 頂点のグラフ
c14 = chapter(14)
J = nx.full_join(nx.cycle_graph(5), nx.cycle_graph(5), rename=("a", "b"))
same("10 頂点の反例", (10, 4, 6), (len(J), c14["omega"](J), c14["chi"](J)))
# 第2章・第8章：条件（つながっていること）の抜けたまとめは、うそになる
has(2, "- 辺のある所が一つにつながっていて、奇数の頂点がちょうど 2 つなら")
has(8, "- 連結で、完全グラフでも奇数の輪でもなければ")

# 第14章：付録・表に書いた数
same("グラフの数", True, 1018997864 / 10000 > 86400 and 150 < 165091172592 / 10000 / 86400 < 200)

print("\n".join("✗ " + b for b in bad) if bad else "本文と図の数 OK")
sys.exit(bool(bad))
