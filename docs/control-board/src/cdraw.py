"""Readable circuit diagrams of the BMS control board, drawn block by block with schemdraw and checked against the KiCad netlist.

Every part pin, wire end and net label is recorded with its drawn position. check() rebuilds the connectivity from the
geometry (shared points, wire ends landing on a wire, same-name labels) and compares it with the board's netlist:
every pin of every part must be drawn once, on the right net, and every wire's colour must match its net's class."""
import json, re, os, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, FancyBboxPatch
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))
NL = json.load(open(os.path.join(HERE, "bms.json")))
COMPS = NL["comps"]
NETS = {(n[1:] if n.startswith("/") and n.count("/") == 1 else n): v for n, v in NL["nets"].items()}
PIN2NET = {(r, p): n for n, nodes in NETS.items() for r, p, f in nodes}
plt.rcParams["font.family"] = "DejaVu Sans"
FS = 10.5                       # every text, in pt at the size the figure is shown (6 in wide, or 5.2 in for tall ones)

# colour = what the net does (same in every figure of this document)
COL = {"pack": "#E07B00", "rail": "#C62828", "gnd": "#1A1A1A", "logic": "#1565C0", "analog": "#2E7D32", "chassis": "#8E24AA"}
PART = "#2B2B2B"
KEY = [("pack", "pack power and coil current"), ("rail", "regulated supply rails"), ("logic", "logic and control signals"),
       ("analog", "measured signals"), ("chassis", "chassis (insulation monitor)"), ("gnd", "ground = pack− (node A)")]
PACK = {"+BATT", "LOAD_P", "GV14_X2", "CHG_RLY_X", "/8. CONTACTOR/GV14_MID", "/10. CHARGER RELAY/CHG_MID", "/9. PRECHARGE/PRE_MID",
        "Net-(Q902-D)", "Net-(J203-Pin_2)", "Net-(J203-Pin_4)"}
RAIL = {"+5V", "+3V3", "VBUS", "/3. POWER/V_LDO", "BQ_REG1", "BQ_REG2", "Net-(U401-REG18)", "LED_5V_SW", "Net-(U401-BAT)",
        "Net-(C308-Pad1)", "/4. CELL MONITOR/REGIN", "Net-(Q401-C)", "Net-(D401-K)", "Net-(D402-K)", "Net-(U301-BST)", "Net-(U301-SW)"}
ANALOG_RE = re.compile(r"CELL\d_TAP|U401-VC|FLEX_NTC|TS1|TS3|DFETOFF$|_ADC|IMD|R1309|R1006|^AC_SENSE$|SH_OC|LED_IMON|U1201-ILM|U401-PACK|U301-FB")

def nclass(n):
    if n == "GND": return "gnd"
    if n == "CHASSIS": return "chassis"
    if n in PACK: return "pack"
    if n in RAIL: return "rail"
    if ANALOG_RE.search(n): return "analog"
    return "logic"

DISP = {"+BATT": "B+", "LOAD_P": "LOAD+", "GND": "GND", "/3. POWER/V_LDO": "V_LDO", "Net-(U401-VC16)": "VC16", "Net-(U401-VC10)": "VC3…VC15",
        "Net-(U401-VC2)": "VC2", "Net-(U401-VC1)": "VC1", "Net-(U401-VC0)": "VC0", "/4. CELL MONITOR/TS1": "TS1", "/4. CELL MONITOR/TS3": "TS3",
        "/4. CELL MONITOR/DFETOFF": "DFETOFF", "/4. CELL MONITOR/TS2_WAKE": "TS2", "Net-(U401-BAT)": "BQ BAT", "/4. CELL MONITOR/REGIN": "REGIN",
        "/4. CELL MONITOR/BREG": "BREG", "Net-(U401-PACK)": "BQ PACK", "Net-(U401-REG18)": "REG18"}
