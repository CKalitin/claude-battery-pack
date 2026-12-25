"""Feature register (MB-34, review-frontstack MAJOR 2): every hole, slot and cut-out on every SendCutSend part has a written PURPOSE, the
MATE that uses it (a model part that must pass through or sit in it) or a stated clearance purpose, the ACTIVE part it depends on (light
source, antenna, fan, ...), an OWNER and the REQUIREMENT row. The check fails when
  - a feature on a part matches no register row (orphan: geometry whose purpose was deleted elsewhere, like the 309 blank holes);
  - a row's count differs from the features found;
  - a mate is missing from the model, or does not reach into the feature (probe along the hole axis / through the cut-out centre);
  - an active part is missing or does not line up (KiCad LED behind every pixel hole, one hole without an LED (MB-57), the antenna
    pigtail in its bulkhead hole with its coax ending at the BMS U.FL, the fan behind the fan grid).
Positive controls (must FAIL, printed at the end): the old charge pipe slot at z 303.4 with pipe_f (no light source since tower17), and the
a hole on an unlit text node, a charge-row hole left out, and an un-insulated antenna bulkhead.
Inputs: the model (tower17.build, harness on) for hole axes and cut-out loops, the STLs in out_tower17/stl for mate probing (run after
run_tower17.py --export), pcb's lanes/pcb/led/hw/led.kicad_pcb for LED positions (independent of the model), harness17_paths.json.
Run: ~/.venvs/cad/bin/python cad/features17.py   [--dump: list every feature with the parts its axis meets, no verdict]"""
import glob, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tower17 as t
from build123d import GeomType, Plane, section

STL = os.path.join(HERE, "out_tower17", "stl")
KICAD = os.path.join(HERE, "..", "lanes", "pcb", "led", "revc", "led.kicad_pcb")   # LED REV C, 617 LEDs (MB-34)

# SCS part -> model key (one solid of a multi-solid key where the cart buys one part number twice)
SCS = {"body_half_A": "body_half_A", "body_half_B": "body_half_B", "lid": "lid", "plate_front": "plate_front", "plate_rear": "plate_rear",
       "module_endplate": "module_endplates", "deck1": "deck1", "deck2": "deck2", "g10_bay": "g10_bay", "g10_key": "g10_key", "g10_floor": "g10_floor",
       "chg_bracket": "chg_brackets", "diffuser_f": "diffuser_f", "mylar_cap": "mylar_cap", "mylar_spacer": "g10_spacers",
       "bus_A": "bus_A", "bus_B": "bus_B", "bus_C": "bus_C", "bus_mod_in": "bus_mod_in", "bus_mod_neg": "bus_mod_neg", "bus_mod_pos": "bus_mod_pos",
       "bus_pack_neg": "bus_pack_neg", "bus_pack_pos": "bus_pack_pos", "strap_main": "strap_main"}

# ---------------------------------------------------------------- independent sources
def kicad_pixels():
    """LED centres from pcb's KiCad board (independent of tower17's grid), placed in model (y, z) by the board's 4 mounting holes H1-H4,
    which sit on the end-plate standoff taps (tower17.panel_screw_yz, a mechanical interface). Anchoring on the holes, not on the LED set,
    means a one-pitch parity slip in the model's pixel holes shows up as 'no LED behind hole'."""
    s = open(KICAD).read()
    P = np.array([[float(v) for v in re.search(r"\(at ([-\d.]+) ([-\d.]+)", s[m.end():m.end() + 800]).groups()]
                  for m in re.finditer(r'\(footprint "led:IN-PI20TAT"', s)])
    H = []
    for m in re.finditer(r'\(footprint "[^"]*"', s):
        blk = s[m.end():m.end() + 1500]; ref = re.search(r'"Reference" "(H\d)"', blk)
        if ref: H.append([float(v) for v in re.search(r"\(at ([-\d.]+) ([-\d.]+)", blk).groups()])
    H = np.array(H); assert len(H) == 4, "LED board: expected 4 mounting holes H1-H4"
    M = np.array(t.panel_screw_yz())
    off = M.mean(0) - np.c_[H[:, 0], -H[:, 1]].mean(0)
    hk = np.c_[H[:, 0], -H[:, 1]] + off
    assert max(np.min(np.hypot(M[:, 0] - a, M[:, 1] - b)) for a, b in hk) < 0.05, "LED board holes do not match the standoff pattern"
    return np.c_[P[:, 0], -P[:, 1]] + off

