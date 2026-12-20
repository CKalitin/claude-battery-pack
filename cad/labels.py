"""The label style for every CAD render (Chris, MB-50, 2026-12-19: "path length from label to what it's going to is shortest").
Plain white text with no outline or box, placed off the model on whichever side (left, right, above, below) gives the shortest
leaders in total. Leaders are straight, never cross each other and never run through a label; they end in a dot on the part.
add_labels(image, geo, items): geo = True where the model is; items = [(text, Nx2 visible pixels of the part)]."""
import math, random, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
VIEW_IN = 5.2                                      # viewing width, in
PT = 10.5                                          # text size at that width (rule: >= 10 pt)
WHITE, DARK = (242, 242, 242), (20, 20, 22)


def wrap(text, f, maxw):
    text = re.sub(r"(\d) (mm|A)\b", "\\1\u00a0\\2", text); lines = [""]
    for w in text.split(" "):
        t = (lines[-1] + " " + w).strip()
        if lines[-1] and f.getlength(t) > maxw:
            lines.append(w)
        else:
            lines[-1] = t
    return lines


def _cands(dots, tw, th, g, em):
    """(box, text end of the leader, dot, length) in the four bands around the model's box g, shortest first"""
    x0, y0, x1, y1 = g; gap, st = 0.8 * em, 0.4 * em; C = []
    for y in np.arange(y0 - 1.5 * em, y1 + 1.5 * em, st):
        C.append(((x0 - gap - tw, y - th / 2, x0 - gap, y + th / 2), (x0 - gap + 0.25 * em, y)))
        C.append(((x1 + gap, y - th / 2, x1 + gap + tw, y + th / 2), (x1 + gap - 0.25 * em, y)))
    for x in np.arange(x0 + tw / 2, x1 - tw / 2, st):
        for r in range(3):
            o = gap + r * 1.6 * em
            C.append(((x - tw / 2, y0 - o - th, x + tw / 2, y0 - o), (x, y0 - o + 0.1 * em)))
            C.append(((x - tw / 2, y1 + o, x + tw / 2, y1 + o + th), (x, y1 + o - 0.1 * em)))
    out = []
    for box, a in C:
        dd = np.hypot(dots[:, 0] - a[0], dots[:, 1] - a[1]); k = int(dd.argmin())
        out.append((box, a, tuple(dots[k]), float(dd[k])))
    return sorted(out, key=lambda c: c[3])[:110]


def _clash(A, B, em):
    """len(A) x len(B) matrix: the two labels overlap, their leaders cross, or a leader runs through the other's text"""
    ba, bb = np.array([c[0] for c in A])[:, None], np.array([c[0] for c in B])[None]
    p = 0.35 * em
    M = ~((ba[..., 2] + p <= bb[..., 0]) | (bb[..., 2] + p <= ba[..., 0]) | (ba[..., 3] + p <= bb[..., 1]) | (bb[..., 3] + p <= ba[..., 1]))
    a1, a2 = np.array([c[1] for c in A])[:, None], np.array([c[2] for c in A])[:, None]
    b1, b2 = np.array([c[1] for c in B])[None], np.array([c[2] for c in B])[None]
    o = lambda u, v, w: (v[..., 0] - u[..., 0]) * (w[..., 1] - u[..., 1]) - (v[..., 1] - u[..., 1]) * (w[..., 0] - u[..., 0])
    M |= (o(a1, a2, b1) * o(a1, a2, b2) < 0) & (o(b1, b2, a1) * o(b1, b2, a2) < 0)
    q = 0.2 * em
    for t in np.linspace(0, 1, 40):
        for s1, s2, r in ((a1, a2, bb), (b1, b2, ba)):
            x = s1 + t * (s2 - s1)
            M |= (x[..., 0] > r[..., 0] - q) & (x[..., 0] < r[..., 2] + q) & (x[..., 1] > r[..., 1] - q) & (x[..., 1] < r[..., 3] + q)
    M |= np.hypot(*np.moveaxis(a2 - b2, -1, 0)) < 0.5 * em                # two dots on one spot
    return M


