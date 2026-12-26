"""第3章の演習の解答（付録A）

実行：python3 answers/ans03.py
第3章のコード（ch03.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch03.py").read_text(encoding="utf-8"))

def forest(G):
    c = nx.number_connected_components(G)
    return has_cycle(G) or \
        G.number_of_edges() == len(G) - c


check(forest)


def many_leaves(G):
    if not is_tree(G) or len(G) == 1:
        return True
    degrees = [d for _, d in G.degree]
    return degrees.count(1) >= max(degrees)


check(many_leaves)


print(sum(T.degree(0) == 1
          for T in labelled_trees(6)))
