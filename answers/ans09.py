"""第9章の演習の解答（付録A）

実行：python3 answers/ans09.py
第9章のコード（ch09.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch09.py").read_text(encoding="utf-8"))

def stuck(G, ring, color):
    """手順 3 まで進む場合だけ、回した後のまわりを返す"""
    seen = {color[u] for u in ring}
    if len(ring) < 5 or len(seen) < 4:
        return None
    while color[ring[0]] != color[ring[2]]:
        ring = ring[1:] + ring[:1]
    a, x, b, y, z = ring
    for w in (y, z):
        two = color[x], color[w]
        if w not in chain(G, color, x, *two):
            return None
    return ring


def reverse(G, ring, color):
    new = stuck(G, ring, color)
    if new is None:
        return kempe(G, ring, color)
    a, x, b, y, z = new
    red = color[a]
    color = swap(G, color, a, red, color[y])
    return swap(G, color, b, red, color[z])


again = test(reverse, 9, 4)


def names(failed):
    return {(str(H.edges), v, str(sorted(c.items())))
            for H, v, ring, c in failed}


print("両方で失敗",
      len(names(failed) & names(again)), "通り")


four = reach3 = 0
for H, v, ring, color in cases(9, 4):
    if len(ring) == 5:
        four += len({color[u] for u in ring}) == 4
        reach3 += stuck(H, ring, color) is not None
print(four, reach3, len(failed))
