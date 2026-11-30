#!/usr/bin/env python3
"""pcb_floor.py [OUT]: board from the netlist + floor.py (B26); overlap report, 180-degree flips, ratsnest. No routing."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, pcb_build as B, placement as PL, floor as FL
MM, mm = pcbnew.FromMM, pcbnew.ToMM
out = os.path.abspath(sys.argv[1])
PL.BOARD.update(w=FL.W, h=FL.H, corner_r=3.0)
PL.HOLES = {r: (x, FL.H - y) for r, (x, y) in FL.HOLES.items()}
comps, pinnet = B.export_netlist()
if os.path.exists(out): os.remove(out)
b = pcbnew.NewBoard(out); B.setup_board(b, PL); B.outline(b, PL)
for n in sorted(set(pinnet.values())): b.Add(pcbnew.NETINFO_ITEM(b, n))
fps = {}
for ref, c in sorted(comps.items()):
    if not c["footprint"]: continue
    f = B.load_fp(c["footprint"]); f.SetReference(ref); f.SetValue(c["value"])
    for k, v in c["fields"].items():
        if k not in ("Footprint", "Reference", "Value"): f.SetField(k, v)
    if c.get("dnp"): f.SetDNP(True)
    if c.get("exclude_bom"): f.SetExcludedFromBOM(True)
    f.SetPath(pcbnew.KIID_PATH(c["sheet_tstamps"].rstrip("/") + "/" + c["tstamp"]))
    for p in f.Pads():
        n = pinnet.get((ref, p.GetNumber())) if p.GetNumber() else None
        if n: p.SetNet(b.FindNet(n))
    f.Value().SetLayer(pcbnew.F_Fab); B.hide_fields(f)
    t = f.Reference(); t.SetTextSize(pcbnew.VECTOR2I(MM(.8), MM(.8))); t.SetTextThickness(MM(.12))
    b.Add(f); fps[ref] = f
for k in (1, 2, 3):
    f = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Fiducial.pretty", "Fiducial_1mm_Mask2mm"); f.SetReference(f"FID{k}")
    f.SetAttributes(f.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    f.Reference().SetLayer(pcbnew.F_Fab); f.Value().SetVisible(False); b.Add(f); fps[f"FID{k}"] = f
def put(f, x, y, r): f.SetOrientationDegrees(r); f.SetPosition(pcbnew.VECTOR2I(MM(100 + x), MM(100 + y)))
def box(f):
    f.BuildCourtyardCaches(); p = f.GetCourtyard(pcbnew.F_CrtYd); q = p.BBox() if p.OutlineCount() else f.GetBoundingBox(False)
    return [mm(q.GetLeft()) - 100, mm(q.GetTop()) - 100, mm(q.GetRight()) - 100, mm(q.GetBottom()) - 100]
for r, (x, y) in FL.HOLES.items(): put(fps[r], x, y, 0)
for r, (side, al, rot) in FL.EDGE.items():
    f = fps[r]; put(f, 50, 30, rot); q = box(f); cx, cy = (q[0] + q[2]) / 2 - 50, (q[1] + q[3]) / 2 - 30
    x = al - cx if side in ("top", "bottom") else (50 - q[0] if side == "left" else FL.W + 50 - q[2])
    y = al - cy if side in ("left", "right") else (30 - q[1] if side == "top" else FL.H + 30 - q[3])
    put(f, x, y, rot)
left = []
for r, f in fps.items():
    if r in FL.P: put(f, *FL.P[r])
    elif r not in FL.EDGE and r not in FL.HOLES: left.append(r)
xx, yy = 2, 72
for r in sorted(left):
    f = fps[r]; put(f, 0, 0, 0); q = box(f); w = q[2] - q[0]
    if xx + w > 158: xx, yy = 2, yy + 6
    put(f, xx - q[0], yy, 0); xx += w + .5
print("unplaced", len(left), sorted(left))
pads = {}
for r, f in fps.items():
    for p in f.Pads():
        if p.GetNetCode() and p.GetNetname() not in ("GND", "+BATT"): pads.setdefault(p.GetNetCode(), []).append(p)
def mst(net):
    pts = [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in pads[net]]
    if len(pts) < 2: return 0
    inn, d, tot = {0}, [math.dist(pts[0], q) for q in pts], 0
    while len(inn) < len(pts):
        k = min((i for i in range(len(pts)) if i not in inn), key=lambda i: d[i]); tot += d[k]; inn.add(k)
        d = [min(d[i], math.dist(pts[k], pts[i])) for i in range(len(pts))]
    return tot
def cost(f): return sum(mst(n) for n in {p.GetNetCode() for p in f.Pads()} if n in pads)
flip = [r for r, f in fps.items() if r in FL.P and f.GetPadCount() == 2 and r[0] in "RC" and r != "R911" and r not in FL.NOFLIP]
for c, ic, pin, _w in FL.CAPS:                       # rail pad toward its pin
    f = fps[c]; q = [x for x in fps[ic].Pads() if x.GetNumber() == pin][0]
    dist = lambda: min((x.GetPosition() - q.GetPosition()).EuclideanNorm() for x in f.Pads() if x.GetNetCode() == q.GetNetCode())
    d0 = dist(); f.SetOrientationDegrees(f.GetOrientationDegrees() + 180)
    if dist() > d0: f.SetOrientationDegrees(f.GetOrientationDegrees() + 180)
flip = [r for r in flip if r not in {c[0] for c in FL.CAPS}]
for _ in range(3):
    for r in flip:
        f = fps[r]; c = cost(f); a = f.GetOrientationDegrees(); f.SetOrientationDegrees(a + 180)
        if cost(f) >= c - .01: f.SetOrientationDegrees(a)
L = sorted(((round(mst(n), 1), b.FindNet(n).GetNetname()) for n in pads), reverse=True)
print("ratsnest mm", round(sum(x for x, _ in L)), L[:14])
R = {r: box(f) for r, f in fps.items() if r not in left}
bad = []
for i, (a, p) in enumerate(R.items()):
    for c, q in list(R.items())[i + 1:]:
        if c.startswith("FID") and a.startswith("FID"): continue
        ox, oy = min(p[2], q[2]) - max(p[0], q[0]), min(p[3], q[3]) - max(p[1], q[1])
        if ox > -.02 and oy > -.02: bad.append((a, c, round(ox, 2), round(oy, 2)))
print("overlaps", len(bad), bad)
edge = [(r, [round(v, 1) for v in q]) for r, q in R.items() if r not in FL.EDGE and r not in FL.HOLES and not r.startswith("FID") and (q[0] < 3.5 or q[1] < 3.5 or q[2] > FL.W - 3.5 or q[3] > FL.H - 3.5)]
print("edge band < 3.5:", edge)
B.keepouts(b, PL); pcbnew.SaveBoard(out, b)
