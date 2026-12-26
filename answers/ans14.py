"""第14章の演習の解答（付録A）

実行：python3 answers/ans14.py
第14章のコード（ch14.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch14.py").read_text(encoding="utf-8"))

from itertools import combinations

for a, b in combinations(VALUES, 2):
    k = max(row[a] + row[b] - len(G)
            for row, G in zip(table, ALL))
    if k <= 1:
        print(f"{a} + {b} ≤ n + {k}")


def graffiti(G):
    if len(G) == 1 or not nx.is_connected(G):
        return True
    mean = nx.average_shortest_path_length(G)
    return alpha(G) >= mean - 1e-9


check(graffiti)
