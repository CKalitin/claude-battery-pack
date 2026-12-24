"""Step-by-step pictures for docs/build-plan (one PNG per entry in PICS), from the meshes in cad/out_tower17/stl (run_tower17.py).
Run: heavy-run xvfb-run -a ~/.venvs/cad/bin/python cad/render_build_steps.py NAME...      (names or prefixes such as 09; no name = all)
Reuses load, shot, mat of render_tower17_plain.py and its label style (cad/labels.py). In a picture: `done` = parts already in place (dull
grey), `new` = parts of this step (normal colours), everything else is not drawn. Positions come from tower17.py / bay17.py, never typed in.
Output: docs/build-plan/fig/cad_NAME.png, 1600 px wide."""
import os, sys, math
import warnings; warnings.filterwarnings("ignore")
import numpy as np
import pyvista as pv
import render_tower17_plain as R
import tower17 as t
import bay17 as b

FIG = os.path.join(R.D, "..", "docs", "build-plan", "fig"); os.makedirs(FIG, exist_ok=True)
GREY = "Grey: already in place. Colour: this step."
BMAT = {"g10_spacers": ("#F2EFE4", 0.2, 0.9), "edge_": ("#0A0A0B", 0, 1), "hole_": ("#050506", 0, 1), "sign_p": ("#FF4B3A", 0.1, 1), "sign_n": ("#35D3E6", 0.1, 1),
        "disc_": ("#101012", 0.1, 1), "wood": ("#B98C58", 0.1, 1), "box_": ("#A98862", 0.1, 1), "card": ("#C9A574", 0.1, 1), "park_spacer": ("#E3E5E8", 0.6, 1),
        "park_": (R.STEEL, 0.6, 1), "side_pads": ("#E8842A", 0.2, 1), "pe_ring": (R.STEEL, 0.6, 1), "stack_": (R.STEEL, 0.6, 1), "tnuts": ("#F0C040", 0.5, 1),
        "chg_pads": ("#E8842A", 0.2, 1), "out_": (R.CU, 0.2, 1), "out_pp": (R.POS, 0.2, 1), "out_pn": (R.NEG, 0.2, 1), "flex_strip": ("#0B0B0C", 0.1, 1),
        "plate": ("#62666E", 0.35, 1), "feet": ("#2A2A2D", 0.1, 1), "screws_front": ("#C9CCD1", 0.6, 1), "screws_rear": ("#C9CCD1", 0.6, 1), "screws_fan": ("#C9CCD1", 0.6, 1)}

# ------------------------------------------------ mesh tools
def hexrgb(c): return np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)], float)
def bx(x0, x1, y0, y1, z0, z1): return pv.Box((x0, x1, y0, y1, z0, z1)).triangulate()
def cyl(c, d, L, r): return pv.Cylinder(center=c, direction=d, radius=r, height=L, resolution=48).triangulate()
def bodies(m):
    s = m.connectivity(); k = s.cell_data["RegionId"]
    return [s.extract_cells(np.where(k == i)[0]).extract_surface().triangulate() for i in np.unique(k)]
def near(m, p):
    """the separate body of m whose bounding-box centre is nearest to p"""
    return min(bodies(m), key=lambda q: math.dist(q.center, p))
def cutbox(m, bnd, inside=True):
    q = m.clip_box(bnd, invert=not inside)
    return q.extract_surface().triangulate()
def split(M, name, key, bnd):
    """divide mesh `name` (drawn the same) so that the piece inside box bnd can carry its own label `key`"""
    M[key] = cutbox(M[name], bnd); M[name] = cutbox(M[name], bnd, False)

def cutsolid(m, bnd):
    """as cutbox (inside), with the cut faces closed"""
    q = m
    for ax in range(3):
        for lo, val in ((1, bnd[2 * ax]), (-1, bnd[2 * ax + 1])):
            if lo * q.bounds[2 * ax + (0 if lo > 0 else 1)] >= lo * val: continue
            n = [0, 0, 0]; n[ax] = lo; o = [0, 0, 0]; o[ax] = val
            try: q = q.clip_closed_surface(normal=n, origin=o)
            except ValueError: return cutbox(m, bnd)                       # touching solids in one mesh: plain cut, open edge
    return q.triangulate()

def sel(M, keys):
    return [n for n in M if any(n == k or (k.endswith("*") and n.startswith(k[:-1])) for k in keys)]

# ------------------------------------------------ groups of STL names
CLAMP = ["cell_*", "g10_spacers", "module_endplates", "tnuts", "rods", "rodnuts", "g10_floor", "mylar_cap"]
SERIES = ["bus_A", "bus_B", "bus_C"]
PACKB = ["bus_pack_pos", "bus_pack_neg"]
MODX = SERIES + PACKB + ["screws_term", "screws_tap", "flex_ccs", "flex_up", "so_deck1", "panel_standoffs", "bolt_nodeA", "bolt_5191"]
MODULE = CLAMP + MODX
WALLS = ["body_half_A", "body_half_B", "pem_body_lid", "side_pads"]
WALLPE = ["pem_wall", "pe_nut_AR", "pe_nut_BF", "pe_nut_BR", "pe_ring_AR", "pe_ring_BF", "pe_ring_BR", "w_pe_brl_AR", "w_pe_brl_BF", "w_pe_brl_BR"]
FPE = ["plate_front_pem", "pe_nut_F", "pe_ring_F1", "pe_ring_F2", "w_pe_brl_F1", "w_pe_brl_F2"]
RPE = ["pem_rear", "pe_nut_RA", "pe_nut_RB", "pe_ring_RA1", "pe_ring_RA2", "pe_ring_RB", "w_pe_brl_RA1", "w_pe_brl_RA2", "w_pe_brl_RB"]
FPL, RPL = ["plate_front"] + FPE, ["plate_rear"] + RPE
D1M = ["deck1", "charger_npb360", "term_chg_*", "chg_brackets", "chg_pads", "screws_chg", "bay_standoffs", "screws_bay_bot", "posts_d2", "screws_d2_bot", "plug_c13"]
BAYB = ["g10_bay", "shunt_*", "sb175_*", "hw_sb_*", "contactor_gv141bax", "hw_ct_*", "nut_ct_*", "bs2151_body", "bs2151_strap", "bs2151_stud_*", "bolt_2151",
        "nut_2151_m10", "bus_mod_*", "bolt_nodeB", "bolt_foot"]
F2151 = ["bs2151_fuse_*"]
B5191 = ["bs5191_body", "bs5191_strap", "bs5191_stud_0", "nut_5191_m10"]
F5191 = ["bs5191_fuse_*"]
NODEA = ["nut_nodeA", "ring_neg_gnd", "w_ring_gnd"]
BAYALL = BAYB + ["screws_bay_top"] + F2151 + B5191 + NODEA
BMS = ["bms_*", "screws_bms", "screws_bms_bot"]
D2M = ["deck2", "inverter_nts400p", "spacers_inv", "screws_inv", "plug_cn100", "plug_cn301"] + BMS
RELAY = ["relay_*", "screws_relay"]
CLOSED = MODULE + ["deck1", "screws_deck1"] + D1M + BAYALL
OPEN = CLOSED + ["deck2", "inverter_nts400p", "spacers_inv", "screws_inv", "fan_8015"] + RELAY          # everything under the BMS board
LID = ["lid", "panel_*", "lid_pe_*", "pem_lid_panel", "screws_panel", "ant_insul_*", "ant_nut", "ant_bulkhead"]
CHG_L = ["w_p1a", "w_p1b", "w_p2", "lug_pos_chg", "lug_neg_chg", "nut_2151_chg", "plug_relay_30", "plug_relay_87"]
INV_L = ["w_p3", "w_p3b", "w_p4", "w_p4b", "lug_pos_inv", "lug_pos_inv_b", "lug_neg_inv", "lug_neg_inv_b", "nut_2151_inv", "nut_nodeB", "screw_nodeC", "washer_nodeC", "plug_pp45_*"]

# ------------------------------------------------ pieces that are not single STL files
def prep(M):
    pem = bodies(M.pop("pem_bond_clinch"))
    M["pem_rear"] = pv.merge([q for q in pem if q.center[0] < t.XR + 5]); M["pem_wall"] = pv.merge([q for q in pem if q.center[0] >= t.XR + 5])
    c = M["bus_A"].copy(); q = c.points; q[:, 0] = (t.cell_x[3] + t.cell_x[4]) - q[:, 0]; c.points = q; c.flip_faces(inplace=True)
    dy = M["bus_C"].center[1] - c.center[1]; assert abs(dy) < 0.01 and np.allclose(c.bounds, M["bus_C"].bounds, atol=0.02)
    M["bus_C"] = c                                                              # the real part: bus_A turned over end for end. The STL bus_C has its round hole on cell 5, the turned part has it on cell 8
    f = M["flex_ccs"]; zc = t.Z_BMST - 8.0                                      # tail as it is until step 11: upright, up to z 384 (README step 2)
    low = f.clip(normal=(0, 0, 1), origin=(0, 0, zc), invert=True).extract_surface().triangulate()
    rim = low.points[low.points[:, 2] > zc - 0.5]
    M["flex_up"] = pv.merge([low, bx(t.FLEX_X - t.FLEX_T, t.FLEX_X, rim[:, 1].min(), rim[:, 1].max(), zc, 384.0)])
    return M

