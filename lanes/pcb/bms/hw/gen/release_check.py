#!/usr/bin/env python3
"""Release check for a fab package (rigid boards). Fails (exit 1) on any finding.

  python3 release_check.py bms      # lanes/pcb/bms/hw, board bms.kicad_pcb, fab/
  python3 release_check.py led      # lanes/pcb/led/hw
  RC_HW=<hw dir>, RC_FAB=<dir> RC_PCB=<file> RC_NOTES=<file> override the paths, RC_NOEXC=1 drops the exceptions (planted-fault proofs run on copies).

Needs pcbnew, shapely, openpyxl and gerbonara 1.6.3 (pip install --user --break-system-packages gerbonara==1.6.3).
Born from the 2026-12-03 rigid DFM review (/home/claude/pcb-work/dfm-rigid/review.md, automatable items 1-4, 6).

Checks
 1. BOM, CPL and the NextPCB xlsx pair: designators one-to-one, no duplicates, BOM qty = designator count
    (x2 on the 3517 clip line), xlsx = csv.
 2. CPL position, rotation and side match the board (0.01 mm, 0.1 deg).
 3. DNP parts are absent from BOM and CPL; if the paste Gerber prints on a DNP pad, the fab-notes claims say so.
 4. Gerbers: mask webs >= 0.127 mm (NextPCB black), copper gaps >= 0.20 mm, except gaps next to a listed part
    (EXC below, each with its reason).
 5. Hole to other-net copper >= 0.25 mm on every copper layer (board geometry), except listed parts.
 6. fab-notes "## Release claims" block: placements, BOM lines, DNP list, vias in pads and rails agree with the files.
 0. (adversarial DFM 2026-12-03, A5/B1) Gerber reader self-test: a known arc (R 2, quarter turn) must come back at R 2.
 7. What the fab receives: <name>-gerbers.zip has exactly the files of fab/gerbers/, byte for byte, and checks 3-4 read the
    Gerbers out of the zip. The NextPCB xlsx pair equals the csv field by field: BOM qty, MPN and maker per designator line,
    CPL X, Y, rotation and side per designator. Listed intended differences only (XLSX_OK).
"""
from __future__ import annotations

import csv
import glob
import math
import os
import re
import sys

import pcbnew
from openpyxl import load_workbook
from shapely.geometry import Point, Polygon
from shapely.ops import nearest_points, unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
LANES = os.path.abspath(os.path.join(HERE, "..", "..", ".."))       # lanes/pcb

# Per board: paths, CPL/Gerber origin, accepted exceptions (part, minimum, reason).
BOARDS = {
    "bms": dict(hw=os.path.abspath(os.path.join(HERE, "..")), origin="board_ll",
                layout_prefixes=("U", "Q", "J", "F"),   # ops 2026-12-07: every IC, FET, connector, fuse clip
                exc_copper={},                      # U301 RAK0009A exception dropped in rev C1 (TPS62933 SOT-583, 0.22 mm pad gaps)
                exc_hole={"J601": (0.19, "GCT USB4105 peg NPTH 0.196 mm from GND pads, maker land pattern, accepted")},
                exc_mask={}),
    "led": dict(hw=os.path.join(LANES, "led", "hw"), origin="board_ll", layout_prefixes=("LED", "J", "F"),      # plotted from the board's lower-left since 2026-12-03
                exc_copper={}, exc_hole={}, exc_mask={}),
}
XLSX_OK = {("J601", "MPN"): ("USB4105-GF-A", "USB4105GFA", "NextPCB's matcher finds GCT's part under this spelling (PCB-19)")}
MASK_MIN, CU_MIN, HOLE_MIN, RAIL_EDGE = 0.127, 0.20, 0.25, 3.5
IU = 1e6
fails: list[str] = []


def fail(msg):
    fails.append(msg)
    print("  FAIL", msg)


def refs_of(cell):
    return [r.strip() for r in str(cell).split(",") if r.strip()]


