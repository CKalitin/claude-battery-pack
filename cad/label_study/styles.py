"""Label study, step 2: six ways to label the same two renders (cache from capture.py). Writes docs/fig/label_study/*.jpg.
No render is redone here: every style works on base.png and the flat ID pass, so all six compare on identical pixels.
Rules kept in every style: text >= 10 pt at 5.2 in (font em >= image width / 37), leaders and dots drawn last, the dot on a
visible pixel of its own part (ID pass), leaders never cross each other or a label, labels never on a labelled part.
Run: ~/.venvs/cad/bin/python cad/label_study/styles.py"""
import os, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "docs", "fig", "label_study"); os.makedirs(OUT, exist_ok=True)
REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
BG = (20, 20, 22)
VIEW_IN = 5.2

# short names (same in every style); full part numbers belong in the doc's table, not on the picture
SHORT = {
    "SB175 DC out (175 A)": "SB175 DC out", "GV141BAX contactor": "Contactor", "MRBF 250 A main (5191)": "250 A main fuse",
    "MRBF 30 A (charger)": "30 A charger fuse", "MRBF 50 A (inverter)": "50 A inverter fuse", "Z-strap (service off)": "Z-strap",
    "Tesla shunt": "Shunt", "MEAN WELL NTS-400P-112": "Inverter", "BMS board 213 x 65": "BMS board", "Charger relay (TE F4)": "Charger relay",
    "80 mm fan (intake)": "80 mm fan", "LED board (front)": "LED board", "AC in (mains)": "AC in", "Inverter DC": "Inverter DC",
    "Charger + (via relay)": "Charger +", "Flex antenna AANI-FB-0154-1": "Flex antenna", "Plastic spacer 8.9 mm (polycarbonate)": "Spacer 8.9 mm",
    "3M VHB tape 1.1 mm": "VHB tape 1.1 mm", "Antenna coax to BMS": "Coax to BMS", "Antenna slot 59.3 x 4.8": "Antenna slot", "80 mm fan": "80 mm fan",
}
# function of each labelled part (style 6), light enough to read on the dark render
FUNC = {"Carries current": (242, 140, 40), "Control": (76, 195, 110), "Converter": (150, 175, 210), "Cooling": (120, 215, 230),
        "RF": (60, 200, 235), "Plastic": (232, 212, 77), "Adhesive": (176, 124, 240), "Structure": (165, 168, 175)}
ROLE = {"Contactor": "Carries current", "250 A main fuse": "Carries current", "30 A charger fuse": "Carries current", "50 A inverter fuse": "Carries current",
        "Z-strap": "Carries current", "Shunt": "Carries current", "SB175 DC out": "Carries current", "AC in": "Carries current",
        "Inverter DC": "Carries current", "Charger +": "Carries current", "BMS board": "Control", "Charger relay": "Control", "LED board": "Control",
        "Inverter": "Converter", "80 mm fan": "Cooling", "Flex antenna": "RF", "Coax to BMS": "RF", "Spacer 8.9 mm": "Plastic",
        "VHB tape 1.1 mm": "Adhesive", "Antenna slot": "Structure"}


def em_for(W):
    return math.ceil(W / 36.5)                     # >= 10 pt when the whole image is shown 5.2 in wide