# ---------------------------------------------------------------- model features
def holes(solid):
    """Round through-holes: inner cylindrical faces grouped by axis line, radius and axial position; a group counts only when its faces
    sweep >= 340 deg (slot ends, outline arcs and copper bend faces are partial cylinders) -> list of (d, centre(3), axis(3))."""
    G = []
    for f in solid.faces():
        if f.geom_type != GeomType.CYLINDER: continue
        try:
            ax = f.axis_of_rotation
        except Exception:
            continue
        p0 = np.array(tuple(ax.position)); d = np.array(tuple(ax.direction)); d /= np.linalg.norm(d)
        V = np.array([tuple(v) for v in f.vertices()]) if f.vertices() else None
        pt = np.array(tuple(f.center())); n = np.array(tuple(f.normal_at(f.center())))
        radial = pt - (p0 + d * float((pt - p0) @ d)); r = float(np.linalg.norm(radial))
        if r < 0.5 or r > 15 or float(radial @ n) >= 0: continue          # boss / round edge, not a hole
        s_ = (V - p0) @ d if V is not None and len(V) else np.array([float((pt - p0) @ d)])
        L = max(float(s_.max() - s_.min()), 1e-6); th = f.area / (r * L)
        c = p0 + d * float((s_.max() + s_.min()) / 2)
        for g in G:
            if abs(g["d"] - 2 * r) < 0.02 and abs(abs(float(g["a"] @ d)) - 1) < 1e-4 and np.linalg.norm(np.cross(c - g["c"], d)) < 0.05 and abs(float((c - g["c"]) @ d)) < 3.0:
                g["th"] += th; break
        else:
            G.append(dict(d=round(2 * r, 3), c=c, a=d, th=th))
    return [(g["d"], g["c"], g["a"]) for g in G if g["th"] >= math.radians(340)]

def cutouts(solid, normal):
    """Non-round inner loops of a flat part's mid-section: list of (w, h, centre(3)) in model coordinates."""
    bb = solid.bounding_box()
    ax = {"x": 0, "y": 1, "z": 2}[normal]; mid = [(bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, (bb.min.Z + bb.max.Z) / 2][ax]
    pl = {"x": Plane.YZ.offset(mid), "z": Plane.XY.offset(mid), "y": Plane.XZ.offset(-mid)}[normal]
    out = []
    for fc in section(solid, section_by=pl).faces():
        for w in fc.inner_wires():
            if len(w.edges()) == 1 and w.edges()[0].geom_type == GeomType.CIRCLE: continue
            if all(e.geom_type == GeomType.CIRCLE for e in w.edges()) and len(w.edges()) <= 2: continue
            b = w.bounding_box(); c = np.array([(b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2, (b.min.Z + b.max.Z) / 2])
            dims = sorted([b.max.X - b.min.X, b.max.Y - b.min.Y, b.max.Z - b.min.Z], reverse=True)
            out.append((round(dims[0], 1), round(dims[1], 1), c))
    return out

# ---------------------------------------------------------------- STL probe
_M = {}
def mesh(n):
    import pyvista as pv
    if n not in _M: _M[n] = pv.read(os.path.join(STL, n + ".stl"))
    return _M[n]
NAMES = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(STL, "*.stl")))
BB = {}
def bbox(n):
    if n not in BB: BB[n] = np.array(mesh(n).bounds).reshape(3, 2)
    return BB[n]

def axis_hits(c, d, r, L=14.0, names=None, self_=None):
    """Model parts with material inside the cylinder (axis c + s d, |s| <= L, radius r): name -> min radial distance."""
    import pyvista as pv
    s = np.linspace(-L, L, 57); q = c[None] + s[:, None] * d[None]
    lo, hi = q.min(0) - r - 1, q.max(0) + r + 1; out = {}
    for n in names or NAMES:
        if self_ and n == self_: continue
        b = bbox(n)
        if (b[:, 1] < lo).any() or (b[:, 0] > hi).any(): continue
        m = mesh(n); P = np.asarray(m.points)
        k = ((P > lo) & (P < hi)).all(1)
        dist = np.abs(pv.PolyData(q).compute_implicit_distance(m)["implicit_distance"])
        inside = pv.PolyData(q).compute_implicit_distance(m)["implicit_distance"] < 0
        dm = 0.0 if inside.any() else float(dist.min())
        if k.any():
            Pk = P[k] - c; ax = Pk @ d; rad = np.linalg.norm(Pk - ax[:, None] * d[None], axis=1); sel = np.abs(ax) <= L
            if sel.any(): dm = min(dm, float(rad[sel].min()))
        if dm <= r: out[n] = round(dm, 2)
    return out

# ---------------------------------------------------------------- register
# A row: (part, kind, test, purpose, mate, active, owner, req). kind 'h' = round hole with diameter test (lo, hi), 'c' = cut-out with
# (w, h) ± 0.6; test(centre, axis) -> bool selects the features of this row by position (None = all of that size); mate = tuple of model
# part prefixes, at least one must reach into EVERY feature of the row, or a string "clear: <reason>" when the feature is a clearance or
# a look; active = None or a function(features) -> list of failure strings.
def at_yz(yz, tol=0.1):
    return lambda c, a: any(abs(c[1] - y) < tol and abs(c[2] - z) < tol for y, z in yz)