def to_shapely(sps):
    polys = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        ext = [(o.CPoint(k).x / IU, o.CPoint(k).y / IU) for k in range(o.PointCount())]
        holes = [[(sps.Hole(i, h).CPoint(k).x / IU, sps.Hole(i, h).CPoint(k).y / IU)
                  for k in range(sps.Hole(i, h).PointCount())] for h in range(sps.HoleCount(i))]
        if len(ext) >= 3:
            p = Polygon(ext, holes)
            polys.append(p if p.is_valid else p.buffer(0))
    return unary_union(polys) if polys else None


def shape_of(item, layer):
    sps = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(sps, layer, 0, int(0.002 * IU), pcbnew.ERROR_INSIDE)
    return to_shapely(sps)


def cu_items(b, fps, layer, cache={}):
    """Net-tagged copper on one layer: (shape mm, net, owner id, owner name)."""
    if layer in cache:
        return cache[layer]
    items = []
    for f in fps.values():
        for p in f.Pads():
            if p.IsOnLayer(layer) and p.FlashLayer(layer):
                items.append((shape_of(p, layer), p.GetNetname(), id(p), f.GetReference()))
    for t in b.GetTracks():
        if t.IsOnLayer(layer) and (t.GetClass() != "PCB_VIA" or t.FlashLayer(layer)):
            items.append((shape_of(t, layer), t.GetNetname(), id(t), "track"))
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(layer):
            g = to_shapely(z.GetFilledPolysList(layer))
            for gg in (g.geoms if hasattr(g, "geoms") else [g]) if g is not None else []:
                items.append((gg, z.GetNetname(), -1, "zone"))
    cache[layer] = [it for it in items if it[0] is not None and not it[0].is_empty]
    return cache[layer]


