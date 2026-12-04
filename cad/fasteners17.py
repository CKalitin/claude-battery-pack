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
    "vent": (4.8, 4.8), "GV14 nut relief": (19.0, 19.0), "M3 inlet flange (Schurter 6100-3), coat allowance": (4.0, 4.0), "flush stud M3 (PEM FH-M3-10, SCS H .121 in)": (3.07, 3.08), "flush stud M4 (PEM FH-M4, SCS H .159 in)": (4.03, 4.05), "flush nut M4 (SCS F-M4-2, H .290 in)": (7.36, 7.38), "M4 float + washer (bent-tab tolerance)": (5.5, 5.5), "M3 float + washer (lid skirt)": (4.5, 4.5), "stud tip clearance": (8.0, 8.0), "edge vent": (5.0, 5.0), "SB175 knurl clearance": (10.5, 10.5), "fan grid": (6.1, 6.1), "tie": (3.8, 3.8), "air": (6.0, 6.0), "pole contact cap": (18.6, 18.6), "clinch nut M3 (SCS S-M3-0, H .168 in, catalog 2026-12-04)": (4.27, 4.34), "lid button (part not picked ⚠️)": (19.4, 19.4),
    }
PARTS = {
    "bus_A": ["M6", "tap M3"], "bus_B": ["M6", "tap M3"], "bus_C": ["M6", "tap M3"], "bus_mod_in": ["M8", "M6"], "bus_mod_neg": ["M8"], "bus_mod_pos": ["M8", "M10"],
    "bus_pack_neg": ["M8", "M6", "tap M3"], "bus_pack_pos": ["M10", "M6", "tap M3"], "strap_main": ["M8", "M6"], "g10_bay": ["M4", "M8", "SB175 knurl clearance", "hex pockets are polygons", "GV14 nut relief"],
    "deck1": ["M4", "M3", "stud tip clearance"], "deck2": ["M4", "M3", "tie"], "plate_front": ["M4", "vent", "M4 float + washer (bent-tab tolerance)", "flush stud M4"], "plate_rear": ["M4", "vent", "fan grid", "M5", "M4 float + washer (bent-tab tolerance)", "clinch nut M3"], "module_endplate": ["M6", "tap M3"],
    "chg_bracket": ["M3"], "g10_floor": ["M4"], "diffuser_f": ["M3", "air", "edge vent"], "lid": ["M3", "clinch nut M3", "flush stud M3", "M3 inlet flange", "lid button", "M3 float + washer (lid skirt)"], "body_half_A": ["tap M4", "clinch nut M3", "M4"], "body_half_B": ["tap M4", "clinch nut M3", "M4"], "mylar_cap": ["pole"]}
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
    return bad

# ---- PEM bond joints (review-pebond M1, M2): torque in docs/torque.md vs PEM's own ratings, and screw engagement vs PEM thread length ----
# (rec. tightening torque or None, torque-out, source). Limit = min(rec, 0.6 x torque-out). Typed from PEM sheets, not from the model.
PEM_LIMITS = {
    "S-M3-0": (None, 0.9, "PEM S/CLS datasheet, perf. table, 5052-H34, M2-M3 shank code 0: torque-out 0.9 N·m, pushout 280 N"),
    "FH-M4-12": (2.1, 2.9, "PEM FH-M4-12 product page, 1.6 mm aluminium: rec. nut torque 2.1, torque-out 2.9 N·m"),
    "F-M4-2": (0.58, None, "PEM F/F4 fdata p. F-5, M4 in 5052-H34: rec. 0.58 N·m, axial 1 kN (positive control only; not used)"),
    "FH-M3-10": (None, 0.9, "⚠️ PEM FH-M3 page not read (pemnet refuses scripts): S-M3-0's torque-out taken as a floor until read"),
}
import re
def pem_limit(sku):
    rec, to, _ = PEM_LIMITS[sku]
    return min(x for x in (rec, 0.6 * to if to else None) if x is not None)
def pem_torque(lines=None):
    """Every torque.md table row tagged "PEM <SKU>": its Use torque (5th column, first N·m number) must be <= min(rec, 0.6 x torque-out); every bond SKU
    in tower17.BOND_SKU plus the lid FH-M3-10 must have a row. Positive control: the old row 20 ("PE lug (rear plate) ... 1.2 N·m") tagged F-M4-2 must FAIL."""
    import tower17 as t
    if lines is None:
        lines = open(os.path.join(HERE, "..", "docs", "torque.md")).read().split("\n")
    bad, seen, out = 0, set(), []
    for l in lines:
        if not l.startswith("|"): continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        for sku in PEM_LIMITS:
            if f"PEM {sku}" in l and len(c) >= 4:
                m = re.search(r"([0-9.]+)\s*N·m", c[3])
                use = float(m.group(1)) if m else None
                lim = pem_limit(sku); seen.add(sku)
                ok = use is not None and use <= lim + 1e-9
                bad += not ok
                out.append(f"  torque {sku}: use {use} N·m vs PEM limit {lim:.2f} ({c[0][:50]}) {'OK' if ok else 'FAIL'}")
    need = set(t.BOND_SKU.values()) | {"FH-M3-10"}
    for sku in sorted(need - seen):
        bad += 1; out.append(f"  torque {sku}: no torque.md row tagged 'PEM {sku}' FAIL")
    return bad, out
