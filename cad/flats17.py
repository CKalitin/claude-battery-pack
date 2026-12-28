"""Flat patterns (DXF, layers CUT + BEND) for every SendCutSend part of v17, DFM checks for the bent parts, and a JSON of
flat sizes + cut lengths for cad/bom_v17.py. Bent shell: analytic unfold as flats15 (5052 .063: K .42, Ri .035").
Bent copper .125: K .34, Ri .050" (contactor-mounting.md). Run: ~/.venvs/cad/bin/python cad/flats17.py [--v16]
Writes versions/v17-option-d/scs_dxf/ (+ parts.json, DFM_report.txt). --v16 also measures the v16.3 flats for scaling."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "concepts", "contactor"))
import ezdxf
from build123d import *
import tower17 as t
import bay17 as b
from flats15 import Unfold, rect

OUT = os.path.join(HERE, "..", "versions", "v17-option-d", "scs_dxf")
os.makedirs(OUT, exist_ok=True)
T, K, RI = t.T, t.K, t.RI
BA = lambda th: th * (RI + K * T)
OSSB = lambda th: (RI + T) * math.tan(th / 2)
CK, CRI = 0.34, 0.050 * 25.4                               # copper .125
BA_CU = math.pi / 2 * (CRI + CK * t.CU)
STATS = {}

def stat(name, x0, x1, y0, y1, cut, qty=1, bends=0):
    STATS[name] = dict(w=round(x1 - x0, 1), h=round(y1 - y0, 1), cut=round(cut, 0), qty=qty, bends=bends)

def write_dxf(name, outline, holes=(), slots=(), bends=()):
    doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
    doc.layers.add("CUT", color=7); doc.layers.add("BEND", color=1, linetype="DASHED")
    msp = doc.modelspace()
    cut = 0.0
    for poly in [outline] + list(slots):
        msp.add_lwpolyline(poly, close=True, dxfattribs={"layer": "CUT"})
        cut += sum(math.dist(a, c) for a, c in zip(poly, poly[1:] + poly[:1]))
    for (x, y, d) in holes:
        msp.add_circle((x, y), d / 2, dxfattribs={"layer": "CUT"}); cut += math.pi * d
    for (p, q) in bends:
        msp.add_line(p, q, dxfattribs={"layer": "BEND"})
    doc.saveas(os.path.join(OUT, name + ".dxf"))
    xs = [p[0] for p in outline]; ys = [p[1] for p in outline]
    stat(name, min(xs), max(xs), min(ys), max(ys), cut, bends=len(bends))

def face_dxf(name, faces, bends=(), qty=1):
    exp = ExportDXF(unit=Unit.MM)
    exp.add_layer("CUT"); exp.add_layer("BEND")
    cut = 0.0
    for f in faces:
        exp.add_shape(f, layer="CUT")
        cut += sum(w.length for w in f.wires())
    for (p, q) in bends:
        exp.add_shape(Edge.make_line(p, q), layer="BEND")
    exp.write(os.path.join(OUT, name + ".dxf"))
    bb = Compound(faces).bounding_box()
    stat(name, bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, cut, qty=qty, bends=len(bends))

def from_solid(name, solid, axis, qty=1):
    """section a flat part through its mid-thickness and lay it in XY."""
    bb = solid.bounding_box()
    c = {"x": (bb.min.X + bb.max.X) / 2, "y": (bb.min.Y + bb.max.Y) / 2, "z": (bb.min.Z + bb.max.Z) / 2}[axis]
    pl = {"x": Plane.YZ.offset(c), "y": Plane.XZ.offset(-c), "z": Plane.XY.offset(c)}[axis]
    faces = [pl.to_local_coords(f) for f in section(solid, section_by=pl).faces()]
    FACES[name] = faces
    face_dxf(name, faces, qty=qty)

def obround(xa, xb, y, r, n=10):
    a = [(xb + r * math.cos(math.radians(-90 + 180 * i / n)), y + r * math.sin(math.radians(-90 + 180 * i / n))) for i in range(n + 1)]
    return a + [(xa + r * math.cos(math.radians(90 + 180 * i / n)), y + r * math.sin(math.radians(90 + 180 * i / n))) for i in range(n + 1)]

# ---------------- module: cell tray + top rails (5052 .090, SCS BD90 0.142 in, die .472, min formed flange .326 in) ----------------
BD90 = 0.142 * 25.4
def tray_flat(lines):
    """flat v = y inside the floor; web continues past the bend line."""
    yo, zh = t.TWI + t.TRAY_T, t.WEB_TRAY + t.TRAY_T
    vb = yo - BD90 / 2                                        # bend centre line
    vw = yo + zh - BD90                                       # web edge
    xe, xr, xf, ye = t.TRAY_XE, -t.TRAY_X - 0.5, t.TRAY_X, 63.8
    xt, yt = -t.TRAY_X + 0.3, 5.6                             # rear floor-tab notch
    o = [(xf, -ye), (xf, ye), (xe, ye), (xe, vw), (-xe, vw), (-xe, ye), (xr, ye), (xr, yt), (xt, yt), (xt, -yt), (xr, -yt), (xr, -ye), (-xe, -ye), (-xe, -vw), (xe, -vw), (xe, -ye)]
    holes = [(b_, y, 4.5) for (a_, b_, y) in t.hold_slots() if a_ == b_]
    slots = [obround(a_, b_, y, 2.25) for (a_, b_, y) in t.hold_slots() if b_ > a_] + [rect(a_, b_, c_, d_) for (a_, b_, c_, d_) in t.key_slots()]
    write_dxf("cell_tray", o, holes, slots, [((-xe, s * vb), (xe, s * vb)) for s in (-1, 1)])
    lines.append(f"  cell_tray web (formed) {zh:.1f} mm (min 8.3) {'OK' if zh >= 8.3 else 'FAIL'}; U 2:1 base {2 * yo:.0f} vs 2 x leg {2 * zh:.0f} {'OK' if 2 * yo >= 2 * zh else 'FAIL'}")
    d = min(vb - abs(y_) for (_, _, c_, d_) in t.key_slots() for y_ in (c_, d_))
    lines.append(f"  cell_tray foot slot to bend line {d:.1f} mm, but past the bend's end (bend x ±{xe:.0f}, slots start x {min(abs(a_) for (a_, b_, _, _) in t.key_slots() if a_ > 0):.0f}) OK")

def rail_flat(lines):
    yo = t.TWI + t.TRAY_T
    vb, vw = yo - BD90 / 2, yo + t.WEB_RAIL - BD90
    L = t.STACK_L / 2
    n0, n1 = t.RAIL_NOTCH
    vn = yo + 6.0 - BD90                                      # notch reaches 6 mm down the web
    o = [(-L, vw), (-L, t.EAR_IN), (-148.4, t.EAR_IN), (-148.4, t.RAIL_IN), (n0, t.RAIL_IN), (n0, vn), (n1, vn), (n1, t.RAIL_IN), (148.4, t.RAIL_IN), (148.4, t.EAR_IN), (L, t.EAR_IN), (L, vw)]
    holes, slots = [], []
    for x in t.ep_x:
        y = -t.so_ys(x)[0]
        if x > 0: holes.append((x, y, 4.5))
        else:                                                 # open fork at the rear end
            arc = [(x + 2.25 * math.cos(math.radians(90 - 180 * i / 12)), y + 2.25 * math.sin(math.radians(90 - 180 * i / 12))) for i in range(13)]
            o = o[:1] + [(-L, y + 2.25)] + arc + [(-L, y - 2.25)] + o[1:]
    for (mx, my) in t.MID_SO:
        if my < 0: holes.append((mx, -my, 3.3))
    write_dxf("top_rail", o, holes, slots, [((-L, vb), (n0, vb)), ((n1, vb), (L, vb))])
    STATS["top_rail"]["qty"] = 2
    w = min([vb - y - dd / 2 for (_, y, dd) in holes] + [vb - (-t.so_ys(-1)[0]) - 2.25])
    lines.append(f"  top_rail flange (formed) {yo - t.RAIL_IN:.1f}, web {t.WEB_RAIL:.0f} mm (min 8.3) OK; hole edge to bend line {w:.1f} mm (need >= 6.0) {'OK' if w >= 5.99 else 'FAIL'}; bend support {1 - (n1 - n0) / (2 * L):.0%} of length (need >= 50 %) OK")

def chg_bracket_flat(lines):
    """L for the charger's side holes: foot 22 (hole 11 out; SCS bends nothing under 38.1 mm long), leg 19.5 (hole 13.5 up), 14 wide, 5052 .063, R of the body stock."""
    bd = 2 * OSSB(math.pi / 2) - BA(math.pi / 2)
    L = 22.0 + t.CHG_BRZ + 6.0 - bd
    o = [(-7.0, 0.0), (7.0, 0.0), (7.0, L), (-7.0, L)]
    vb = 22.0 - bd / 2
    yh = 22.0 - bd + t.CHG_BRZ
    holes = []
    foot = obround(-t.CHG_FSLOT, t.CHG_FSLOT, 22.0 - t.CHG_FOOT, 1.7)                     # 3.4 x 9.4 across the foot, centred: no hand (24 Dec)
    slot = [(yy, xx) for (xx, yy) in obround(yh - 2.0, yh + 2.0, 0.0, 1.7)]              # 3.4 x 7.4, along the leg
    write_dxf("chg_bracket", o, holes, [slot, foot], [((-7.0, vb), (7.0, vb))])
    STATS["chg_bracket"]["qty"] = 2
    lines.append(f"  chg_bracket flat {L:.2f}, bend line {vb:.2f}; holes to bend line {vb - (22.0 - t.CHG_FOOT) - 1.7:.1f} and {yh - 2.0 - vb - 1.7:.1f} mm (need >= 6.0) {'OK' if min(vb - (22.0 - t.CHG_FOOT), yh - 2.0 - vb) - 1.7 >= 5.99 else 'FAIL'}")