def disp(n):
    if n in DISP: return DISP[n]
    return re.sub(r"^/[^/]*/", "", n)

def val(ref):
    v = COMPS[ref]["value"]
    if ref[0] in "RC" and not ref.startswith("CH"): v = v.split()[0]
    v = re.sub(r"(\d)u$", r"\1µ", v)
    return v.replace("R", "Ω") if ref.startswith("R") and v.endswith("R") else v

SHEETS = []
WIDTH = 6.0                     # 6 in wide unless the figure is taller than 4.6 in; then it is redrawn 5.2 in wide (md2pdf's tall-figure rule)

class Sheet:
    def __init__(self, key, title, width=None):
        width = width or WIDTH
        self.key, self.title, self.width = key, title, width
        self.fig = plt.figure(figsize=(width, 5))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.d = schemdraw.Drawing(canvas=self.ax, show=False)
        self.d.config(unit=2, fontsize=FS, lw=1.6, color=PART, font="DejaVu Sans")
        self.pins, self.segs, self.labels, self.parts, self.notes = [], [], [], set(), []
        self.plabels, self._ptexts = [], []           # movable part labels: (text, candidate (x, y, ha, va) list, first = preferred)
        SHEETS.append(self)

    # ---------------------------------------------------------------- parts
    def add(self, e):
        return self.d.add(e)

    def rec(self, ref, pin, pt):
        self.pins.append((ref, str(pin), (round(pt[0], 4), round(pt[1], 4))))
        self.parts.add(ref)

    def two(self, ref, kind, at, direction, pins=("1", "2"), side="right", length=2, text=None, gap=0.35, fix=False, **kw):
        """two-terminal part from `at` going 'up'/'down'/'left'/'right'; pins = (pin at start, pin at end); label on `side`
        ('right'/'left' for vertical parts, 'above'/'below' for horizontal ones)."""
        cls = {"R": elm.Resistor, "C": elm.Capacitor, "D": elm.Diode, "Z": elm.Zener, "S": elm.Schottky, "TVS": elm.Zener, "L": elm.Inductor2,
               "F": elm.Fuse, "Rth": elm.Thermistor, "SG": elm.Gap, "SW": elm.Switch}[kind]
        e = cls(**kw).at(at).length(length)
        e = self.add(getattr(e, direction)())
        if pins[0] is not None: self.rec(ref, pins[0], e.start)
        if pins[1] is not None: self.rec(ref, pins[1], e.end)
        lbl = text if text is not None else f"{ref}\n{val(ref)}"
        if lbl:
            mx, my = (e.start[0] + e.end[0]) / 2, (e.start[1] + e.end[1]) / 2
            L = length
            C = {"right": (mx + gap, my, "left", "center"), "left": (mx - gap, my, "right", "center"),
                 "above": (mx, my + gap, "center", "bottom"), "below": (mx, my - gap, "center", "top")}
            vert = direction in ("up", "down")
            opp = {"right": "left", "left": "right", "above": "below", "below": "above"}[side]
            cands = [C[side], C[opp]]
            for f in (0.3, -0.3, 0.55, -0.55):
                for sd in (side, opp):
                    x, y, ha, va = C[sd]
                    cands.append((x, y + f * L, ha, va) if vert else (x + f * L, y, ha, va))
            self.plabels.append((lbl, cands[:1] if fix else cands))
        return e

    def ic(self, ref, at, pins, size, name=None, anchor=None, lblloc="top", **kw):
        """pins: list of (side, name, pin numbers as str or tuple); left and right pins listed top to bottom, top and bottom pins
        left to right. Returns the element; anchors 'p<first pin>'."""
        ip = []
        lr = [q for q in pins if q[0] in ("left", "right")]
        pins = [q for q in pins if q[0] not in ("left", "right")] + [q for q in reversed(lr)]
        sides = kw.pop("sides", {})                    # e.g. {"left": 3.0}: own pin spacing for one side
        psp = kw.get("pinspacing", 1.0)
        cnt = {sd: sum(1 for q in pins if q[0] == sd) for sd in ("left", "right", "top", "bottom")}
        def zpos(side, z):
            """absolute offset z (from the bottom for left/right sides, from the left for top/bottom) as schemdraw's pos fraction."""
            sp = sides.get(side, psp); n = cnt[side]
            L = size[1] if side in ("left", "right") else size[0]
            pad = (L - sp * (n - 1)) / 2
            return (z - pad) / ((n - 1) * sp) if n > 1 else None
        for q in pins:
            side, nm, nums = q[:3]; pos = q[3] if len(q) > 3 else None
            if isinstance(pos, tuple): pos = zpos(side, pos[1])
            if pos == 0: pos = 1e-9
            nums = (nums,) if isinstance(nums, str) else tuple(nums)
            ip.append(elm.IcPin(name=nm, pin=nums[0] if len(nums) == 1 else f"{nums[0]}–{nums[-1]}" if all(n.isdigit() for n in nums) and len(nums) > 2 else ",".join(nums),
                                side=side, anchorname="p" + nums[0], lblsize=FS, pinlblsize=FS, pos=pos))
        e = elm.Ic(pins=ip, size=size, pinspacing=kw.pop("pinspacing", 1.0), edgepadW=kw.pop("edgepadW", 0.5), edgepadH=kw.pop("edgepadH", 0.5),
                   plblsize=FS, pinlblsize=FS, lblsize=FS, leadlen=kw.pop("leadlen", 0.6), **kw)
        for sd, sp in sides.items():
            e = e.side({"left": "L", "right": "R", "top": "T", "bottom": "B"}[sd], spacing=sp, leadlen=0.6, label_size=FS, pinlabel_size=FS)
        e = e.label(name or f"{ref}\n{COMPS[ref]['value']}", loc=lblloc, fontsize=FS)
        e = e.theta(0)
        e = self.add(e.at(at) if anchor is None else e.anchor(anchor).at(at))
        for q in pins:
            side, nm, nums = q[:3]
            nums = (nums,) if isinstance(nums, str) else tuple(nums)
            for n in nums: self.rec(ref, n, getattr(e, "p" + nums[0]))
        return e

    def fet(self, ref, at, kind="n", anchor="drain", flip=False, rev=False, pins=None, label=None, loc=None):
        cls = elm.NFet if kind == "n" else elm.PFet
        e = cls(bulk=False).theta(0).anchor(anchor).at(at)
        if flip: e = e.flip()
        if rev: e = e.reverse()
        e = self.add(e)
        lbl = label if label is not None else ref
        if lbl:
            xs = [e.drain[0], e.source[0], e.gate[0]]; ym = (e.drain[1] + e.source[1]) / 2
            if (loc or "right") == "right": self.add(elm.Label().at((max(xs) + 0.35, ym)).label(lbl, halign="left", valign="center", fontsize=FS, color=PART))
            else: self.add(elm.Label().at((min(xs) - 0.35, ym)).label(lbl, halign="right", valign="center", fontsize=FS, color=PART))
        g, s, dd = pins or ("1", "2", "3")
        for p in (g if isinstance(g, tuple) else (g,)): self.rec(ref, p, e.gate)
        for p in (s if isinstance(s, tuple) else (s,)): self.rec(ref, p, e.source)
        for p in (dd if isinstance(dd, tuple) else (dd,)): self.rec(ref, p, e.drain)
        return e

    def bjt(self, ref, at, anchor="collector", flip=False, rev=False, pins=("1", "2", "3"), loc=None):
        e = elm.BjtNpn().theta(0).anchor(anchor).at(at)
        if flip: e = e.flip()
        if rev: e = e.reverse()
        e = self.add(e)
        xs = [e.base[0], e.collector[0], e.emitter[0]]; ym = (e.collector[1] + e.emitter[1]) / 2
        if (loc or "right") == "right": self.add(elm.Label().at((max(xs) + 0.35, ym)).label(ref, halign="left", valign="center", fontsize=FS, color=PART))
        else: self.add(elm.Label().at((min(xs) - 0.35, ym)).label(ref, halign="right", valign="center", fontsize=FS, color=PART))
        b, em, c = pins
        self.rec(ref, b, e.base); self.rec(ref, em, e.emitter); self.rec(ref, c, e.collector)
        return e

    def tp(self, ref, at, side="up"):
        """test point: a small ring with its name."""
        e = self.add(elm.Dot(open=True, radius=0.2).at(at).linewidth(1.2))
        x, y = at; g = 0.3
        C = {"up": (x, y + g, "center", "bottom"), "right": (x + g, y, "left", "center"), "left": (x - g, y, "right", "center"),
             "down": (x, y - g, "center", "top")}
        self.plabels.append((COMPS[ref]["value"].replace("TP_", "TP "), [C[side]] + [C[k] for k in C if k != side]))
        self.rec(ref, "1", at)
        return e

    # ---------------------------------------------------------------- wiring
    def wire(self, pts, net):
        pts = [(round(float(p[0]), 4), round(float(p[1]), 4)) for p in pts]
        for a, b in zip(pts, pts[1:]):
            self.add(elm.Line().at(a).to(b).color(COL[nclass(net)]).linewidth(1.9))
            self.segs.append((a, b, net))

    def gnd(self, at, net="GND"):
        self.add(elm.Ground(lead=False).at(at).color(COL["gnd"]))
        self.labels.append((net, tuple(map(float, at)), False))

    def rail(self, at, net, down=False):
        e = elm.Vdd(lead=False).at(at).color(COL[nclass(net)]).label(disp(net), fontsize=FS)
        if down: e = e.down()
        self.add(e)
        self.labels.append((net, tuple(map(float, at)), True))

    def tag(self, at, net, side="right", text=None):
        """net name flag at a wire end; side = which way the flag points out from the wire end."""
        c = COL[nclass(net)]
        ha = {"right": "left", "left": "right", "up": "center", "down": "center"}[side]
        va = {"right": "center", "left": "center", "up": "bottom", "down": "top"}[side]
        dx, dy = {"right": (0.12, 0), "left": (-0.12, 0), "up": (0, 0.12), "down": (0, -0.12)}[side]
        self.add(elm.Label().at((at[0] + dx, at[1] + dy)).label(text or disp(net), halign=ha, valign=va, fontsize=FS, color=c))
        self.labels.append((net, tuple(map(float, at)), True))

    def note(self, xy, text, ha="left", va="top", color="#444444"):
        self.add(elm.Label().at(xy).label(text, halign=ha, valign=va, fontsize=FS, color=color))

    def box(self, x0, y0, x1, y1, text=None, color="#9E9E9E", loc="tl"):
        """dashed region outline with a small caption (e.g. 'on the BMS board' vs off-board parts)."""
        self.ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.3", fill=False, ls=(0, (4, 3)),
                                         ec=color, lw=1.0, zorder=0))
        if text:
            self.add(elm.Label().at((x0 + 0.2, y1 - 0.15) if loc == "tl" else (x0 + 0.2, y0 + 0.15)).label(
                text, halign="left", valign="top" if loc == "tl" else "bottom", fontsize=FS, color="#757575"))

    # ---------------------------------------------------------------- output
    def finish(self, out_dir, keys=None):
        """fit the figure to `width` inches with every text inside, add the claim title and the colour key, save PNG at 220 dpi."""
        import textwrap
        W = self.width
        used = sorted({nclass(n) for *_, n in self.segs} | {nclass(n) for n, *_ in self.labels})
        items = [(k, t) for k, t in KEY if (k in used if keys is None else k in keys)]
        line_h = FS * 1.42 / 72
        h_key = math.ceil(len(items) / 2) * line_h + 0.15 if items else 0.05
        self._dots()
        bb = self.d.get_bbox()
        x0, y0, x1, y1 = bb.xmin, bb.ymin, bb.xmax, bb.ymax
        self.fig.set_size_inches(W, 6)
        self.ax.set_position([0, 0, 1, 1])
        self.d.draw(show=False)
        self.ax.axis("off")
        # title: wrap to the measured width
        r = self.fig.canvas.get_renderer()
        for wrapw in range(70, 20, -2):
            tt = "\n".join(textwrap.wrap(self.title, wrapw))
            t = self.fig.text(0, 0, tt, fontsize=FS + 2, fontweight="bold")
            ok = t.get_window_extent(r).width <= (W - 0.25) * self.fig.dpi
            t.remove()
            if ok: break
        title_lines = tt.count("\n") + 1
        h_title = title_lines * (FS + 2) * 1.32 / 72 + 0.18
        pad = 0.12                                                   # inches of white around the drawing
        for _ in range(4):
            s_ = (W - 2 * pad) / (x1 - x0)                            # inches per unit
            h_draw = (y1 - y0) * s_
            H = h_title + h_draw + h_key + 2 * pad
            self.fig.set_size_inches(W, H)
            self.ax.set_position([pad / W, (h_key + pad) / H, (W - 2 * pad) / W, h_draw / H])
            self.ax.set_xlim(x0, x1); self.ax.set_ylim(y0, y1); self.ax.set_aspect("equal", adjustable="box")
            self._place()
            self.fig.canvas.draw(); r = self.fig.canvas.get_renderer(); inv = self.ax.transData.inverted()
            nx0, ny0, nx1, ny1 = bb.xmin, bb.ymin, bb.xmax, bb.ymax
            for t in self.ax.texts:
                if not t.get_text().strip(): continue
                e = t.get_window_extent(r); (a0, b0), (a1, b1) = inv.transform([(e.x0, e.y0), (e.x1, e.y1)])
                nx0, ny0, nx1, ny1 = min(nx0, a0), min(ny0, b0), max(nx1, a1), max(ny1, b1)
            if abs(nx0 - x0) + abs(nx1 - x1) + abs(ny0 - y0) + abs(ny1 - y1) < 0.02: break
            x0, y0, x1, y1 = nx0 - 0.1, ny0 - 0.1, nx1 + 0.1, ny1 + 0.1
        self.scale = s_
        self.fig.text(0.12 / W, 1 - 0.1 / H, tt, ha="left", va="top", fontsize=FS + 2, fontweight="bold", color="#111111")
        handles = [Line2D([0], [0], color=COL[k], lw=3) for k, _ in items]
        if handles:
            self.fig.legend(handles, [t for _, t in items], loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=2, columnspacing=1.2, fontsize=FS, frameon=False,
                            handlelength=1.6, borderaxespad=0.3, handletextpad=0.5, labelspacing=0.25)
        self.H = H
        p = os.path.join(out_dir, f"{self.key}.png")
        self.fig.savefig(p, dpi=220)
        self.path = p
        return p

    def _place(self):
        """put each movable label where it covers the least ink (wires, parts, other text), preferring the first candidate."""
        import numpy as np
        for t in self._ptexts: t.remove()
        self._ptexts = []
        fig = self.fig; fig.canvas.draw(); r = fig.canvas.get_renderer()
        buf = np.asarray(fig.canvas.buffer_rgba())
        ink = buf[..., :3].min(axis=2) < 215
        Hp, Wp = ink.shape
        ax_bb = self.ax.get_window_extent(r)
        def cost(bb):
            x0, x1 = int(max(0, bb.x0 - 3)), int(min(Wp, bb.x1 + 3))
            y0, y1 = int(max(0, Hp - bb.y1 - 3)), int(min(Hp, Hp - bb.y0 + 3))
            out = 0
            if bb.x0 < ax_bb.x0 - 1 or bb.x1 > ax_bb.x1 + 1 or bb.y0 < ax_bb.y0 - 1 or bb.y1 > ax_bb.y1 + 1: out = 400
            if x1 <= x0 or y1 <= y0: return 1e9
            return int(ink[y0:y1, x0:x1].sum()) + out
        for txt, cands in self.plabels:
            best = None
            for i, (x, y, ha, va) in enumerate(cands):
                t = self.ax.text(x, y, txt, ha=ha, va=va, fontsize=FS, color=PART, linespacing=1.15)
                bb = t.get_window_extent(r)
                c = cost(bb) + 25 * i
                t.remove()
                if best is None or c < best[0]: best = (c, x, y, ha, va, bb)
            c, x, y, ha, va, bb = best
            self._ptexts.append(self.ax.text(x, y, txt, ha=ha, va=va, fontsize=FS, color=PART, linespacing=1.15))
            ink[int(max(0, Hp - bb.y1 - 2)):int(min(Hp, Hp - bb.y0 + 2)), int(max(0, bb.x0 - 2)):int(min(Wp, bb.x1 + 2))] = True

    def _dots(self):
        """junction dots where a wire end or a pin lands on another wire's interior, or where 3+ wire ends meet."""
        ends = {}
        for a, b, n in self.segs:
            for q in (a, b): ends[q] = ends.get(q, 0) + 1
        pts = set(ends) | {p for *_, p in self.pins}
        done = set()
        for q in pts:
            on = sum(1 for a, b, n in self.segs if q not in (a, b) and _on(q, a, b))
            npin = len({r for r, _, p in self.pins if p == q})
            if (on and (q in ends or npin)) or ends.get(q, 0) >= 3 or (ends.get(q, 0) >= 1 and ends.get(q, 0) + npin >= 3):
                if q not in done:
                    done.add(q); self.add(elm.Dot(radius=0.11).at(q).color("#1A1A1A"))


