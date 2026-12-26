"""第7章の演習の解答（付録A）

実行：python3 answers/ans07.py
第7章のコード（ch07.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch07.py").read_text(encoding="utf-8"))

for G in (K5, K33):
    H = nx.Graph(G)
    H.remove_edge(*next(iter(G.edges)))
    print(nx.check_planarity(H)[0])