class View:
    def __init__(self, name):
        d = json.load(open(os.path.join(HERE, "cache", name, "parts.json")))
        base = np.asarray(Image.open(os.path.join(HERE, "cache", name, "base.png")).convert("RGB"))
        ids = np.asarray(Image.open(os.path.join(HERE, "cache", name, "ids.png")).convert("RGB")).astype(int)
        lab = np.full(ids.shape[:2], -2, int); lab[(ids > 235).all(2)] = -1
        parts = [p for p in d["parts"] if p["visible"]]
        for i, p in enumerate(parts):
            lab[np.abs(ids - np.array(p["id"])).sum(2) < 30] = i
        for i, p in enumerate(parts):              # an opening (the antenna slot) has no surface of its own: use the background seen through it
            if (lab == i).sum() < 200 and p["samples"]:
                cc, n = ndi.label(lab == -1); S = np.array(p["samples"]).astype(int)
                S = S[(S[:, 0] >= 0) & (S[:, 0] < lab.shape[1]) & (S[:, 1] >= 0) & (S[:, 1] < lab.shape[0])]
                border = set(np.unique(np.r_[cc[0], cc[-1], cc[:, 0], cc[:, -1]]))
                cy, cx = S[:, 1].mean(), S[:, 0].mean(); best = None
                for k in range(1, n + 1):
                    if k in border:
                        continue
                    yy, xx = np.nonzero(cc == k)
                    if len(xx) < 2000:
                        continue
                    dd = np.min((xx - cx) ** 2 + (yy - cy) ** 2)
                    if best is None or dd < best[0]:
                        best = (dd, k)
                if best:
                    lab[cc == best[1]] = i; print(f"{name}: {p['text']} anchored on the opening seen through it")
        geo = lab != -1                            # crop empty rows (and columns) with a small margin
        r = np.where(geo.any(1))[0]; c = np.where(geo.any(0))[0]; m = int(0.025 * base.shape[1])
        y0, y1 = max(0, r[0] - m), min(base.shape[0], r[-1] + m); x0, x1 = max(0, c[0] - m), min(base.shape[1], c[-1] + m)
        self.base = base[y0:y1, x0:x1].copy(); self.lab = lab[y0:y1, x0:x1].copy()
        self.H, self.W = self.lab.shape
        self.parts = []
        for i, p in enumerate(parts):
            mk = self.lab == i
            if mk.sum() < 200:
                print(f"{name}: {p['text']} has no ID pixels, skipped"); continue
            dt = ndi.distance_transform_edt(mk)
            py, px = np.unravel_index(np.argmax(dt), dt.shape)
            self.parts.append(dict(i=i, text=SHORT.get(p["text"], p["text"]), mask=mk, dt=dt, pole=(float(px), float(py)), colour=p["colour"]))
        gray = self.base.mean(2) / 255.0
        g = np.hypot(ndi.sobel(gray, 0), ndi.sobel(gray, 1))
        self.detail = np.clip(ndi.uniform_filter(g, 25) / (np.percentile(g, 97) + 1e-6), 0, 1)
        self.name = name


# ---------- drawing helpers ----------
def font(em):
    return ImageFont.truetype(REG, em)


def wrap(text, f, maxw):
    import re
    text = re.sub(r"(\d) (mm|A)\b", "\\1\u00a0\\2", text)         # never break a number from its unit
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cur and f.getlength(t) > maxw:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def text_size(lines, f, em):
    return max(f.getlength(l) for l in lines), len(lines) * round(1.15 * em)


def pt(W):
    return W / VIEW_IN / 72.0                       # px per point at the viewing width


def dot_point(part, toward, rpx):
    """visible pixel of the part, at least rpx inside its edge if it can be, nearest the leader's other end:
    the leader stops at the part's edge instead of running across it"""
    dt = part["dt"]; need = min(rpx, 0.6 * dt.max())
    ys, xs = np.nonzero(dt >= need)
    k = np.argmin((xs - toward[0]) ** 2 + (ys - toward[1]) ** 2)
    return float(xs[k]), float(ys[k])


def seg_cross(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0


def seg_hits_rect(a, b, r, pad=0):
    x0, y0, x1, y1 = r[0] - pad, r[1] - pad, r[2] + pad, r[3] + pad
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 6))
    for t in np.linspace(0.02, 0.98, n):
        x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        if x0 <= x <= x1 and y0 <= y <= y1:
            return True
    return False


def rect_overlap(a, b, pad=0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def draw_text(d, lines, box, f, em, fill=(242, 242, 242), halo=None, align="l", halo_w=None):
    x0, y0, x1, y1 = box; lh = round(1.15 * em)
    for k, l in enumerate(lines):
        w = f.getlength(l)
        x = x0 if align == "l" else (x1 - w if align == "r" else (x0 + x1 - w) / 2)
        kw = dict(stroke_width=halo_w or max(2, round(0.09 * em)), stroke_fill=halo) if halo else {}
        d.text((x, y0 + k * lh + 0.08 * em), l, font=f, fill=fill, **kw)


def draw_leaders(d, W, leaders):
    """leaders (polylines ending at the dot), then dots, drawn last: above everything else"""
    p = pt(W); lw = max(2, round(0.6 * p)); cw = lw + 2 * max(1, round(0.35 * p)); r = round(1.4 * p)
    for poly, col in leaders:
        d.line(poly, fill=BG, width=cw, joint="curve")
    for poly, col in leaders:
        d.line(poly, fill=col, width=lw, joint="curve")
    for poly, col in leaders:
        x, y = poly[-1]
        d.ellipse((x - r - 2, y - r - 2, x + r + 2, y + r + 2), fill=BG)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)