def pem_engagement():
    """Bond screw engagement from PEM thread length (tower17.bond_screw_ok); positive control = the old F-M4-2 rear joint."""
    import tower17 as t
    out, bad = [], 0
    for k, (c, n, t_, L, b) in t.bond_axes().items():
        if L is not None: continue
        a = b + t.BOND_RINGS[k] * t.RING_T; sl = t.BS3_L[t.BOND_RINGS[k]]; tip = a + t.TW3_T - sl
        ok, eng = t.bond_screw_ok(t.BOND_SKU[k], 0.0, b - tip, tip, t_)
        # one length longer by mistake (M3 x 6 is in the kit, S4): how far the tip stands out of the outer face
        out.append(f"  engagement {k} ({t.BOND_SKU[k]}, M3 x {sl:.0f}): {eng:.2f} of {t.PEM_THREAD[t.BOND_SKU[k]]} mm, tip {tip + t_:.2f} inside the outer face; "
                   f"M3 x 6 by mistake: tip {max(0.0, -(tip - (6 - sl)) - t_):.2f} proud {'OK' if ok else 'FAIL'}")
        bad += not ok
    okp, engp = t.bond_screw_ok("F-M4-2", 3.175 - 2.3 + 0.0, 2.7, 0.8 + 0.5 - 4.0, 3.175)
    out.append(f"  positive control: old F-M4-2 pressed from outside, M4 x 4 over 1 ring: engaged {engp:.2f} of 2.3 -> {'rejected (expected)' if not okp else 'accepted: CHECK BROKEN, FAIL'}")
    bad += okp
    return bad, out
def pe_harness_docs(text=None):
    """review-pebond M3: every PE / bond lead routed in harness17_paths.json (w_pe_*, w_a3_pe_*, w_a1_pe, w_h2b*) must be named in a docs/harnesses.md
    table row, and every bond ring (harness17.BOND_R) must be named in a row that gives its stud size (M3 / M4). Positive control: the doc with
    "w_pe_bf" removed must FAIL."""
    import json, harness17 as h
    if text is None:
        text = open(os.path.join(HERE, "..", "docs", "harnesses.md")).read()
    rows = [l for l in text.split("\n") if l.startswith("|")]
    leads = [k for k in json.load(open(os.path.join(HERE, "harness17_paths.json"))) if k.startswith(("w_pe_", "w_a3_pe", "w_a1_pe", "w_h2b"))]
    out, bad = [], 0
    for k in leads:
        ok = any(f"`{k}`" in r for r in rows); bad += not ok
        out.append(f"  harness row for {k}: {'OK' if ok else 'FAIL (no harnesses.md row names it)'}")
    for rings in h.BOND_R.values():
        for nm, *_ in rings:
            ok = any(f"`{nm}`" in r and re.search(r"M[34] ring", r) for r in rows); bad += not ok
            out.append(f"  ring size for {nm}: {'OK' if ok else 'FAIL (no row names it with an M3 / M4 ring)'}")
    return bad, out
def pem_checks():
    b1, o1 = pem_torque(); b2, o2 = pem_engagement()
    planted = ["| PE lug (rear plate, safety) (PEM F-M4-2) | M4 | – | **1.2 N·m** ⚠️ | old row 20 |"]
    bp, _ = pem_torque(planted + open(os.path.join(HERE, "..", "docs", "torque.md")).read().split("\n"))
    o1.append(f"  positive control: old row 20 (1.2 N·m on an F-M4-2) planted -> {'rejected (expected)' if bp > b1 else 'accepted: CHECK BROKEN, FAIL'}")
    print("--- PEM bond joints: torque.md vs PEM ratings, engagement vs PEM thread length (review-pebond M1, M2)")
    print("\n".join(o1 + o2))
    b3, o3 = pe_harness_docs()
    doc = open(os.path.join(HERE, "..", "docs", "harnesses.md")).read()
    bpp, _ = pe_harness_docs(doc.replace("`w_pe_bf`", "w_pe_bf"))
    o3.append(f"  positive control: harnesses.md without the w_pe_bf row -> {'rejected (expected)' if bpp > b3 else 'accepted: CHECK BROKEN, FAIL'}")
    print("\n".join(o3))
    bad = b1 + b2 + b3 + (bp <= b1) + (bpp <= b3)
    print("PEM bond joints:", "PASS" if not bad else f"FAIL ({bad})")
    return bad

if __name__ == "__main__":
    sys.path.insert(0, HERE)
    sys.exit(1 if (main() + pem_checks()) else 0)