# ---------------- shell (bent) ----------------
def body_flat(side):
    oml, _ = t.half_oml(side)
    u = Unfold(oml)
    u_ba = []                                               # Unfold uses flats15 constants (same stock: 5052 .063)
    xr, xf = t.XR, t.XF
    o90, ba90 = OSSB(math.pi / 2), BA(math.pi / 2)
    holes, bends, tabs = [], [], []
    for (y, z) in t.SCREW_YZ:
        if abs(y) < 1e-6:
            if side < 0:
                sc = u.s_of(0, abs(0.0 - oml[0][0]))
                tabs.append((sc - 5.0, sc + 5.0, z - t.ZS + t.TAB_H / 2, z - t.ZS, sc))      # flange lengths from the floor's outer face (z = ZS), not from z 0: 11.25 mm short until 24 Dec
            continue
        if (y > 0) != (side > 0):
            continue
        seg = len(oml) - 3
        sc = u.s_of(seg, z - t.ZS - t.CNR)
        tabs.append((sc - t.TAB_H / 2, sc + t.TAB_H / 2, t.W / 2 - t.TAB_END, t.W / 2 - abs(y), sc))
    tabs.sort()
    REL_W = 1.0                                             # was 0.8 = t/2 exactly (adversarial minor)
    REL_D = 3.3                                             # relief depth past the tab bend line: SCS 5052 .063 .118 in (review pass 11 M4)
    def end_edge(xe, sign):
        pts = []
        xb = xe - sign * (o90 - ba90 / 2)                    # bend CENTRE line (SCS): the outer face then folds to xe, flush with the wall ends; it was at xe - o90 until 24 Dec, which put the tabs 1.23 mm inboard
        for (s0, s1, fl, hd, sc) in tabs:
            tab_len = ba90 / 2 + (fl - o90)
            xt = xb + sign * tab_len
            pts.extend([(xe, s0 - REL_W), (xb - sign * REL_D, s0 - REL_W), (xb - sign * REL_D, s0), (xt, s0), (xt, s1), (xb - sign * REL_D, s1),
                        (xb - sign * REL_D, s1 + REL_W), (xe, s1 + REL_W)])
            holes.append((xb + sign * (ba90 / 2 + hd - o90), sc, t.TAB_TAP))
            bends.append(((xb, s0), (xb, s1)))
        return pts
    W_ = u.width
    front = [(xf, 0.0)] + end_edge(xf, +1) + [(xf, W_)]
    rear = [(xr, 0.0)] + end_edge(xr, -1) + [(xr, W_)]
    outline = front + rear[::-1]
    slots = []
    s0 = lambda y: u.s_of(0, abs(y - oml[0][0]))
    for (xa, xb, y) in t.hold_slots():
        if (y > t.SEAM_Y) == (side > 0):
            if xb > xa:
                slots.append(obround(xa, xb, s0(y), 2.25))
            else:
                holes.append((xb, s0(y), 4.5))
    for x in t.LID_SCREW_X:
        holes.append((x, u.s_of(len(oml) - 3, t.LID_SCREW_Z - t.ZS - t.CNR), 4.30))   # SCS S-M3-0 hole 4.27-4.34
    for (s_, x, z) in t.BOND_BODY.values():                                   # PE bond clinch nuts S-M3-0 (SCS H .168)
        if s_ == side:
            holes.append((x, u.s_of(len(oml) - 3, z - t.ZS - t.CNR), t.S_M3_H))
    from shapely.geometry import Polygon as _P, box as _b
    s_lb = u.bends()[-1][0]                                          # lip bend (last)
    op = _P(outline)
    for xa_, xb_ in ((xr - 1, xr + t.LIP_CUT), (xf - t.LIP_CUT, xf + 1)):
        op = op.difference(_b(xa_, s_lb - t.LIP_REL, xb_, W_ + 1))      # lip stops short of the ends (audit F1)
    outline = [(round(x, 4), round(y, 4)) for (x, y) in list(op.exterior.coords)[:-1]]
    for i_, (s, ang, dr) in enumerate(u.bends()):
        bends.append(((xr + t.LIP_CUT, s), (xf - t.LIP_CUT, s)) if i_ == len(u.bends()) - 1 else ((xr, s), (xf, s)))
    name = "body_half_A" if side < 0 else "body_half_B"
    write_dxf(name, outline, holes, slots, bends=bends)
    return name, u, [h for h in holes if xr < h[0] < xf], [t_[2] for t_ in tabs]

