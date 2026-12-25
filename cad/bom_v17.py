"""v17 (option D) SendCutSend BOM. No new live quotes: each part is scaled from its v16.3 quote (docs/v16-bom.md) by the
model flats: price17 = price16 x (A17/A16 + C17/C16) / 2, A = flat bounding box, C = cut length. Parts without a v16 twin
are scaled from the nearest same-material part, floor $5. Every scaled line is an estimate (⚠️) until re-quoted from the
DXF flats in versions/v17-option-d/scs_dxf (cad/flats17.py). Run after flats17: ~/.venvs/cad/bin/python cad/bom_v17.py
Writes versions/v17-option-d/bom.md and bom.json (read by cad/analysis/budget_D.py)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "concepts", "contactor"))
VER = os.path.join(HERE, "..", "versions", "v17-option-d")

def v16_flats():
    """(bbox area mm2, cut mm) of the v16.3 parts, measured from tower15 / C1 with the same method as flats17."""
    import ezdxf
    from build123d import Plane, section
    import tower15 as t5, flats15
    from c1_power_module import build as c1
    out = {}
    def sec(solid, axis):
        bb = solid.bounding_box()
        c = {"x": (bb.min.X + bb.max.X) / 2, "y": (bb.min.Y + bb.max.Y) / 2, "z": (bb.min.Z + bb.max.Z) / 2}[axis]
        pl = {"x": Plane.YZ.offset(c), "y": Plane.XZ.offset(-c), "z": Plane.XY.offset(c)}[axis]
        faces = [pl.to_local_coords(f) for f in section(solid, section_by=pl).faces()]
        from build123d import Compound
        b = Compound(faces).bounding_box()
        return b.size.X * b.size.Y, sum(w.length for f in faces for w in f.wires())
    def dxf(path):
        msp = ezdxf.readfile(path).modelspace()
        xs, ys, cut = [], [], 0.0
        for e in msp:
            if e.dxf.layer != "CUT":
                continue
            if e.dxftype() == "CIRCLE":
                cut += 2 * math.pi * e.dxf.radius
            else:
                p = [(v[0], v[1]) for v in e.get_points()]
                xs += [a for a, _ in p]; ys += [a for _, a in p]
                cut += sum(math.dist(a, c) for a, c in zip(p, p[1:] + p[:1]))
        return (max(xs) - min(xs)) * (max(ys) - min(ys)), cut
    for side in (-1, 1):
        f = flats15.body_flat(side)[0]
        out["body_half_A" if side < 0 else "body_half_B"] = dxf(f)
    out["lid"] = dxf(flats15.lid_flat()[0])
    out["plate_front"] = sec(t5.plate(True), "x"); out["plate_rear"] = sec(t5.plate(False), "x")
    out["module_endplate"] = sec(t5.module_endplates()[0].solids()[0], "x")
    out["g10_floor"] = sec(t5.g10_floor(), "z"); out["g10_frame"] = sec(t5.g10_frame(), "z")
    out["tray1"] = sec(t5.tray1(), "z"); out["tray2"] = sec(t5.tray2(), "z")
    out["diffuser_f"] = sec(t5.diffuser(), "x")
    out["mylar_top"] = sec(t5.g10_top(), "z"); out["mylar_spacer"] = sec(t5.spacers().solids()[0], "x")
    bars = t5.busbars()
    out["bus_ABC"] = sec(bars["A"], "z")
    c = c1("gv14up")
    out["g10_plate"] = sec(c.parts["g10_plate"], "z"); out["g10_sb_cheek"] = sec(c.parts["g10_sb_cheek_0"], "x")
    for n in ("bus_mod_in", "bus_mod_load", "bus_mod_neg"):
        out[n] = sec(c.parts[n], "z")
    out["bus_pack_pos"] = (74.6 * 80.3, 2 * (74.6 + 80.3)); out["bus_pack_neg"] = (229.6 * 76.8, 2 * (229.6 + 76.8))   # v16-bom.md sizes
    out["strap_main"] = (122.0 * 19.0, 2 * (122.0 + 19.0))
    return out

# v17 part: (label, qty, v16 twin for scaling, v16.3 price each, note, quote status)
PARTS = [
    ("body_half_A", "body_half_A (5052 .063, 12 bends, gloss red, 8 M4 taps, 4 S-M3-0 clinch nuts)", 1, "body_half_A", 174.98, "live SCS cart 2026-12-24 (v17e_body_half_A): 8 x 90 + 4 x 30 deg bends DOWN, 4 S-M3-0 install UP (head on the inner face), 8 M4 taps, Gloss Red, no DFM warning"),
    ("body_half_B", "body_half_B (5052 .063, 10 bends, gloss red, 6 M4 taps, 5 S-M3-0 clinch nuts)", 1, "body_half_B", 157.35, "live SCS cart 2026-12-24 (v17e_body_half_B): 6 x 90 + 4 x 30 deg bends UP, 5 S-M3-0 install DOWN (head on the inner face), 6 M4 taps, Gloss Red, no DFM warning"),
    ("lid", "lid (5052 .063, 6 bends, gloss red, 1 FH-M4-12 earth stud)", 1, "lid", 109.39, "live SCS cart 2026-12-24 (v17h_lid, earth stud moved): 6 x 30 deg bends DOWN, FH-M4-12 install DOWN (head flush on the outer face), Gloss Red"),
    ("plate_front", "plate_front (5052 .125, hole grid, black powder coat, 1 FH-M4-12 PE stud)", 1, "plate_front", 213.52, "live SCS cart 2026-12-24 (v17g_plate_front, 618 round holes, MB-57): Matte Black (MB-22), FH-M4-12 install DOWN (head flush on the outer face), no DFM warning"),
    ("plate_rear", "plate_rear (5052 .125, full grid, black powder coat, 2 S-M3-0 clinch nuts)", 1, "plate_rear", 240.70, "live SCS cart 2026-12-24 (v17d_plate_rear, full grid): Matte Black (MB-22), 2 S-M3-0 install DOWN (head on the inner face), Ø6.0 fan holes"),
    ("module_endplate", "module_endplate (6061 .313; feet, rail slots)", 2, "module_endplate", 62.75, "live SCS cart 2026-12-24: qty 2 = 125.50, deburr, 4 M3 taps"),
    ("g10_floor", "g10_floor (G10 .125, flat)", 1, "g10_plate", 88.52, "live SCS cart 2026-12-24"),
    ("chg_bracket", "chg_bracket (5052 .063, 1 bend) for the charger side holes", 2, "body_half_A", 8.23, "live SCS cart 2026-12-24 (v17f, cross slot in the foot): qty 2 = 16.46, one 90 deg bend (part is symmetric, direction immaterial)"),
    ("deck1", "deck1 (G10 .250)", 1, "tray1", 167.26, "live SCS cart 2026-12-24 (v17j_deck1: no stud holes, three corners 2 mm in, + window edge at y 11), no DFM warning"),
    ("deck2", "deck2 (G10 .125)", 1, "tray2", 96.06, "live SCS cart 2026-12-24 (v17d_deck2)"),
    ("g10_bay", "g10_bay (G10 .125)", 1, "g10_plate", 93.38, "live SCS cart 2026-12-24 (v17h_g10_bay), no DFM warning"),
    ("g10_key", "g10_key (G10 .125): stop and barrier beside the 5191", 1, "g10_plate", 9.23, "live SCS cart 2026-12-24 (v17i_g10_key), no DFM warning"),
    ("mylar_cap", "mylar_cap (Mylar .010, folded by hand)", 1, "mylar_top", 18.45, "live SCS cart 2026-12-24 (v17e)"),
    ("mylar_spacer", "mylar_spacers (Mylar .010)", 13, "mylar_spacer", 4.38, "live SCS cart 2026-12-24: qty 13 = 56.94 (9 in the pack, 4 spare)"),
    ("bus_A", "bus_A (Cu .125): positions A and C, order qty 2 (C is A turned over end for end)", 2, "bus_ABC", 31.01, "live SCS cart 2026-12-24 (v17h_bus_A, 25.5 mm wide): qty 2 = 62.02, M3 x 0.5 tapped by SCS, deburr"),
    ("bus_B", "bus_B (Cu .125): position B only, order qty 1 (its tap is centred, 0.36 mm off bus_A's since 24 Dec)", 1, "bus_ABC", 43.37, "live SCS cart 2026-12-24 (v17h_bus_B, 25.5 mm wide): qty 1, M3 x 0.5 tapped by SCS, deburr"),
    ("bus_pack_pos", "bus_pack_pos (Cu .125, 2 bends)", 1, "bus_pack_pos", 56.76, "live SCS cart 2026-12-24: bent Z (90 up at y -19.2, 90 down at y 34.6), deburr, 1 M3 tap"),
    ("bus_pack_neg", "bus_pack_neg (Cu .125, 2 bends)", 1, "bus_pack_neg", 61.91, "live SCS cart 2026-12-24 (v17k_bus_pack_neg, node-A slot 8.6 x 9.8 along y): bent Z (90 up at x -116.8, 90 down at x -170.6), deburr, 1 M3 tap"),
    ("bus_mod_pos", "bus_mod_pos (Cu .125, + rail)", 1, "bus_mod_load", 35.05, "live SCS cart 2026-12-24, deburr"),
    ("bus_mod_neg", "bus_mod_neg (Cu .125, - rail)", 1, "bus_mod_neg", 23.76, "live SCS cart 2026-12-24: 1 M4 tap"),
    ("bus_mod_in", "bus_mod_in (Cu .125, in-bar)", 1, "bus_mod_in", 12.97, "live SCS cart 2026-12-24 (v17h_bus_mod_in)"),
    ("strap_main", "strap_main (Cu .125, 2 bends)", 1, "strap_main", 33.77, "live SCS cart 2026-12-24 (v17h_strap_main): bent Z (90 up at y 3.3, 90 down at y 28.6), deburr"),
    ("diffuser_f", "diffuser_f (white acrylic .118)", 1, "diffuser_f", 16.64, "live SCS cart 2026-12-24 (v17c_diffuser_f, no fuse window)"),
]
FLOOR = 5.0
UNCHANGED = tuple(p[0] for p in PARTS)   # live prices or identical to the v16.3 parts: quote stands

def main():
    import tower17 as t17
    st = json.load(open(os.path.join(VER, "scs_dxf", "parts.json")))
    old = v16_flats()
    rows, tot, tot_a, tot_c = [], 0.0, 0.0, 0.0
    for key, label, qty, twin, p16, note in PARTS:
        a17, c17 = st[key]["w"] * st[key]["h"], st[key]["cut"]
        a16, c16 = old[twin]
        f = (a17 / a16 + c17 / c16) / 2
        each = p16 if key in UNCHANGED else max(FLOOR, p16 * f)
        q = "✓" if key in UNCHANGED else "⚠️"
        tot += qty * each
        tot_a += qty * (each if key in UNCHANGED else max(FLOOR, p16 * a17 / a16))
        tot_c += qty * (each if key in UNCHANGED else max(FLOOR, p16 * c17 / c16))
        rows.append(dict(key=key, label=label, qty=qty, p16=p16, f=round(f, 2), each=round(each, 2), total=round(qty * each, 2), note=note, ok=q,
                         w=st[key]["w"], h=st[key]["h"], cut=c17, bends=st[key]["bends"]))
    L = ["# v17 option D: SendCutSend BOM (USD, live cart 2026-12-24)", "",
         "Generated by `cad/bom_v17.py` from the model flats (`cad/flats17.py`, DXFs and `DFM_report.txt` in `scs_dxf/`). "
         "Every price is the live SendCutSend cart line of 2026-12-24 (bends, PEM hardware, taps, deburr and powder coat included). The Factor column is kept for reference only.", "",
         "| Part | Qty | Flat w × h [mm] | Cut [mm] | v16.3 ea | Factor | Each | Total | Basis | |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['label']} | {r['qty']} | {r['w']} × {r['h']} | {r['cut']:.0f} | {r['p16']:.2f} | {r['f']:.2f} | {r['each']:.2f} | {r['total']:.2f} | {r['note']} | {r['ok']} |")
    L += [f"| **SCS total** | | | | | | | **{tot:,.0f}** | under the $2,000 sponsorship cap by ${2000 - tot:,.0f} ⚠️ | |", "",
          f"- Sensitivity of the scaling method: area-only **${tot_a:,.0f}**, cut-length-only **${tot_c:,.0f}** (both ⚠️).",
          "- G10 .125 is in stock at SCS (2026-11-30; .063 and .187 are out): deck 1, deck 2 and the bay plate are live .125 prices.",
          "- Not in the total: shipping and tax (SCS shows them only after an address; ≈ $19 shipping on 3 Dec ⚠️).",
          "- SCS PEM hardware in the cart lines (D58): FH-M4-12 × 2 (lid earth stud and front plate, heads flush outside), S-M3-0 × 2 (rear plate, inside), S-M3-0 × 4 (body A, inside) + 5 (body B, inside) = 13; all in the prices above.",
          "- The three series bars are 25.5 mm wide, so SCS taps their M3 sense holes (its tapping needs a part of at least 1 in).", ""]
    open(os.path.join(VER, "bom.md"), "w").write("\n".join(L))
    json.dump(dict(rows=rows, total=tot, total_area=tot_a, total_cut=tot_c), open(os.path.join(VER, "bom.json"), "w"), indent=1)
    print(f"SCS {tot:.0f}  area-only {tot_a:.0f}  cut-only {tot_c:.0f}")
    for r in rows:
        print(f"  {r['key']:16s} x{r['qty']} f {r['f']:.2f} each {r['each']:.2f}")

if __name__ == "__main__":
    main()