def at_xy(xy, tol=0.1):
    return lambda c, a: any(abs(c[0] - x) < tol and abs(c[1] - y) < tol for x, y in xy)
def ztop(z0):
    return lambda c, a: c[2] > z0

KPX = None
def act_pixels(F):
    """MB-57: every pixel hole sits on an LED node of spec/c2_front_nodes.json and on a KiCad LED (0.3 mm), every LED has its own hole, and exactly
    one hole, tower17.NO_LED_KJ, has no LED. The white diffuser is behind every hole."""
    bad = []; allN = np.vstack([C2M, C2S]); y0, z0 = t.node(*t.NO_LED_KJ)
    blind = [f for f in F if math.hypot(f[1][1] - y0, f[1][2] - z0) < 0.3]; lit = [f for f in F if not math.hypot(f[1][1] - y0, f[1][2] - z0) < 0.3]
    if len(blind) != 1: bad.append(f"{len(blind)} holes at the no-LED node {t.NO_LED_KJ}, want 1")
    if len(lit) != len(allN): bad.append(f"{len(lit)} lit pixel holes vs {len(allN)} nodes in spec/c2_front_nodes.json")
    if "ledboard_f" not in NAMES: bad.append("ledboard_f missing")
    K = kicad_pixels()                                          # pcb's LED REV C, placed by its 4 mounting holes (independent of tower17's grid)
    if len(K) != len(allN): bad.append(f"KiCad REV C has {len(K)} LEDs vs {len(allN)} nodes")
    H = np.array([(c[1], c[2]) for (d, c, a) in lit])
    for a, b in K:
        if np.min(np.hypot(H[:, 0] - a, H[:, 1] - b)) > 0.3: bad.append(f"KiCad LED at y {a:.2f} z {b:.2f} has no plate hole")
    for y, z in H:
        if np.min(np.hypot(allN[:, 0] - y, allN[:, 1] - z)) > 0.3: bad.append(f"no LED node behind hole at y {y:.2f} z {z:.2f}")
        if np.min(np.hypot(K[:, 0] - y, K[:, 1] - z)) > 0.3: bad.append(f"no KiCad LED behind hole at y {y:.2f} z {z:.2f}")
    if "diffuser_f" not in NAMES: bad.append("diffuser_f missing")
    else:
        B = bbox("diffuser_f")
        for (d, c, a) in F:
            if min(c[1] - B[1, 0], B[1, 1] - c[1], c[2] - B[2, 0], B[2, 1] - c[2]) < d / 2: bad.append(f"no diffuser behind the whole hole at y {c[1]:.2f} z {c[2]:.2f}")
    return bad
def act_antenna(F):
    """antenna whip and bulkhead in the model, bulkhead axis on the hole, coax from the BMS U.FL ends at the bulkhead tail, and the jack is
    insulated from the lid (pack- must not reach the chassis)."""
    bad = []
    for n in ("ant_whip", "ant_bulkhead", "ant_insul_in", "ant_insul_out", "ant_nut"):
        if n not in NAMES: bad.append(f"{n} missing")
    if bad: return bad
    P = json.load(open(os.path.join(HERE, "harness17_paths.json"))).get("w_h7_coax")
    if not P: return ["w_h7_coax not routed"]
    a, b = np.array(P["pts"][0]), np.array(P["pts"][-1])
    if np.linalg.norm(a - np.array(t.ESP_UFL)) > 2.0: bad.append(f"coax start {a.round(1)} not at the ESP32 U.FL {t.ESP_UFL}")
    for (d, c, ax) in F:
        tail = c + np.array([1, 0, 0]) * 0                       # bulkhead axis: the tail end must lie on it
        if np.linalg.norm(np.cross(b - c, ax)) > 1.0: bad.append(f"coax end {b.round(1)} off the bulkhead axis")
        bad += isolation()
    return bad
def isolation(plant=False):
    """jack body and nut to the lid >= 0.4 mm (nylon in between). plant=True: the jack hex moved onto the lid (no washer)."""
    import pyvista as pv
    out = []
    pr = mesh("lid")
    for n in ("ant_bulkhead", "ant_nut"):
        m = mesh(n); pts = np.asarray(m.points)
        if plant and n == "ant_bulkhead": pts = pts + np.array([0, 0, 1.63 - 0.81])
        dd = np.abs(pv.PolyData(pts).compute_implicit_distance(pr)["implicit_distance"]).min()
        if dd < 0.4: out.append(f"{n} {dd:.2f} mm from the lid: pack- (coax shield) would bond to the chassis")
    return out