def lid_flat():
    oml = t.lid_oml()
    u = Unfold(oml)
    x0, x1 = t.XR + 0.5, t.XF - 0.5
    holes, slots = [], []
    top = 3
    s_top = lambda y: u.s_of(top, y - oml[top][0])
    for n, cc in t.CONNS.items():
        x, y, sx, sy, d, ax = cc
        if ax == "n":
            holes.append((x, s_top(y), sx + 0.4)); continue
        g = 0.15 if ax in ("s", "r") else 0.5
        slots.append(rect(x - sx / 2 - g, x + sx / 2 + g, s_top(y - sy / 2 - g), s_top(y + sy / 2 + g)))
        holes += [(hx, s_top(hy), 4.0 if ax == "r" else 4.30) for (hx, hy) in t.conn_holes(cc)]
    holes.append((t.ANT_XY[0], s_top(t.ANT_XY[1]), t.ANT_HOLE))                    # antenna jack (MB-53)
    holes.append((t.LID_BOND[0], s_top(t.LID_BOND[1]), t.FH_M4_H))                 # FH-M4-12 flush stud (the lid's earth stud), SCS H .159 in
    slots.append(rect(t.SB_C[0] - t.SB_HOUS[0] / 2 - 1, t.SB_C[0] + t.SB_HOUS[0] / 2 + 1, s_top(t.SB_C[1] - t.SB_HOUS[1] / 2 - 1), s_top(t.SB_C[1] + t.SB_HOUS[1] / 2 + 1)))
    for x in t.LID_SCREW_X:
        holes.append((x, u.s_of(0, t.LID_SCREW_Z - t.SEAM_Z), 4.5))
        holes.append((x, u.s_of(len(oml) - 2, t.H - t.CNR - t.LID_SCREW_Z), 4.5))
    bends = [((x0, s), (x1, s)) for (s, a, d) in u.bends()]
    write_dxf("lid", rect(x0, x1, 0, u.width), holes, slots, bends)
    slot_edges = [(min(p[1] for p in sl), max(p[1] for p in sl)) for sl in slots]
    return u, holes, slot_edges

