#!/usr/bin/env python3
"""silk_floor.py BOARD: silkscreen for the clean layout (B26). Every reference 0.8 mm, same side where it fits (above, below, right, left);
boxed labels for connectors and test points; block captions; title. Body lines of 0603/0805 R and C go to F.Fab."""
import re, sys
import pcbnew
MM, mm = pcbnew.FromMM, pcbnew.ToMM
p = sys.argv[1]; b = pcbnew.LoadBoard(p)
F = pcbnew.F_SilkS
for d in list(b.GetDrawings()):
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() == F: b.Delete(d)
obst = []                                                        # rects nothing may touch
def rect(bb, g=0.0): return (mm(bb.GetLeft()) - g, mm(bb.GetTop()) - g, mm(bb.GetRight()) + g, mm(bb.GetBottom()) + g)
def hit(a, c): return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
E = b.GetBoardEdgesBoundingBox(); inner = rect(E, -0.6)
for f in b.GetFootprints():
    n = f.GetFPIDAsString(); small = re.search(r":(R|C)_(0603|0805)_", n)
    for g in f.GraphicalItems():
        if g.GetLayer() == F and g.GetClass() in ("PCB_SHAPE", "FP_SHAPE"):
            pass
    for q in f.GetFields():
        if not (q.IsReference() or q.IsValue()): q.SetLayer(pcbnew.F_Fab); q.SetVisible(False)
    for q in f.Pads():
        if q.IsOnLayer(pcbnew.F_Mask) or q.HasHole(): obst.append(rect(q.GetBoundingBox(), 0.14))
    for g in f.GraphicalItems():
        if g.GetLayer() == F and g.GetClass() in ("PCB_SHAPE", "FP_SHAPE"):
            r = rect(g.GetBoundingBox(), 0.12)
            if r[2] - r[0] > 2.5 and r[3] - r[1] > 2.5:            # outline: its four sides only
                w = .25; obst += [(r[0], r[1], r[2], r[1] + w), (r[0], r[3] - w, r[2], r[3]), (r[0], r[1], r[0] + w, r[3]), (r[2] - w, r[1], r[2], r[3])]
            else: obst.append(r)
def free(r): return r[0] > inner[0] and r[1] > inner[1] and r[2] < inner[2] and r[3] < inner[3] and not any(hit(r, o) for o in obst)
def text(s, x, y, h=.8, box=False, ang=0, force=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(F); t.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h))); t.SetTextThickness(MM(max(.15, h * .16) if not box else h * .17))
    t.SetPosition(pcbnew.VECTOR2I(MM(100 + x), MM(100 + y))); t.SetTextAngleDegrees(ang); t.SetIsKnockout(box)
    hw, hh = len(s) * h * .46 + (.15 if box else 0), h / 2 + (.22 if box else .1)
    if ang: hw, hh = hh, hw
    r = (100 + x - hw, 100 + y - hh, 100 + x + hw, 100 + y + hh)
    if not force and not free(r): return None
    b.Add(t); obst.append(r); return t
CONN = {"J201": ("CELLS", 5.0, 12.6), "J208": ("BUTTON", 5.5, 33.9), "H201": ("CHASSIS", 13.0, 60.0), "J202": ("SHUNT", 22.5, 43.9), "J205": ("LED BOARD", 111.8, 57), "J204": ("GV14 COIL: OUT FIRST", 180.0, 44.2),
        "J203": ("PACK", 205.35, 41.8), "J206": ("CHG RELAY", 42, 22.95), "J207": ("INVERTER", 60, 23.6), "J601": ("USB", 118.2, 2.4)}
PINS = [("B+", 205.36, 53.4), ("LD+", 209.56, 42.3), ("GND", 201.15, 42.3)]
for r, v in CONN.items():
    near = sorted(((dx * .4, dy * .4) for dx in range(-15, 16) for dy in range(-15, 16)), key=lambda d: d[0] ** 2 + d[1] ** 2)
    if not any(text(v[0], v[1] + dx, v[2] + dy, 1.1, True, v[3] if len(v) > 3 else 0) for dx, dy in near): print("label blocked", r)
