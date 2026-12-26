"""第2章の演習の解答（付録A）

実行：python3 answers/ans02.py
第2章のコード（ch02.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch02.py").read_text(encoding="utf-8"))

def fake3(G):
    least = min(d for _, d in G.degree)
    if not nx.is_connected(G) or least < 2:
        return True
    return hamilton(G) is not None


check(fake3)


def fake4(G):
    if len(G) < 3 or not nx.is_biconnected(G):
        return True
    return hamilton(G) is not None


check(fake4)