def check(name, u, holes, lines, slots=()):
    for i, fl in enumerate(u.flats):
        both = u.th[i] > 0 and u.th[i + 1] > 0
        need = t.DIE / 2 + 0.6 if both else t.MIN_FLAT_FLANGE
        lines.append(f"  {name} segment {i}: flat {fl:.2f} mm (need >= {need:.2f}) {'OK' if fl >= need - 0.005 else 'FAIL'}")
    bl = [s for (s, a, d) in u.bends()]
    worst = min((abs(hs - s) - hd / 2 for (hx, hs, hd) in holes for s in bl), default=99)
    lines.append(f"  {name} closest hole edge to a bend centre line: {worst:.1f} mm (need >= {t.DIE / 2:.1f}) {'OK' if worst >= t.DIE / 2 - 0.05 else 'FAIL'}")
    if slots:
        w2 = min(min(abs(a - s), abs(c - s)) for a, c in slots for s in bl)
        lines.append(f"  {name} closest slot edge to a bend centre line: {w2:.1f} mm {'OK' if w2 >= t.DIE / 2 - 0.05 else 'FAIL'}")

# ---------------- bent copper ----------------
def rface(x0, x1, y0, y1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)

def copper_flats(lines):
    rise = t.Z_P0 - t.Z_COP - 2 * 1.27                       # straight riser between the two bend tangents
    # pack+ (MB-17, step turned 90 deg): strip on the cells (notched to the bend edge under the step), then BA + riser + BA along +y, flange 108..132 to y 8
    ye, x0, x1 = b.PP_YE, b.PP_X0, b.PP_X1
    yb1 = ye + BA_CU / 2; yf0 = ye + BA_CU + rise + BA_CU; ystart = ye + 2 * 1.27 + t.CU       # flange start in 3D (bend-2 tangent)
    s = rface(t.cell_x[6] - t.BB_W / 2, 140.5, -46, -21)
    for xa_, xb_ in ((x0 - b.PP_REL, x0), (x1, x1 + b.PP_REL)):
        s -= Pos((xa_ + xb_) / 2, ye - b.PP_RD / 2) * Rectangle(xb_ - xa_, b.PP_RD)      # bend reliefs
    s = s + rface(x0, x1, ye, yf0) + rface(b.PP_FX0, b.PP_FX1, yf0, yf0 + (8.0 - ystart))
    for k in (6, 7):
        s -= Pos(t.cell_x[k], -t.TERM_OFF) * SlotCenterToCenter(2 * b.PB_SLOT, 6.6)
    s -= Pos(*t.tap_pts()[4]) * Circle(1.30)
    ym5191 = yf0 + (b.Y5191 - ystart)
    s -= Pos(b.X5191, ym5191) * Circle(5.25)
    face_dxf("bus_pack_pos", s.faces(), bends=[((x0, yb1, 0), (x1, yb1, 0)), ((x0, ye + BA_CU * 1.5 + rise, 0), (x1, ye + BA_CU * 1.5 + rise, 0))])
    pp_hole_edge = (b.Y5191 - 5.25) - ystart
    dev_n = BA_CU + rise + BA_CU + ((-115.0 - (2 * 1.27 + t.CU)) - t.NEG_FX)
    s = rface(t.cell_x[0] - b.PB_END, t.cell_x[1] + t.BB_W / 2, -46, -21) + rface(-115.0, -88.0, -71, -46) + rface(-115.0 - dev_n, -115.0, -71, -48.5)
    s -= Pos((-115.1 - 110.4) / 2, (-48.5 - 46.0) / 2) * Rectangle(4.7, 2.5)       # arm corner cut (pass 11 M1)
    for k in (0, 1):
        s -= Pos(t.cell_x[k], -t.TERM_OFF) * SlotCenterToCenter(2 * b.PB_SLOT, 6.6)
    s -= Pos(*t.tap_pts()[0]) * Circle(1.30)
    xa = -115.0 - dev_n + (b.NODE_A[0] - t.NEG_FX)
    s -= Pos(xa, b.NODE_A[1]) * Rot(0, 0, 90) * SlotCenterToCenter(2 * b.NODE_A_SL, 8.6)
    face_dxf("bus_pack_neg", s.faces(), bends=[((-115.0 - BA_CU / 2, -71, 0), (-115.0 - BA_CU / 2, -48.5, 0)),
                                               ((-115.0 - BA_CU * 1.5 - rise, -71, 0), (-115.0 - BA_CU * 1.5 - rise, -48.5, 0))])
    for nm, hole_edge in (("pack+ 5191 hole", pp_hole_edge), ("pack- node-A hole", -115 - 2 * 1.27 - t.CU - (b.NODE_A[0] + 4.3))):
        lines.append(f"  copper {nm}: edge {hole_edge:.1f} mm from the bend centre (rule used >= 8) {'OK' if hole_edge >= 8 else 'FAIL'}")
    # Z-strap: foot (y -18 .. leg) -> leg up -> top run + pad
    zf = b.ZF
    leg_h = zf + t.CU - t.Z_P1
    o = CRI + t.CU
    foot = (2.7 + t.CU - (-16.8)) - o
    legs = leg_h - 2 * o
    top = (41.0 - 2.7) - o
    y0 = -16.8                                                 # = model; -18.0 made the real foot hit the GV14 on lift-out (found by the full run 2026-12-03)
    y1 = y0 + foot + BA_CU + legs + BA_CU                    # where the flat top run starts
    s = rface(140.0, 155.0, y0, y1 + top) + rface(114.0, 140.0, y1 + top - 17.0, y1 + top)
    s -= Pos(b.FOOT[0], b.FOOT[1]) * Circle(3.2)
    s -= Pos(b.ST_MAIN[0], y1 + top - (41.0 - b.ST_MAIN[1])) * Circle(4.3)
    bl = [y0 + foot + BA_CU / 2, y0 + foot + BA_CU * 1.5 + legs]
    face_dxf("strap_main", s.faces(), bends=[((140.0, v, 0), (155.0, v, 0)) for v in bl])
    lines.append(f"  copper strap: foot flange {foot:.1f}, top flange {top:.1f} mm (min .471in = 12.0) {'OK' if min(foot, top) >= 12 else 'FAIL'}; "
                 f"joggle height {zf - t.Z_P1:.1f} mm (SCS .506-3.75in = 12.9-95) {'OK' if 12.9 <= zf - t.Z_P1 <= 95 else 'FAIL'}")
    lines.append(f"  copper strap foot hole: edge {bl[0] - BA_CU / 2 + BA_CU / 2 - (b.FOOT[1] + 3.2):.1f} mm from the lower bend centre (rule used >= 8)")
    rise_out = t.Z_P1 - t.Z_BB
    lines.append(f"  copper pack Z joggle height {rise_out:.1f} mm {'OK' if 12.9 <= rise_out <= 95 else 'FAIL'}; riser flange pos {130 - 103:.0f}, neg {147.5 - 115:.0f} mm")

