"""第8章の演習の解答（付録A）

実行：python3 answers/ans08.py
第8章のコード（ch08.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch08.py").read_text(encoding="utf-8"))

def one_step(G):
    k = chi(G)
    return all(chi(G.subgraph(set(G) - {v})) >= k - 1
               for v in G if len(G) > 1)


check(one_step)


def total(G):
    return chi(G) + chi(nx.complement(G))


check(lambda G: total(G) <= len(G) + 1)
six = [G for G in small if len(G) == 6]
print(sum(total(G) == 7 for G in six))