def main(name):
    cfg = dict(BOARDS[name])
    if os.environ.get("RC_NOEXC"):          # planted-fault proof: drop the accepted exceptions
        cfg.update(exc_copper={}, exc_hole={}, exc_mask={})
    hw = os.environ.get("RC_HW", cfg["hw"])
    fab = os.environ.get("RC_FAB", os.path.join(hw, "fab"))
    pcb = os.environ.get("RC_PCB", os.path.join(hw, f"{name}.kicad_pcb"))
    notes = os.environ.get("RC_NOTES", os.path.join(hw, "fab-notes.md"))
    b = pcbnew.LoadBoard(pcb)
    e = b.GetBoardEdgesBoundingBox()
    if cfg["origin"] == "board_ll":
        ox, oy = e.GetLeft() / IU, e.GetBottom() / IU
    else:
        ox, oy = 0.0, 0.0
    tx = lambda x, y: (x - ox, oy - y)         # board mm -> CPL / Gerber mm (y up)
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    dnp = sorted(r for r, f in fps.items() if f.IsDNP())

    # ---- L. Makers' layout rules are a gated checklist (PCB-25, ops policy 2026-12-07): every IC / connector /
    #      fuse on the board needs a row in the per-IC datasheet layout table. 'U801/802' covers U802; 'LED*' covers all LEDs.
    lmd = os.environ.get("RC_LAYOUT_MD", os.path.join(LANES, "bms", "design", "layout-guidelines.md"))
    lpre = tuple(cfg.get("layout_prefixes", ("U",)))
    if not os.path.exists(lmd):
        fail(f"layout-guidelines table missing: {lmd}")
    else:
        txt = open(lmd).read()
        seen, wild = set(), set(re.findall(r"\b([A-Z]+)\*", txt))
        for m in re.finditer(r"\b([A-Z]+)(\d+)((?:/\d+)*)", txt):
            seen.add(m.group(1) + m.group(2))
            seen.update(m.group(1) + n for n in m.group(3).split("/")[1:])
        need = sorted(r for r in fps if re.fullmatch(r"[A-Z]+\d+", r) and r.rstrip("0123456789") in lpre)
        miss = [r for r in need if r not in seen and r.rstrip("0123456789") not in wild]
        print(f"   layout-guidelines: {len(need)} parts ({'/'.join(lpre)}), {len(miss)} without a datasheet-layout row")
        for r in miss:
            fail(f"{r} has no row in {os.path.basename(lmd)} (maker's layout rules not checked)")

    # ---- 0. Gerber reader self-test
    print("0. Gerber reader arc self-test")
    arc_selftest()
    # ---- 7. what the fab receives (run first: checks 3-4 read the Gerbers out of the zip)
    print("7. zip = gerbers/, xlsx = csv field by field")
    zdir = zip_check(fab, name)
    # ---- 1. BOM / CPL / xlsx
    print("1. BOM, CPL, xlsx designators")
    bom = list(csv.DictReader(open(os.path.join(fab, f"{name}-bom.csv"))))
    cpl = list(csv.DictReader(open(os.path.join(fab, f"{name}-cpl.csv"))))
    mpn_col = "Manufacturer Part Number" if "Manufacturer Part Number" in bom[0] else "MPN"
    bom_refs = []
    for r in bom:
        rs = refs_of(r["Designator"])
        bom_refs += rs
        want = 2 * len(rs) if r[mpn_col] == "3517" else len(rs)
        if int(r["Qty"]) != want:
            fail(f"BOM line {r['Designator'][:40]} qty {r['Qty']} != {want}")
    cpl_refs = [r["Designator"] for r in cpl]
    for lab, lst in (("BOM", bom_refs), ("CPL", cpl_refs)):
        d = sorted({x for x in lst if lst.count(x) > 1})
        if d:
            fail(f"{lab} duplicate designators {d[:8]}")
    if set(bom_refs) != set(cpl_refs):
        fail(f"BOM-only {sorted(set(bom_refs) - set(cpl_refs))[:8]}, CPL-only {sorted(set(cpl_refs) - set(bom_refs))[:8]}")
    for kind, csv_refs in (("bom", sorted(bom_refs)), ("cpl", sorted(cpl_refs))):
        p = os.path.join(fab, f"{name}-{kind}-nextpcb.xlsx")
        if not os.path.exists(p):
            fail(f"missing {os.path.basename(p)}")
            continue
        rows = list(load_workbook(p).active.values)[1:]
        x = sorted(sum((refs_of(r[0]) for r in rows if r and r[0]), []))
        if x != csv_refs:
            fail(f"{os.path.basename(p)} designators differ from the csv ({len(x)} vs {len(csv_refs)})")
        if kind == "bom":
            q = {",".join(refs_of(r[0])): int(r[1]) for r in rows if r and r[0]}
            for r in bom:
                if q.get(",".join(refs_of(r["Designator"]))) != int(r["Qty"]):
                    fail(f"xlsx qty differs for {r['Designator'][:40]}")
    xlsx_fields(fab, name, bom, cpl, mpn_col)
    print(f"   BOM {len(bom)} lines / {len(bom_refs)} refs, CPL {len(cpl)} rows")

    # ---- 2. CPL against the board
    print("2. CPL against the board")
    nbad = 0
    for r in cpl:
        f = fps.get(r["Designator"])
        if f is None:
            fail(f"CPL {r['Designator']} not on the board")
            continue
        x, y = tx(f.GetPosition().x / IU, f.GetPosition().y / IU)
        rot = (float(r["Rotation"]) - f.GetOrientationDegrees()) % 360
        side = "top" if f.GetLayer() == pcbnew.F_Cu else "bottom"
        if (abs(float(r["Mid X"]) - x) > 0.01 or abs(float(r["Mid Y"]) - y) > 0.01 or min(rot, 360 - rot) > 0.1
                or r["Layer"].lower() != side):
            nbad += 1
            if nbad <= 5:
                fail(f"CPL {r['Designator']} ({r['Mid X']},{r['Mid Y']},{r['Rotation']},{r['Layer']}) != board "
                     f"({x:.3f},{y:.3f},{f.GetOrientationDegrees() % 360:.1f},{side})")

    # ---- 3. DNP
    print(f"3. DNP {dnp}")
    for r in dnp:
        if r in bom_refs or r in cpl_refs:
            fail(f"DNP {r} is in the BOM/CPL")
    paste_dnp = []
    gdir = zdir or os.path.join(fab, "gerbers")      # the files inside the zip the fab receives
    eg = glob.glob(os.path.join(gdir, f"{name}-Edge_Cuts.g*"))     # CPL origin = Gerber origin: the outline Gerber sits where tx() puts the board edge
    if eg:
        ge = gerber_geom(eg[0])[0]
        want = (*tx(e.GetLeft() / IU, e.GetBottom() / IU), *tx(e.GetRight() / IU, e.GetTop() / IU))
        if ge is None or max(abs(a_ - b_) for a_, b_ in zip(ge.bounds, want)) > 0.2:
            fail(f"Edge_Cuts Gerber bounds {[round(v, 2) for v in ge.bounds] if ge is not None else None} != CPL frame {[round(v, 2) for v in want]} (origin mismatch)")
        else:
            print(f"   Edge_Cuts Gerber in the CPL frame: lower-left {ge.bounds[0]:.2f}, {ge.bounds[1]:.2f}")
    else:
        fail("no Edge_Cuts Gerber")
    pg = glob.glob(os.path.join(gdir, f"{name}-F_Paste.g*"))
    paste = gerber_geom(pg[0])[0] if pg else None
    for r in dnp:
        pads = [p for p in fps[r].Pads() if p.IsOnLayer(pcbnew.F_Paste)]
        if paste is not None and any(paste.intersects(Point(*tx(p.GetPosition().x / IU, p.GetPosition().y / IU)).buffer(0.1))
                                     for p in pads):
            paste_dnp.append(r)
    print(f"   paste printed on DNP {paste_dnp}")

    # ---- 4. Gerber mask webs and copper gaps
    print("4. Gerber mask webs and copper gaps")
    pads_g = []        # (ref, point in Gerber coords) for exception lookup
    for r, f in fps.items():
        for p in f.Pads():
            pads_g.append((r, Point(*tx(p.GetPosition().x / IU, p.GetPosition().y / IU)),
                           math.hypot(p.GetBoundingBox().GetWidth(), p.GetBoundingBox().GetHeight()) / IU))   # custom pads report a tiny size
    ptree = STRtree([q for _, q, _ in pads_g])

    def near_ref(x, y, refs):
        for j in ptree.query(Point(x, y).buffer(1.5)):
            r, q, s = pads_g[j]
            if r in refs and q.distance(Point(x, y)) <= s / 2 + 0.3:
                return r
        return None

    for f in sorted(glob.glob(os.path.join(gdir, f"{name}-*"))):
        base = os.path.basename(f)
        if base.endswith((".drl", ".gbrjob", ".pdf")):
            continue
        is_mask, is_cu = "Mask" in base, re.search(r"-(F|B|In\d+)_Cu\.", base) is not None
        if not (is_mask or is_cu):
            continue
        lim, exc = (MASK_MIN, cfg["exc_mask"]) if is_mask else (CU_MIN, cfg["exc_copper"])
        g, _ = gerber_geom(f)
        isl = list(g.geoms) if hasattr(g, "geoms") else ([g] if g is not None else [])
        bad, excused, same, worst = 0, 0, 0, 9.0
        if is_cu:
            lay = b.GetLayerID(re.search(r"-((?:F|B|In\d+)_Cu)\.", base).group(1).replace("_", "."))
            its = cu_items(b, fps, lay)
            itree = STRtree([it[0] for it in its])

            def nets_at(q):
                bq = Point(q.x + ox, oy - q.y)
                return {its[k][1] for k in itree.query(bq.buffer(0.01)) if its[k][0].distance(bq) < 0.01}
        tree = STRtree(isl)
        for i, a in enumerate(isl):
            for j in tree.query(a.buffer(lim)):
                if j <= i:
                    continue
                d = a.distance(isl[j])
                if d >= lim - 1e-4:
                    continue
                n1, n2 = nearest_points(a, isl[j])
                x, y = (n1.x + n2.x) / 2, (n1.y + n2.y) / 2
                if is_cu:
                    na, nb = nets_at(n1), nets_at(n2)
                    if len(na) == 1 and na == nb and "" not in na:     # same net (joined on another layer): not a clearance
                        same += 1
                        continue
                r = near_ref(x, y, exc)
                if r and d >= exc[r][0]:
                    excused += 1
                    continue
                bad += 1
                worst = min(worst, d)
                if bad <= 5:
                    fail(f"{base}: gap {d:.4f} < {lim} at ({x:.3f},{y:.3f})" + (f" near {r}" if r else ""))
        print(f"   {base}: {len(isl)} islands, {bad} below {lim}, {excused} excused, {same} same-net ({', '.join(f'{k}: {v[1]}' for k, v in exc.items()) or 'none listed'})")

    # ---- 5. hole to other-net copper (board geometry)
    print("5. Hole to other-net copper")
    cu = list(b.GetEnabledLayers().CuStack())
    holes = []
    for r, f in fps.items():
        for p in f.Pads():
            if p.HasHole():
                ds = p.GetDrillSize()
                holes.append((Point(p.GetPosition().x / IU, p.GetPosition().y / IU).buffer(min(ds.x, ds.y) / 2 / IU, 32),
                              p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH, p.GetNetname(), r, id(p)))
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            holes.append((Point(t.GetPosition().x / IU, t.GetPosition().y / IU).buffer(t.GetDrillValue() / 2 / IU, 32),
                          True, t.GetNetname(), "via", id(t)))
    for layer in cu:
        items = cu_items(b, fps, layer)
        tree = STRtree([it[0] for it in items])
        bad = 0
        for c, plated, net, owner, oid in holes:
            for j in tree.query(c.buffer(HOLE_MIN)):
                g, n2, o2, own2 = items[j]
                if o2 == oid or (plated and net and n2 == net):
                    continue
                d = c.distance(g)
                if d >= HOLE_MIN - 1e-4:
                    continue
                if owner in cfg["exc_hole"] and d >= cfg["exc_hole"][owner][0]:
                    continue
                bad += 1
                if bad <= 5:
                    fail(f"{b.GetLayerName(layer)}: hole {owner} ({'PTH' if plated else 'NPTH'} {net}) {d:.3f} mm to {own2} {n2}")
        print(f"   {b.GetLayerName(layer)}: {bad} below {HOLE_MIN}")

    # ---- 6. fab-notes claims
    print("6. fab-notes release claims")
    txt = open(notes).read()
    m = re.search(r"^## Release claims.*?$(.*?)(?=^## |\Z)", txt, re.M | re.S)
    if not m:
        fail("fab-notes has no '## Release claims' block")
        return
    blk = m.group(1)

    def claim(key):
        k = re.search(rf"^- {key}:\s*(.+)$", blk, re.M)
        if not k:
            fail(f"claim '{key}' missing")
        return k.group(1).strip() if k else ""
    if int(re.match(r"\d+", claim("Placements") or "0").group()) != len(cpl):
        fail(f"claimed placements != CPL rows {len(cpl)}")
    if int(re.match(r"\d+", claim("BOM lines") or "0").group()) != len(bom):
        fail(f"claimed BOM lines != {len(bom)}")
    c_dnp = claim("DNP")
    named = sorted(set(re.findall(r"\b[A-Z]+\d+\b", c_dnp)))
    if named != dnp:
        fail(f"claimed DNP {named} != board {dnp}")
    for r in paste_dnp:
        if not re.search(rf"{r}[^\n]*paste", c_dnp, re.I):
            fail(f"paste printed on DNP {r} but the DNP claim doesn't state the paste policy")
    vip = sorted({f.GetReference() for f in fps.values() for p in f.Pads()
                  if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                  for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and p.HitTest(t.GetPosition())})
    for f in fps.values():           # holes inside an SMD footprint's own pad (stock EPAD vias)
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and any(
                    q.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and q.GetNumber() == p.GetNumber() for q in f.Pads()):
                vip.append(f.GetReference())
    vip = sorted(set(vip))
    c_vip = claim("Vias in pads")
    if sorted(set(re.findall(r"\b[A-Z]+\d+\b", c_vip))) != vip:
        fail(f"claimed vias in pads '{c_vip}' != files {vip}")
    near = min((-max(p.GetBoundingBox().GetWidth(), p.GetBoundingBox().GetHeight()) / 2 / IU + Point(*tx(p.GetPosition().x / IU, p.GetPosition().y / IU)).distance(
        Polygon([tx(e.GetLeft() / IU, e.GetTop() / IU), tx(e.GetRight() / IU, e.GetTop() / IU),
                                        tx(e.GetRight() / IU, e.GetBottom() / IU), tx(e.GetLeft() / IU, e.GetBottom() / IU)]).exterior)
        for f in fps.values() for p in f.Pads() if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH), default=99)
    c_rail = claim("Rails")
    if near < RAIL_EDGE and not re.search(r"\d+\s*mm", c_rail):
        fail(f"pad {near:.2f} mm from the edge (< {RAIL_EDGE}) but no rail width claimed")
    print(f"   nearest pad to edge {near:.2f} mm; vias in pads {vip}")