def _on(q, a, b, tol=1e-6):
    (x, y), (x0, y0), (x1, y1) = q, a, b
    if min(x0, x1) - tol <= x <= max(x0, x1) + tol and min(y0, y1) - tol <= y <= max(y0, y1) + tol:
        return abs((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) <= tol * max(1, math.hypot(x1 - x0, y1 - y0))
    return False


def check(sheets, skip_refs=("H202", "H203", "H204")):
    """rebuild connectivity from the drawn geometry and compare with the netlist. Returns a list of error strings."""
    errs = []
    parent = {}
    def f(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            parent[k] = parent[parent[k]]; k = parent[k]
        return k
    def u(a, b): parent[f(a)] = f(b)
    drawn = {}
    for sh in sheets:
        nodes = []                                               # (key, point)
        for r, p, pt in sh.pins:
            k = ("pin", r, p)
            if k in drawn: errs.append(f"{r}.{p} drawn twice ({drawn[k]} and {sh.key})")
            drawn[k] = sh.key; nodes.append((k, pt))
        for i, (a, b, n) in enumerate(sh.segs):
            nodes.append((("seg", sh.key, i, 0), a)); nodes.append((("seg", sh.key, i, 1), b)); u(("seg", sh.key, i, 0), ("seg", sh.key, i, 1))
        for n, pt, vis in sh.labels:
            k = ("lab", n); nodes.append((("labpt", sh.key, pt, n), pt)); u(("labpt", sh.key, pt, n), k)
        bypt = {}
        for k, pt in nodes: bypt.setdefault(pt, []).append(k)
        for pt, ks in bypt.items():
            for k in ks[1:]: u(ks[0], k)
        for i, (a, b, n) in enumerate(sh.segs):
            for pt, ks in bypt.items():
                if pt not in (a, b) and _on(pt, a, b): u(ks[0], ("seg", sh.key, i, 0))
    groups = {}
    for k in list(parent): groups.setdefault(f(k), []).append(k)
    for g, ks in groups.items():
        pins = [(k[1], k[2]) for k in ks if k[0] == "pin"]
        labs = {k[1] for k in ks if k[0] == "lab"}
        true = {PIN2NET.get(p, "?") for p in pins}
        if len(labs) > 1: errs.append(f"labels shorted together: {sorted(labs)} pins {pins[:6]}")
        if len(true) > 1: errs.append(f"pins of different nets joined: {sorted(true)}: {pins}")
        if labs and true and labs != true: errs.append(f"label {sorted(labs)} on pins of {sorted(true)}: {pins[:6]}")
        segnets = set()
        for k in ks:
            if k[0] == "seg":
                sh = next(s for s in sheets if s.key == k[1]); segnets.add(sh.segs[k[2]][2])
        if true and segnets and segnets != true: errs.append(f"wire drawn as {sorted(segnets)} but carries {sorted(true)}: {pins[:4]}")
        if not true and labs and segnets and segnets != labs: errs.append(f"wire drawn as {sorted(segnets)} under label {sorted(labs)}")
    # every net's drawn pins in one group
    where = {}
    for g, ks in groups.items():
        for k in ks:
            if k[0] == "pin": where[(k[1], k[2])] = g
    for n, nodes in NETS.items():
        gs = {where[(r, p)] for r, p, _ in nodes if (r, p) in where}
        if len(gs) > 1: errs.append(f"net {n} split into {len(gs)} unconnected pieces")
    # every pin of every part drawn (unconnected pins may be left off)
    for (r, p), n in PIN2NET.items():
        if r in skip_refs or n.startswith("unconnected-"): continue
        if ("pin", r, p) not in drawn: errs.append(f"not drawn: {r}.{p} ({n})")
    for k in drawn:
        if (k[1], k[2]) not in PIN2NET: errs.append(f"drawn pin not in the netlist: {k[1]}.{k[2]}")
    return errs


def text_overlaps(sh, pad=1.0):
    """pairs of text boxes that overlap (in display pixels) and texts crossing wires."""
    fig = sh.fig; fig.canvas.draw(); r = fig.canvas.get_renderer()
    texts = [t for t in sh.ax.texts + fig.texts if t.get_text().strip()]
    for lg in fig.legends: texts += [t for t in lg.get_texts()]
    bbs = [(t, t.get_window_extent(r).expanded(1.0, 1.0)) for t in texts]
    out = []
    for i in range(len(bbs)):
        for j in range(i + 1, len(bbs)):
            a, b = bbs[i][1], bbs[j][1]
            if a.x0 < b.x1 - pad and b.x0 < a.x1 - pad and a.y0 < b.y1 - pad and b.y0 < a.y1 - pad:
                out.append(f"text overlap: {bbs[i][0].get_text()!r} / {bbs[j][0].get_text()!r}")
    tr = sh.ax.transData
    for t, bb in bbs:
        if t in fig.texts: continue
        for a, b, n in sh.segs:
            (xa, ya), (xb, yb) = tr.transform(a), tr.transform(b)
            if _seg_box(xa, ya, xb, yb, bb.x0 + 2, bb.y0 + 2, bb.x1 - 2, bb.y1 - 2):
                out.append(f"wire through text {t.get_text()!r} ({disp(n)})"); break
    small = [t.get_text() for t, _ in bbs if t.get_fontsize() < 10]
    if small: out.append(f"text under 10 pt: {small[:5]}")
    return out


def _seg_box(x0, y0, x1, y1, bx0, by0, bx1, by1):
    if max(x0, x1) < bx0 or min(x0, x1) > bx1 or max(y0, y1) < by0 or min(y0, y1) > by1: return False
    # axis-aligned wires only (all wires here are horizontal or vertical)
    return True


import schemdraw.logic as logic

def buf(s, ref, out_at, vcc_net, label=None, vcc_up=1.0):
    """SN74LV1T34 single buffer as a triangle: pin 2 in (left), 4 out (right, at out_at), 5 VCC stub up, 3 GND stub down."""
    b = s.add(logic.Buf().theta(0).anchor("out").at(out_at))
    ip, op = b.in1, b.out
    cx = (ip[0] + op[0]) / 2 - 0.35
    yc = op[1]
    s.rec(ref, "2", ip); s.rec(ref, "4", op)
    vtop = (round(cx, 4), round(yc + vcc_up, 4)); vbot = (round(cx, 4), round(yc - 1.0, 4))
    s.add(elm.Line().at((cx, yc + 0.45)).to(vtop).color(PART)); s.add(elm.Line().at((cx, yc - 0.45)).to(vbot).color(PART))
    s.rec(ref, "5", vtop); s.rec(ref, "3", vbot)
    s.add(elm.Label().at((cx + 0.25, yc - 0.75)).label(label or ref, halign="left", valign="top", fontsize=FS, color=PART))
    return b, vtop, vbot


def connector(s, ref, x, pins, name, side="right", w=3.4, stub=1.2, name_side="top"):
    """connector drawn as a box at x (its pin edge) with pins at chosen heights: pins = [(pin or tuple of pins, y, inner name)].
    side = which edge the pins leave from. Returns {first pin: stub end point}."""
    ys = [y for _, y, _ in pins]
    y0, y1 = min(ys) - 0.7, max(ys) + 0.7
    bx0, bx1 = (x - w, x) if side == "right" else (x, x + w)
    for a, b in (((bx0, y0), (bx1, y0)), ((bx1, y0), (bx1, y1)), ((bx1, y1), (bx0, y1)), ((bx0, y1), (bx0, y0))):
        s.add(elm.Line().at(a).to(b).color(PART))
    out = {}
    for p, y, nm in pins:
        ps = p if isinstance(p, tuple) else (p,)
        e = (x + stub, y) if side == "right" else (x - stub, y)
        s.add(elm.Line().at((x, y)).to(e).color(PART))
        for q in ps: s.rec(ref, q, e)
        num = ",".join(ps)
        s.add(elm.Label().at((x + 0.15, y + 0.12) if side == "right" else (x - 0.15, y + 0.12)).label(num, halign="left" if side == "right" else "right", valign="bottom", fontsize=FS - 0.5 if FS > 10.5 else FS, color="#555555"))
        if nm:
            s.add(elm.Label().at((x - 0.2, y) if side == "right" else (x + 0.2, y)).label(nm, halign="right" if side == "right" else "left",
                                                                                         valign="center", fontsize=FS, color=PART))
        out[ps[0]] = (round(e[0], 4), round(e[1], 4))
    if name:
        if name_side == "top":
            s.add(elm.Label().at((bx1 - 0.1, y1 + 0.15) if side == "right" else (bx0 + 0.1, y1 + 0.15)).label(
                name, halign="right" if side == "right" else "left", valign="bottom", fontsize=FS, color=PART))
        else:
            s.add(elm.Label().at(((bx0 + bx1) / 2, y0 - 0.15)).label(name, halign="center", valign="top", fontsize=FS, color=PART))
    return out


def to_gnd(s, pt, dy=0.5):
    """short ground lead below a point."""
    q = (pt[0], round(pt[1] - dy, 4))
    if dy: s.wire([pt, q], "GND")
    s.gnd(q)
    return q


def shunt_down(s, ref, kind, top, side="right", length=2.0, pins=("1", "2"), text=None, **kw):
    """part from `top` straight down to a ground symbol."""
    if text is None and length < 2.2: text = f"{ref} {val(ref)}"
    e = s.two(ref, kind, top, "down", pins=pins, side=side, length=length, text=text, **kw)
    s.gnd(tuple(round(v, 4) for v in e.end))
    return e
