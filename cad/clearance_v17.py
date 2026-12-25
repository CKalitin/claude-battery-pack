"""v17 clearance checks on the tower17 model:
  1. bare + copper to bare - copper >= 10 mm;
  2. bare pack copper (+ and -) to chassis metal >= 7 mm;
  3. pack copper to series bars (info);
  4. everything above the cells inside the module footprint x ±156, y ±79 (front zone, shell hardware and lid-top parts listed);
  5. nothing inside the box above the lid inside face except lid-mounted parts and the SB175;
  6. no wire or connector over an MRBF fuse lift-out prism (fuse footprint, fuse top -> lid);
  7. mains (A1-A3) to low-voltage wiring and bare pack copper >= 6 mm.
Run: ~/.venvs/cad/bin/python cad/clearance_v17.py   (writes versions/v17-option-d/clearance.txt)"""
import itertools, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tower17 as t
import bay17 as bay
from build123d import Pos, Rot
from tower17 import box

POS = ("bus_pack_pos", "bus_mod_in", "bus_mod_pos", "strap_main", "bs5191_strap", "bs5191_stud", "bs5191_fuse_0_bot", "bs5191_fuse_0_top",
       "bs2151_strap", "bs2151_stud", "bs2151_fuse_0_bot", "bs2151_fuse_0_top", "bs2151_fuse_1_bot", "bs2151_fuse_1_top", "bolt_5191", "nut_5191",
       "bolt_2151", "nut_2151", "nut_strap_top", "bolt_foot", "nut_foot", "hw_foot_disc", "hw_ct_stud", "hw_ct_disc", "nut_ct", "sb175_contact_pos", "hw_sb_stud_pos",
       "hw_sb_nut_pos", "relay_tab_30", "relay_tab_87", "lug_pos", "ring_pos")
NEG = ("bus_pack_neg", "shunt_bar", "shunt_pcb", "bus_mod_neg", "sb175_contact_neg", "hw_sb_stud_neg", "hw_sb_nut_neg", "bolt_nodeA", "nut_nodeA",
       "bolt_nodeB", "nut_nodeB", "washer_nodeC", "screw_nodeC", "lug_neg", "ring_neg")
COIL = ("relay_tab_85", "relay_tab_86")                       # battery-referenced coil terminals: chassis rule applies
MID = ("bus_A", "bus_B", "bus_C")
CHASSIS = ("body_half", "lid", "plate_front", "plate_rear", "screws_front", "screws_rear", "screws_pe", "pe_", "screws_imd", "imd_", "ring_chassis", "screws_lid", "pem_", "module_endplates",
           "rods", "rodnuts", "tnuts", "so_deck1", "so_rail_studs", "g10_floor", "rail_neg", "rail_pos", "screws_hold", "screws_deck1", "charger_npb360", "screws_chg",
           "inverter_nts400p", "screws_inv", "screws_fan", "panel_standoffs", "screws_panelmount", "screws_panel",
           "panel_pushbutton")
# footprint exemptions (outside x ±156, y ±79 above the cells), each with its reason
SHELL = ("side_pads", "body_half", "lid", "plate_", "screws_front", "screws_rear", "screws_pe", "pe_", "screws_imd", "imd_", "screws_lid", "pem_", "feet", "screws_hold")
FRONT_ZONE = ("ledboard", "diffuser", "panel_standoffs", "panel_spacers", "screws_panelmount", "plug_led")
FRONT_WIRES = ("w_h4_led", "w_a3_pe", "w_a1_pe", "tie_w_a3", "tie_w_a2")                     # end on front-zone parts / the front-plate PE screw
WALL_GAP = {"w_a1_ac_in": 5.0, "w_a1_ac_rib": 5.0, "w_p2": 5.0}   # cables that lean into the free gap between the footprint (y 79) and the side wall: A1 has to pass the (115, 74) deck post on the wall side, P2 rounds node B; most mm past y 79 allowed. The box is no bigger for it
SIDE_WALL = ()   # was the MB-45 B wall-mounted relay hardware; the relay lies on deck 2 since 19 Dec (MB-48)      # MB-45 B: relay ear on a nylon spacer on the +y wall: only the spacer, screw and nut sit past y 79 (wall hardware, like the PE nuts)
REAR_WALL = ("flex_strip", "flex_ccs", "fan_8015", "screws_fan", "ring_chassis", "w_ring_chassis", "w_h2b")                                              # rear-wall hardware behind x -156
LID_TOP = ("ant_", "panel_", "screws_panel", "sb175_housing", "pem_lid_panel")                # through / above the lid
MODULE = ("cell_", "g10_spacers", "module_endplates", "rods", "rodnuts", "tnuts", "g10_floor", "mylar_", "rail_neg", "rail_pos", "so_deck1", "so_rail_studs")
MAINS = ("w_a1_ac", "w_a2", "plug_c13", "plug_cn500", "panel_inlet", "panel_outlet", "term_chg_c14", "term_chg_switch")      # charger inlet and rocker added 24 Dec 2026 (term_chg_tb is its 12 V output, not mains). Live conductors only: the PE leads (w_a3_*, w_a1_pe) are at chassis potential, not mains-live (2026-12-03)      # lid review B1: the connector bodies carry live FASTONs
LV = ("w_h", "w_ring", "w_shunt", "plug_j", "plug_shunt", "plug_cn100", "plug_cn301", "plug_led", "plug_relay", "fuseholder", "ntc", "bms_", "ledboard", "ant_bulkhead", "ant_nut", "panel_pushbutton", "relay_", "contactor_")      # + LED board, antenna, button, relay, GV14 (lid review 3)