def gerber_geom(path):
    """Dark area of one Gerber layer as shapely (mm), arcs by chords; from dfm-rigid/gerbmeasure.py."""
    from gerbonara import GerberFile
    from gerbonara import graphic_primitives as gp
    from gerbonara.utils import MM
    from shapely.geometry import LineString

    def geom(p):
        if isinstance(p, gp.Circle):
            return Point(p.x, p.y).buffer(p.r, 24)
        if isinstance(p, gp.Line):
            return LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(p.width / 2, 16)
        if isinstance(p, gp.Arc):
            cx, cy = p.cx, p.cy                       # gerbonara 1.6.3: absolute centre (was x1 + cx: radius of hundreds of mm, B1)
            r = math.hypot(p.x1 - cx, p.y1 - cy)
            a1, a2 = math.atan2(p.y1 - cy, p.x1 - cx), math.atan2(p.y2 - cy, p.x2 - cx)
            if p.clockwise and a2 > a1:
                a2 -= 2 * math.pi
            if not p.clockwise and a2 < a1:
                a2 += 2 * math.pi
            n = max(4, int(abs(a2 - a1) / 0.1))
            pts = [(cx + r * math.cos(a1 + (a2 - a1) * k / n), cy + r * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
            return LineString(pts).buffer(p.width / 2, 16)
        if isinstance(p, gp.Rectangle):
            from shapely.affinity import rotate
            from shapely.geometry import box
            return rotate(box(p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2), p.rotation, origin=(p.x, p.y), use_radians=True)
        if isinstance(p, gp.ArcPoly):
            pts = list(p.outline)
            if len(pts) >= 3:
                g = Polygon(pts)
                return g if g.is_valid else g.buffer(0)
        return None

    f = GerberFile.open(path)
    acc, pending = None, []
    for obj in f.objects:
        try:
            prims = list(obj.to_primitives(unit=MM))
        except Exception:
            continue
        for pr in prims:
            g = geom(pr)
            if g is None or g.is_empty:
                continue
            if getattr(pr, "polarity_dark", True):
                pending.append(g)
            else:
                if pending:
                    acc = unary_union(([acc] if acc is not None else []) + pending)
                    pending = []
                if acc is not None:
                    acc = acc.difference(g)
    if pending:
        acc = unary_union(([acc] if acc is not None else []) + pending)
    return acc, None


ARC_GBR = """%FSLAX46Y46*%
%MOMM*%
%ADD10C,0.200000*%
D10*
G75*
X12000000Y2000000D02*
G03*
X10000000Y4000000I-2000000J0D01*
M02*
"""


def arc_selftest():
    """Planted arc: quarter circle R 2 about (10, 2) from (12, 2) to (10, 4), 0.2 wide. Must read back at R 2."""
    import tempfile
    p = os.path.join(tempfile.mkdtemp(), "arc.gbr")
    open(p, "w").write(ARC_GBR)
    g, _ = gerber_geom(p)
    want_area = math.pi / 2 * 2 * 0.2 + math.pi * 0.1 ** 2
    x0, y0, x1, y1 = g.bounds if g is not None else (0, 0, 0, 0)
    if g is None or abs(g.area - want_area) > 0.02 or abs(x0 - 9.9) > 0.02 or abs(y1 - 4.1) > 0.02 or abs(x1 - 12.1) > 0.02:
        fail(f"Gerber reader arc self-test: area {getattr(g, 'area', 0):.3f} (want {want_area:.3f}), bounds {[round(v, 2) for v in (x0, y0, x1, y1)]} (want 9.9,1.9,12.1,4.1)")
    else:
        print(f"   arc R 2 read back: area {g.area:.3f}, bounds {[round(v, 2) for v in g.bounds]}")


def zip_check(fab, name):
    """Unzip <name>-gerbers.zip, assert its files == fab/gerbers/ byte for byte; return the unzip dir."""
    import tempfile
    import zipfile
    zp, gd = os.path.join(fab, f"{name}-gerbers.zip"), os.path.join(fab, "gerbers")
    if not os.path.exists(zp):
        fail(f"missing {os.path.basename(zp)}")
        return None
    zd = tempfile.mkdtemp(prefix="rc-zip-")
    with zipfile.ZipFile(zp) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        if any("/" in n for n in names):
            fail(f"zip has folders: {[n for n in names if '/' in n][:4]}")
        z.extractall(zd)
    disk = sorted(os.listdir(gd)) if os.path.isdir(gd) else []
    if sorted(os.path.basename(n) for n in names) != disk:
        fail(f"zip files != gerbers/: zip-only {sorted(set(map(os.path.basename, names)) - set(disk))}, gerbers-only {sorted(set(disk) - set(map(os.path.basename, names)))}")
    for n in names:
        q = os.path.join(gd, os.path.basename(n))
        if os.path.exists(q) and open(os.path.join(zd, n), "rb").read() != open(q, "rb").read():
            fail(f"zip member {n} differs from gerbers/{os.path.basename(n)} (stale zip)")
    pdf = [n for n in names if n.lower().endswith(".pdf")]
    if pdf:
        fail(f"zip carries PDFs {pdf} (NextPCB parser; Gerbers and drills only)")
    print(f"   zip {len(names)} files = gerbers/ ({len(disk)}), {os.path.getsize(zp) / 1e6:.2f} MB")
    return zd


def xlsx_fields(fab, name, bom, cpl, mpn_col):
    """NextPCB xlsx against the csv, field by field (A5b)."""
    pb, pc = os.path.join(fab, f"{name}-bom-nextpcb.xlsx"), os.path.join(fab, f"{name}-cpl-nextpcb.xlsx")
    if not (os.path.exists(pb) and os.path.exists(pc)):
        return
    hdr, *rows = list(load_workbook(pb).active.values)
    col = {h: i for i, h in enumerate(hdr)}
    xb = {",".join(refs_of(r[0])): r for r in rows if r and r[0]}
    nd = 0
    for r in bom:
        key = ",".join(refs_of(r["Designator"]))
        x = xb.get(key)
        if x is None:
            fail(f"xlsx BOM has no line {key[:40]}")
            continue
        for fld, cv, xv in (("Qty", int(r["Qty"]), x[col["Quantity"]]), ("MPN", r[mpn_col], x[col["Manufacturer Part Number"]]),
                            ("Maker", r["Manufacturer"], x[col["Manufacturer"]])):
            if str(cv).strip() == str(xv if xv is not None else "").strip() or (fld == "Qty" and int(xv or -1) == cv):
                continue
            ok = XLSX_OK.get((key, fld))
            if ok and (str(cv), str(xv)) == ok[:2]:
                nd += 1
                continue
            fail(f"xlsx BOM {key[:40]} {fld} '{xv}' != csv '{cv}'")
    hdr, *rows = list(load_workbook(pc).active.values)
    col = {h: i for i, h in enumerate(hdr)}
    xc = {r[0]: r for r in rows if r and r[0]}
    for r in cpl:
        x = xc.get(r["Designator"])
        if x is None:
            fail(f"xlsx CPL has no {r['Designator']}")
            continue
        for fld in ("Mid X", "Mid Y", "Rotation"):
            if abs(float(x[col[fld]]) - float(r[fld])) > 1e-4:
                fail(f"xlsx CPL {r['Designator']} {fld} {x[col[fld]]} != csv {r[fld]}")
        if str(x[col["Layer"]]).lower() != r["Layer"].lower():
            fail(f"xlsx CPL {r['Designator']} Layer {x[col['Layer']]} != csv {r['Layer']}")
    print(f"   xlsx = csv field by field ({len(bom)} BOM lines, {len(cpl)} CPL rows; {nd} listed difference(s): "
          + "; ".join(f"{k[0]} {k[1]} {v[0]} -> {v[1]}" for k, v in XLSX_OK.items()) + ")")


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "bms"
    print(f"release check: {name}")
    main(name)
    print(f"{name}: {'FAIL ' + str(len(fails)) if fails else 'PASS'}")
    sys.exit(1 if fails else 0)