def act_fan(F):
    bad = [] if "fan_8015" in NAMES else ["fan_8015 missing"]
    for (d, c, a) in F:
        if math.hypot(c[1] - t.FAN_Y, c[2] - t.FAN_Z) > t.FAN_R + 0.1: bad.append(f"fan-grid hole at y {c[1]:.1f} z {c[2]:.1f} outside the fan opening")
    return bad

REQ_GRID = "owner: full rear hole grid (CLAUDE.md working rules, 'Chris likes the full rear hole grid')"
REQ_LED = "owner-requirements: LED matrix front (MB-13 D54); MB-34 option C"
def REGISTER():
    pix = t.front_holes()
    R = [
     # ---- front plate
     ("plate_front", "h", (4.79, 4.81), at_yz(pix), "pixel window over the white diffuser: 617 with an LED, 1 without (MB-57)", "clear: light window, no part passes", act_pixels, "main-battery + pcb (LED board)", REQ_LED),
     ("plate_front", "h", (5.49, 5.51), at_yz(t.SCREW_YZ), "shell screw ISO 7380 M4 into the body-tab tap (float for bent-tab tolerance)", ("screws_front",), None, "main-battery", "D40 shell"),
     ("plate_front", "h", (4.03, 4.05), at_yz([t.BOND_PLATE["F"]]), "PE bond stud PEM FH-M4-12", ("plate_front_pem",), None, "main-battery", "hard rule 15 / D58"),
     ("plate_front", "c", (t.SLOT_L, t.SLOT_H), None, "carry handle hand hole", "clear: hand", None, "main-battery", "v14 handle"),
     # ---- rear plate
     ("plate_rear", "h", (4.79, 4.81), None, "air inlet grid / look", "clear: " + REQ_GRID, None, "main-battery", REQ_GRID),
     ("plate_rear", "h", (6.09, 6.11), None, "fan inlet grid (larger holes in the fan circle)", "clear: fan air", act_fan, "main-battery", "cooling.md"),
     ("plate_rear", "h", (5.99, 6.01), at_yz(t.FAN_SCREW_YZ), "fan screw S9 from outside into the fan frame", ("screws_fan",), None, "main-battery", "D41a"),
     ("plate_rear", "h", (5.49, 5.51), at_yz(t.SCREW_YZ), "shell screw ISO 7380 M4 into the body-tab tap", ("screws_rear",), None, "main-battery", "D40 shell"),
     ("plate_rear", "h", (4.27, 4.34), at_yz([t.BOND_PLATE["RA"], t.BOND_PLATE["RB"]]), "PE bond clinch nut PEM S-M3-0 (H2b ring, rear jumpers)", ("pem_bond_clinch",), None, "main-battery", "hard rule 15 / D58"),
     ("plate_rear", "c", (t.SLOT_L, t.SLOT_H), None, "carry handle hand hole", "clear: hand", None, "main-battery", "v14 handle"),
     # ---- diffuser
     ("diffuser_f", "h", (3.39, 3.41), None, "LED panel screw S6 through diffuser + spacer + board", ("screws_panelmount",), None, "main-battery", "spec §5"),
     # diffuser fuse window removed: LED REV C puts F1 on the back (pcb, MB-34 2026-12-04)
     # ---- body halves (bent: holes from the model, cut-outs from the DXF)
     *[(n, "h", (3.40, 3.42), None, "M4 tap for the end-plate shell screws (front + rear tabs)", ("screws_front", "screws_rear"), None, "main-battery", "D40 shell") for n in ("body_half_A", "body_half_B")],
     *[(n, "h", (4.49, 4.51), None, "front M4 hold-down: floor -> G10 floor -> end-plate T-nut", ("screws_hold",), None, "main-battery", "loads.md 5 g") for n in ("body_half_A", "body_half_B")],
     *[(n, "h", (4.27, 4.34), None, "PEM S-M3-0 clinch nuts: 3 lid screws + 1 PE bond", ("pem_body_lid", "pem_bond_clinch"), None, "main-battery", "D58 / lid") for n in ("body_half_A", "body_half_B")],
     *[(n, "d", (11.5, 4.5), None, "rear M4 hold-down, open fork (the stud moves out as the cells swell)", ("screws_hold",), None, "main-battery", "D36 swelling") for n in ("body_half_A", "body_half_B")],
      # ---- lid
     ("lid", "h", (8.29, 8.31), at_xy([t.ANT_XY]), "Wi-Fi antenna RP-SMA bulkhead (Linx CSI-RGFB-300-UFFR) in 2 nylon shoulder washers", ("ant_bulkhead",), act_antenna, "main-battery (+ pcb: U.FL on the BMS)", "MB-53: antenna on top"),
     ("lid", "h", (4.49, 4.51), None, "lid skirt M3 screws into the body clinch nuts", ("screws_lid",), None, "main-battery", "lid"),
     ("lid", "h", (3.99, 4.01), None, "IEC C14 inlet flange M3 screws", ("screws_panel",), None, "main-battery", "lid / A1"),
     ("lid", "h", (4.03, 4.05), None, "earth stud, flush, PEM FH-M4-12", ("pem_lid_panel",), None, "main-battery", "hard rule 15"),
     ("lid", "h", (19.39, 19.41), None, "push button E-Switch PV1F240SS", ("panel_pushbutton",), None, "main-battery", "D33 wake"),
     ("lid", "d", (28.8, 21.3), None, "IEC C14 inlet cut-out", ("panel_inlet",), None, "main-battery", "lid / A1"),
     ("lid", "d", (24.8, 24.8), None, "NEMA 5-15R outlet cut-out", ("panel_outlet",), None, "main-battery", "lid / A2"),
     ("lid", "d", (57.6, 27.4), None, "SB175 service connector housing through the lid", ("sb175_housing",), None, "main-battery", "DC out"),
     # ---- module end plate (the FRONT one is checked; the rear one is the same part: its 4 M3 taps are unused, MINOR 2)
     ("module_endplate", "h", (6.49, 6.51), None, "M6 compression rod (D36)", ("rods",), None, "main-battery", "D36 swelling"),
     ("module_endplate", "h", (2.49, 2.51), None, "M3 taps for the LED standoffs S7 (rear end plate: same part, taps unused)", ("panel_standoffs",), None, "main-battery", "spec §5"),
     # ---- decks and G10
     ("deck1", "h", (4.29, 4.41), None, "M4: deck-1 screws on the module standoffs, bay standoffs and deck-2 posts from below", ("screws_deck1", "screws_bay_bot", "screws_d2_bot"), None, "main-battery", "decks"),
     ("deck1", "h", (3.39, 3.41), None, "charger bracket M3 screws", ("screws_chg",), None, "main-battery", "charger mount"),
     ("deck1", "c", (30.6, 26.0), None, "pack - riser passage", ("bus_pack_neg",), None, "main-battery", "D28 busbars"),
     ("deck1", "c", (37.5, 30.5), None, "pack + riser passage", ("bus_pack_pos",), None, "main-battery", "D28 busbars"),
     ("deck2", "h", (3.79, 3.81), None, "cable-tie holes for the inverter + / charger + trunk (the tie loops through both holes)", ("tie_shelf",), None, "main-battery", "harnesses.md"),
     ("deck2", "h", (4.39, 4.41), None, "deck-2 M4 screws on its 4 posts (the (-132, -6) one also clamps the charger-relay ear, MB-48)", ("screws_d2_top", "screws_relay"), None, "main-battery", "decks"),
     ("g10_bay", "h", (11.39, 11.41), None, "deck-2 post passage through the bay plate (post at (-37, -28), MB-48)", ("posts_d2",), None, "main-battery", "bay17"),
     ("deck2", "h", (2.49, 2.51), None, "M3 taps for the inverter screws, from above through the 3.0 mm spacers", ("screws_inv",), None, "main-battery", "decks"),
     ("deck2", "h", (3.39, 3.41), None, "BMS post screws from below", ("screws_bms_bot",), None, "main-battery", "decks"),
     ("g10_bay", "h", (4.39, 4.41), None, "bay plate M4 screws on the bay standoffs", ("screws_bay_top",), None, "main-battery", "bay17"),
     ("g10_bay", "h", (10.49, 10.51), None, "SB175 contact stud knurl clearance", ("hw_sb_stud",), None, "main-battery", "bay17"),
     ("g10_bay", "c", (15.6, 13.5), None, "node-B M8 bolt hex pocket", ("bolt_nodeB",), None, "main-battery", "bay17"),
     ("g10_bay", "h", (4.99, 5.01), None, "room for the tip of the second inverter - screw (M4 x 6 into the copper above)", ("screw_nodeC",), None, "main-battery", "harnesses.md C14"),
     ("g10_bay", "c", (19.1, 16.5), None, "2151 M10 bolt hex pocket", ("bolt_2151",), None, "main-battery", "bay17"),
     ("g10_bay", "c", (37.9, 37.9), None, "GV14 contactor body through the bay plate, with its 2 stud-nut reliefs (Ø19 arcs in this loop)", ("contactor_",), None, "main-battery", "contactor-mounting.md"),
     ("g10_bay", "c", (12.1, 10.5), None, "M6 foot bolt hex pocket", ("bolt_foot",), None, "main-battery", "bay17"),
     ("g10_bay", "c", (9.7, 3.9), None, "slot for the tab of the 5191 key", ("g10_key",), None, "main-battery", "bay17"),
     ("g10_floor", "h", (4.49, 4.51), None, "front M4 hold-down", ("screws_hold",), None, "main-battery", "loads.md"),
     ("g10_floor", "c", (11.5, 4.5), None, "rear M4 hold-down, open fork", ("screws_hold",), None, "main-battery", "D36"),
     ("g10_floor", "c", (17.5, 10.7), None, "T-nut / end-plate foot key", ("module_endplates", "tnuts"), None, "main-battery", "D53"),
     ("g10_floor", "c", (10.7, 10.5), None, "T-nut / end-plate foot key", ("module_endplates", "tnuts"), None, "main-battery", "D53"),
     ("chg_bracket", "d", (9.4, 3.4), None, "charger foot screw, cross slot", ("screws_chg",), None, "main-battery", "charger mount"),
     ("chg_bracket", "d", (7.4, 3.4), None, "charger side screw, upright slot (hole height scaled from a photo)", ("screws_chg",), None, "main-battery", "charger mount"),
     ("mylar_cap", "h", (23.99, 24.01), None, "cell pole window (terminal + contact cap)", ("screws_term",), None, "main-battery", "cells.md"),
     ("mylar_cap", "c", (24.0, 22.0), None, "window over the LF105 safety vent", "clear: cell vent", lambda F: [] if sum(n.startswith("cell_") for n in NAMES) == 8 else ["cells missing"], "main-battery", "EVE rev E fig. 7: round vent, Ø18.2 scaled"),
     # ---- copper
     *[(n, "h", (6.59, 6.61), None, "M6 cell-terminal screw", ("screws_term",), None, "main-battery", "D28") for n in ("bus_A", "bus_B", "bus_C")],
     *[(n, "d", (11.6, 6.6), None, "M6 cell-terminal slot (cell thickness, fab review B1)", ("screws_term",), None, "main-battery", "D28") for n in ("bus_pack_neg", "bus_pack_pos")],
     *[(n, "c", (9.6, 6.6), None, "M6 cell-terminal slot (cell pitch tolerance)", ("screws_term",), None, "main-battery", "D28") for n in ("bus_A", "bus_B", "bus_C")],
     *[(n, "h", (2.59, 2.61), None, "M3 tap for the sense-flex tab screw", ("screws_tap",), None, "main-battery + pcb (flex)", "flex17") for n in ("bus_A", "bus_B", "bus_C", "bus_pack_neg", "bus_pack_pos")],
     ("bus_pack_neg", "d", (10.0, 8.6), None, "node-A M8 bolt, slot along y (24 Dec)", ("bolt_nodeA",), None, "main-battery", "tesla-shunt.md"),
     ("bus_pack_pos", "h", (10.49, 10.51), None, "Blue Sea 5191 M10 flange bolt", ("bolt_5191",), None, "main-battery", "D35"),
     ("bus_mod_in", "h", (8.59, 8.61), None, "GV14 contactor stud", ("hw_ct_stud",), None, "main-battery", "contactor-mounting.md"),
     ("bus_mod_in", "h", (6.59, 6.61), None, "M6 foot bolt to the Z-strap", ("bolt_foot",), None, "main-battery", "D28"),
     ("bus_mod_neg", "h", (8.59, 8.61), None, "node-B M8 bolt", ("bolt_nodeB",), None, "main-battery", "tesla-shunt.md"),
     ("bus_mod_neg", "h", (3.29, 3.31), None, "M4 tap: second inverter - ring (Panduit PN10-8R-L), load side of the shunt", ("screw_nodeC",), None, "main-battery", "harnesses.md C14"),
     ("bus_mod_neg", "c", (9.5, 8.2), None, "SB175 contact stud (D hole)", ("hw_sb_stud",), None, "main-battery", "bay17"),
     ("bus_mod_pos", "h", (8.59, 8.61), None, "GV14 contactor stud", ("hw_ct_stud",), None, "main-battery", "contactor-mounting.md"),
     ("bus_mod_pos", "h", (10.49, 10.51), None, "2151 M10 bolt", ("bolt_2151",), None, "main-battery", "D35"),
     ("bus_mod_pos", "c", (9.5, 8.2), None, "SB175 contact stud (D hole)", ("hw_sb_stud",), None, "main-battery", "bay17"),
     ("strap_main", "h", (8.59, 8.61), None, "Blue Sea 5191 stud", ("bs5191_stud",), None, "main-battery", "D35"),
     ("strap_main", "h", (6.39, 6.41), None, "M6 foot bolt", ("bolt_foot",), None, "main-battery", "D28"),
    ]
    return R

