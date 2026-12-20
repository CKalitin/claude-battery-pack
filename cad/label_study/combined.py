"""MB-50 result: the combined style (cad/labels.py) on the two study views, with total leader length against columns and rows."""
import os, sys, math, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import styles as S, labels
tot = []
orig = S.draw_leaders
def spy(d, W, leaders):
    tot.append(sum(math.dist(p[i], p[i + 1]) for p, _ in leaders for i in range(len(p) - 1))); orig(d, W, leaders)
S.draw_leaders = spy
for vn in ("top", "mount"):
    v = S.View(vn)
    for nm, fn in (("columns", S.style_columns), ("rows", S.style_rows)):
        fn(v); print(vn, nm, f"{tot[-1]:.0f} px")
    items = []
    for P in v.parts:
        ys, xs = np.nonzero(P["dt"] >= min(3.2 * S.pt(v.W), 0.6 * P["dt"].max())); k = slice(None, None, max(1, len(xs) // 3000))
        items.append((P["text"], np.c_[xs, ys][k]))
    S.finish(labels.add_labels(Image.fromarray(v.base), v.lab != -1, items), f"7_combined_{vn}.jpg")
