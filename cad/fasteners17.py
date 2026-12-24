"""Every round hole in every SCS DXF against a fastener table typed from the standards, not from the model (review pass 3: checks must not read their
own inputs). ISO 273 clearance fine / medium, ISO 4762-style tap drills, PEM clinch-nut hole ⚠️ from memory unless noted. Run after flats17.py.
A hole whose diameter is in no table row for its part FAILS: add a row with its reason, or fix the hole."""
import collections, glob, os, sys
import ezdxf
HERE = os.path.dirname(os.path.abspath(__file__)); DXF = os.path.join(HERE, "..", "versions", "v17-option-d", "scs_dxf")
# clearance range per thread [mm], (fine .. medium) ISO 273, min is the fastener major diameter + 0.1
CLEAR = {"M3": (3.2, 3.4), "M4": (4.3, 4.5), "M5": (5.3, 5.5), "M6": (6.4, 6.6), "M8": (8.4, 9.0), "M10": (10.5, 11.0)}
TAP = {"M3": (2.5, 2.6), "M4": (3.3, 3.41)}
OTHER = {  # dia range: (part, why)
    "vent": (4.8, 4.8), "fan screw clearance, coat allowance (S9 #10 AB tapper 4.80 max major; Ø6.0 kept from the #12, review-pebond6 M1)": (6.0, 6.0), "GV14 nut relief": (19.0, 19.0), "M3 inlet flange (Schurter 6100-3), coat allowance": (4.0, 4.0), "flush stud M3 (PEM FH-M3-10, SCS H .121 in)": (3.07, 3.08), "flush stud M4 (PEM FH-M4, SCS H .159 in)": (4.03, 4.05), "flush nut M4 (SCS F-M4-2, H .290 in)": (7.36, 7.38), "M4 float + washer (bent-tab tolerance)": (5.5, 5.5), "M3 float + washer (lid skirt)": (4.5, 4.5), "stud tip clearance": (8.0, 8.0), "edge vent": (5.0, 5.0), "SB175 knurl clearance": (10.5, 10.5), "deck-2 post passage (hex 8 AF across corners 9.24 + 2.2 mm)": (11.4, 11.4), "fan grid": (6.1, 6.1), "tie": (3.8, 3.8), "M4 screw tip room": (5.0, 5.0), "air": (6.0, 6.0), "pole contact cap": (24.0, 24.0), "clinch nut M3 (SCS S-M3-0, H .168 in, catalog 2026-12-04)": (4.27, 4.34), "lid button (part not picked ⚠️)": (19.4, 19.4), "antenna bulkhead in 2 nylon shoulder washers (Keystone 7687 shoulder Ø7.87 + 2 x 0.13 coat + 0.17 float; tower17.ant_parts)": (8.3, 8.3),
    }
PARTS = {
    "bus_A": ["M6", "tap M3"], "bus_B": ["M6", "tap M3"], "bus_C": ["M6", "tap M3"], "bus_mod_in": ["M8", "M6"], "bus_mod_neg": ["M8", "tap M4"], "bus_mod_pos": ["M8", "M10"],
    "bus_pack_neg": ["M8", "M6", "tap M3"], "bus_pack_pos": ["M10", "M6", "tap M3"], "strap_main": ["M8", "M6"], "g10_bay": ["M4", "M8", "SB175 knurl clearance", "hex pockets are polygons", "M4 screw tip room", "GV14 nut relief", "deck-2 post passage (hex 8 AF across corners 9.24 + 2.2 mm)"],
    "deck1": ["M4", "M3", "stud tip clearance"], "deck2": ["M4", "M3", "tap M3", "tie"], "plate_front": ["M4", "vent", "M4 float + washer (bent-tab tolerance)", "flush stud M4"], "plate_rear": ["M4", "vent", "fan grid", "fan screw clearance", "M4 float + washer (bent-tab tolerance)", "clinch nut M3"], "module_endplate": ["M6", "tap M3"],
    "chg_bracket": ["M3"], "g10_floor": ["M4"], "g10_key": [], "diffuser_f": ["M3", "air", "edge vent"], "lid": ["antenna", "M3", "clinch nut M3", "flush stud M4", "M3 inlet flange", "lid button", "M3 float + washer (lid skirt)"], "body_half_A": ["tap M4", "clinch nut M3", "M4"], "body_half_B": ["tap M4", "clinch nut M3", "M4"], "mylar_cap": ["pole"]}
def rng(tag):
    if tag.startswith("tap "): return [TAP[tag[4:]]]
    if tag in CLEAR: return [CLEAR[tag]]
    return [v for k, v in OTHER.items() if k.startswith(tag) or tag.startswith(k.split(" ")[0]) and k.startswith(tag[:4])] or ([OTHER["pole contact cap"]] if tag == "pole" else [])