# ---------- style 1: halo text in the nearest quiet spot ----------
def near_place(v, parts, em, f, fixed_boxes=(), maxw=None, tries=40):
    """candidate text boxes around each part; cost = covered geometry and detail, leader length and leader over other
    labelled parts. Greedy over several random orders, keep the cheapest. Returns [(part, lines, box, attach, dot)]"""
    W, H = v.W, v.H; maxw = maxw or 7.5 * em; rdot = 1.6 * pt(W) * 2
    other_lab = v.lab >= 0; geo = v.lab != -1
    I_lab = np.pad(other_lab.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    I_geo = np.pad(geo.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    I_det = np.pad(v.detail, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    def bsum(I, b):
        x0, y0, x1, y1 = [int(round(t)) for t in b]
        return I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0]
    cands = {}
    for P in parts:
        lines = wrap(P["text"], f, maxw); tw, th = text_size(lines, f, em)
        ys, xs = np.nonzero(P["mask"]); sel = np.random.default_rng(0).choice(len(xs), min(4000, len(xs)), replace=False)
        xs, ys = xs[sel], ys[sel]; cx, cy = P["pole"]
        C = []
        for ang in np.radians(np.arange(0, 360, 15)):
            ux, uy = math.cos(ang), math.sin(ang)
            ext = float(((xs - cx) * ux + (ys - cy) * uy).max())
            for r in np.array([0.6, 1.2, 2.0, 3.0, 4.5, 6.5, 9.0, 12.0]) * em:
                ax, ay = cx + (ext + r) * ux, cy + (ext + r) * uy
                if ux > 0.38:
                    box = (ax, ay - th / 2, ax + tw, ay + th / 2); al = "l"
                elif ux < -0.38:
                    box = (ax - tw, ay - th / 2, ax, ay + th / 2); al = "r"
                elif uy < 0:
                    box = (ax - tw / 2, ay - th, ax + tw / 2, ay); al = "c"
                else:
                    box = (ax - tw / 2, ay, ax + tw / 2, ay + th); al = "c"
                g = 0.25 * em
                if box[0] < g or box[1] < g or box[2] > W - g or box[3] > H - g:
                    continue
                pb = (box[0] - 0.2 * em, box[1] - 0.1 * em, box[2] + 0.2 * em, box[3] + 0.1 * em)
                pb = (max(0, pb[0]), max(0, pb[1]), min(W - 1, pb[2]), min(H - 1, pb[3]))
                area = (pb[2] - pb[0]) * (pb[3] - pb[1])
                c_lab = bsum(I_lab, pb) / area; c_geo = bsum(I_geo, pb) / area; c_det = bsum(I_det, pb) / area
                dot = dot_point(P, (ax, ay), rdot)
                L = math.hypot(dot[0] - ax, dot[1] - ay)
                n = max(2, int(L / 8)); t = np.linspace(0.05, 0.95, n)
                lx = np.clip((ax + t * (dot[0] - ax)).astype(int), 0, W - 1); ly = np.clip((ay + t * (dot[1] - ay)).astype(int), 0, H - 1)
                ll = v.lab[ly, lx]; over = float(((ll >= 0) & (ll != P["i"])).mean())
                cost = 60 * c_lab + 14 * c_geo + 25 * c_det + L / em * 1.0 + 25 * over
                C.append((cost, lines, box, (ax, ay), dot, al))
        C.sort(key=lambda c: c[0]); cands[P["i"]] = C[:120]
        if not C:
            print("no candidate for", P["text"])
    best, bestc = None, 1e18
    rnd = random.Random(1)
    order0 = sorted(parts, key=lambda P: P["mask"].sum())
    for it in range(tries):
        order = order0[:] if it == 0 else rnd.sample(parts, len(parts))
        boxes = list(fixed_boxes); segs = []; dots = []; res = []; tot = 0
        for P in order:
            ok = False
            for cost, lines, box, at, dot, al in cands.get(P["i"], []):
                if any(rect_overlap(box, b, 0.35 * em) for b in boxes):
                    continue
                if any(seg_hits_rect(a, b, box, 0.15 * em) for a, b in segs):
                    continue
                if any(seg_hits_rect(at, dot, b, 0.1 * em) for b in boxes):
                    continue
                if any(seg_cross(at, dot, a, b) for a, b in segs):
                    continue
                if any(box[0] - em < x < box[2] + em and box[1] - em < y < box[3] + em for x, y in dots):
                    continue
                boxes.append(box); segs.append((at, dot)); dots.append(dot); res.append((P, lines, box, at, dot, al)); tot += cost; ok = True
                break
            if not ok:
                tot += 1e5; print("  unplaced:", P["text"])
        if tot < bestc:
            best, bestc = res, tot
    return best


def finish(im, name):
    im = im.convert("RGB"); w = 2400
    im.resize((w, round(w * im.size[1] / im.size[0])), Image.LANCZOS).save(os.path.join(OUT, name), quality=88)
    print("wrote", name, im.size)


def style_near(v, base_img=None, colour_of=None, tag="1_near"):
    im = Image.fromarray(base_img if base_img is not None else v.base); d = ImageDraw.Draw(im)
    em = em_for(v.W); f = font(em)
    res = near_place(v, v.parts, em, f)
    leaders = []
    for P, lines, box, at, dot, al in res:
        draw_text(d, lines, box, f, em, halo=BG, align=al)
        leaders.append(([at, dot], colour_of(P) if colour_of else (242, 242, 242)))
    draw_leaders(d, v.W, leaders)
    return im


# ---------- style 2: on the part where it fits, else style 1 ----------
def style_direct(v):
    im = Image.fromarray(v.base); d = ImageDraw.Draw(im); em = em_for(v.W); f = font(em)
    direct, rest, boxes = [], [], []
    for P in v.parts:
        lines = wrap(P["text"], f, 7.5 * em); tw, th = text_size(lines, f, em)
        mk = P["mask"]; padx, pady = 0.3 * em, 0.2 * em
        bw, bh = int(tw + 2 * padx), int(th + 2 * pady)
        Im = np.pad(mk.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        H, W = mk.shape; best = None
        if bw < W and bh < H:
            Y, X = np.mgrid[0:H - bh:6, 0:W - bw:6]
            s = Im[Y + bh, X + bw] - Im[Y, X + bw] - Im[Y + bh, X] + Im[Y, X]
            ok = s >= 0.995 * bw * bh
            if ok.any():
                cx, cy = P["pole"]; dd = (X + bw / 2 - cx) ** 2 + (Y + bh / 2 - cy) ** 2; dd[~ok] = np.inf
                k = np.unravel_index(np.argmin(dd), dd.shape); best = (X[k], Y[k])
        if best is not None:
            x, y = best; box = (x + padx, y + pady, x + padx + tw, y + pady + th)
            region = v.base[int(box[1]):int(box[3]), int(box[0]):int(box[2])]
            lum = (0.2126 * region[..., 0] + 0.7152 * region[..., 1] + 0.0722 * region[..., 2]).mean() / 255
            direct.append((P, lines, box, lum)); boxes.append(box)
        else:
            rest.append(P)
    res = near_place(v, rest, em, f, fixed_boxes=boxes)
    for P, lines, box, lum in direct:
        fill, halo = ((15, 15, 15), (235, 235, 235)) if lum > 0.45 else ((245, 245, 245), (10, 10, 10))
        draw_text(d, lines, box, f, em, fill=fill, halo=halo, align="c", halo_w=max(1, round(0.04 * em)))
    leaders = []
    for P, lines, box, at, dot, al in res:
        draw_text(d, lines, box, f, em, halo=BG, align=al)
        leaders.append(([at, dot], (242, 242, 242)))
    draw_leaders(d, v.W, leaders)
    print("  direct:", [p[0]["text"] for p in direct])
    return im


# ---------- style 3: columns in bands left and right of the render, leaders bend once ----------
def assign_slots(items, ys, cost_fn, n_it=4000):
    """order items into slots to minimise crossings, then length (annealing; same idea as place_labels)"""
    n = len(items)
    if n < 2:
        return list(range(n))
    rnd = random.Random(0); cur = list(range(n)); cc = cost_fn(cur); best, bc = cur[:], cc; T = 3000.0
    for _ in range(n_it):
        nx = cur[:]; i, j = rnd.sample(range(n), 2)
        if rnd.random() < 0.5:
            nx[i], nx[j] = nx[j], nx[i]
        else:
            nx.insert(j, nx.pop(i))
        nc = cost_fn(nx)
        if nc < cc or rnd.random() < math.exp((cc - nc) / T):
            cur, cc = nx, nc
            if cc < bc:
                best, bc = cur[:], cc
        T *= 0.999
    return best


def polycross(a, b):
    return any(seg_cross(a[i], a[i + 1], b[j], b[j + 1]) for i in range(len(a) - 1) for j in range(len(b) - 1))


def bg_rows(v, y0, y1, ncols):
    """background for added bands: the render's own vertical gradient, fitted to its background pixels (rows y0..y1-1,
    may run past the image), so a band never smears the parts at the image edge"""
    ys, xs = np.nonzero(v.lab == -1)
    y = np.arange(y0, y1, dtype=float)
    if len(ys) > 500:
        A = np.c_[np.ones(len(ys)), ys]; col = v.base[ys, xs].astype(float)
        coef, *_ = np.linalg.lstsq(A, col, rcond=None)
        rows = np.c_[np.ones(len(y)), y] @ coef
    else:
        rows = np.tile(np.array(BG, float), (len(y), 1))
    rows = rows.clip(0, 255).astype(np.uint8)
    return np.repeat(rows[:, None, :], ncols, 1)


class Padded:
    """the view with background rows added above and below (copies of the edge rows), parts shifted to match"""
    def __init__(self, v, top, bot):
        self.base = np.concatenate([bg_rows(v, -top, 0, v.W), v.base, bg_rows(v, v.H, v.H + bot, v.W)])
        self.lab = np.pad(v.lab, ((top, bot), (0, 0)), constant_values=-1); self.H, self.W = self.lab.shape
        self.detail = np.pad(v.detail, ((top, bot), (0, 0))); self.name = v.name
        self.parts = [dict(P, mask=np.pad(P["mask"], ((top, bot), (0, 0))), dt=np.pad(P["dt"], ((top, bot), (0, 0))),
                           pole=(P["pole"][0], P["pole"][1] + top)) for P in v.parts]
        for P in self.parts:
            P.pop("_in", None)


def style_columns(v):
    W0 = v.W
    left = [P for P in v.parts if P["pole"][0] < W0 / 2]; right = [P for P in v.parts if P["pole"][0] >= W0 / 2]
    em = em_for(W0)
    for _ in range(8):                             # balance the columns and pad the height until both fit
        f = font(em); maxw = 6.5 * em
        def need(side):
            return sum(text_size(wrap(P["text"], f, maxw), f, em)[1] + 0.45 * em for P in side) + 0.6 * em
        if need(right) > v.H and need(left) < need(right) - 1.5 * em:
            P = min(right, key=lambda P: P["pole"][0]); right.remove(P); left.append(P); continue
        if need(left) > v.H and need(right) < need(left) - 1.5 * em:
            P = max(left, key=lambda P: P["pole"][0]); left.remove(P); right.append(P); continue
        extra = int(max(need(left), need(right)) - v.H)
        if extra > 0:
            names = ({P["text"] for P in left}, {P["text"] for P in right})
            v = Padded(v, extra // 2 + 1, extra - extra // 2 + 1)
            left = [P for P in v.parts if P["text"] in names[0]]; right = [P for P in v.parts if P["text"] in names[1]]
        bw = max(text_size(wrap(P["text"], f, maxw), f, em)[0] for P in left + right) + 1.6 * em
        em2 = em_for(W0 + 2 * bw)
        if em2 == em and extra <= 0:
            break
        em = em2
    H = v.H
    for _ in range(6):                             # text size follows the final width, which follows the text: iterate
        f = font(em); maxw = 6.5 * em
        def bandw(side):
            return 0 if not side else max(text_size(wrap(P["text"], f, maxw), f, em)[0] for P in side) + 1.6 * em
        BL, BR = bandw(left), bandw(right); Wf = W0 + BL + BR; em2 = em_for(Wf)
        if em2 == em:
            break
        em = em2
    f = font(em); BL, BR = int(BL), int(BR); Wf = W0 + BL + BR
    arr = np.concatenate([bg_rows(v, 0, H, BL), v.base, bg_rows(v, 0, H, BR)], 1)   # bands carry on the render's background
    im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    leaders = []; gap = 0.45 * em
    for side, items in (("L", left), ("R", right)):
        if not items:
            continue
        info = []
        for P in items:
            lines = wrap(P["text"], f, maxw); tw, th = text_size(lines, f, em)
            ex = BL if side == "L" else BL + W0      # elbow on the render's edge
            dot = dot_point(P, (ex - BL, P["pole"][1]), 1.6 * pt(Wf) * 2)
            info.append((P, lines, tw, th, (dot[0] + BL, dot[1])))
        items_sorted = sorted(info, key=lambda t: t[4][1])
        hs = [t[3] for t in items_sorted]
        def slots(order):
            hh = [info_o[3] for info_o in order]; ys = []
            for k, t in enumerate(order):
                y = min(max(t[4][1], hh[k] / 2 + 0.3 * em), H - hh[k] / 2 - 0.3 * em)
                if ys:
                    y = max(y, ys[-1] + (hh[k - 1] + hh[k]) / 2 + gap)
                ys.append(y)
            over = ys[-1] + hh[-1] / 2 - (H - 0.3 * em)
            if over > 0:
                ys = [y - over for y in ys]
                for k in range(len(ys) - 2, -1, -1):
                    ys[k] = min(ys[k], ys[k + 1] - (hh[k] + hh[k + 1]) / 2 - gap)
            return ys
        def poly(t, y):
            if side == "L":
                return [(BL - 0.5 * em, y), (BL + 0.2 * em, y), t[4]]
            return [(BL + W0 + 0.5 * em, y), (BL + W0 - 0.2 * em, y), t[4]]
        def cost(perm):
            order = [items_sorted[k] for k in perm]; ys = slots(order)
            pl = [poly(t, y) for t, y in zip(order, ys)]
            c = sum(polycross(pl[i], pl[j]) for i in range(len(pl)) for j in range(i + 1, len(pl)))
            L = sum(math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1]) for p in pl)
            return 5000 * c + L
        perm = assign_slots(items_sorted, None, cost)
        order = [items_sorted[k] for k in perm]; ys = slots(order)
        for t, y in zip(order, ys):
            P, lines, tw, th, dot = t
            box = (BL - 0.8 * em - tw, y - th / 2, BL - 0.8 * em, y + th / 2) if side == "L" else (BL + W0 + 0.8 * em, y - th / 2, BL + W0 + 0.8 * em + tw, y + th / 2)
            draw_text(d, lines, box, f, em, align="r" if side == "L" else "l")
            leaders.append((poly(t, y), (242, 242, 242)))
    draw_leaders(d, Wf, leaders)
    return im


# ---------- style 4: rows above and below the render, leaders drop vertically then bend once ----------
def style_rows(v):
    W, H = v.W, v.H; em = em_for(W); f = font(em); maxw = 7.0 * em; lh = round(1.15 * em); gap = 0.5 * em
    rowh = 2 * lh + gap                            # every label wraps to at most two lines
    items = []
    for P in v.parts:
        lines = wrap(P["text"], f, maxw); tw, th = text_size(lines, f, em)
        top = P["pole"][1] < H / 2
        dot = dot_point(P, (P["pole"][0], 0 if top else H), 1.6 * pt(W) * 2)
        items.append(dict(P=P, lines=lines, tw=tw, th=th, top=top, dot=dot))
    placed = {True: [], False: []}; polys = {True: [], False: []}; boxes = {True: [], False: []}
    def try_band(t, top):
        for r in range(6):
            for sh in sorted(np.arange(-10, 10.5, 0.5) * em, key=abs):
                x0 = min(max(t["dot"][0] - t["tw"] / 2 + sh, 0.3 * em), W - 0.3 * em - t["tw"]); x1 = x0 + t["tw"]; cx = (x0 + x1) / 2
                if top:                            # band coordinates: y < 0 above the render, y > H below it
                    yb1 = -(r * rowh + gap); box = (x0, yb1 - t["th"], x1, yb1); poly = [(cx, yb1 + 0.15 * em), (cx, 0.2 * em), t["dot"]]
                else:
                    yb0 = H + r * rowh + gap; box = (x0, yb0, x1, yb0 + t["th"]); poly = [(cx, yb0 - 0.15 * em), (cx, H - 0.2 * em), t["dot"]]
                B, PL = boxes[top], polys[True] + polys[False]
                if any(rect_overlap(box, b, 0.6 * em) for b in B):
                    continue
                if any(seg_hits_rect(p[k], p[k + 1], box, 0.2 * em) for p in polys[top] for k in range(2)):
                    continue
                if any(seg_hits_rect(poly[k], poly[k + 1], b, 0.2 * em) for b in B for k in range(2)):
                    continue
                if any(polycross(poly, p) for p in PL):
                    continue
                boxes[top].append(box); polys[top].append(poly); placed[top].append((t, r, box, poly)); return True
        return False
    for t in sorted(items, key=lambda t: abs(t["dot"][0] - W / 2)):
        if not (try_band(t, t["top"]) or try_band(t, not t["top"])):
            print("  rows: unplaced", t["P"]["text"])
    nT = 1 + max((r for _, r, _, _ in placed[True]), default=-1); nB = 1 + max((r for _, r, _, _ in placed[False]), default=-1)
    BT, BB = int(nT * rowh + gap), int(nB * rowh + gap)
    arr = np.concatenate([bg_rows(v, -BT, 0, W), v.base, bg_rows(v, H, H + BB, W)])
    im = Image.fromarray(arr); d = ImageDraw.Draw(im); leaders = []
    for top in (True, False):
        for t, r, box, poly in placed[top]:
            b = (box[0], box[1] + BT, box[2], box[3] + BT)
            if top:                                # two-line slot: one-line labels sit next to the render
                b = (b[0], b[3] - t["th"], b[2], b[3])
            draw_text(d, t["lines"], b, f, em, align="c")
            leaders.append(([(x, y + BT) for x, y in poly], (242, 242, 242)))
    draw_leaders(d, W, leaders)
    return im


# ---------- styles 5 and 6: the named parts stand out; labels as style 1 ----------
def lum(a):
    return (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0


def style_focus(v):
    b = v.base.astype(float); L = lum(b); out = b.copy()
    ctx = v.lab == -2                              # unlabelled geometry: grey, flatter
    g = 28 + 0.45 * L * 255
    out[ctx] = np.stack([g, g, g], -1)[ctx]
    return style_near(v, base_img=out.clip(0, 255).astype(np.uint8))


def style_function(v):
    b = v.base.astype(float); L = lum(b); out = b.copy()
    ctx = v.lab == -2; g = 28 + 0.45 * L * 255
    out[ctx] = np.stack([g, g, g], -1)[ctx]
    roles = []
    for P in v.parts:
        role = ROLE.get(P["text"], "Structure"); c = np.array(FUNC[role], float); mk = P["mask"]
        shade = (0.35 + 0.85 * L)[..., None]
        out[mk] = (c[None, None, :] * shade)[mk]
        if role not in roles:
            roles.append(role)
    im = style_near(v, base_img=out.clip(0, 255).astype(np.uint8), colour_of=lambda P: FUNC[ROLE.get(P["text"], "Structure")])
    # key: one band under the render, colour swatch and word per function
    W = im.size[0]; em = em_for(W); f = font(em); sw = em
    items = [(FUNC[r], r) for r in roles]
    widths = [sw + 0.4 * em + f.getlength(t) + 1.2 * em for _, t in items]
    rows, cur, cw = [], [], 0.6 * em
    for it, w in zip(items, widths):
        if cur and cw + w > W - 0.6 * em:
            rows.append(cur); cur, cw = [], 0.6 * em
        cur.append((it, w)); cw += w
    rows.append(cur)
    band = int(len(rows) * 1.5 * em + 0.6 * em)
    out_im = Image.new("RGB", (W, im.size[1] + band), BG); out_im.paste(im, (0, 0)); d = ImageDraw.Draw(out_im)
    for r, row in enumerate(rows):
        x = 0.6 * em; y = im.size[1] + 0.4 * em + r * 1.5 * em
        for (c, t), w in row:
            d.rectangle((x, y + 0.15 * em, x + sw, y + 0.15 * em + sw), fill=tuple(c))
            d.text((x + sw + 0.4 * em, y + 0.08 * em), t, font=f, fill=(235, 235, 235)); x += w
    return out_im


STYLES = [("1_near", style_near), ("2_direct", style_direct), ("3_columns", style_columns), ("4_rows", style_rows),
          ("5_focus", style_focus), ("6_function", style_function)]

if __name__ == "__main__":
    import sys
    want = sys.argv[1:]
    for vn in ("top", "mount"):
        v = View(vn)
        print(vn, v.W, v.H, "em", em_for(v.W), [P["text"] for P in v.parts])
        for tag, fn in STYLES:
            if want and tag not in want:
                continue
            print(tag, vn)
            finish(fn(v), f"{tag}_{vn}.jpg")
