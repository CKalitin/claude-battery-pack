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
    "deck1": ["M4", "M3", "stud tip clearance"], "deck2": ["M4", "M3", "tie"], "plate_front": ["M4", "vent", "M4 float + washer (bent-tab tolerance)", "flush stud M4"], "plate_rear": ["M4", "vent", "fan grid", "M5", "M4 float + washer (bent-tab tolerance)", "flush nut M4"], "module_endplate": ["M6", "tap M3"],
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
if __name__ == "__main__":
    sys.exit(1 if main() else 0)