def _solve(C, K, n_it=60000, starts=4):
    n = len(C); best, bc = None, 1e18; BAD = 1e5
    for s in range(starts):
        rnd = random.Random(s); cur = [0 if s == 0 else rnd.randrange(min(30, len(c))) for c in C]
        pen = lambda i, k: C[i][k][3] + BAD * sum(bool(K[i][j][k, cur[j]]) for j in range(n) if j != i)
        T = 2e4
        for _ in range(n_it):
            i = rnd.randrange(n); k = rnd.randrange(len(C[i])) if rnd.random() < 0.3 else max(0, min(len(C[i]) - 1, cur[i] + rnd.randint(-8, 8)))
            dE = pen(i, k) - pen(i, cur[i])
            if dE <= 0 or rnd.random() < math.exp(-dE / T):
                cur[i] = k
            T = max(1.0, T * 0.9998)
        for _ in range(5):
            for i in range(n):
                cur[i] = min(range(len(C[i])), key=lambda k: pen(i, k))
        bad = sum(bool(K[i][j][cur[i], cur[j]]) for i in range(n) for j in range(i)); L = sum(C[i][cur[i]][3] for i in range(n))
        if bad * BAD + L < bc:
            best, bc, info = cur[:], bad * BAD + L, (bad, L)
    return best, info


def add_labels(im, geo, items):
    base = np.asarray(im.convert("RGB")); H, W = geo.shape
    r, c = np.where(geo.any(1))[0], np.where(geo.any(0))[0]; g = (c[0], r[0], c[-1], r[-1])
    Wf = g[2] - g[0]
    for _ in range(6):                             # text size follows the final width
        em = math.ceil(PT * Wf / VIEW_IN / 72); f = ImageFont.truetype(REG, em); lh = round(1.15 * em)
        T = [wrap(t, f, 7 * em) for t, _ in items]
        C = [_cands(np.asarray(p, float), max(map(f.getlength, l)), len(l) * lh, g, em) for l, (_, p) in zip(T, items)]
        n = len(C); K = [[None] * n for _ in range(n)]
        for i in range(n):
            for j in range(i):
                K[i][j] = _clash(C[i], C[j], em); K[j][i] = K[i][j].T
        pick, (bad, L) = _solve(C, K)
        S = [C[i][pick[i]] for i in range(n)]; m = 0.6 * em
        x0 = math.floor(min([g[0]] + [s[0][0] for s in S]) - m); x1 = math.ceil(max([g[2]] + [s[0][2] for s in S]) + m)
        y0 = math.floor(min([g[1]] + [s[0][1] for s in S]) - m); y1 = math.ceil(max([g[3]] + [s[0][3] for s in S]) + m)
        if x1 - x0 <= 1.01 * Wf:
            break
        Wf = x1 - x0
    if bad:
        print(f"WARNING {bad} label clash(es) left: label fewer parts or add a view")
    ys = np.nonzero(~geo)[0]; px = base[~geo].astype(float)                 # carry the render's own background gradient outwards
    co = np.linalg.lstsq(np.c_[np.ones(len(ys)), ys], px, rcond=None)[0] if len(ys) > 500 else np.array([DARK, (0, 0, 0)], float)
    Y = np.arange(y0, y1); rows = (np.c_[np.ones(len(Y)), Y] @ co).clip(0, 255).astype(np.uint8)
    out = np.repeat(rows[:, None], x1 - x0, 1)
    sy, ey, sx, ex = max(0, y0), min(H, y1), max(0, x0), min(W, x1)
    sub = out[sy - y0:ey - y0, sx - x0:ex - x0]; mk = geo[sy:ey, sx:ex]
    sub[mk] = base[sy:ey, sx:ex][mk]
    im = Image.fromarray(out); d = ImageDraw.Draw(im); pt = (x1 - x0) / VIEW_IN / 72; lw = max(2, round(0.6 * pt)); rd = round(1.4 * pt)
    sh = lambda p: (p[0] - x0, p[1] - y0)
    for w, col in ((lw + 2 * max(1, round(0.35 * pt)), DARK), (lw, WHITE)):
        for s in S:
            d.line([sh(s[1]), sh(s[2])], fill=col, width=w)
    for s in S:
        x, y = sh(s[2]); d.ellipse((x - rd - 2, y - rd - 2, x + rd + 2, y + rd + 2), fill=DARK); d.ellipse((x - rd, y - rd, x + rd, y + rd), fill=WHITE)
    for s, l in zip(S, T):
        b = s[0]; side = "r" if b[2] <= g[0] else ("l" if b[0] >= g[2] else "c")
        for k, t in enumerate(l):
            w = f.getlength(t); x = {"l": b[0], "r": b[2] - w, "c": (b[0] + b[2] - w) / 2}[side]
            d.text((x - x0, b[1] - y0 + k * lh + 0.08 * em), t, font=f, fill=WHITE)
    print(f"labels {n}, clashes {bad}, total leader {L:.0f} px, text {em / pt:.1f} pt")
    return im