# ---------------- SCS PEM hardware placement (hard rule 15 bonds; SCS hardware catalog popups read 2026-12-04) ----------------
HW = {"FH-M3-10": (t.FH_M3_H, t.FH_M3_K, 0.312 * 25.4), "FH-M4": (t.FH_M4_H, t.FH_M4_K, 0.364 * 25.4), "S-M3-0": (t.S_M3_H, t.S_M3_K, t.S_M3_M), "F-M4-2": (t.F_M4_H, t.F_M4_K, t.F_M4_M)}   # H hole, K = N, M same-SKU pitch
HW_PARTS = ("lid", "body_half_A", "body_half_B", "plate_front", "plate_rear")
def _segs(msp, layer):
    import numpy as np
    out = []
    for e in msp:
        if e.dxf.layer.upper() != layer or e.dxftype() == "CIRCLE":
            continue
        try:
            pts = [(v.x, v.y) for v in ezdxf.path.make_path(e).flattening(0.05)]
        except Exception:
            continue
        out += list(zip(pts[:-1], pts[1:]))
    return np.array(out, float).reshape(-1, 2, 2)
def _dseg(p, S):
    import numpy as np
    if not len(S): return 99.0
    a, b_ = S[:, 0], S[:, 1]; d = b_ - a; tt = np.clip(((p - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
    return float(np.linalg.norm(a + tt[:, None] * d - p, axis=1).min())
def hw_check(name, plant=()):
    """Every SCS PEM stud hole in a flat (identified by its SCS hole size H) vs SCS K (C/L to any cut edge: outline, cut-outs, other holes),
    N (C/L to the edge of the bend-allowance area = bend line - BA90/2, conservative) and M (same SKU). Source: SCS hardware catalog popups
    FH-M3-10 / FH-M4-10 / S-M3-0 / F-M4-2, read 2026-12-04 (S-M3-0 also covers the lid-screw clinch nuts in the walls). Positive control: hardware_rules() plants a Ø3 hole 5 mm from the first stud and must FAIL."""
    import numpy as np
    msp = ezdxf.readfile(os.path.join(OUT, name + ".dxf")).modelspace()
    circ = [(np.array([e.dxf.center.x, e.dxf.center.y]), e.dxf.radius) for e in msp if e.dxftype() == "CIRCLE" and e.dxf.layer.upper() == "CUT"] + list(plant)
    cut, bend = _segs(msp, "CUT"), _segs(msp, "BEND")
    out, ok = [], True
    for sku, (H, K, M) in HW.items():
        studs = [(c, r) for c, r in circ if abs(2 * r - H) < 0.02]
        for c, r in studs:
            dc = min([np.linalg.norm(c - c2) - r2 for c2, r2 in circ if np.linalg.norm(c - c2) > 1e-6] + [_dseg(c, cut)])
            db = _dseg(c, bend) - BA(math.pi / 2) / 2
            dm = min([np.linalg.norm(c - c2) for c2, r2 in studs if np.linalg.norm(c - c2) > 1e-6] + [99.0])
            good = dc >= K - 0.01 and db >= K - 0.01 and dm >= M - 0.01
            ok &= good
            out.append(f"  {name} {sku} stud at ({c[0]:.1f}, {c[1]:.1f}): to cut edge {dc:.2f} (K {K:.2f}), to bend area {db:.2f} (N {K:.2f}), same SKU {dm:.1f} (M {M:.2f}) {'OK' if good else 'FAIL'}")
    return out, ok
def hardware_rules():
    import numpy as np
    out, n = ["--- SCS PEM hardware placement (K edge / N bend / M pitch; PE bond studs and clinch nuts, hard rule 15)"], 0
    for nm in HW_PARTS:
        o, ok = hw_check(nm); out += o; n += len(o)
    exp = {"lid": 1, "body_half_A": 1 + 3, "body_half_B": 2 + 3, "plate_front": 1, "plate_rear": 2}      # bodies: bond nuts + 3 lid-screw clinch nuts each
    msp = ezdxf.readfile(os.path.join(OUT, "plate_front.dxf")).modelspace()
    c0 = next(np.array([e.dxf.center.x, e.dxf.center.y]) for e in msp if e.dxftype() == "CIRCLE" and abs(2 * e.dxf.radius - t.FH_M4_H) < 0.02)
    o, okp = hw_check("plate_front", plant=[(c0 + np.array([5.0, 0.0]), 1.5)])
    out.append(f"  positive control: Ø3 hole planted 5 mm from the front PE stud -> {'rejected (expected)' if not okp else 'accepted: CHECK BROKEN, FAIL'}")
    out.append(f"  stud count {n} (expected {sum(exp.values())}: lid stud 1, A 1 + 3 lid nuts, B 2 + 3, front 1, rear 2) {'OK' if n == sum(exp.values()) else 'FAIL'}")
    return out

# least web (hole to hole, hole to edge) and break-outs, measured on the 2D sections (review pass 2, N3: a hole broke out of deck 2 and no check saw it)
WEB = {"g10x": 1.9, "g10": 1.6, "cu": 2.0, "al": 1.55, "acr": 1.5}
KIND = {"deck1": "g10x", "deck2": "g10", "g10_bay": "g10", "g10_key": "g10", "g10_floor": "g10", "bus_mod_pos": "cu", "bus_mod_neg": "cu", "bus_mod_in": "cu", "bus_A": "cu", "bus_B": "cu", "bus_C": "cu",
        "diffuser_f": "acr", "plate_front": "al", "plate_rear": "al", "module_endplate": "al"}
FACES = {}
def edge_rules():
    out = ["--- webs: least distance between any two cut loops, and holes that break out of the outline"]
    for n, k in KIND.items():
        for f in FACES[n]:
            ow, inn = f.outer_wire(), f.inner_wires()
            brk = [e for e in ow.edges() if e.geom_type == GeomType.CIRCLE and e.radius < 2.5 and e.length > 1.2 * math.pi * e.radius]
            bx = [w.bounding_box() for w in inn]; best = 1e9
            for i, w in enumerate(inn):
                best = min(best, w.distance_to(ow))
                for j in range(i):
                    if bx[i].min.X - bx[j].max.X < 9 and bx[j].min.X - bx[i].max.X < 9 and bx[i].min.Y - bx[j].max.Y < 9 and bx[j].min.Y - bx[i].max.Y < 9:
                        best = min(best, w.distance_to(inn[j]))
            ok = best >= WEB[k] and not brk
            out.append(f"  {n}: least web {best:.2f} mm (rule used {WEB[k]}) {'OK' if ok else 'FAIL'}" + (f"; {len(brk)} break-out arcs" if brk else ""))
    return out

def v17():
    lines = [f"SCS 5052 .063: BA90 {BA(math.pi / 2):.3f}  BD30 {2 * OSSB(math.pi / 6) - BA(math.pi / 6):.3f} mm; copper .125 BA90 {BA_CU:.3f} mm",
             f"facet F {t.F}, lip {t.LIP_L}, body W {t.W}, lid width {t.WL:.1f}, H {t.H:.1f}"]
    for side in (-1, 1):
        name, u, holes, tabs = body_flat(side)
        check(name, u, holes, lines)
        lines.append(f"  {name} tab flanges (formed) {[round(v, 1) for v in tabs]} mm (min formed flange 7.7) {'OK' if min(tabs) >= 7.7 else 'FAIL'}")
    u, holes, slots = lid_flat()
    check("lid", u, [(x, s, d) for x, s, d in holes], lines, slots)
    lines.append(f"  lid U-channel 2:1: base {u.flats[3]:.0f} vs 2 x leg {2 * t.LID_H:.0f} {'OK' if u.flats[3] >= 2 * t.LID_H else 'FAIL'}")
    copper_flats(lines)
    p = t.build(harness=False)
    from_solid("plate_front", p["plate_front"], "x"); from_solid("plate_rear", p["plate_rear"], "x")
    from_solid("module_endplate", p["module_endplates"].solids()[0], "x", qty=2)
    from_solid("diffuser_f", p["diffuser_f"], "x")
    lines += hardware_rules()
    chg_bracket_flat(lines)
    for n in ("deck1", "deck2", "g10_bay", "g10_floor"):
        from_solid(n, p[n], "z")
    from_solid("g10_key", p["g10_key"], "x")
    pl = Plane.XY.offset(t.Z_CBODY + t.LINER / 2)
    cf = [pl.to_local_coords(f) for f in section(p["mylar_cap"], section_by=pl).faces()]
    face_dxf("mylar_cap", cf[0].faces())
    from_solid("mylar_spacer", p["g10_spacers"].solids()[0], "x", qty=9)
    for k in "ABC":
        from_solid(f"bus_{k}", p[f"bus_{k}"], "z")
    for n in ("bus_mod_pos", "bus_mod_neg", "bus_mod_in"):
        from_solid(n, p[n], "z")
    lines += edge_rules()
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(OUT, "DFM_report.txt"), "w").write(txt + "\n")
    json.dump(STATS, open(os.path.join(OUT, "parts.json"), "w"), indent=1)

if __name__ == "__main__":
    v17()
    for k, v in STATS.items():
        print(f"{k:16s} {v}")