def polarity(M):
    """sign of all 16 studs, from the bars: pack- bar = -, the other stud of that cell = +, each series bar joins + of one pair to - of the next"""
    pts = [(k, s) for k in range(8) for s in (1, -1)]
    def on(bar):
        q = M[bar].bounds
        return [(k, s) for k, s in pts if q[0] < t.cell_x[k] < q[1] and q[2] < s * t.TERM_OFF < min(q[3], 47)]
    neg = on("bus_pack_neg"); sg = {p: "n" for p in neg}; path = [("bus_pack_neg", neg)]
    assert len(neg) == 2
    while True:
        plus = [(k, -s) for k, s in neg]
        sg.update({p: "p" for p in plus})
        nxt = [q for q in SERIES + ["bus_pack_pos"] if set(plus) <= set(on(q))]
        assert len(nxt) == 1, (plus, nxt)
        path.append((nxt[0], on(nxt[0]))); neg = [p for p in on(nxt[0]) if p not in plus]
        if nxt[0] == "bus_pack_pos":
            assert not neg; break
        assert len(neg) == 2 and not any(p in sg for p in neg)
        sg.update({p: "n" for p in neg})
    assert len(sg) == 16 and [q for q, _ in path] == ["bus_pack_neg", "bus_A", "bus_B", "bus_C", "bus_pack_pos"]
    print("polarity:", {f"cell {k + 1} {'+y' if s > 0 else '-y'}": v for (k, s), v in sorted(sg.items())})
    return sg

def signs(M, z):
    out = {"p": [], "n": []}; discs = []
    for (k, s), v in polarity(M).items():
        x, y = t.cell_x[k], s * t.TERM_OFF
        discs.append(cyl((x, y, z), (0, 0, 1), 1.0, 9.0)); q = [bx(x - 6, x + 6, y - 1.6, y + 1.6, z + 0.5, z + 1.5)]
        if v == "p": q.append(bx(x - 1.6, x + 1.6, y - 6, y + 6, z + 0.5, z + 1.5))
        out[v] += q
    M["sign_p"], M["sign_n"], M["disc_t"] = pv.merge(out["p"]), pv.merge(out["n"]), pv.merge(discs)