def gather():
    """(part -> {'h': [(d, c, a)], 'c': [(w, h, c)]}) from the model."""
    p = t.build(harness=False); out = {}
    for n, k in SCS.items():
        s = p[k]
        if len(s.solids()) > 1:                                   # one part number bought twice: check the one that carries the mates (front end plate)
            s = max(s.solids(), key=lambda q: q.bounding_box().max.X) if n == "module_endplate" else s.solids()[0]
        nor = {"plate_front": "x", "plate_rear": "x", "module_endplate": "x", "diffuser_f": "x", "mylar_spacer": "x", "g10_key": "x"}.get(n, "z")
        flat = n in ("plate_front", "plate_rear", "module_endplate", "diffuser_f", "deck1", "deck2", "g10_bay", "g10_key", "g10_floor", "mylar_cap", "mylar_spacer",
                     "bus_A", "bus_B", "bus_C", "bus_mod_in", "bus_mod_neg", "bus_mod_pos")
        out[n] = {"h": holes(s), "c": cutouts(s, nor) if flat else [], "d": dxf_loops(n) if not flat else [], "solid": s}
    return out

DXF = os.path.join(HERE, "..", "versions", "v17-option-d", "scs_dxf")
def dxf_loops(n):
    """inner closed polylines of a bent part's flat DXF (the outline, the largest loop, dropped): [(w, h, centre)]"""
    import ezdxf
    f = os.path.join(DXF, n + ".dxf")
    if not os.path.exists(f): return []
    L = []
    for e in ezdxf.readfile(f).modelspace().query("LWPOLYLINE"):
        p = np.array([(x, y) for x, y, *_ in e.get_points()]); w, h = np.ptp(p[:, 0]), np.ptp(p[:, 1])
        L.append((round(max(w, h), 1), round(min(w, h), 1), np.r_[p.mean(0), 0.0]))
    # copper flats draw their loops as separate lines and arcs: chain them (24 Dec; their slots were invisible to this register)
    from shapely.geometry import LineString; from shapely.ops import linemerge
    seg = []
    for e in ezdxf.readfile(f).modelspace().query("LINE ARC"):
        if e.dxf.layer != "CUT": continue
        q = [e.dxf.start, e.dxf.end] if e.dxftype() == "LINE" else list(e.flattening(0.02))
        seg.append(LineString([(round(v[0], 2), round(v[1], 2)) for v in q]))
    m = linemerge(seg) if seg else None
    for g in ([] if m is None else [m] if m.geom_type == "LineString" else m.geoms):
        if not g.is_ring: raise SystemExit(f"FAIL: {n}.dxf has an open cut contour")
        x0, y0, x1, y1 = g.bounds; w, h = x1 - x0, y1 - y0
        L.append((round(max(w, h), 1), round(min(w, h), 1), np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0.0])))
    L.sort(key=lambda q: -q[0] * q[1])
    return L[1:]