def main():
    bad = 0
    for f in sorted(glob.glob(os.path.join(DXF, "*.dxf"))):
        n = os.path.basename(f)[:-4]; m = ezdxf.readfile(f).modelspace(); c = collections.Counter(round(2 * e.dxf.radius, 2) for e in m if e.dxftype() == "CIRCLE")
        rows = PARTS.get(n, []); rs = [r for t in rows for r in rng(t)]
        for d, k in sorted(c.items()):
            hit = any(a - 0.02 <= d <= b + 0.02 for a, b in rs)          # was ±0.06: passed a 4.25 PEM hole as M4 clearance (adversarial A5)
            if not hit:
                bad += 1
                print(f"  {n}: {k} x Ø{d} matches no fastener row {rows}")
    print("holes vs fasteners:", "PASS" if not bad else f"FAIL ({bad} hole sizes)")
    b2, o2 = hole_positions(); print("\n".join(o2))
    pcs = [("rear fan holes back at Ø5.5 (review-mb24-carts M1 fault, review-pebond6 plant)", 0, 5.5),
           ("rear S-M3-0 holes at Ø4.039 (FH-M4 size in the wrong part)", 1, 4.039)]
    for nm, k, d in pcs:
        planted = _circles(); key = ["plate_rear", "plate_rear"][k]
        exp = [e for e in EXPECT_POS() if e[0] == key][[0, 4][k]]
        planted[key] = [(d if (abs(x - exp[1]) < 0.05 and (exp[2] is None or abs(y - exp[2]) < 0.05)) else dd, x, y) for dd, x, y in planted[key]]
        r = hole_positions(planted)[0] > b2; bad += not r
        print(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    b3, o3 = bought_interface(); print("\n".join(o3)); bad += b2 + b3
    for nm, row in (("S9 as the #10 x 3/8 AB (Bolt Depot #9870, review-pebond7 MINOR 1: under-bites)", SCREW_10),
                    ("S9 as the #12 x 3/8 AB (Bolt Depot #9872, review-pebond6 M1: 2 x the M5's bite)", SCREW_12),
                    ("S9 as a #8 AB (no bite)", ("#8 AB", 4.04, 4.22))):
        r = bought_interface(row)[0] > 0; bad += not r
        print(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    return bad

# ---- hole size keyed by POSITION (review-pebond6 MAJOR 2): the per-part sets above pass a hole whose size is legal anywhere on the part
# (Ø5.5 fan holes passed as M4 float holes). Positions from tower17 (where the feature is); diameters typed from the tables (SCS catalog
# 2026-12-04: FH-M4 H .159 in = 4.039, FH-M3 H .121 in = 3.073, S-M3-0 H .168 +.003 -> 4.30 cut; fan screw Ø6.0, S9 row). Plates: DXF (x, y) =
# model (y, z). Lid and body flats: DXF x = model x, y unfolded, so those are keyed by x alone (each x is unique among that part's holes).
D_FAN, D_FHM4, D_FHM3, D_SM3 = 6.0, 4.039, 3.073, 4.30
def EXPECT_POS():
    import tower17 as t
    e = [("plate_rear", y, z, D_FAN, "fan screw") for (y, z) in t.FAN_SCREW_YZ]
    e += [("plate_rear", *t.BOND_PLATE[k], D_SM3, f"S-M3-0 {k}") for k in ("RA", "RB")]
    e += [("plate_front", *t.BOND_PLATE["F"], D_FHM4, "FH-M4-12 F")]
    e += [("lid", t.ANT_XY[0], None, 8.3, "antenna bulkhead (Keystone 7687 x 2), MB-53")]
    e += [("lid", t.LID_BOND[0], None, D_FHM4, "FH-M4-12 lid earth stud")]
    for part, side in (("body_half_A", -1), ("body_half_B", +1)):
        e += [(part, x, None, D_SM3, f"S-M3-0 lid nut x {x:.2f}") for x in t.LID_SCREW_X]
        e += [(part, x, None, D_SM3, f"S-M3-0 bond {k}") for k, (s_, x, z) in t.BOND_BODY.items() if s_ == side]
    return e
def _circles():
    out = {}
    for n in ("plate_rear", "plate_front", "lid", "body_half_A", "body_half_B"):
        m = ezdxf.readfile(os.path.join(DXF, n + ".dxf")).modelspace()
        out[n] = [(round(2 * c.dxf.radius, 3), c.dxf.center.x, c.dxf.center.y) for c in m if c.dxftype() == "CIRCLE"]
    return out
def hole_positions(circ=None):
    circ = circ or _circles(); bad, out = 0, ["--- hole size at each special feature position (review-pebond6 MAJOR 2)"]
    for part, x, y, d, what in EXPECT_POS():
        hs = [dd for dd, cx, cy in circ[part] if abs(cx - x) < 0.05 and (y is None or abs(cy - y) < 0.05)]
        ok = len(hs) >= 1 and all(abs(dd - d) <= 0.01 for dd in hs); bad += not ok
        out.append(f"  {part} {what} at ({x:.2f}, {'-' if y is None else f'{y:.2f}'}): {hs or 'NO HOLE'} vs Ø{d} {'OK' if ok else 'FAIL'}")
    return bad, out

# ---- bought-part screw interfaces (review-pebond6 MAJOR 1): each screw's thread major range vs the maker's hole and screw size.
# Fan: Same Sky CFM-80CF rev 1.04 (09/12/2024) p. 5, CFM-8015CF: self-tapping screw M5, JIS B1122 type 2, 7.5 kgf·cm; 4 x Ø4.50 ± 0.3; flange 3.00 ± 0.2
# (re-read 2026-12-04, PDF from sameskydevices.com). p. 6: the CFM-8020CF frame takes M4.8 (= ISO ST4.8). Rule: major min >= 4.60 (an ST4.8-class
# thread, which the maker itself uses on the sister frame) and major max <= 5.10 (M5 nominal + 0.1: no more radial interference in the PBT corner than
# the specified M5). Plate side: coated Ø6.0 hole (6.0 - 2 x 0.13 coat) >= major max + 0.3.
# Thread majors: ASME B18.6.3-2013 type AB table (copy on a seller's page, SttypeAB.pdf, read 2026-12-04 ⚠️ not the ASME original):
# #8 .159-.166 in, #10 .182-.189, #12 .208-.215.
FAN_SCREW = ("M5 PT-type", 4.85, 5.00)    # S9, McMaster 99461A977: M5 x 10 18-8 Phillips pan thread-forming screw for plastic, 2.24 mm pitch, drill 0.159"
                                           # (read 2026-12-04; ⚠️ major dia not stated by McMaster: M5 nominal 5.00, -0.15 assumed for a rolled thread)
SCREW_10 = ("#10 AB", 0.182 * 25.4, 0.189 * 25.4)   # Bolt Depot #9870 (S9 until 2026-12-04): planted control
SCREW_12 = ("#12 AB", 0.208 * 25.4, 0.215 * 25.4)   # Bolt Depot #9872 (S9b until 2026-12-04): planted control
# Fan holes: Same Sky CFM-80CF rev 1.04 p. 5, 4 x Ø4.50 ± 0.3, the maker's screw an M5 self-tapping pan head (JIS B1122 type 2), 0.74 N·m.
# The maker's pairings (M5 / Ø4.5 p. 5, M4.8 / Ø4.3 p. 6) both give 0.25 mm radial bite at nominal. Gate: the screw's bite in the NOMINAL hole stays in
# the maker's band 0.25 ± 0.10 (review-pebond7 MINOR 1: the #10 gave 0.06-0.15, the #12 0.39-0.48). The hole tolerance moves any screw's bite
# the same way, so the worst case at Ø4.8 / Ø4.2 is printed, not gated (it is the maker's own case).
FAN_HOLE_NOM, FAN_HOLE = 4.50, (4.2, 4.8)
BITE_BAND = (0.15, 0.35)
PASS_CLR = 0.2                    # mm diametral, coated plate hole over the screw's max major (the screw passes, never threads the coat)
def bought_interface(row=None):
    """Fan screw bite in the nominal Ø4.5 hole within BITE_BAND, and the coated Ø6.0 plate hole clears it by >= PASS_CLR. Positive controls
    (pem_checks): the #10 (#9870) and #12 (#9872) that were S9 / S9b, and a #8: all must FAIL."""
    nm, dmin, dmax = row or FAN_SCREW; coated = D_FAN - 2 * 0.13
    b0, b1 = (dmin - FAN_HOLE_NOM) / 2, (dmax - FAN_HOLE_NOM) / 2
    ok = BITE_BAND[0] <= b0 and b1 <= BITE_BAND[1] and coated >= dmax + PASS_CLR
    o = ["--- bought-part screw interface (review-pebond6 MAJOR 1, review-pebond7 MINOR 1): Same Sky fan holes Ø4.50 ± 0.3, maker's M5",
         f"  fan {nm} (major {dmin:.2f}-{dmax:.2f}): radial bite in Ø{FAN_HOLE_NOM} {b0:+.3f}-{b1:+.3f} vs maker band {BITE_BAND[0]}-{BITE_BAND[1]} "
         f"(at Ø{FAN_HOLE[1]} {(dmin - FAN_HOLE[1]) / 2:+.3f}, at Ø{FAN_HOLE[0]} {(dmax - FAN_HOLE[0]) / 2:+.3f}, not gated); coated plate hole {coated:.2f} -> {'OK' if ok else 'FAIL'}"]
    return (0 if ok else 1), o

# ---- PEM bond joints (review-pebond M1, M2): torque in docs/torque.md vs PEM's own ratings, and screw engagement vs PEM thread length ----
# (rec. tightening torque or None, torque-out, source). Limit = min(rec, 0.6 x torque-out). Typed from PEM sheets, not from the model.
PEM_LIMITS = {
    "S-M3-0": (None, 0.9, "PEM S/CLS datasheet, perf. table, 5052-H34, M2-M3 shank code 0: torque-out 0.9 N·m, pushout 280 N"),
    "FH-M4-12": (2.1, 2.9, "PEM FH-M4-12 product page, 1.6 mm aluminium: rec. nut torque 2.1, torque-out 2.9 N·m"),
    "F-M4-2": (0.58, None, "PEM F/F4 fdata p. F-5, M4 in 5052-H34: rec. 0.58 N·m, axial 1 kN (positive control only; not used)"),
    "FH-M3-10": (1.1, 1.7, "PEM FH-M3-10ZC product page, 1.6 mm aluminium: rec. nut torque 1.1, torque-out 1.7 N·m, pushout 600 N (read by review-pebond2, 2026-12-04)"),
}
# ISO 2320:2015 first-assembly prevailing torque max, ALL-METAL nuts, property class 6 / 5 / 04 (fasteners.eu ISO 2320 tables, read 2026-12-04):
# M3 0.43, M4 0.9 N·m; nylon-insert nuts max 50 % of these (footnote e). The all-metal values are used for both (conservative for the nylocs).
# ⚠️ ISO 2320 covers steel nuts; the A2 nuts here are taken to the same limits: measure the run-down torque on the driver and reject a nut above it.
# A prevailing-torque joint's Use torque (total, as read on the driver) must leave >= 0.3 N·m of clamping torque above it.
PREV_MAX = {"M3": 0.43, "M4": 0.9}
NYLOC_PREV = PREV_MAX
NYLOC_MIN_CLAMP = 0.3
TOOL_TOL = 0.06                   # Multicomp MP014810 / MP014811 ±6 % (T1, T3): Use x 1.06 must stay <= the PEM limit
# Each PEM joint class has its own row in docs/torque.md, keyed by a tag `[joint:<key>]` (review-pebond2 MINOR 3: a shared "PEM S-M3-0" text let the
# bond row go missing while the lid-screw row still matched). key -> (PEM SKU, thread, nyloc?)
PEM_JOINTS = {"bond-clinch": ("S-M3-0", "M3", False), "bond-front-stud": ("FH-M4-12", "M4", False), "bond-lid-stud": ("FH-M4-12", "M4", False),
              "lid-screws": ("S-M3-0", "M3", False)}      # True: prevailing-torque nut (nyloc or all-metal) on the joint
# ---- lock type of every PE / bond joint (review-pebond4 MAJOR 1, review-pebond5 MAJOR 1). Every bond stack clamps tin-plated copper ring tongues,
# and the front and lid stacks also clamp powder coat (tower17.BOND_COAT): both creep and embed. A prevailing-torque nut (all-metal or nyloc) keeps its
# POSITION but only 2-5 µm of elastic reserve, against ≈ 10 µm of embedding (VDI 2230 typical ⚠️) plus coat creep, so its clamp can fall to ~0 (pebond5 M1).
# Rule (checklist "Bolted copper: washers/disc springs, nothing compressible in the clamp path"; LESSONS 13): any stack that clamps copper tongues or
# coat must carry an elastic element, a DIN 6796 conical spring washer (lock type "spring"; ≈ 0.2-0.3 mm of spring travel).
ELASTIC = ("spring",)
JOINT_ROW = {"F": "bond-front-stud", "lid": "bond-lid-stud", "RA": "bond-clinch", "RB": "bond-clinch", "BF": "bond-clinch", "BR": "bond-clinch", "AR": "bond-clinch"}
def bond_locks():
    """joint -> (lock type, what, part token that its torque.md row must name, clamps coat?). Read from tower17's hardware constants (FRONT_LOCK,
    LID_LOCK, BOND_LOCK, BOND_COAT), not typed here (review-pebond5 MINOR 5: the lid lock was hard-coded)."""
    import tower17 as t
    out = {}
    for k in t.BOND_SKU:
        lt, what, tok = t.FRONT_LOCK if t.BOND_SKU[k].startswith("FH-M4") else (t.BOND_LOCK, f"DIN 6796 M3 conical spring washer (h {t.TW3_T}) + ISO 7380 M3", "DIN 6796 M3")
        out[k] = (lt, what, tok, t.BOND_COAT.get(k, False))
    out["lid"] = t.LID_LOCK + (t.BOND_COAT["lid"],)
    return out
def lock_check(locks=None, torque_lines=None):
    """FAIL any bond joint without an elastic element (every stack clamps copper tongues; F and lid also coat), and FAIL when the joint's torque.md
    row does not name the model's lock part. Positive controls (pem_checks): the d16f770 front stud (ISO 4032 + DIN 6797 J: 'tooth'); the d16f770
    wall screw (DIN 6797 J M3); the 2336165 front stud (DIN 980V all-metal 'prevailing' over coat); the 2336165 lid (DIN 6797 J + nyloc, 'nyloc' over
    coat); and the torque.md lid row with its DIN 6796 M3 replaced by ISO 4032 - all must FAIL."""
    locks = locks or bond_locks(); out, bad = [], 0
    if torque_lines is None:
        torque_lines = open(os.path.join(HERE, "..", "docs", "torque.md")).read().split("\n")
    for k, (lt, what, tok, coat) in sorted(locks.items()):
        row = [l for l in torque_lines if f"[joint:{JOINT_ROW[k]}]" in l]
        ok_e = lt in ELASTIC; ok_d = len(row) == 1 and tok in row[0]; bad += (not ok_e) + (not ok_d)
        out.append(f"  lock {k}: {lt} ({what}); clamps copper tongues{' + powder coat' if coat else ''} -> " + ("elastic element OK" if ok_e else "FAIL (no spring washer: a prevailing nut keeps position, not clamp)")
                   + f"; torque.md [joint:{JOINT_ROW[k]}] names '{tok}': " + ("OK" if ok_d else "FAIL"))
    return bad, out
import re
def pem_limit(sku):
    rec, to, _ = PEM_LIMITS[sku]
    return min(x for x in (rec, 0.6 * to if to else None) if x is not None)
def pem_torque(lines=None):
    """Every torque.md row tagged `[joint:<key>]` (PEM_JOINTS): its Use torque (4th column, first N·m number) must be <= min(rec, 0.6 x torque-out) of
    the joint's own SKU, the SKU's PEM source must have been read (a ⚠️ source FAILS), and a nyloc joint must leave >= NYLOC_MIN_CLAMP above the
    nyloc's prevailing torque. Every joint key is required once, and every bond SKU in tower17.BOND_SKU must belong to a required bond key.
    Positive controls (pem_checks): the old row 20 (1.2 N·m on the bond clinch nuts) -> FAIL; the bond-clinch row deleted (review-pebond2 P2) -> FAIL;
    lid stud at 0.5 N·m (nyloc clamp 0.07) -> FAIL."""
    import tower17 as t
    if lines is None:
        lines = open(os.path.join(HERE, "..", "docs", "torque.md")).read().split("\n")
    bad, seen, out = 0, collections.Counter(), []
    for l in lines:
        if not l.startswith("|"): continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        for key, (sku, th, nyl) in PEM_JOINTS.items():
            if f"[joint:{key}]" not in l or len(c) < 4: continue
            seen[key] += 1
            m = re.search(r"([0-9.]+)\s*N·m", c[3])
            use = float(m.group(1)) if m else None
            lim = pem_limit(sku); src = PEM_LIMITS[sku][2]
            lo = PREV_MAX[th] + NYLOC_MIN_CLAMP if nyl else 0.0
            ok = use is not None and lo - 1e-9 <= use and use * (1 + TOOL_TOL) <= lim + 1e-9 and not src.startswith("⚠️") and f"PEM {sku}" in l
            bad += not ok
            out.append(f"  torque [{key}] {sku}: use {use} N·m (+{TOOL_TOL:.0%} tool {use * (1 + TOOL_TOL) if use else 0:.2f}), allowed {lo:.2f}-{lim:.2f}" + (" (prevailing max + 0.3)" if nyl else "") + f" {'OK' if ok else 'FAIL'}")
    for key in PEM_JOINTS:
        if seen[key] != 1:
            bad += 1; out.append(f"  torque [{key}]: {seen[key]} rows tagged [joint:{key}] (need exactly 1) FAIL")
    for k, sku in t.BOND_SKU.items():
        if not any(v[0] == sku and kk.startswith("bond") for kk, v in PEM_JOINTS.items()):
            bad += 1; out.append(f"  torque: bond {k} ({sku}) has no bond joint key FAIL")
    return bad, out
L_TOL_M3 = 0.24        # ISO 7380 lengths are ISO 4759-1 grade A, js15: IT15 for 3-6 mm = 0.48 (ISO 286-1), so ±0.24 on M3 x 4 / x 5
TW3_FLAT = 0.6          # DIN 6796 M3 pressed flat = its thickness s 0.6 (McMaster 91477A121)
ENG_MIN = 1.8           # in-house floor at the short worst case: one ISO 4035 M3 thin nut's height (m max 1.8 ⚠️ from memory) of engaged thread
def pem_engagement(lengths=None):
    """Bond screw engagement from PEM thread length (tower17.bond_screw_ok) at nominal, and at the worst cases (review-pebond5 MINOR 2): long = screw
    L + 0.24 with the spring washer flat (0.6): tip must stay >= 0.2 inside the outer face; short = L - 0.24 with the washer at its free height 0.9:
    engaged thread >= ENG_MIN. Positive controls: the old F-M4-2 rear joint, and an M3 x 5 in a 1-ring wall joint (tip proud) must FAIL."""
    import tower17 as t
    out, bad = [], 0
    for k, (c, n, t_, L, b) in t.bond_axes().items():
        if L is not None: continue
        a = b + t.ring_stack(k); sl = (lengths or {}).get(k, t.BS3_L[t.BOND_RINGS[k]]); tip = a + t.TW3_T - sl
        ok, eng = t.bond_screw_ok(t.BOND_SKU[k], 0.0, b - tip, tip, t_)
        tl = a + TW3_FLAT - (sl + L_TOL_M3); ts = a + t.TW3_T - (sl - L_TOL_M3)
        es = min(b - ts, t.PEM_THREAD[t.BOND_SKU[k]]); okw = tl >= -t_ + 0.2 and es >= ENG_MIN
        out.append(f"  engagement {k} ({t.BOND_SKU[k]}, M3 x {sl:.0f}): nominal {eng:.2f} of {t.PEM_THREAD[t.BOND_SKU[k]]} mm, tip {tip + t_:.2f} inside the outer face; "
                   f"worst long (L +{L_TOL_M3}, washer flat): tip {tl + t_:.2f} inside (>= 0.2); worst short (L -{L_TOL_M3}, washer free): {es:.2f} engaged (>= {ENG_MIN}) "
                   f"{'OK' if ok and okw else 'FAIL'}")
        bad += not (ok and okw)
    okp, engp = t.bond_screw_ok("F-M4-2", 3.175 - 2.3 + 0.0, 2.7, 0.8 + 0.5 - 4.0, 3.175)
    out.append(f"  positive control: old F-M4-2 pressed from outside, M4 x 4 over 1 ring: engaged {engp:.2f} of 2.3 -> {'rejected (expected)' if not okp else 'accepted: CHECK BROKEN, FAIL'}")
    bad += okp
    if lengths is None:
        r = pem_engagement({"BF": 5.0})[0] > 0
        out.append(f"  positive control: M3 x 5 in the 1-ring wall joint BF (tip proud at the long case) -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
        bad += not r
    return bad, out
def pe_harness_docs(text=None):
    """review-pebond M3 / pebond2 MINOR 3: every PE / bond lead routed in harness17_paths.json (w_pe_*, w_a3_pe_*, w_a1_pe, w_h2b*) must be named in a
    docs/harnesses.md table row, and every bond ring (harness17.BOND_R) must be written "`<ring>` (M3 ring)" / "(M4 ring)" with the size taken from
    the model's hardware on that joint (tower17.BOND_SKU: FH-M4 -> M4, S-M3 -> M3), never a different size anywhere. Each of the four rings
    on the lid stud (harness17.LID_RINGS) must be named with its lead and its part, PN18-8R-C. Positive controls (pem_checks): w_pe_bf row removed; "(M3 ring)" after pe_ring_RB deleted (P8); pe_ring_RB
    written "(M4 ring)" (P9); all must FAIL."""
    import json, harness17 as h, tower17 as t
    if text is None:
        text = open(os.path.join(HERE, "..", "docs", "harnesses.md")).read()
    rows = [l for l in text.split("\n") if l.startswith("|")]
    leads = [k for k in json.load(open(os.path.join(HERE, "harness17_paths.json"))) if k.startswith(("w_pe_", "w_a3_pe", "w_a1_pe", "w_h2b"))]
    out, bad = [], 0
    for k in leads:
        ok = any(f"`{k}`" in r for r in rows); bad += not ok
        out.append(f"  harness row for {k}: {'OK' if ok else 'FAIL (no harnesses.md row names it)'}")
    for key, rings in h.BOND_R.items():
        size = "M4" if t.BOND_SKU[key].startswith("FH-M4") else "M3"
        for nm, *_ in rings:
            right = any(f"`{nm}` ({size} ring)" in r for r in rows)
            wrong = [m for r in rows for m in re.findall(rf"`{nm}` \((M\d) ring\)", r) if m != size]
            ok = right and not wrong; bad += not ok
            out.append(f"  ring size for {nm}: model {t.BOND_SKU[key]} -> {size}; " + ("OK" if ok else f"FAIL ({'not written' if not right else 'also written as ' + ', '.join(wrong)})"))
    for sfx, lead, _ in t.LID_RINGS:
        nm = f"lid_pe_ring_{sfx}"
        ok = any(f"`{nm}` (M4 ring)" in r and f"`{lead}`" in r and "PN18-8R-C" in r for r in rows) and f"`{nm}` (M3 ring)" not in text; bad += not ok
        out.append(f"  lid stud ring {nm}: row of {lead} names it, (M4 ring), PN18-8R-C: {'OK' if ok else 'FAIL'}")
    return bad, out
# ---- stale part numbers (review-pebond3 MAJOR 4): a superseded part named in an ordering or build document would get bought or fitted.
# superseded part -> (what replaced it, docs that must not name it except in a struck-through / "was" / "replaces" context)
STALE = {"19073-0132": "four Panduit PN18-8R-C on the lid stud, one lead each",
         "0190730132": "four Panduit PN18-8R-C on the lid stud, one lead each",
         "35605": "four Panduit PN18-8R-C on the lid stud, one lead each (24 Dec: every lead arrives finished, nothing is crimped over the pack)",
         "DIN 985 M4": "DIN 6796 M4 + ISO 4035 M4 thin nut on the front PE stud (review-pebond3 M3, pebond4 M1, pebond5 M1)",
         "90045A111": "McMaster 90695A035 zinc steel ISO 4035 thin nut (an A2 nut galls on the stainless stud)",
         "93795A205": "McMaster 90695A035 ISO 4035 M4 thin nut + 91477A141 DIN 6796 M4 (review-pebond5 M1: no elastic element under the DIN 980V)",
         "P18-8R-C": "Panduit PN18-8R-C insulated (24 Dec: the bare ring needs its own crimper; the light pipe that ruled the insulated one out is gone)",
         "FH-M3-10": "PEM FH-M4-12 lid earth stud (MB-47, 19 Dec)",
         "221-412": "nothing: C16 is soldered onto the Qualtek 738W-X2/35 lugs (MB-47, Chris: 'Delete the fucking part')",
         "739W-X2/45": "Qualtek 738W-X2/35 solder-lug outlet (MB-47)",
         "JN418": "nothing: C16 FG and the lid ring's outlet lead are soldered onto the 738W-X2/35 G lug (MB-47)"}
# Class rules (review-pebond4 MAJOR 2: the literal "DIN 985 M4" missed "DIN 985 nyloc" and "nyloc" alone): a superseded part pattern on any line that
# names the joint's context. (pattern, context pattern, exclude pattern, use instead). review-pebond5 MINOR 4 widened the wall rule (star / external-tooth /
# DIN 6798 / lock washer) and added the DIN 980 class on the front stud and the tooth washer on the lid stud.
FRONT_CTX = r"FH-M4-12|front[ -]stud|front PE|front-plate PE"
NEW_FRONT = "DIN 6796 M4 (McMaster 91477A141) + ISO 4035 M4 thin nut (McMaster 90695A035) on the front PE stud (review-pebond5 M1)"
STALE_RX = [(r"nyloc|DIN 985|ISO 10511", FRONT_CTX, r"lid|FH-M3", NEW_FRONT),
            (r"ISO 4032|plain nut", FRONT_CTX, r"$^", NEW_FRONT),
            (r"DIN 980|all-metal lock nut|all-metal prevailing", FRONT_CTX, r"$^", NEW_FRONT),
            (r"DIN 6797 J M4|internal-tooth washer \(DIN 6797 J M4", FRONT_CTX, r"$^", NEW_FRONT),
            (r"DIN 6797|internal-tooth|tooth washer|star washer|external[- ]tooth|DIN 6798|lock ?washer", r"S-M3-0|wall (PE )?bond|bond screw|clinch-nut screw|wall clinch", r"lid|FH-M3|lid-screw",
             "DIN 6796 M3 conical spring washer (McMaster 91477A121) under each S-M3-0 bond screw (review-pebond4 M1)"),
            (r"DIN 6797|internal-tooth|tooth washer|star washer|DIN 6798", r"FH-M3-10|lid PE (bond|stud|splice)|lid stud|bond-lid", r"flex tap|sense", "DIN 6796 M4 under the lid-stud ISO 4035 thin nut (MB-47)"),
            (r"nyloc|DIN 985|DIN 6796 M3", r"lid PE (bond|stud|splice)|lid stud|bond-lid|lid splice", r"lid screw|lid-screws|\[joint:lid-screws", "DIN 6796 M4 + ISO 4035 M4 thin nut on the lid FH-M4-12 earth stud (MB-47)"),
            (r"DIN 6797|internal-tooth|tooth washer|star washer|DIN 6798|serrated|Nord-?Lock", r"flex tap|Tap screw|joint:flex-tap|tap contact|fit check", r"$^",
             "bare ISO 7380 M3 x 5 head on the flex ring, no washer (pcb layout-guidelines §15, 2026-12-07)")]
STALE_DOCS = ("versions/v17-option-d/README.md", "docs/hardware-bom.md", "docs/torque.md", "docs/harnesses.md", "docs/v16-decisions.md", "docs/enclosure.md", "docs/flex-and-connectors.md")
HIST = ("~~", "was ", "were ", "replaces", "replaced", "superseded", "rejected", "instead of", "until review-pebond", "not the ", "history", "losing", "pattern", "positive control", "dropped", "old ")
def is_hist(l, i):
    """review-pebond5 MINOR 4: the match at l[i] is history only if it sits inside a struck ~~...~~ span, or inside a parenthesis (or the line's
    '|'-cell) in which a HIST word comes BEFORE it. "rings + DIN 985 nyloc (was a plain nut)" is not history: its "was" follows the match."""
    if l[:i].count("~~") % 2 == 1:
        return True
    depth, j = 0, i - 1
    while j >= 0:
        if l[j] == ")": depth += 1
        elif l[j] == "(":
            if depth == 0: break
            depth -= 1
        elif l[j] == "|" and depth == 0: break
        j -= 1
    return any(h in l[j + 1:i].lower() for h in HIST)
# Presence rule (review-pebond5 MINOR 4): every README / torque.md line that names an S-M3-0 bond screw must name its DIN 6796 M3 washer.
BOND_SCREW = (r"S-M3-0", r"ISO 7380 M3|M3 × [45]|M3 x [45]", r"[Ll]id screw|lid-screws|\[joint:lid")
def stale_docs(texts=None):
    """Every line of STALE_DOCS that names a superseded part FAILS unless that mention is history (is_hist) - for v16-decisions.md only the D58 row
    is scanned. README / torque.md lines naming an S-M3-0 bond screw must name DIN 6796. The S18 BOM row must link PN18-8R-C and count the rings the model fits.
    Positive controls (pem_checks): the old README step 0 (Molex 19073-0132), a TE 35605 row, S18 with the old count, the d16f770 BOM and harness rows, a wall bond with a
    tooth / star / DIN 6798 washer, a wall bond with no washer, and "rings + DIN 985 nyloc (was a plain nut)" on the front stud must all FAIL."""
    out, bad = [], 0
    root = os.path.join(HERE, "..")
    texts = texts or {d: open(os.path.join(root, d)).read() for d in STALE_DOCS}
    for d, txt in texts.items():
        for i, l in enumerate(txt.split("\n"), 1):
            if d.endswith("decisions.md"):
                if "D58" not in l:
                    continue
                l = l[max(0, l.rfind("**Amended")):]     # earlier amendments are history by construction; the latest one must be current
            hist = (lambda i_, l=l: any(h in l[max(0, i_ - 160): i_ + 40].lower() for h in HIST)) if d.endswith("decisions.md") else (lambda i_, l=l: is_hist(l, i_))
            # the decision log is history by nature: its D58 row keeps the old 160-character window; the build / order docs use is_hist
            for pn, new in STALE.items():
                for m in re.finditer(re.escape(pn), l):
                    if not hist(m.start()):
                        bad += 1; out.append(f"  stale part {pn} in {d}:{i} (use {new}) FAIL"); break
            for pat, ctx, exc, new in STALE_RX:
                if not re.search(ctx, l, re.I):
                    continue
                for m in re.finditer(pat, l, re.I):
                    seg = l[max(0, m.start() - 160): m.end() + 40]
                    if not hist(m.start()) and not re.search(exc, seg, re.I):
                        bad += 1; out.append(f"  stale '{m.group(0)}' in {d}:{i} (use {new}) FAIL"); break
            if d.endswith(("README.md", "torque.md")) and re.search(BOND_SCREW[0], l) and re.search(BOND_SCREW[1], l) and not re.search(BOND_SCREW[2], l) and "DIN 6796" not in l:
                bad += 1; out.append(f"  S-M3-0 bond screw without its DIN 6796 M3 washer in {d}:{i} FAIL")
    import tower17 as t
    n18 = len(t.LID_RINGS) + 2                                             # the lid stud's rings and the two on the front stud
    s18 = [l for l in texts.get("docs/hardware-bom.md", "").split("\n") if l.startswith("| S18 ")]
    ok = len(s18) == 1 and "PN18-8R-C" in s18[0].split("](")[-1] and f"{n18} fitted" in s18[0]
    bad += not ok; out.append(f"  hardware-bom S18 links PN18-8R-C and says {n18} fitted: {'OK' if ok else 'FAIL'}")
    out.append(f"  stale part numbers in {len(texts)} build / order docs: " + ("none" if bad == (not ok) else "see above"))
    return bad, out
def stud_thread():
    """Front PE stud (FH-M4-12) and lid earth stud (FH-M4-12, four rings), worst case (tower17.stud_past at L - PEM_L_TOL, sheet + tol, SCS raise, coat, rings at max,
    washer at free height, nut at h max): >= THREAD_PAST_MIN past the nut (review-pebond5 MINOR 6 added the lid). Positive controls: front DIN 985 nyloc
    + washer (review-pebond3), DIN 6796 M4 under an ISO 4032, DIN 6796 M4 under the DIN 980V (the pebond5 option that fails); lid: the new stack plus
    the old DIN 6797 J kept as well (0.4) - all must FAIL."""
    import tower17 as t
    rm = [t.RING_TMAX["pe_ring_F1"], t.RING_TMAX["pe_ring_F2"]]
    L = 12.0 - t.PEM_L_TOL
    now = t.stud_past(L, t.PT, rm, t.TW_T, t.BNUT_H)
    Ll = t.LID_STUD_L - t.PEM_L_TOL; lr = [t.LID_RING_TMAX] * len(t.LID_RINGS)
    lid = t.stud_past(Ll, t.T, lr, t.TW_T, t.LID_NUT_H)
    pcs = [("DIN 985 nyloc + DIN 6797 J (review-pebond3)", t.stud_past(L, t.PT, rm, 0.5, 5.0)), ("DIN 6796 M4 1.3 + ISO 4032 3.2 under the pre-MB-47 rings (1.07 splice tongue + 0.85; with two rings it reaches 1.60, but ISO 4032 stays out on lock_check)", t.stud_past(L, t.PT, [1.07, rm[1]], 1.3, 3.2)),
           ("DIN 6796 M4 1.3 + DIN 980V 4.2", t.stud_past(L, t.PT, rm, 1.3, 4.2)),
           ("lid: the same stack on an FH-M4-8", t.stud_past(8.0 - t.PEM_L_TOL, t.T, lr, t.TW_T, t.LID_NUT_H)),
           ("lid: DIN 6796 M4 under a DIN 980V (4.2) on an FH-M4-10", t.stud_past(10.0 - t.PEM_L_TOL, t.T, lr, t.TW_T, 4.2))]
    bad = (now < t.THREAD_PAST_MIN) + (lid < t.THREAD_PAST_MIN)
    out = [f"  front stud FH-M4-12, worst case (L {L} = 12 - {t.PEM_L_TOL}, sheet +{t.SHEET_TOL}, SCS raise {t.SCS_STUD_RAISE:.2f}, coat {t.COAT_MAX}, rings {rm}, "
           f"DIN 6796 M4 {t.TW_T}, ISO 4035 M4 thin nut m max {t.BNUT_H}): {now:.2f} mm past the nut vs {t.THREAD_PAST_MIN} {'OK' if now >= t.THREAD_PAST_MIN else 'FAIL'} "
           f"(as bought, McMaster 90695A035 h {t.BNUT_H_BUY}: {t.stud_past(L, t.PT, rm, t.TW_T, t.BNUT_H_BUY):.2f})",
           f"  lid earth stud FH-M4-12, worst case (L {Ll} = {t.LID_STUD_L} - {t.PEM_L_TOL}, sheet {t.T:.2f} +{t.SHEET_TOL}, raise, coat, rings {lr}, "
           f"DIN 6796 M4 {t.TW_T}, ISO 4035 M4 m max {t.LID_NUT_H}): {lid:.2f} mm past the nut vs {t.THREAD_PAST_MIN} {'OK' if lid >= t.THREAD_PAST_MIN else 'FAIL'}"]
    for nm, v in pcs:
        r = v < t.THREAD_PAST_MIN; bad += not r
        out.append(f"  positive control: {nm}: {v:.2f} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    return bad, out
def pem_checks():
    b1, o1 = pem_torque(); b2, o2 = pem_engagement()
    tq = open(os.path.join(HERE, "..", "docs", "torque.md")).read().split("\n")
    pcs = []
    planted = [l.replace("**0.4 N·m**", "**1.2 N·m**") if "[joint:bond-clinch]" in l else l for l in tq]
    pcs.append(("bond clinch row at 1.2 N·m (old row 20)", pem_torque(planted)[0] > b1))
    pcs.append(("bond clinch row deleted, lid-screw row kept (P2)", pem_torque([l for l in tq if "[joint:bond-clinch]" not in l])[0] > b1))
    pcs.append(("lid earth stud at 1.8 N·m (x 1.06 over the FH-M4-12 limit 1.74)", pem_torque([re.sub(r"\*\*1\.6 N·m", "**1.8 N·m", l) if "[joint:bond-lid-stud]" in l else l for l in tq])[0] > b1))
    for nm, r in pcs:
        o1.append(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("--- PEM bond joints: torque.md vs PEM ratings, engagement vs PEM thread length (review-pebond M1, M2; pebond2 MINOR 2, 3)")
    print("\n".join(o1 + o2))
    b3, o3 = pe_harness_docs()
    doc = open(os.path.join(HERE, "..", "docs", "harnesses.md")).read()
    hp = [("harnesses.md without the w_pe_bf row", doc.replace("`w_pe_bf`", "w_pe_bf")),
          ("P8: '(M3 ring)' after pe_ring_RB removed", doc.replace("`pe_ring_RB` (M3 ring)", "`pe_ring_RB`")),
          ("P9: pe_ring_RB written as an M4 ring", doc.replace("`pe_ring_RB` (M3 ring)", "`pe_ring_RB` (M4 ring)")),
          ("lid ring part number removed", doc.replace("PN18-8R-C", "ring"))]
    for nm, d in hp:
        r = pe_harness_docs(d)[0] > b3
        pcs.append((nm, r))
        o3.append(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("\n".join(o3))
    b6, o6 = lock_check()
    bl = bond_locks()
    for nm, lk, tl in (("d16f770 front stud: ISO 4032 + DIN 6797 J", dict(bl, F=("tooth", "ISO 4032 M4 + DIN 6797 J M4", "DIN 6796 M4", True)), None),
                   ("d16f770 wall screw BF: DIN 6797 J M3 + M3", dict(bl, BF=("tooth", "DIN 6797 J M3 + ISO 7380 M3", "DIN 6796 M3", False)), None),
                   ("2336165 front stud: DIN 980V all-metal nut over coat", dict(bl, F=("prevailing", "DIN 980V M4 over coat", "DIN 6796 M4", True)), None),
                   ("2336165 lid: DIN 6797 J + nyloc over coat", dict(bl, lid=("nyloc", "DIN 6797 J M3 + DIN 985 M3", "DIN 6796 M3", True)), None),
                   ("torque.md lid row naming ISO 4032 instead of DIN 6796 M4", bl, [l.replace("DIN 6796 M4", "ISO 4032 M4") if "[joint:bond-lid-stud]" in l else l for l in tq])):
        r = lock_check(lk, tl)[0] > b6; pcs.append((nm, r))
        o6.append(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("--- elastic element in every PE / bond stack (review-pebond4 M1, pebond5 M1)")
    print("\n".join(o6))
    b4, o4 = stale_docs(); b5, o5 = stud_thread()
    root = os.path.join(HERE, "..")
    base = {d: open(os.path.join(root, d)).read() for d in STALE_DOCS}
    sp = [("README step 0 naming the Molex splice ring", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. on its stud the PE splice ring (Molex 19073-0132, 12-10 AWG M4)"})),
          ("a TE 35605 row back in the hardware BOM", dict(base, **{STALE_DOCS[1]: base[STALE_DOCS[1]] + "\n| S17 | TE 35605 ring on the lid stud |"})),
          ("S18 with the count from before 24 Dec", dict(base, **{STALE_DOCS[1]: base[STALE_DOCS[1]].replace(f"{len(__import__('tower17').LID_RINGS) + 2} fitted", "2 fitted")})),
          ("hardware-bom.md:194 as at d16f770", dict(base, **{STALE_DOCS[1]: base[STALE_DOCS[1]] + "\n| Front PE bond stud (SCS FH-M4-12: rings + DIN 6797 J + DIN 985 nyloc) | stud = SCS; S3, S2 |"})),
          ("harnesses.md:112 as at d16f770", dict(base, **{STALE_DOCS[3]: base[STALE_DOCS[3]] + "\n| A3 PE bonds | front stud FH-M4-12: DIN 6797 J M4 + nyloc, 1.5 N·m |"})),
          ("torque.md flex tap with a serrated head (old row 9)", dict(base, **{"docs/torque.md": base["docs/torque.md"] + "\n| Tap screw (5) [joint:flex-tap] | M3 × 6 | – | 0.6 N·m | use a serrated plated M3 or Nord-Lock |"})),
          ("flex fit-check buy list with serrated M3 × 6", dict(base, **{"docs/flex-and-connectors.md": base["docs/flex-and-connectors.md"] + "\nOrder for the fit check: 10 × M3 × 6 plated/serrated"})),
          ("wall bond with a tooth washer", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. ring, internal-tooth washer, ISO 7380 M3 x 4 into each wall clinch nut (S-M3-0)"})),
          ("wall bond with a star washer", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. ring, star washer, ISO 7380 M3 × 4 into each wall clinch nut (S-M3-0), DIN 6796 spare"})),
          ("wall bond with DIN 6798 A M3", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. ring, DIN 6798 A M3, ISO 7380 M3 × 4 into each wall clinch nut (S-M3-0), DIN 6796 spare"})),
          ("wall bond with no washer", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. ISO 7380 M3 × 4 into each wall clinch nut (S-M3-0), no washer"})),
          ("front stud 'DIN 985 nyloc (was a plain nut)'", dict(base, **{STALE_DOCS[2]: base[STALE_DOCS[2]] + "\n| front stud FH-M4-12: rings + DIN 985 nyloc (was a plain nut) |"})),
          ("front stud with the DIN 980V nut (2336165)", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. on the front-plate PE stud FH-M4-12: F1, F2, DIN 980V M4 all-metal lock nut, 1.6 N·m"})),
          ("lid stud with DIN 6797 J + nyloc (2336165)", dict(base, **{STALE_DOCS[2]: base[STALE_DOCS[2]] + "\n| Lid PE stud (PEM FH-M3-10) + ring + DIN 6797 J M3 + M3 nyloc |"}))]
    for nm, tx in sp:
        r = stale_docs(tx)[0] > b4
        pcs.append((nm, r)); o4.append(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("\n".join(o4 + o5))
    bad = b1 + b2 + b3 + b4 + b5 + b6 + sum(not r for _, r in pcs)
    print("PEM bond joints:", "PASS" if not bad else f"FAIL ({bad})")
    return bad

if __name__ == "__main__":
    sys.path.insert(0, HERE)
    sys.exit(1 if (main() + pem_checks()) else 0)