def outline(m, r):
    e = m.extract_feature_edges(25, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
    return e.tube(radius=r, n_sides=6).triangulate()

# ------------------------------------------------ pictures: name -> dict
PICS = {}
def pic(name, title, new, done=(), labels=(), view=(1.0, -1.15, 0.62), focal=(0, 0, 100), dist=750, zoom=1.0, move=None, clip=None, make=None, col=None, sub=None, size=(1920, 1440)):
    """labels: [(mesh name or prefix, text)]; move: {name or prefix*: (dx, dy, dz)}; make(M): adds or splits meshes first; clip: (normal, origin, names)"""
    PICS[name] = dict(title=title, new=list(new), done=list(done), labels=list(labels), view=view, focal=focal, dist=dist, zoom=zoom, move=move or {}, clip=clip,
                      make=make, col=col or {}, sub=sub or (GREY if done else "Claude battery pack v17"), size=size)

TOP, BELOW = (0.0, -0.001, 1.0), (0.0, -0.001, -1.0)

# ---- 1 cell stack
G = 40.0
def mk01(M):
    for k in range(8): M[f"cell_{k + 1}"].translate(((k - 3.5) * G, 0, 0), inplace=True)
    sp = sorted(bodies(M["g10_spacers"]), key=lambda q: q.center[0])
    M["g10_spacers"] = pv.merge([q.translate(((k - 4) * G, 0, 0), inplace=False) for k, q in enumerate(sp)])
    for n in ("module_endplates", "tnuts"):
        q = bodies(M.pop(n))
        for tag, s in (("rear", -1), ("front", 1)):
            M[f"{n}_{tag}"] = pv.merge([m for m in q if m.center[0] * s > 0]).translate((s * 4.9 * G, 0, 0), inplace=False)
    for n in ("rods", "rodnuts"):
        M[n] = pv.merge([m.translate((0, math.copysign(75, m.center[1]), 0), inplace=False) for m in bodies(M[n])])
pic("01_cell_stack_exploded", "Cell stack, pulled apart: 8 cells, 9 Mylar sheets, 2 end plates, 4 rods, floor and film", [n for n in CLAMP if n not in ("module_endplates", "tnuts")] + ["module_endplates_*", "tnuts_*"], make=mk01,
    col={"mylar_cap": ("#F2EFE4", 0.2, 1)}, move={"g10_floor": (0, 0, -70), "mylar_cap": (0, 0, 75)}, view=(0.75, -1.2, 0.6), focal=(0, 0, 95), dist=1500, zoom=1.0,
    labels=[("cell_1", "Cell 1 (rear)"), ("cell_8", "Cell 8 (front)"), ("g10_spacers", "Mylar sheet, 9 in all"), ("module_endplates_rear", "Rear end plate"),
            ("module_endplates_front", "Front end plate"), ("rods", "M6 rod, 4 in all"), ("rodnuts", "Rod nut, 8 in all"), ("g10_floor", "G10 floor"), ("mylar_cap", "Film over the cell tops")])

# ---- 2 polarity
def mk02a(M):
    signs(M, t.Z_COP + 1.2)
    for n, k in (("bus_A", "out_A"), ("bus_B", "out_B"), ("bus_C", "out_C"), ("bus_pack_pos", "out_pp"), ("bus_pack_neg", "out_pn")):
        M[k] = outline(M[n], 0.55)
CN = [(f"cell_{k}", f"Cell {k}") for k in range(1, 9)]
pic("02a_polarity_map", "Which stud is + and which is −, seen from above. The bars are only outlined", ["cell_*", "sign_*", "disc_t", "out_*"], make=mk02a, view=TOP, focal=(1, 0, 200), dist=640,
    sub="Rear of the pack is left, front is right. The +y wall is up.",
    labels=CN + [("out_A", "Bar A"), ("out_B", "Bar B"), ("out_C", "Bar A, turned"), ("out_pp", "Pack + bar"), ("out_pn", "Pack − bar")])
def mk02b(M):
    signs(M, t.Z_BB + 21.0)
    for i, (n, k) in enumerate((("bus_pack_neg", "T1"), ("bus_A", "T2"), ("bus_B", "T3"), ("bus_C", "T4"), ("bus_pack_pos", "T5"))):
        x, y = t.tap_pts()[i]; M["hole_" + k] = cyl((x, y, t.Z_COP), (0, 0, 1), 0.4, 1.7)
pic("02b_bars_on", "All five bars on the cells: each series bar joins the + of one pair to the − of the next", ["cell_*", "sign_*", "disc_t", "screws_term"] + SERIES + PACKB, make=mk02b, view=TOP,
    focal=(1, 0, 200), dist=640, sub="Rear of the pack is left, front is right. Black dots: tapped sense holes.",
    labels=[("bus_A", "Bar A: + of 1 and 2 to − of 3 and 4"), ("bus_B", "Bar B: + of 3 and 4 to − of 5 and 6"), ("bus_C", "Bar A, turned: + of 5 and 6 to − of 7 and 8"),
            ("bus_pack_pos", "Pack + bar: + of 7 and 8"), ("bus_pack_neg", "Pack − bar: − of 1 and 2")])
PICS["02b_bars_on"]["new"].append("hole_*")

# ---- 3 series bars
def mk03(names):
    def f(M):
        tp = t.tap_pts(); cy = dict(zip(names, (25.0, -25.0) if len(names) > 1 else (0.0,)))
        for n in names:
            i = SERIES.index(n); q = M[n].bounds; mv = (-(q[0] + q[1]) / 2, cy[n] - (q[2] + q[3]) / 2, 0); y = t.cell_pos_y(2 * i)
            M["hole_t" + n[-1]] = cyl((tp[i + 1][0], tp[i + 1][1], t.Z_COP - 0.6), (0, 0, 1), 1.0, 1.4).translate(mv, inplace=False)
            M["hole_r" + n[-1]] = cyl((t.cell_x[7 if n == "bus_C" else 2 * i], y, t.Z_COP - 0.6), (0, 0, 1), 1.0, 3.35).translate(mv, inplace=False)
            M[n] = M[n].translate(mv, inplace=False)
            if n != "bus_B":
                q = M[n].bounds; x = (q[0], q[0] + 6) if n == "bus_A" else (q[1] - 6, q[1])
                split(M, n, "bus_cut" + n[-1], (x[0] - 1, x[1] + 1, q[3] - 6, q[3] + 1, t.Z_BB - 1, t.Z_COP + 1))
    return f
V3 = dict(view=(0.0, -0.22, 1.0), sub="Seen from above, rear end left, the +y wall is up.")
pic("03a_bars_A", "The two bars A as they lie in the pack: the second one is the first turned over end for end", ["bus_A", "bus_C", "bus_cut*", "hole_*"], make=mk03(["bus_A", "bus_C"]), focal=(0, 0, 195), dist=330, **V3,
    labels=[("bus_A", "Cells 1 to 4"), ("bus_C", "Cells 5 to 8, turned over"), ("bus_cutA", "Cut corner, rear end"), ("bus_cutC", "Cut corner, front end"), ("hole_tA", "M3 sense hole, toward the pack middle"), ("hole_tC", "M3 sense hole, toward the pack middle"),
            ("hole_rA", "Round hole, cell 1"), ("hole_rC", "Round hole, cell 8")])
pic("03b_bar_B", "Bar B as it lies in the pack: four square corners", ["bus_B", "hole_*"], make=mk03(["bus_B"]), focal=(0, 0, 195), dist=300, size=(1920, 900), **V3,
    labels=[("bus_B", "Cells 3 to 6"), ("hole_tB", "M3 sense hole, toward the pack middle"), ("hole_rB", "Round hole, cell 3")])

# ---- 4 end plate
def mk04(M):
    xe = t.ep_x[1]; M["ep"] = near(M["module_endplates"], (xe, 0, 90))
    tn = [q for q in bodies(M.pop("tnuts")) if q.center[0] > 0]
    M["tnuts_top"], M["tnuts_bot"] = (pv.merge([q for q in tn if (q.center[2] > 90) == up]) for up in (True, False))
    M["hole_rod"] = pv.merge([cyl((xe + t.EP_T / 2 - 0.3, y, z), (1, 0, 0), 1.0, t.ROD_D / 2 + 0.3) for y in (-t.ROD_Y, t.ROD_Y) for z in t.ROD_Z])
BMAT["ep"] = R.MAT["module_endplates"]
E4 = [("tnuts_top", "Captive M4 nut for a deck-1 standoff, 2 per plate"), ("tnuts_bot", "Captive M4 nut for a hold-down screw, 2 per plate"), ("panel_standoffs", "LED-board standoff, 4, front plate only"),
      ("hole_rod", "Rod hole, 4")]
pic("04a_end_plate", "Front end plate: captive nuts in their slots, LED-board standoffs, rod holes", ["ep", "tnuts_*", "panel_standoffs", "hole_rod"], make=mk04, view=(1.0, -0.55, 0.35), focal=(152, 0, 90), dist=480,
    sub="Seen from the front of the pack.", labels=E4)
pic("04b_captive_nut", "A captive nut slides into its slot from the face; the screw comes from above or below", ["ep", "tnuts_*", "so_front"], view=(1.0, -0.5, 0.45), focal=(156, -52, 178), dist=95,
    make=lambda M: (mk04(M), M.update(so_front=near(M["so_deck1"], (t.ep_x[1], -55, 200)).translate((0, 0, 14), inplace=False))), col={"so_front": (R.BRASS, 0.5, 1)},
    labels=[("tnuts_top", "Captive M4 nut"), ("so_front", "Deck-1 standoff, screws down into it"), ("ep", "End plate")], sub="Top edge of the front end plate, −y side.")

# ---- 5, 6 earth stacks on the plates
def cutx(M, name, x, a, b_):
    """split mesh `name` at the plane x: below -> a, above -> b_"""
    m = M.pop(name)
    M[a] = m.clip(normal=(1, 0, 0), origin=(x, 0, 0), invert=True).extract_surface().triangulate(); M[b_] = m.clip(normal=(1, 0, 0), origin=(x, 0, 0), invert=False).extract_surface().triangulate()
def mk05(M):
    c, n, _, _, b0 = t.bond_axes()["F"]; cutx(M, "pe_nut_F", c[0] - b0 - t.ring_stack("F") - t.TW_T, "stack_nut", "stack_washer"); M["plate_front"] = cutbox(M["plate_front"], (100, 200, 28, 96, 290, 352))
F5 = ["plate_front", "plate_front_pem", "pe_ring_F1", "pe_ring_F2", "w_pe_brl_F1", "w_pe_brl_F2", "stack_*"]
L5 = [("w_pe_brl_F1", "Ring F1, chassis lead: level, toward the pack centre"), ("w_pe_brl_F2", "Ring F2, wall jumper: down, 46° toward the pack centre"), ("stack_nut", "M4 thin nut")]
pic("05a_front_earth_rings", "Front-plate earth stud: the angle of the two rings, seen from inside the pack", F5[1:], ["plate_front"], make=mk05, view=(-1.0, 0.0, 0.0), focal=(175, 66, 318), dist=150, labels=L5,
    sub="The +y edge of the pack is left, the pack centre is right.")
pic("05b_front_earth_stack", "Front-plate earth stud, pulled apart: the order of the stack", F5[1:], ["plate_front"], make=mk05, view=(-1.0, -0.95, 0.4), focal=(158, 68, 320), dist=190,
    move={"pe_ring_F1": (-9, 0, 0), "w_pe_brl_F1": (-9, 0, 0), "pe_ring_F2": (-20, 0, 0), "w_pe_brl_F2": (-20, 0, 0), "stack_washer": (-31, 0, 0), "stack_nut": (-40, 0, 0)},
    labels=[("plate_front_pem", "M4 stud in the plate"), ("pe_ring_F1", "1. Ring F1, chassis lead"), ("pe_ring_F2", "2. Ring F2, wall jumper"), ("stack_washer", "3. Spring washer"), ("stack_nut", "4. Thin nut")])
def mk06(M):
    for k in ("RA", "RB"):
        M["plate_rear"] = cutbox(M["plate_rear"], (-200, 0, -96, 96, 290, 352)); c, n, _, _, b0 = t.bond_axes()[k]; cutx(M, "pe_nut_" + k, c[0] + b0 + t.ring_stack(k) + t.TW3_T, "stack_washer" + k, "stack_screw" + k)
F6 = ["pem_rear", "pe_ring_RA1", "pe_ring_RA2", "pe_ring_RB", "w_pe_brl_RA1", "w_pe_brl_RA2", "w_pe_brl_RB", "stack_*"]
pic("06a_rear_earth_rings", "Rear-plate earth joints: the angle of the three rings, seen from inside the pack", F6, ["plate_rear"], make=mk06, view=(1.0, 0.0, 0.0), focal=(-166, 0, 318), dist=270, zoom=1.0,
    sub="−y side is left, +y side is right.", size=(1920, 1000),
    labels=[("w_pe_brl_RA1", "Chassis lead: level, straight at the −y wall"), ("w_pe_brl_RA2", "Jumper to body A: straight down"), ("w_pe_brl_RB", "Jumper to body B: straight down"), ("stack_screwRA", "M3 × 5"), ("stack_screwRB", "M3 × 4")])
pic("06b_rear_earth_stack", "Rear-plate earth joint on the −y side, pulled apart: the order of the stack", F6, ["plate_rear"], make=lambda M: (mk06(M), M.update(plate_rear=cutbox(M["plate_rear"], (-200, 0, -96, -15, 290, 352))), M.update(pem_rear=cutbox(M["pem_rear"], (-400, 400, -100, 0, 0, 400))), [M.pop(k) for k in ("stack_washerRB", "stack_screwRB")]), view=(1.0, -0.95, 0.4), focal=(-148, -52, 320), dist=190,
    move={"pe_ring_RA1": (9, 0, 0), "w_pe_brl_RA1": (9, 0, 0), "pe_ring_RA2": (20, 0, 0), "w_pe_brl_RA2": (20, 0, 0), "stack_washerRA": (31, 0, 0), "stack_screwRA": (42, 0, 0)},
    labels=[("pem_rear", "Pressed-in M3 nut"), ("pe_ring_RA1", "1. Ring of the chassis lead"), ("pe_ring_RA2", "2. Ring of the body-A jumper"), ("stack_washerRA", "3. Spring washer"), ("stack_screwRA", "4. M3 × 5 screw")])

# ---- 7 body halves
def pads(M):
    q = bodies(M.pop("side_pads")); M["side_padsA"], M["side_padsB"] = (pv.merge([m for m in q if m.center[1] * s > 0]) for s in (-1, 1))
pic("07a_body_B_joints", "Body half B from inside: two earth joints near the top edge, two bumpers below", ["pe_ring_BF", "pe_nut_BF", "w_pe_brl_BF", "pe_ring_BR", "pe_nut_BR", "w_pe_brl_BR", "side_padsB", "side_padsB*"],
    ["body_half_B"], make=pads, view=(0.25, -1.0, 0.35), focal=(5, 80, 160), dist=640, sub="Seen from the −y side. Rear of the pack is left, front is right.",
    labels=[("w_pe_brl_BF", "Front joint: sleeve down and toward the front"), ("w_pe_brl_BR", "Rear joint: sleeve down and toward the rear"), ("side_padsB", "Side bumper, 2")])
pic("07b_body_A_joints", "Body half A from inside: one earth joint at the rear, two bumpers below", ["pe_ring_AR", "pe_nut_AR", "w_pe_brl_AR", "side_padsA"], ["body_half_A"], make=pads,
    view=(-0.25, 1.0, 0.35), focal=(5, -80, 160), dist=640, sub="Seen from the +y side. Front of the pack is left, rear is right.",
    labels=[("w_pe_brl_AR", "Rear joint: sleeve down and toward the rear"), ("side_padsA", "Side bumper, 2")])
def mk07(key, s):
    def f(M):
        c, n, _, _, b0 = t.bond_axes()[key]; y = c[1] + n[1] * (b0 + t.ring_stack(key) + t.TW3_T); m = M.pop("pe_nut_" + key)
        M["stack_washer"], M["stack_screw"] = (m.clip(normal=(0, 1, 0), origin=(0, y, 0), invert=(i == 0) == (s < 0)).extract_surface().triangulate() for i in (0, 1))
    return f
pic("07c_wall_joint_front", "Front wall joint in body half B: sleeve 45° down, toward the front", ["pem_wall", "pe_ring_BF", "w_pe_brl_BF", "stack_*"], ["body_half_B"], make=mk07("BF", 1), view=(0.0, -1.0, 0.0),
    focal=(134, 82, 300), dist=130, sub="Front of the pack is right.", labels=[("stack_screw", "M3 × 4 screw"), ("stack_washer", "Spring washer"), ("w_pe_brl_BF", "Sleeve, 45° down"), ("pe_ring_BF", "Ring")])
pic("07d_wall_joint_stack", "A wall joint pulled apart: ring, spring washer, M3 × 4 screw into the pressed-in nut", ["pem_wall", "pe_ring_BF", "w_pe_brl_BF", "stack_*"], ["body_half_B"], make=mk07("BF", 1),
    view=(0.9, -1.0, 0.45), focal=(134, 68, 300), dist=150, move={"pe_ring_BF": (0, -9, 0), "w_pe_brl_BF": (0, -9, 0), "stack_washer": (0, -19, 0), "stack_screw": (0, -30, 0)},
    labels=[("pem_wall", "Pressed-in M3 nut"), ("pe_ring_BF", "1. Ring"), ("stack_washer", "2. Spring washer"), ("stack_screw", "3. M3 × 4 screw")])

# ---- 8 build stand
PK = 32.55
PARK = {n: (PK, 0, 0) for n in FPL} ; PARK_R = {n: (-PK, 0, 0) for n in RPL}
def stand(M, front=True, rear=True, wood=True):
    y0, z0 = [(y, z) for y, z in t.SCREW_YZ if y < -1 and z < 60][0]
    sp, sc = [], []
    for on, xf, s in ((front, t.XF, 1), (rear, t.XR, -1)):
        if not on: continue
        for y in (y0, -y0):
            sp.append(cyl((xf + s * 31.75 / 2, y, z0), (1, 0, 0), 31.75, 5.89 / 2)); sc.append(cyl((xf + s * (31.75 + 0.4), y, z0), (1, 0, 0), 0.8, 4.5))
            h = xf + s * (PK + t.PT); sc += [cyl((h + s * 1.1, y, z0), (1, 0, 0), 2.2, 3.8)]
    near_ = [q for q in sc if q.center[1] < 0 and q.center[0] > 0][-1:]; sc = [q for q in sc if not any(q is k for k in near_)]
    if near_: M["park_headF"] = near_[0]
    M["park_spacer"], M["park_screw"] = pv.merge(sp), pv.merge(sc)
    if wood: M["wood"] = pv.merge([bx(x - 44.5, x + 44.5, -125, 125, t.ZS - 38, t.ZS) for x in (-90, 90)])
pic("08a_build_stand", "Both halves on two wood blocks, both plates parked 32.55 mm out on their bottom screws", WALLS + WALLPE + FPL + RPL + ["park_*", "wood"], make=stand, move={**PARK, **PARK_R},
    view=(0.9, -1.15, 0.7), focal=(5, 0, 150), dist=1150, labels=[("wood", "Wood block, 38 mm high"), ("plate_front", "Front plate, parked"), ("plate_rear", "Rear plate, parked"), ("body_half_A", "Body half A"),
    ("body_half_B", "Body half B"), ("park_spacer", "Spacer")])
pic("08b_parked_plate", "Parking a plate: spacer on the tab, washer, plate, then the M4 × 40 screw", ["park_*", "plate_front"], ["body_half_A", "body_half_B", "wood"], make=stand, move=PARK,
    view=(0.35, -1.0, 0.45), focal=(190, -78, 42), dist=230, labels=[("park_spacer", "Spacer, 31.75 mm"), ("park_headF", "M4 × 40 screw"), ("plate_front", "Front plate"), ("body_half_A", "Body half A"), ("wood", "Wood block")])

# ---- 9, 10 power bay
pic("09a_power_bay_top", "Power bay on the bench, from above", BAYB, view=TOP, focal=(1, -40, 260), dist=520, sub="Rear is left, front is right. The −y edge is down.", size=(1920, 900),
    labels=[("shunt_bar", "Shunt"), ("sb175_housing", "SB175"), ("bs2151_body", "2151 fuse block"), ("contactor", "Contactor"), ("bus_mod_neg", "− rail"), ("bus_mod_pos", "+ rail"), ("bus_mod_in", "In-bar"),
            ("bolt_nodeB", "M8 bolt, node B"), ("bolt_foot", "M6 bolt, strap foot"), ("nut_2151_m10", "M10 thin nut"), ("g10_bay", "Bay plate")])
pic("09b_power_bay", "Power bay on the bench, from the −y side", BAYB, view=(0.35, -1.0, 0.75), focal=(1, -40, 270), dist=560,
    labels=[("shunt_bar", "Shunt"), ("shunt_pcb", "Shunt board"), ("sb175_housing", "SB175"), ("bs2151_body", "2151 fuse block"), ("contactor", "Contactor, turned 45°"), ("g10_bay", "Bay plate"),
            ("bolt_nodeB", "M8 bolt, node B")])
pic("10_power_bay_below", "Power bay from below: every bolt head and nut", BAYB, view=BELOW, focal=(1, -40, 245), dist=520, sub="Rear is left, front is right. The −y edge is now up.", size=(1920, 900),
    labels=[("bolt_nodeB", "M8 head, node B"), ("hw_sb_nut_neg", "SB175 − nut"), ("hw_sb_nut_pos", "SB175 + nut"), ("bolt_2151", "M10 head, 2151"), ("nut_ct_1", "Contactor nut A2 (load)"), ("nut_ct_0", "Contactor nut A1 (line)"),
            ("bolt_foot", "M6 head, strap foot")])

# ---- 11 stacks at the power bolts
def stack(M, xy, order, r=20.0, gap=9.0):
    """cut every part of a joint to a square of half width r round the bolt axis and lift them apart in the given order, lowest first"""
    x, y = xy; keep = {}
    for i, (key, names, extra) in enumerate(order):
        q = pv.merge([cutsolid(M[n], (x - r, x + r, y - r, y + r, (t.Z_P0 - 14 if n.startswith("bus_pack") else 0), 400)) for n in names])
        keep[key] = (q, extra)
    M.clear(); z = 0.0; prev = None
    for i, (key, _, extra) in enumerate(order):
        q, e = keep[key]
        M[f"j{i}_{key}"] = q.translate((-x, -y, i * gap + (extra or 0)), inplace=False)
FUSE = ("#E4DCC6", 0.3, 1)
def joint(name, title, xy, order, labels, col, r=20.0, gap=9.0, dist=230, zc=None, sub=None, view=(0.55, -1.0, 0.38)):
    pic(name, title, ["j*"], make=lambda M: stack(M, xy, order, r, gap), view=view, focal=(0, 0, zc), dist=dist, sub=sub or "Pulled apart along the bolt, lowest part at the bottom.",
        labels=[(f"j{i}_{k}", txt) for i, ((k, _, _), txt) in enumerate(zip(order, labels))], col={f"j{i}_{k}": FUSE if k == "fuse" else R.mat(ns[0]) for i, (k, ns, _) in enumerate(order)} | col)
joint("11a_node_A", "Node A: rear bolt of the shunt, on the pack − bar", b.NODE_A, [("bolt", ["bolt_nodeA"], 0), ("neg", ["bus_pack_neg"], 6), ("shunt", ["shunt_bar"], 6), ("ring", ["ring_neg_gnd", "w_ring_gnd"], 6), ("nut", ["nut_nodeA"], 6)],
      ["M8 flange bolt, from below", "Pack − bar", "Shunt", "GND ring", "Washer and nut"], {}, gap=8, zc=276, dist=260)
joint("11b_node_B", "Node B: front bolt of the shunt, on the − rail", b.NODE_B, [("bolt", ["bolt_nodeB"], 0), ("g10", ["g10_bay"], 8), ("rail", ["bus_mod_neg"], 8), ("shunt", ["shunt_bar"], 8), ("p2", ["lug_neg_chg"], 8), ("p4", ["lug_neg_inv"], 8), ("nut", ["nut_nodeB"], 8)],
      ["M8 hex bolt, head in the pocket", "Bay plate", "− rail", "Shunt", "Charger − lead (P2)", "Inverter − lead (P4)", "Washer and nut"], {}, gap=8, zc=290, dist=330, r=24)
joint("11c_2151_block", "2151 fuse block on the + rail", (b.X2151, b.Y2151), [("bolt", ["bolt_2151"], 0), ("g10", ["g10_bay"], 8), ("rail", ["bus_mod_pos"], 8), ("blk", ["bs2151_strap"], 8), ("nut", ["nut_2151_m10"], 10)],
      ["M10 hex bolt, head in the pocket", "Bay plate", "+ rail", "Fuse-block strap", "M10 thin nut"], {}, gap=9, zc=280, dist=270)
joint("11d_inverter_fuse", "2151 inner stud: the 50 A inverter fuse and its three rings", b.ST_INV, [("blk", ["bs2151_body", "bs2151_strap", "bs2151_stud_0"], 0), ("fuse", ["bs2151_fuse_0_body", "bs2151_fuse_0_bot", "bs2151_fuse_0_top"], 24),
      ("a", ["lug_pos_inv_b"], 24), ("b", ["lug_pos_inv"], 24), ("load", ["ring_pos_load", "w_ring_load"], 24), ("nut", ["nut_2151_inv"], 24)],
      ["2151 fuse block with stud", "50 A fuse", "Inverter + lead (P3, upper socket)", "Inverter + lead (P3, lower socket)", "LOAD+ ring", "Washer and nut"], {}, gap=8, zc=312, dist=380, r=24)
joint("11e_charger_fuse", "2151 outer stud: the 30 A charger fuse and its lead", b.ST_CHG, [("blk", ["bs2151_body", "bs2151_strap", "bs2151_stud_1"], 0), ("fuse", ["bs2151_fuse_1_body", "bs2151_fuse_1_bot", "bs2151_fuse_1_top"], 24),
      ("a", ["lug_pos_chg"], 24), ("nut", ["nut_2151_chg"], 24)], ["2151 fuse block with stud", "30 A fuse", "Charger + lead (P1b)", "Washer and nut"], {}, gap=9, zc=300, dist=340, r=24)
joint("11f_5191_block", "5191 fuse block on the pack + bar", (b.X5191, b.Y5191), [("bolt", ["bolt_5191"], 0), ("pos", ["bus_pack_pos"], 6), ("blk", ["bs5191_strap"], 10), ("nut", ["nut_5191_m10"], 10)],
      ["M10 flange bolt, from below", "Pack + bar", "Fuse-block strap", "M10 nut"], {}, gap=10, zc=274, dist=250)
joint("11g_main_fuse", "5191 stud: the 250 A main fuse, Z-strap and B+ ring", b.ST_MAIN, [("blk", ["bs5191_body", "bs5191_strap", "bs5191_stud_0"], 0), ("fuse", ["bs5191_fuse_0_body", "bs5191_fuse_0_bot", "bs5191_fuse_0_top"], 24),
      ("strap", ["strap_main"], 24), ("ring", ["ring_pos_bplus", "w_ring_bplus"], 24), ("nut", ["nut_strap_top"], 24)], ["5191 fuse block with stud", "250 A fuse", "Z-strap", "B+ ring", "Washer and nut"], {}, gap=9, zc=304, dist=360, r=24)
joint("11h_strap_foot", "Foot of the Z-strap on the in-bar", b.FOOT, [("bolt", ["bolt_foot"], 0), ("g10", ["g10_bay"], 6), ("in", ["bus_mod_in"], 6), ("strap", ["strap_foot"], 6), ("disc", ["hw_foot_disc"], 6), ("nut", ["nut_foot"], 6)],
      ["M6 hex bolt, head in the pocket", "Bay plate", "In-bar", "Z-strap foot", "Spring washer", "Washer and nut"], {}, gap=8, zc=284, dist=260, r=14)
joint("11i_contactor_stud", "Contactor stud A1: the nut goes on from below", b.T1, [("nut", ["nut_ct_0"], 0), ("disc", ["hw_ct_disc_0"], 0), ("g10", ["g10_bay"], 0), ("in", ["bus_mod_in"], 4), ("ct", ["contactor_gv141bax", "hw_ct_stud_0"], 26)],
      ["M8 flanged nut", "Spring washer", "Bay plate: the washer passes through it", "In-bar", "Contactor with its stud"], {}, gap=9, zc=276, dist=350, r=22)
joint("11j_sb175_stud", "SB175 contact: the nut goes on from below", b.SBN, [("nut", ["hw_sb_nut_neg"], 0), ("g10", ["g10_bay"], 0), ("rail", ["bus_mod_neg"], 4), ("ct", ["sb175_contact_neg", "hw_sb_stud_neg"], 28)],
      ["Washer and lock nut", "Bay plate", "− rail (+ rail on the other contact)", "SB175 contact with its stud"], {"j3_ct": (R.STEEL, 0.6, 1)}, gap=9, zc=266, dist=270, r=13)
joint("11k_node_C", "Second inverter − lead on the tapped ear of the − rail", b.NODE_C, [("rail", ["bus_mod_neg"], 0), ("lug", ["lug_neg_inv_b"], 0), ("w", ["washer_nodeC"], 0), ("s", ["screw_nodeC"], 0)],
      ["− rail, tapped M4", "Inverter − lead, second ring", "Spring washer", "M4 × 6 screw"], {}, gap=8, zc=267, dist=170, r=13)

# ---- 12, 13 module
def flexname(M):
    for i, q in enumerate(t.tap_pts()): M[f"tap_{i + 1}"] = near(M["screws_tap"], (*q, t.Z_COP))
    M.pop("screws_tap")
BMAT["tap_"] = (R.STEEL, 0.6, 1)
BMAT["bs2151_fuse"] = BMAT["bs5191_fuse"] = ("#E4DCC6", 0.3, 1)
MODN = [n for n in MODX if n != "flex_ccs"]
pic("12a_module", "The finished cell module: bars, flex, deck-1 standoffs and LED-board standoffs", MODN, CLAMP, view=(0.55, -1.0, 0.75), focal=(0, 0, 130), dist=800,
    labels=[("bus_pack_pos", "Pack + bar"), ("bus_pack_neg", "Pack − bar"), ("bus_B", "Bar B"), ("bus_A", "Bar A"), ("bus_C", "Bar A, turned"), ("flex_up", "Flex, tail taped upright"), ("so_deck1", "Deck-1 standoff, 4"), ("panel_standoffs", "LED-board standoff, 4"),
            ("bolt_nodeA", "M8 bolt, node A"), ("bolt_5191", "M10 bolt for the 5191")])
pic("12b_flex_screws", "The flex on the bars: five sense screws, from above", ["flex_ccs", "tap_*"], CLAMP + SERIES + PACKB + ["screws_term", "so_deck1", "bolt_nodeA", "bolt_5191"], make=flexname, view=TOP, focal=(1, 0, 200), dist=640,
    sub="Rear is left, front is right. The flex tail runs up at the rear.", labels=[(f"tap_{i}", f"Sense screw {i}") for i in range(1, 6)] + [("flex_ccs", "Flex")])
UP = {n: (0, 0, 260) for n in MODULE}
pic("13a_module_lowered", "The module goes straight down between the parked plates", MODN + CLAMP, WALLS + WALLPE + FPL + RPL + ["park_*", "wood"], make=stand, move={**PARK, **PARK_R, **UP},
    view=(0.8, -1.2, 0.5), focal=(5, 0, 260), dist=1500, labels=[("module_endplates", "Module"), ("body_half_A", "Body half A"), ("plate_front", "Front plate, parked"), ("plate_rear", "Rear plate, parked"), ("wood", "Wood block")])
pic("13b_hold_down", "Four hold-down screws from below, up into the captive nuts of the end plates", ["screws_hold"], ["body_half_A", "body_half_B", "wood"], make=stand, view=(0.5, -0.9, -1.0), focal=(5, 0, 0), dist=850,
    move={"screws_hold": (0, 0, -30)}, labels=[("screws_hold", "M4 × 20, 4 in all"), ("wood", "Wood block"), ("body_half_A", "Body half A"), ("body_half_B", "Body half B")], sub="Seen from below. The screws are drawn 30 mm out. Plates not drawn.")
pic("13c_rear_plate_home", "Rear plate home on its seven screws", RPL + ["screws_rear", "flex_strip"], WALLS + MODN + CLAMP, view=(-1.0, -0.6, 0.35), focal=(-20, 0, 165), dist=1050,
    labels=[("screws_rear", "M4 plate screw, 7"), ("plate_rear", "Rear plate"), ("flex_up", "Flex tail, upright")])

# ---- 14, 15 deck 1
D1L = ["w_p1a", "w_p2"]
pic("14a_deck1_rear", "Deck 1 on the bench, from the rear: charger, posts, bay standoffs, charger leads", D1M + D1L, view=(-1.0, -0.85, 0.75), focal=(0, 0, 235), dist=640, sub="The two leads are drawn in their final shape.",
    labels=[("deck1", "Deck 1"), ("charger", "Charger"), ("term_chg_tb", "Charger terminal block"), ("w_p1a", "Charger + lead (P1a)"), ("w_p2", "Charger − lead (P2)"), ("bay_standoffs", "Bay standoff, 5"), ("posts_d2", "Deck-2 post, 4"),
            ("chg_brackets", "Charger bracket, 2"), ("chg_pads", "Rubber dome, 2")])
pic("14b_deck1_front", "Deck 1 on the bench, from the front: mains plug and rocker switch of the charger", D1M, view=(1.0, 0.75, 0.6), focal=(20, 10, 235), dist=600, sub="The three mains wires of the plug are not drawn.",
    labels=[("plug_c13", "Right-angle C13, stays in for good"), ("term_chg_switch", "Rocker switch, on I"), ("posts_d2", "Deck-2 post"), ("charger", "Charger"), ("deck1", "Deck 1")])
def mk14c(M):
    pass
pic("14c_deck1_below", "Deck 1 from below: which screw holds what", D1M, view=BELOW, focal=(0, 0, 215), dist=640, sub="Rear is left, front is right. The −y edge is up.",
    labels=[("screws_bay_bot", "Bay standoff screw, 5"), ("screws_d2_bot", "Deck-2 post screw, 4"), ("screws_chg", "Charger bracket screw, 2"), ("deck1", "Deck 1")])
SHELL = WALLS + WALLPE + ["plate_rear"] + RPE + ["screws_rear", "flex_strip"]
PF = {n: (PK, 0, 0) for n in FPL}
INP = dict(view=(-0.25, -0.75, 1.15), focal=(5, 0, 215), dist=900)
pic("15_deck1_in_place", "Deck 1 in the pack, on the four standoffs", D1M + D1L + ["screws_deck1"], SHELL + FPL + MODN + CLAMP, move=PF, sub="Grey: already in place. The front plate is still parked; its spacers are not drawn.", **INP,
    labels=[("screws_deck1", "Deck-1 screw, 4"), ("deck1", "Deck 1"), ("charger", "Charger"), ("bus_pack_neg", "Pack − bar, live"), ("bus_pack_pos", "Pack + bar, live"), ("flex_up", "Flex tail, upright"), ("plate_front", "Front plate, parked")])

# ---- 16, 17 front
pic("16_led_board", "LED board, four spacers, diffuser, four screws, in front of the module", ["ledboard_*", "panel_spacers", "diffuser_f", "screws_panelmount"], CLAMP + ["panel_standoffs"], view=(1.0, -1.1, 0.35), focal=(230, 0, 150), dist=1000,
    move={"ledboard_*": (45, 0, 0), "panel_spacers": (85, 0, 0), "diffuser_f": (125, 0, 0), "screws_panelmount": (170, 0, 0)}, col={"ledboard_f": ("#1E5A3A", 0.2, 1)}, sub="Pulled apart toward the front. The LEDs are not drawn; the shell is hidden.",
    labels=[("ledboard_f", "LED board"), ("panel_spacers", "3 mm spacer, 4"), ("diffuser_f", "Diffuser"), ("screws_panelmount", "M3 × 12 screw, 4"), ("panel_standoffs", "Standoff"), ("ledboard_hdr", "LED plug socket, on the back")])
pic("17a_front_plate_on", "Front plate home on its seven screws, rubber feet on the legs", FPL + ["screws_front", "feet"], SHELL + D1M + MODN + CLAMP + ["ledboard_*", "diffuser_f"], view=(1.0, -0.6, 0.35), focal=(20, 0, 165), dist=1050,
    labels=[("screws_front", "M4 plate screw, 7"), ("plate_front", "Front plate"), ("feet", "Rubber foot, 4")])
pic("17b_front_jumper_route", "The wall jumper inside the front +y corner: one open curve, no sharp bend", ["w_pe_bf"] + FPE + ["pe_ring_BF", "pe_nut_BF", "w_pe_brl_BF"], ["plate_front", "body_half_B", "diffuser_f", "ledboard_f"], view=(-1.0, -0.9, 0.35),
    focal=(158, 66, 304), dist=210, labels=[("w_pe_bf", "Wall jumper"), ("w_pe_brl_F2", "Ring on the front plate"), ("w_pe_brl_BF", "Ring on the wall"), ("pe_nut_F", "Front stud")], sub="Seen from inside the pack.")

# ---- 18 bay in place
pic("18_bay_in_place", "Power bay in the pack with its fuses, node-A nut and the 5191 block", BAYALL, SHELL + FPL + ["ledboard_*", "diffuser_f"] + D1M + MODN + CLAMP + D1L, view=(0.0, -0.45, 1.0), focal=(3, -20, 260), dist=640,
    sub="The 5191 block stays without its 250 A fuse until step 15.",
    labels=[("bs2151_fuse_0_body", "50 A fuse (inverter)"), ("bs2151_fuse_1_body", "30 A fuse (charger)"), ("bs5191_body", "5191 block, 250 A fuse comes later"), ("nut_nodeA", "Node-A nut"), ("ring_neg_gnd", "GND ring"), ("shunt_bar", "Shunt"),
            ("sb175_housing", "SB175"), ("contactor", "Contactor"), ("screws_bay_top", "Bay screw, 5")])

# ---- 19, 20 deck 2 and relay
def mk19(M):
    split(M, "bms_posts", "bms_postlow", (-200, 200, -100, 100, 0, 1))if False else None
pic("19a_deck2_exploded", "Deck 2 module, pulled apart: spacers, inverter, posts, BMS board", D2M, view=(-0.8, -1.0, 0.55), focal=(0, 15, 335), dist=800,
    move={"spacers_inv": (0, 0, 18), "inverter_nts400p": (0, 0, 45), "plug_cn100": (0, 0, 45), "plug_cn301": (0, 0, 45), "screws_inv": (0, 0, 80), "bms_*": (0, 0, 110), "bms_posts": (0, 0, 0), "screws_bms": (0, 0, 130), "screws_bms_bot": (0, 0, -20)},
    labels=[("deck2", "Deck 2"), ("spacers_inv", "3 mm spacer, 4"), ("inverter", "Inverter"), ("screws_inv", "M3 × 8 screw, 4"), ("bms_posts", "45 mm post, 4"), ("bms_pcb", "BMS board"), ("screws_bms", "Nylon M3 × 8, 3"), ("screws_bms_bot", "Post screw from below, 4")])
pic("19b_deck2_module", "Deck 2 module, ready to lower", D2M, view=(-0.9, -1.0, 0.55), focal=(0, 15, 300), dist=640,
    labels=[("deck2", "Deck 2"), ("inverter", "Inverter"), ("bms_posts", "45 mm post"), ("bms_pcb", "BMS board"), ("plug_cn301", "Remote plug, CN301"), ("plug_cn100", "Fan plug, CN100")])
pic("19c_deck2_in_place", "Deck 2 in the pack, charger relay beside the inverter", D2M + RELAY + ["screws_d2_top"], SHELL + FPL + ["ledboard_*", "diffuser_f"] + D1M + MODN + CLAMP + BAYALL, view=(-0.35, -0.7, 1.15), focal=(0, 0, 270), dist=780,
    labels=[("bms_pcb", "BMS board"), ("relay_body", "Charger relay"), ("screws_d2_top", "Deck-2 screw, 3"), ("deck2", "Deck 2"), ("inverter", "Inverter"), ("sb175_housing", "SB175"), ("contactor", "Contactor")])
RT = [("relay_tab_30", "30 (lowest)"), ("relay_tab_87", "87 (highest)"), ("relay_tab_85", "85 (toward the rear)"), ("relay_tab_86", "86 (toward the front)")]
pic("20a_relay_pins", "Charger relay on its side: the four pins, seen from the +y side", RELAY, ["deck2", "posts_d2", "deck1"], view=(0.25, 1.0, 0.3), focal=(-132, 34, 291), dist=150, sub="Front of the pack is left, rear is right. ⚠ Check 85 and 86 against the numbers on the relay.",
    labels=RT + [("relay_body", "Relay"), ("deck2", "Deck 2")])
pic("20b_relay_leads", "Charger relay with its four push-ons and the post screw", RELAY + ["plug_relay_*", "w_p1a", "w_p1b", "w_h3_relay_85", "w_h3_relay_86", "w_h5_acsense_a"], ["deck2", "posts_d2", "deck1", "charger_npb360", "term_chg_tb"], view=(-0.9, 0.75, 0.75), focal=(-128, 36, 290), dist=250,
    labels=[("plug_relay_30", "30: charger + (P1a) and sense wire"), ("plug_relay_87", "87: to the 30 A fuse (P1b)"), ("plug_relay_85", "85: coil"), ("plug_relay_86", "86: coil"), ("relay_body", "Relay"), ("screws_relay", "M4 × 12, through the ear")])

# ---- 21 fan
pic("21a_fan_inside", "Fan on the inside of the rear plate, with the earth jumpers", ["fan_8015", "w_pe_la", "w_pe_lb", "w_h2b_chassis"], ["plate_rear", "flex_strip", "flex_ccs"] + RPE + WALLPE, view=(1.0, -0.35, 0.4), focal=(-155, 0, 275), dist=400,
    sub="Walls, module and decks are hidden.", clip=((0, 0, -1), (0, 0, 205), ("plate_rear", "flex_ccs", "flex_strip")),
    labels=[("fan_8015", "80 mm fan, blows into the pack"), ("w_pe_la", "Jumper to body A"), ("w_pe_lb", "Jumper to body B, under the flex"), ("w_h2b_chassis", "Chassis lead to the BMS"), ("flex_ccs", "Flex tail")])
pic("21b_fan_screws", "Four fan screws from outside, through the rear plate", ["screws_fan"], ["plate_rear", "screws_rear", "fan_8015"], view=(-1.0, -0.6, 0.3), focal=(-175, 0, 265), dist=420, move={"screws_fan": (-25, 0, 0)},
    labels=[("screws_fan", "M5 × 10 screw, 4"), ("screws_rear", "Plate screw"), ("plate_rear", "Rear plate")], sub="The fan screws are drawn 25 mm out.")

# ---- 22 lead routes
BASE = ["module_endplates", "deck1", "charger_npb360", "term_chg_tb", "deck2", "inverter_nts400p", "posts_d2", "fan_8015"] + BAYALL + RELAY
pic("22a_charger_leads", "Charger leads: terminal block to relay, relay to the 30 A fuse, − to node B", CHG_L, BASE, view=(-0.55, -0.7, 1.0), focal=(-35, -5, 265), dist=560, sub="Grey: already in place. BMS board and shell hidden.",
    labels=[("w_p1a", "P1a: charger + to relay 30"), ("w_p1b", "P1b: relay 87 to the 30 A fuse"), ("w_p2", "P2: charger − to node B"), ("lug_neg_chg", "P2 ring, bottom of node B"), ("lug_pos_chg", "P1b ring"), ("term_chg_tb", "Charger terminals")])
pic("22b_inverter_leads", "Inverter leads: two + wires to the 50 A fuse, two − wires to the − rail", INV_L + ["ring_pos_load", "w_ring_load"], BASE + ["lug_neg_chg"], view=(-0.45, -0.8, 1.0), focal=(-40, -25, 270), dist=440, sub="Grey: already in place. BMS board and shell hidden.",
    labels=[("w_p3", "+ wire, lower socket"), ("w_p3b", "+ wire, upper socket"), ("w_p4", "− wire, lower socket"), ("w_p4b", "− wire, upper socket"), ("lug_neg_inv_b", "Ring on the M4 screw"), ("lug_neg_inv", "Ring on node B, top"), ("nut_2151_inv", "50 A fuse nut"), ("plug_pp45_pos", "Red sockets"), ("plug_pp45_neg", "Black sockets")])
SB = BASE + ["bms_*"]
pic("22c_signal_leads_front", "Signal leads on the −y edge of the BMS board: J2, J3, J4, J5", ["w_h1_shunt", "w_h2_*", "w_h3_coil", "w_h4_led", "ring_pos_bplus", "w_ring_bplus", "ring_pos_load", "w_ring_load", "ring_neg_gnd", "w_ring_gnd", "plug_j2", "plug_j3", "plug_j4", "plug_j5", "plug_led"],
    [n for n in SB if n != "ring_neg_gnd"] + ["ledboard_*", "strap_main"] + F5191, view=(0.1, -0.8, 1.0), focal=(5, -30, 290), dist=560, sub="Grey: already in place. Shell and power leads hidden.",
    labels=[("w_h1_shunt", "Shunt lead, J2"), ("w_h2_gnd", "GND, J3"), ("w_h2_bplus_a", "B+, J3"), ("w_h2_load_a", "LOAD+, J3"), ("w_h3_coil", "Contactor coil, J4"), ("w_h4_led", "LED link, J5")])
pic("22d_signal_leads_rear", "Signal leads at the rear and the +y edge: J6, J7, J8, chassis, fan, antenna", ["w_h3_relay_85", "w_h3_relay_86", "w_h5_acsense_a", "w_h3_cn301", "w_h4_btn", "w_h6_fan", "w_h2b_chassis", "w_h7_coax", "ring_chassis_bms", "w_ring_chassis_bms", "screws_h201", "plug_j6", "plug_j7", "plug_j8", "plug_cn301", "plug_cn100"],
    [n for n in SB if n != "bms_hdr_j8"], view=(-0.7, 0.55, 1.0), focal=(-40, 5, 300), dist=560, sub="Grey: already in place. Shell and power leads hidden.",
    labels=[("w_h3_relay_85", "Relay 85, J6"), ("w_h3_relay_86", "Relay 86, J6"), ("w_h5_acsense_a", "Sense wire, relay 30, J6"), ("w_h3_cn301", "Inverter remote, J7"), ("w_h4_btn", "Button lead, J8"), ("w_h2b_chassis", "Chassis lead"), ("w_h7_coax", "Antenna coax"), ("w_h6_fan", "Fan lead")])
EARTH = ["w_pe_bf", "w_pe_la", "w_pe_lb", "w_a3_pe_ch", "w_a3_pe_in", "w_a3_pe_out", "w_a1_pe"] + FPE + RPE + WALLPE + ["lid_pe_*"]
pic("22e_earth_leads", "Earth leads: plates, body walls and the lid's earth stud", EARTH, ["plate_front", "plate_rear", "body_half_B", "panel_inlet_iec_c14", "panel_outlet_*"], view=(-0.35, -1.0, 0.75), focal=(5, 10, 300), dist=640,
    clip=((0, 0, -1), (0, 0, 270), ("plate_front", "plate_rear", "body_half_B")), sub="Body half A, lid, module and decks are hidden. Drawn above z 270 mm only.",
    labels=[("w_pe_bf", "Jumper, front plate to body B"), ("w_pe_la", "Jumper, rear plate to body A"), ("w_pe_lb", "Jumper, rear plate to body B"), ("w_a3_pe_ch", "Chassis lead, front stud to lid stud"), ("lid_pe_nut", "Lid earth stud, four rings"), ("panel_inlet", "Inlet"), ("panel_outlet_nema515", "Outlet")])
pic("22f_mains_leads", "Mains leads: charger to inlet, inverter to outlet", ["w_a1_ac_in", "w_a1_ac_rib", "w_a1_pe", "w_a2_*", "plug_c13", "plug_cn500", "panel_inlet_iec_c14", "panel_outlet_*"], BASE, view=(1.0, 0.85, 0.6), focal=(110, 35, 285), dist=380,
    sub="Lid, BMS board and shell are hidden.", col={"panel_inlet_iec_c14": ("#4A4A50", 0.3, 1), "panel_outlet_nema515": ("#4A4A50", 0.3, 1)},
    labels=[("w_a1_ac_in", "Charger mains lead"), ("plug_c13", "C13 in the charger"), ("w_a2_ac_out", "Outlet lead"), ("plug_cn500", "CN500 on the inverter"), ("panel_inlet", "Inlet"), ("panel_outlet_nema515", "Outlet")])

# ---- 23 BMS connectors
pic("23_bms_connectors", "BMS board from above: J1 to J8", ["bms_*", "plug_j*", "screws_bms", "screws_h201"], ["deck2", "relay_*"], view=TOP, focal=(0, 12, 325), dist=440, size=(1920, 1000), sub="Rear is left, front is right. The −y edge is down.",
    labels=[("bms_hdr_j1", "J1 flex, last of all"), ("plug_j2", "J2 shunt"), ("plug_j3", "J3 B+, LOAD+, GND"), ("plug_j4", "J4 contactor coil"), ("plug_j5", "J5 LED link"), ("plug_j6", "J6 relay"), ("plug_j7", "J7 inverter remote"), ("plug_j8", "J8 button"), ("bms_usbc", "USB-C, bench only"),
            ("screws_h201", "Metal screw with the chassis ring")])

# ---- 24 strap and main fuse
SM = ["strap_main", "ring_pos_bplus", "w_ring_bplus", "nut_strap_top", "nut_foot", "hw_foot_disc"] + F5191
pic("24a_main_fuse_strap", "Main fuse, Z-strap and B+ ring in place", SM, ["deck1", "contactor_gv141bax", "g10_bay", "bus_mod_*", "bus_pack_pos", "bolt_foot"] + B5191, view=(0.9, -0.55, 0.65), focal=(130, 10, 268), dist=230, sub="Grey: already in place. Shell and front boards hidden.",
    labels=[("bs5191_fuse_0_body", "250 A fuse"), ("strap_main", "Z-strap"), ("w_ring_bplus", "B+ ring, sleeve toward −y"), ("nut_strap_top", "Top nut"), ("nut_foot", "Foot nut"), ("contactor", "Contactor"), ("bus_mod_in", "In-bar")])
pic("24b_main_fuse_order", "Main fuse stud and strap foot, pulled apart: fuse, strap, B+ ring, nut", SM, ["deck1", "contactor_gv141bax", "g10_bay", "bus_mod_*", "bus_pack_pos", "bolt_foot"] + B5191, view=(0.9, -0.55, 0.5), focal=(130, 10, 290), dist=300, sub="Grey: already in place. Shell and front boards hidden.",
    move={"bs5191_fuse_*": (0, 0, 22), "strap_main": (0, 0, 40), "ring_pos_bplus": (0, 0, 56), "w_ring_bplus": (0, 0, 56), "nut_strap_top": (0, 0, 72), "hw_foot_disc": (0, 0, 52), "nut_foot": (0, 0, 62)},
    labels=[("bs5191_fuse_0_body", "1. 250 A fuse"), ("strap_main", "2. Z-strap"), ("ring_pos_bplus", "3. B+ ring"), ("nut_strap_top", "4. Top nut"), ("hw_foot_disc", "Spring washer, foot"), ("nut_foot", "Foot nut")])

# ---- 25, 26 lid
LIDW = ["w_a3_pe_in", "w_a3_pe_out", "w_a1_pe"]
pic("25a_lid_inside", "Lid from inside, front edge right: every part that stays on it", LID + LIDW, view=(0.0, -0.45, -1.0), focal=(5, 0, 330), dist=640, sub="Seen from below: the −y edge is up. Leads that cross to the pack are not drawn.",
    col={"panel_inlet_iec_c14": ("#4A4A50", 0.3, 1), "panel_outlet_nema515": ("#4A4A50", 0.3, 1), "panel_pushbutton": ("#8A8D93", 0.5, 1)},
    labels=[("panel_inlet", "Inlet"), ("panel_outlet_nema515", "Outlet"), ("lid_pe_nut", "Earth stud"), ("panel_pushbutton", "Wake button"), ("ant_bulkhead", "Antenna jack"), ("lid", "Lid")])
pic("25b_lid_corner", "Front corner of the lid from inside: inlet, outlet lugs and earth stud", LID + LIDW + ["w_a2_l", "w_a2_n", "w_a2_fg"], view=(-0.75, -0.5, -0.9), focal=(152, 28, 322), dist=200, sub="Seen from below and behind.",
    col={"panel_inlet_iec_c14": ("#4A4A50", 0.3, 1), "panel_outlet_nema515": ("#4A4A50", 0.3, 1)},
    labels=[("panel_inlet", "Inlet"), ("panel_outlet_nema515", "Outlet"), ("panel_outlet_hs_l", "L lug under heat-shrink"), ("panel_outlet_hs_n", "N lug under heat-shrink"), ("w_a2_fg", "G lug lead"), ("lid_pe_nut", "Splice nut"), ("lid_pe_barrel", "Splice sleeve")])
def mk26(M):
    dx, zt = 2 * (t.XF + t.PT) - (t.XF + t.PT - M["lid"].bounds[1]) + 1.0, t.PZ1 + 7.0
    for n in sel(M, LID):
        m = M[n].copy(); p = m.points; p[:, 0] = dx - p[:, 0]; p[:, 2] = zt + t.H - p[:, 2]; m.points = p; M[n] = m
    q = M["lid"].bounds; zb = t.PZ0 - 1.6
    M["box_park"] = bx(q[0] + 8, q[1] - 15, -80, 80, zb, zt - 7.0)
    M["card"] = bx(t.XR + 3, t.XF - 3, -84, 84, t.H + 5, t.H + 8)
pic("26_lid_parked", "Lid upside down on a box as high as the pack, its front edge against the front plate", LID + ["box_park", "card"], WALLS + ["plate_front", "plate_rear", "screws_front", "screws_rear", "feet"], make=mk26, view=(0.45, -1.2, 0.75), focal=(180, 0, 210), dist=1500,
    sub="Box and cardboard are approximate. The mains and earth leads are not drawn.",
    labels=[("lid", "Lid, inside up"), ("box_park", "Steady box"), ("card", "Dry cardboard over the open top"), ("plate_front", "Front plate"), ("panel_inlet", "Inlet"), ("panel_outlet_nema515", "Outlet")])

# ------------------------------------------------ run
def cp(M): return {n: m.copy() for n, m in M.items()}
def run(name, M0):
    from PIL import Image
    P = PICS[name]; M = cp(M0)
    if name.startswith("11h"):
        M["strap_foot"] = cutbox(M["strap_main"], (100, 160, -30, 1.0, 200, 256.5))
    if P["make"]: P["make"](M)
    new = sel(M, P["new"]); done = [n for n in sel(M, P["done"]) if n not in new]
    for k in P["new"] + P["done"]:
        if not sel(M, [k]): print(f"NOTE {name}: nothing called {k}")
    S = {n: M[n] for n in new + done}
    for n in S:                                                        # exact name first, then the longest prefix
        k = max((k for k in P["move"] if n == k or (k.endswith("*") and n.startswith(k[:-1]))), key=lambda k: (n == k, len(k)), default=None)
        if k: S[n] = S[n].translate(P["move"][k], inplace=False)
    if P["clip"]:
        nn, oo, names = P["clip"]
        for n in S:
            if n in names: S[n] = S[n].clip(normal=nn, origin=oo, invert=True).extract_surface().triangulate()
    r = 0.00033 * P["dist"]; E = []
    for n, m in S.items():
        if n.startswith(("w_", "plate", "body_half", "lid", "deck", "out_", "sign", "hole_", "disc_", "screws", "flex")) or m.n_cells > 9000: continue
        e = m.extract_feature_edges(28, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
        if e.n_cells: E.append(e.tube(radius=r, n_sides=4).triangulate())
    if E: S["edge_all"] = pv.merge(E)
    dset = set(done); v = np.array(P["view"], float); cam = np.array(P["focal"], float) + v * P["dist"]
    for n in list(S):                                                  # a label needs 8 % of its mesh in view: give it only the faces that look at the camera
        if any(n.startswith(k) for k, _ in P["labels"]):
            m = S[n].triangulate(); q = m.compute_normals(cell_normals=True, point_normals=False, consistent_normals=False, auto_orient_normals=False)
            f = np.einsum("ij,ij->i", q.cell_data["Normals"], cam - q.cell_centers().points) > 0
            if f.any() and not f.all():
                S[n] = m.extract_cells(np.where(f)[0]).extract_surface(); S["~" + n] = m.extract_cells(np.where(~f)[0]).extract_surface()
    def mat(n):
        n = n.lstrip("~")
        k = max((k for k in BMAT if n.startswith(k)), key=len, default=None)
        c = P["col"].get(n) or (BMAT[k] if k else R_MAT(n))
        if n in dset:
            v = 0.72 * hexrgb("#7E8187") + 0.28 * hexrgb(c[0]); c = ("#%02X%02X%02X" % tuple(int(q) for q in v), 0.1, c[2])
        return c
    R.mat = mat; R.LABELS = P["labels"]; f = f"bp_{name}.png"
    R.shot(f, P["title"], S, view=P["view"], focal=P["focal"], dist=P["dist"], zoom=P["zoom"], size=P["size"], labels=bool(P["labels"]), sub=P["sub"])
    im = Image.open(os.path.join(R.IMG, f)).convert("RGB"); im = im.resize((1600, round(1600 * im.size[1] / im.size[0])), Image.LANCZOS)
    g = os.path.join(FIG, "cad_" + name + ".png"); im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(g, optimize=True)
    print(f"== {name}: {im.size}, {os.path.getsize(g) // 1000} kB", flush=True)
R_MAT = R.mat

if __name__ == "__main__":
    want = sys.argv[1:]; names = [n for n in PICS if not want or any(n == w or n.startswith(w) for w in want)]
    M0 = prep(R.load())
    for n in names:
        try: run(n, M0)
        except Exception:
            import traceback; print(f"!! {n} failed"); traceback.print_exc()