def sel(p, pre):
    return [k for k in p if k.startswith(pre)]

_SB = {}
def sb_(p, k):
    if k not in _SB:
        _SB[k] = [q.bounding_box() for q in p[k].solids()]
    return _SB[k]
def bbd(a, b):
    dx = max(b.min.X - a.max.X, a.min.X - b.max.X, 0); dy = max(b.min.Y - a.max.Y, a.min.Y - b.max.Y, 0); dz = max(b.min.Z - a.max.Z, a.min.Z - b.max.Z, 0)
    return (dx * dx + dy * dy + dz * dz) ** 0.5

import numpy as np
def mesh_gap(a, b):
    import os, trimesh
    f = lambda n: os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_tower17", "stl", n + ".stl")
    if not (os.path.exists(f(a)) and os.path.exists(f(b))):
        return None
    ma, mb = trimesh.load(f(a)), trimesh.load(f(b))
    return min(surf_dist(mb, ma), surf_dist(ma, mb))

def surf_dist(m, other):
    """Smallest distance from `other` (its vertices and 20000 surface samples) to the surface of m, by VTK's cell locator. Until 24 Dec 2026 this was
    trimesh closest_point, which ran out of memory on the charger inlet's big flat faces."""
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    P = vtk.vtkPoints(); P.SetData(numpy_to_vtk(np.asarray(m.vertices, float), deep=True)); C = vtk.vtkCellArray()
    F = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).astype(np.int64); C.SetCells(len(m.faces), numpy_to_vtkIdTypeArray(F.ravel(), deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(P); pd.SetPolys(C); L = vtk.vtkStaticCellLocator(); L.SetDataSet(pd); L.BuildLocator()
    q, cid, sid, d2, best = [0.0] * 3, vtk.reference(0), vtk.reference(0), vtk.reference(0.0), 1e18
    for x in np.vstack([other.vertices, other.sample(20000)]):
        L.FindClosestPoint(x, q, cid, sid, d2)
        if d2.get() < best: best = d2.get()
    return best ** 0.5

def mind(p, bbs, A, B, cutoff):
    """sorted list of (distance, a, b) for pairs closer than cutoff by bounding box."""
    from par17 import pmap
    for k in {*A, *B}: sb_(p, k)
    def one(ab):
        a, b = ab; n0 = len(WARN); row = _mind1(p, bbs, a, b, cutoff); return row, WARN[n0:]
    near = [(a, b) for a, b in itertools.product(A, B) if bbd(bbs[a], bbs[b]) <= cutoff]
    n0 = len(WARN); got = pmap(one, near); del WARN[n0:]
    for _, w in got: WARN.extend(w)
    return sorted(x for x, _ in got if x)

def _mind1(p, bbs, a, b, cutoff):
    if 1:
        ba, bb = bbs[a], bbs[b]
        dx = max(bb.min.X - ba.max.X, ba.min.X - bb.max.X, 0); dy = max(bb.min.Y - ba.max.Y, ba.min.Y - bb.max.Y, 0)
        dz = max(bb.min.Z - ba.max.Z, ba.min.Z - bb.max.Z, 0)
        if (dx * dx + dy * dy + dz * dz) ** 0.5 > cutoff:
            return None
        pairs = sorted(((bbd(x, y), i, j) for i, x in enumerate(sb_(p, a)) for j, y in enumerate(sb_(p, b))), key=lambda q: q[0])
        d, SA, SB = float("inf"), p[a].solids(), p[b].solids()
        for lb, i, j in pairs:                                   # nearest boxes first; stop when the box gap already exceeds the best distance
            if lb > min(d, cutoff):
                break
            d = min(d, SA[i].distance_to(SB[j]))
        if d < 0.05:                                             # OCC gave ~0: cross-check on the meshes (a malformed swept wire solid read 0.0 against strap_main
            md = mesh_gap(a, b)                                  # while its STL was 22.3 mm away, 19 Dec); a real contact also reads ~0 on the meshes
            if md is not None and md > 0.5:
                # OCC's solid distance is 0 when it wrongly classes a point as inside (swept cables). Face by face it has no inside test: accept that value
                # only if both solids are valid, neither box holds the other (so no containment) and it agrees with the meshes (24 Dec 2026).
                df = min(f.distance_to(g) for f in p[a].faces() for g in p[b].faces())
                inb = lambda u, v: all(getattr(u.min, c) >= getattr(v.min, c) and getattr(u.max, c) <= getattr(v.max, c) for c in "XYZ")
                if not (p[a].is_valid and p[b].is_valid and abs(df - md) < 0.3 and not inb(ba, bb) and not inb(bb, ba)):
                    WARN.append(f"{a} vs {b}: OCC solids {d:.2f}, faces {df:.2f}, meshes {md:.2f} mm: check that solid")
                d = min(df, md)
        if d < float("inf"):
            return (d, a, b)
    return None

WARN = []      # solids whose two distance methods disagree: the run fails until the solid is repaired (review, 24 Dec)
def main(parts=None):
    WARN.clear()
    p = parts or t.build()
    bbs = {k: v.bounding_box() for k, v in p.items()}
    out, ok = [], True
    pos, neg = sel(p, POS), sel(p, NEG)
    for name, A, B, rule, cut in (("+ to -", pos, neg, 10.0, 60), ("pack copper to chassis", pos + neg + sel(p, COIL), sel(p, CHASSIS), 7.0, 25),
                                  ("series bars and cell studs to chassis", sel(p, MID + ("screws_term",)), sel(p, CHASSIS), 7.0, 25),      # 24 Dec (final-mech M2): studs drawn 20 mm long
                                  ("pack copper to series bars", pos + neg, sel(p, MID), None, 30),
                                  ("mains to LV wiring / pack copper", sel(p, MAINS), [x for x in sel(p, LV) if x != "bms_posts"] + pos + neg, 6.0, 25),      # bms_posts: solid nylon (Essentra CBTS150A), not a conductor
                                  # The lid's earth stud and its four rings sit next to the inlet and outlet. No creepage figure exists in the docs (the 6 mm rule is
                                  # live to LV / pack copper; PE is chassis potential). In-house: PE metal (the four rings and sleeves, stack, studs, F rings, outlet
                                  # G lug) >= 2.5 mm from live mains metal and live leads: the L / N lugs and their heat-shrink, A1 / A2 leads, the C14 inlet with its
                                  # live joint block (IEC 62368-1 basic insulation at 250 V order of magnitude ⚠️ clause not read). The outlet's moulded body is not
                                  # counted: it is the listed insulation round its own contacts (Qualtek 738W-X2/35, UL / cUL); the inlet flange screws are earthed lid hardware.
                                  ("lid earth joint to live mains", sel(p, ("w_a1_ac", "w_a2_ac", "w_a2_l", "w_a2_n", "panel_inlet", "panel_outlet_lug_l", "panel_outlet_lug_n", "panel_outlet_hs")),
                                   sel(p, ("lid_pe_", "pe_ring_F", "pe_nut_F", "pem_lid_panel", "panel_outlet_lug_g")), 2.5, 25)):
        r = mind(p, bbs, A, B, cut)
        m = r[0][0] if r else float("inf")
        good = rule is None or m >= rule - 0.05
        ok &= good
        out.append(f"--- {name}: minimum {m:.1f} mm" + (f"  (rule >= {rule:g}: {'PASS' if good else 'FAIL'})" if rule else "  (info)"))
        for d, a, b in r[:8]:
            out.append(f"      {a:22s} {b:24s} {d:6.1f} mm" + ("   <-- FAIL" if rule and d < rule - 0.05 else ""))
    ok &= not WARN; out += [f"--- distance check: FAIL {w}" for w in WARN]
    # footprint
    viol, notes = [], {}
    for k, bb in bbs.items():
        if bb.max.Z <= t.Z_CBODY + 0.5 or k.startswith(SHELL) or k.startswith(MODULE):
            continue
        over = max(bb.max.X - t.FX, -t.FX - bb.min.X, bb.max.Y - t.FY, -t.FY - bb.min.Y)
        if over > 0.05:
            tag = next((n for n, pre in (("front zone", FRONT_ZONE), ("wire to front zone", FRONT_WIRES), ("rear wall", REAR_WALL), ("relay on the +y wall, MB-45", SIDE_WALL), ("lid", LID_TOP), ("PE bond lead between shell studs", ("w_pe_",))) if k.startswith(pre)), None)
            if not tag and over <= WALL_GAP.get(k, -1) and max(bb.max.X, -bb.min.X) <= t.FX:
                tag = "cable in the side-wall gap"
            (notes.setdefault(tag, []) if tag else viol).append(f"{k} (+{over:.2f} mm: x {bb.min.X:.1f}..{bb.max.X:.1f}, y {bb.min.Y:.1f}..{bb.max.Y:.1f})")
    ok &= not viol
    out.append(f"--- footprint above the cells (x ±{t.FX:.0f}, y ±{t.FY:.0f}): {'PASS' if not viol else 'FAIL'}")
    out += [f"      OUTSIDE: {v}" for v in viol]
    for tag, v in notes.items():
        out.append(f"      exempt ({tag}): " + "; ".join(v))
    # lid height
    hi = [f"{k} z {bb.max.Z:.1f}" for k, bb in bbs.items() if bb.max.Z > t.LID_IN + 0.05 and not k.startswith(SHELL + LID_TOP + ("so_",))]
    top = max((bb.max.Z, k) for k, bb in bbs.items() if not k.startswith(SHELL + LID_TOP))
    ok &= not hi
    out.append(f"--- under the lid (inside z {t.LID_IN:.0f}): {'PASS' if not hi else 'FAIL ' + '; '.join(hi)}; highest internal part {top[1]} z {top[0]:.1f} ({t.LID_IN - top[0]:.1f} mm below)")
    # fuse lift-out prisms
    bad = []
    for f in sel(p, ("bs2151_fuse_", "bs5191_fuse_")):
        if not f.endswith("_body"):
            continue
        b = bbs[f]
        prism = box(b.min.X, b.max.X, b.min.Y, b.max.Y, b.max.Z + 1.2, t.LID_IN)
        for k in sel(p, ("w_", "plug_", "fuseholder", "ntc", "bms_", "deck", "inverter", "charger", "sb175", "contactor")):
            if k == "w_h7_coax":                                 # the antenna coil hangs under the lid's jack and leaves with the lid, before any fuse (assembly_v17 LID_OFF)
                continue
            if k in ("w_a3_pe_out", "w_a1_pe"):                  # both ends on the lid (outlet or inlet to the lid's earth stud): off with the lid, before any fuse; the lift-out itself is swept in assembly_v17 with LID_OFF
                continue
            if k.startswith(("w_ring", "ring_")):                # ring + barrel on that stud come off with its nut
                continue
            x = p[k] & prism
            v = x.volume if x is not None else 0.0
            if v > 0.5:
                bad.append(f"{f.replace('_body','')}: {k} ({v:.0f} mm3)")
    ok &= not bad
    out.append(f"--- fuse lift-out prisms clear of wiring and structure: {'PASS' if not bad else 'FAIL'}")
    out += [f"      {x}" for x in bad]
    # G10 key under the main fuse (cut-file review 24 Dec, MAJOR 1): touching the housing would hold the fuse off its contact. Tolerances add up to 1.1, so 1.2 nominal; the old key (top 264.3) must fail
    zh = bbs["bs5191_fuse_0_body"].min.Z; d_ = zh - bbs["g10_key"].max.Z; old_ = zh - 264.3
    ok &= d_ >= 1.2 > old_
    out.append(f"--- G10 key to the main fuse's housing: {d_:.2f} mm (rule 1.2: {'PASS' if d_ >= 1.2 else 'FAIL'}; control, old key {old_:.2f}: {'fails as it must' if old_ < 1.2 else 'CONTROL BROKEN'})")
    # position C gets a bus_A turned over end for end: the drawn bus_C must be that part
    A_, C_ = p["bus_A"], p["bus_C"]; ca, cc = A_.bounding_box().center(), C_.bounding_box().center()
    T_ = Pos(cc.X, cc.Y, cc.Z) * Rot(0, 180, 0) * Pos(-ca.X, -ca.Y, -ca.Z) * A_; dv = sum((x_.volume if x_ is not None else 0.0) for x_ in (T_ - C_, C_ - T_))
    ok &= dv < 1.0
    out.append(f"--- bus_C is bus_A turned over: {'PASS' if dv < 1.0 else 'FAIL'} ({dv:.2f} mm3 different)")
    # cell swelling: the rear end plate, rods, rear nuts and rear T-nuts move 3 mm rearward; nothing in the shell may be in the way
    mov = {k: p[k] for k in ("module_endplates", "rods", "rodnuts", "tnuts")}; hit = []
    for k, v in mov.items():
        for s_ in v.solids():
            if s_.bounding_box().min.X > 0:
                continue
            m_ = s_.moved(Pos(-t.GROW + 0.2, 0, 0))
            for o_ in sel(p, ("body_half", "plate_rear", "screws_rear", "screws_imd", "g10_floor", "rail_", "deck1", "fan", "screws_fan")):
                for so in p[o_].solids():
                    if bbd(m_.bounding_box(), so.bounding_box()) > 0:
                        continue
                    x_ = m_ & so; v_ = x_.volume if x_ is not None else 0.0
                    if v_ > 0.5: hit.append(f"{k} -> {o_} {v_:.1f} mm3")
    ok &= not hit
    out.append(f"--- rear floats {t.GROW - 0.2:.1f} mm for swelling (rear end plate, rods, nuts moved rearward): {'PASS' if not hit else 'FAIL ' + '; '.join(hit)}")
    # purchased parts against their datasheets (review pass 2: every script passed a contactor that was not the part)
    ds = []
    g = bay.GV14; c = p["contactor_gv141bax"]; cb = c.bounding_box()
    ds.append(("GV14 height over the barrier 72.5", abs((cb.max.Z - cb.min.Z) - g["over"]) < 0.6))
    ds.append(("GV14 seat to flange face 55.7", abs(cb.max.Z - t.Z_P1 - g["seat"]) < 0.3))
    ds.append(("GV14 studs 26.7 apart", abs(math.dist(bay.T1, bay.T2) - g["pitch"]) < 0.05))
    ds.append(("GV14 ears on the A1-A2 axis", abs((cb.max.X - cb.min.X) - 2 * (g["holes"] / 2 / math.sqrt(2) + g["flange"] / 2 - g["holes"] / 2)) < 0.8 and abs((bay.T1[0] - bay.T2[0]) - (bay.T1[1] - bay.T2[1])) < 0.05))
    hb = bay.dhole(0, 0, 0, 1).bounding_box()
    ds.append(("SB175 D-hole 9.53 x 8.20 (Anderson)", abs(hb.max.X - hb.min.X - 9.53) < 0.05 and abs((hb.max.Y - hb.min.Y) - 8.195) < 0.05))
    sh = p["sb175_housing"].bounding_box(); ds.append(("SB175 mating face 88.9, housing 10.2 off the bar", abs(sh.max.Z - t.Z_P1 - 88.9) < 0.1 and abs(sh.min.Z - t.Z_P1 - 10.2) < 0.1))
    ok &= all(v for _, v in ds)
    out.append("--- purchased parts vs datasheet: " + ("PASS" if all(v for _, v in ds) else "FAIL") + " " + "; ".join(f"{n} {'ok' if v else 'WRONG'}" for n, v in ds))
    # LED board: its GND is pack node A. Real solid distances (the old bounding-box line could not fail: pass 7 found the rods touching it)
    lb = [k for k in p if k.startswith(("ledboard_f",))]; bad = []
    for m, lim in (("rods", 2.0), ("rodnuts", 2.0), ("module_endplates", 2.0), ("panel_standoffs", None), ("body_half_A", None), ("body_half_B", None), ("plate_front", None)):
        d = min(a_.distance_to(b_) for k in lb for a_ in p[k].solids() for b_ in p[m].solids())
        out.append(f"--- LED board (pack node A) to {m}: {d:.2f} mm" + (f" (rule {lim}: {'PASS' if d >= lim else 'FAIL'})" if lim else " (exception: GND fuse, Chris 2026-11-30)"))
        ok &= d >= lim if lim else True
    out.append("OVERALL: " + ("PASS" if ok else "FAIL"))
    txt = "\n".join(out)
    print(txt)
    d = os.path.join(HERE, "..", "versions", "v17-option-d"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "clearance.txt"), "w").write("v17 clearance check (cad/clearance_v17.py)\n\n" + txt + "\n")
    return ok

if __name__ == "__main__":
    main()