def check(G, R, label=""):
    fails, lines = [], []
    claimed = {n: set() for n in G}
    for (part, kind, dim, test, purpose, mate, act, owner, req) in R:
        g = G.get(part)
        if g is None: fails.append(f"{part}: not in the model"); continue
        if kind == "h":
            F = [(i, f) for i, f in enumerate(g["h"]) if dim[0] <= f[0] <= dim[1] and i not in claimed[part] and (test is None or test(f[1], f[2]))]
        else:
            F = [(i, f) for i, f in enumerate(g[kind]) if abs(f[0] - dim[0]) <= 0.6 and abs(f[1] - dim[1]) <= 0.6 and (kind, i) not in claimed[part]]
        if not F:
            fails.append(f"{part}: register row '{purpose}' finds no feature"); continue
        for i, _ in F: claimed[part].add(i if kind == "h" else (kind, i))
        feats = [f for _, f in F]; msg = []
        if isinstance(mate, tuple):
            miss = [m for m in mate if not any(n.startswith(m) for n in NAMES)]
            if miss: msg.append(f"mate {miss} not in the model")
            else:
                cand = [n for n in NAMES if n.startswith(mate)]
                for f in (feats if kind != "d" else []):                 # DXF loops of bent parts: mate existence only (no 3D frame)
                    c, a, r = (f[1], f[2], f[0] / 2) if kind == "h" else (f[2], np.array([1.0, 0, 0]), min(f[0], f[1]) / 2)
                    if not axis_hits(c, a, r + 0.3, names=cand):
                        msg.append(f"mate {mate} does not reach the feature at {np.round(c, 1)}"); break
        if act:
            msg += act(feats)
        st = "OK" if not msg else "FAIL"
        lines.append(f"  {part:12s} {len(feats):4d} x {('Ø%.2f' % feats[0][0]) if kind == 'h' else ('%.1f x %.1f %s' % (feats[0][0], feats[0][1], 'cut' if kind == 'c' else 'dxf')):14s} {purpose[:70]:70s} mate {mate if isinstance(mate, tuple) else mate[:30]!s:32s} {st}" + ("" if not msg else ": " + "; ".join(msg[:3])))
        if msg: fails.append(f"{part} '{purpose[:50]}': " + "; ".join(msg[:3]))
    for n, g in G.items():
        rows = {r[0] for r in R}
        if n not in rows: continue
        orph_h = [f for i, f in enumerate(g["h"]) if i not in claimed[n]]
        orph_c = [f for i, f in enumerate(g["c"]) if ("c", i) not in claimed[n]] + [f for i, f in enumerate(g["d"]) if ("d", i) not in claimed[n]]
        for f in orph_h[:5]: fails.append(f"{n}: ORPHAN hole Ø{f[0]} at {np.round(f[1], 1)} (no register row: purpose unknown)")
        if len(orph_h) > 5: fails.append(f"{n}: ... {len(orph_h) - 5} more orphan holes")
        for f in orph_c: fails.append(f"{n}: ORPHAN cut-out {f[0]} x {f[1]} at {np.round(f[2], 1)}")
    return fails, lines

