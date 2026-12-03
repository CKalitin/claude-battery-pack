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
                exc_copper={"U301": (0.115, "TI RAK0009A land pattern (0.12-0.125 mm pad and pour gaps), accepted")},
                exc_hole={"J601": (0.19, "GCT USB4105 peg NPTH 0.196 mm from GND pads, maker land pattern, accepted")},
                exc_mask={}),
    "led": dict(hw=os.path.join(LANES, "led", "hw"), origin="page",
                exc_copper={}, exc_hole={}, exc_mask={}),
}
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
    gdir = os.path.join(fab, "gerbers")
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
            cx, cy = p.x1 + p.cx, p.y1 + p.cy
            r = math.hypot(p.cx, p.cy)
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


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "bms"
    print(f"release check: {name}")
    main(name)
    print(f"{name}: {'FAIL ' + str(len(fails)) if fails else 'PASS'}")
    sys.exit(1 if fails else 0)
