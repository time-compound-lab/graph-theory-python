"""第6章の演習の解答（付録A）

実行：python3 answers/ans06.py
第6章のコード（ch06.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch06.py").read_text(encoding="utf-8"))

def ways(G):
    """2 色の塗り方の数（色の名前も区別する）"""
    vs = list(G)
    count = 0
    for colors in product([0, 1], repeat=len(vs)):
        c = dict(zip(vs, colors))
        count += all(c[u] != c[v] for u, v in G.edges)
    return count


def formula(G):
    c = nx.number_connected_components(G)
    return not two_colorable(G) or ways(G) == 2 ** c


check(formula)