if __name__ == "__main__":
    _C2 = json.load(open(os.path.join(HERE, "..", "spec", "c2_front_nodes.json")))["nodes"]
    C2M = np.array([(n["y"], n["z"]) for n in _C2 if n["use"] == "matrix"]); C2S = np.array([(n["y"], n["z"]) for n in _C2 if n["use"] == "charge_slot"])
    G = gather()
    if "--dump" in sys.argv:
        for n, g in G.items():
            print(f"== {n}: {len(g['h'])} holes, {len(g['c'])} cut-outs")
            seen = {}
            for (d, c, a) in g["h"]:
                key = d
                if seen.get(key, 0) >= 6: seen[key] += 1; continue
                seen[key] = seen.get(key, 0) + 1
                print(f"  h Ø{d:6.2f} at {np.round(c, 1)} axis {np.round(a, 2)} hits {axis_hits(c, a, d / 2 + 0.3, self_=SCS[n])}")
            for k, v in seen.items():
                if v > 6: print(f"  ... Ø{k}: {v} total")
            for (w, h, c) in g["c"]:
                print(f"  c {w} x {h} at {np.round(c, 1)}")
            for (w, h, c) in g["d"]:
                print(f"  d {w} x {h} (dxf)")
        sys.exit(0)
    R = REGISTER()
    fails, lines = check(G, R)
    print("--- feature register (features17): purpose, mate, active part per SCS feature")
    print("\n".join(lines))
    for f in fails: print("  FAIL", f)
    # positive controls: each must produce at least one failure
    pc_bad = 0
    import copy
    # 1. old charge pipe: slot at z 303.4 (155.6 x 3.2) with pipe_f as its mate, light from 'edge LEDs' that do not exist
    G1 = dict(G); g = dict(G["plate_front"]); g["c"] = [f for f in g["c"] if True] + [(155.6, 3.2, np.array([t.XF + t.PT / 2, 0.0, 303.38]))]; G1["plate_front"] = g
    f1, _ = check(G1, R)
    r1 = any("303" in s or "LEDs behind" in s or "finds no feature" in s for s in f1)
    print(f"  positive control: old pipe slot at z 303.4 (pipe_f, no light source) -> {'rejected (expected)' if r1 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r1
    # 2. a hole planted on a text node (no LED there), and a charge-row hole left out
    G2 = dict(G); g = dict(G["plate_front"]); y, z = t.node(*sorted(t.text_mask())[0])
    g["h"] = list(g["h"]) + [(4.8, np.array([t.XF + t.PT / 2, y, z]), np.array([1.0, 0, 0]))]; G2["plate_front"] = g
    f2, _ = check(G2, R)
    r2 = any("ORPHAN hole" in s or "no LED node" in s or "lit pixel holes vs" in s for s in f2)
    G4 = dict(G); g = dict(G["plate_front"]); y, z = t.node(t.ROWS_F - 1, 10)
    g["h"] = [h for h in g["h"] if math.hypot(h[1][1] - y, h[1][2] - z) > 0.3]; r4 = len(g["h"]) == len(G["plate_front"]["h"]) - 1; G4["plate_front"] = g
    f4, _ = check(G4, R); r4 = r4 and any("has no plate hole" in s for s in f4)
    print(f"  positive control: hole planted on an unlit text node -> {'rejected (expected)' if r2 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r2
    print(f"  positive control: one charge-row hole left out -> {'rejected (expected)' if r4 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r4
    print("  every plate hole vs an LED on pcb's LED REV C led.kicad_pcb (617 LEDs, anchored on H1-H4): checked in act_pixels")
    # 3. antenna bulkhead clamped straight onto the lid (no inner nylon flange)
    r3 = bool(isolation(plant=True))
    print(f"  positive control: un-insulated antenna bulkhead (hex on the lid) -> {'rejected (expected)' if r3 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r3
    n_f = len(fails) + pc_bad
    print("feature register:", "PASS" if not n_f else f"FAIL ({len(fails)} features, {pc_bad} broken controls)")