for v in PINS:
    if text(*v, .8, True) is None: print("pin label blocked", v)
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    if f.GetReference().startswith("TP"):
        x, y = mm(f.GetPosition().x) - 100, mm(f.GetPosition().y) - 100; s = f.GetValue().replace("TP_", ""); w = len(s) * .4 + 1.4
        if not any(text(s, x + dx, y + dy, .8, True) for dx, dy in (((1.25 + len(s) * .37 + .15, 0),) if f.GetReference().startswith("TP5") else ()) + ((0, 1.85), (0, -1.85), (1 + w, 0), (-1 - w, 0))): print("TP label blocked", s)
for s, x, y in getattr(__import__("floor"), "CAPTIONS", []):
    if text(s, x, y, 1.0) is None: print("caption blocked", s)
text("LID OFF: NEVER PLUG OR UNPLUG LIVE", 80, 56.9, 1.0, force=True); text("Claude battery pack", 80, 59.0, 1.6, force=True); text("BMS  rev B  2026-11", 80, 61.7, 1.2, force=True)
n = [0, 0]
def key(f): m = re.match(r"[A-Z]+", f.GetReference())[0]; return ({"J": 0, "K": 0, "U": 1, "Q": 2, "D": 3, "L": 3}.get(m, 4), f.GetReference())
for f in sorted(b.GetFootprints(), key=key):
    r = f.GetReference(); t = f.Reference()
    if r.startswith(("H", "FID", "TP")): t.SetVisible(False) if not r.startswith("TP") else t.SetLayer(pcbnew.F_Fab); continue
    f.BuildCourtyardCaches(); c = rect(f.GetCourtyard(pcbnew.F_CrtYd).BBox()); 
    pads = [rect(q.GetBoundingBox()) for q in f.Pads()]; B = (min(q[0] for q in pads), min(q[1] for q in pads), max(q[2] for q in pads), max(q[3] for q in pads))
    small = bool(re.search(r":(R|C)_(0603|0805)_", f.GetFPIDAsString())); K = B if small else c
    t.SetLayer(F); t.SetVisible(True); t.SetKeepUpright(True); t.SetTextSize(pcbnew.VECTOR2I(MM(.8), MM(.8))); t.SetTextThickness(MM(.15))
    cx, cy = (K[0] + K[2]) / 2, (K[1] + K[3]) / 2; w = len(r) * .78 / 2; g = .66
    cand = [(cx, K[1] - g, 0), (cx, K[3] + g, 0), (K[2] + w + .2, cy, 0), (K[0] - w - .2, cy, 0)]
    if K[3] - K[1] > K[2] - K[0] + .5: cand += [(K[0] - g, cy, 90), (K[2] + g, cy, 90)]
    if r[0] in "JKU": cand += [(cx, cy, 0)]
    ring = [(x, y, 0) for d in range(1, 18) for x, y in [(cx + s * k * .2, yy) for k in range(0, 12) for s in (1, -1) for yy in (K[1] - g - .2 * d, K[3] + g + .2 * d)] + [(xx, cy + s * k * .2) for k in range(0, 12) for s in (1, -1) for xx in (K[2] + w + .2 * d, K[0] - w - .2 * d)]]
    cand += sorted(ring, key=lambda c: max(K[0] - c[0] - w, c[0] - w - K[2], K[1] - c[1] - .4, c[1] - .4 - K[3], 0)) + [(K[0] - g, cy, 90), (K[2] + g, cy, 90)]     # then the nearest free spot
    for x, y, a in cand:
        t.SetTextAngleDegrees(a); t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y))); hb = .48 if r in ("Q401", "R411", "C301", "C302", "C413", "C412", "R601", "R511") else .45; q = (x - (w if not a else hb), y - (hb if not a else w), x + (w if not a else hb), y + (hb if not a else w))
        if free(q): obst.append(q); n[0] += 1; break
    else: t.SetLayer(pcbnew.F_Fab); n[1] += 1; print("  no room", r, end="")
print("\nrefs on silk", n[0], "F.Fab only", n[1]); pcbnew.SaveBoard(p, b)
