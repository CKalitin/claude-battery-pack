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
    "FH-M3-10": (1.1, 1.7, "PEM FH-M3-10ZC product page, 1.6 mm aluminium: rec. nut torque 1.1, torque-out 1.7 N·m, pushout 600 N (read by review-pebond2, 2026-12-04)"),
}
# ISO 2320:2015 first-assembly prevailing torque max, ALL-METAL nuts, property class 6 / 5 / 04 (fasteners.eu ISO 2320 tables, read 2026-12-04):
# M3 0.43, M4 0.9 N·m; nylon-insert nuts max 50 % of these (footnote e). The all-metal values are used for both (conservative for the nylocs).
# ⚠️ ISO 2320 covers steel nuts; the A2 nuts here are taken to the same limits: measure the run-down torque on the driver and reject a nut above it.
# A prevailing-torque joint's Use torque (total, as read on the driver) must leave >= 0.3 N·m of clamping torque above it.
PREV_MAX = {"M3": 0.43, "M4": 0.9}
NYLOC_PREV = PREV_MAX
NYLOC_MIN_CLAMP = 0.3
TOOL_TOL = 0.06                   # Wiha TorqueVario-S ±6 % (wiha.com 36850 / 26463): Use x 1.06 must stay <= the PEM limit
# Each PEM joint class has its own row in docs/torque.md, keyed by a tag `[joint:<key>]` (review-pebond2 MINOR 3: a shared "PEM S-M3-0" text let the
# bond row go missing while the lid-screw row still matched). key -> (PEM SKU, thread, nyloc?)
PEM_JOINTS = {"bond-clinch": ("S-M3-0", "M3", False), "bond-front-stud": ("FH-M4-12", "M4", True), "bond-lid-stud": ("FH-M3-10", "M3", True),
              "lid-screws": ("S-M3-0", "M3", False)}      # True: prevailing-torque nut (nyloc or all-metal) on the joint
# ---- lock type of every PE / bond joint (review-pebond4 MAJOR 1): each must be a POSITIVE lock - a prevailing-torque nut (all-metal or nyloc) or a
# conical spring washer that holds clamp through coat / ring creep. A tooth washer alone (with a plain nut or a screw) holds only while preload lasts.
POSITIVE = ("prevailing", "nyloc", "spring")
def bond_locks():
    """joint -> (lock type, what). From the model's hardware constants (tower17), so a change there is seen here."""
    import tower17 as t
    out = {k: (t.FRONT_LOCK if t.BOND_SKU[k].startswith("FH-M4") else (t.BOND_LOCK, f"DIN 6796 M3 conical spring washer (h {t.TW3_T}) + ISO 7380 M3"))
           for k in t.BOND_SKU}
    out["lid"] = ("nyloc", "DIN 985 M3 nyloc on FH-M3-10")
    return out
def lock_check(locks=None):
    """FAIL any bond joint whose lock is not in POSITIVE, and the torque.md bond rows must name the positive part. Positive controls (pem_checks):
    the d16f770 front stud (ISO 4032 plain nut + DIN 6797 J: 'tooth') and the d16f770 wall screws (DIN 6797 J M3: 'tooth') must FAIL."""
    locks = locks or bond_locks(); out, bad = [], 0
    for k, (lt, what) in sorted(locks.items()):
        ok = lt in POSITIVE; bad += not ok
        out.append(f"  lock {k}: {lt} ({what}) {'OK' if ok else 'FAIL (tooth washer / plain nut alone: preload-only lock)'}")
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
def pem_engagement():
    """Bond screw engagement from PEM thread length (tower17.bond_screw_ok); positive control = the old F-M4-2 rear joint."""
    import tower17 as t
    out, bad = [], 0
    for k, (c, n, t_, L, b) in t.bond_axes().items():
        if L is not None: continue
        a = b + t.ring_stack(k); sl = t.BS3_L[t.BOND_RINGS[k]]; tip = a + t.TW3_T - sl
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
    """review-pebond M3 / pebond2 MINOR 3: every PE / bond lead routed in harness17_paths.json (w_pe_*, w_a3_pe_*, w_a1_pe, w_h2b*) must be named in a
    docs/harnesses.md table row, and every bond ring (harness17.BOND_R) must be written "`<ring>` (M3 ring)" / "(M4 ring)" with the size taken from
    the model's hardware on that joint (tower17.BOND_SKU: FH-M4 -> M4, S-M3 -> M3), never a different size anywhere. The splice ring pe_ring_F1 must
    also name its part (TE 35605). Positive controls (pem_checks): w_pe_bf row removed; "(M3 ring)" after pe_ring_RB deleted (P8); pe_ring_RB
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
    ok = any("`pe_ring_F1`" in r and "35605" in r for r in rows); bad += not ok
    out.append(f"  splice ring part named (TE 35605, 12-10 AWG M4): {'OK' if ok else 'FAIL'}")
    return bad, out
# ---- stale part numbers (review-pebond3 MAJOR 4): a superseded part named in an ordering or build document would get bought or fitted.
# superseded part -> (what replaced it, docs that must not name it except in a struck-through / "was" / "replaces" context)
STALE = {"19073-0132": "TE 35605 (PE splice ring, pcb rev S: the Molex insulation entry won't take 4 x 18 AWG)",
         "0190730132": "TE 35605 (Molex DigiKey number of the rejected splice ring)",
         "DIN 985 M4": "DIN 980 M4 all-metal lock nut on the front PE stud (review-pebond3 M3, pebond4 M1)",
         "90045A111": "McMaster 93795A205 zinc steel DIN 980V (an A2 lock nut galls on the stainless stud)",
         "PN18-8R-C": "Panduit P18-8R-C uninsulated on pe_ring_F2 (the PN18's sleeve ends over the light pipe)"}
# Class rules (review-pebond4 MAJOR 2: the literal "DIN 985 M4" missed "DIN 985 nyloc" and "nyloc" alone): a superseded part pattern on any line that
# names the joint's context. (pattern, context pattern, exclude pattern, use instead)
FRONT_CTX = r"FH-M4-12|front[ -]stud|front PE|front-plate PE"
STALE_RX = [(r"nyloc|DIN 985|ISO 10511", FRONT_CTX, r"lid|FH-M3", "DIN 980V M4 all-metal lock nut (McMaster 93795A205) on the front PE stud"),
            (r"ISO 4032|plain nut", FRONT_CTX, r"$^", "DIN 980 M4 all-metal lock nut (review-pebond4 M1: a plain nut holds only on preload)"),
            (r"DIN 6797 J M4|internal-tooth washer \(DIN 6797 J M4", FRONT_CTX, r"$^", "no washer on the front stud (review-pebond4 M1)"),
            (r"DIN 6797 J M3|internal-tooth|tooth washer", r"S-M3-0|wall (PE )?bond|bond screw|clinch-nut screw|wall clinch", r"lid|FH-M3|lid-screw",
             "DIN 6796 M3 conical spring washer (McMaster 91477A121) under each S-M3-0 bond screw (review-pebond4 M1)")]
STALE_DOCS = ("versions/v17-option-d/README.md", "docs/hardware-bom.md", "docs/torque.md", "docs/harnesses.md", "docs/v16-decisions.md", "docs/enclosure.md")
HIST = ("~~", "was ", "were ", "replaces", "replaced", "superseded", "rejected", "instead of", "until review-pebond", "not the ", "history", "losing", "pattern", "positive control", "dropped", "old ")
def stale_docs(texts=None):
    """Every line of STALE_DOCS that names a superseded part FAILS unless the line marks it as history (HIST words) - per D58 rows, only the
    D58 row is scanned in v16-decisions.md. Also the S17 BOM row must carry the TE 35605 DigiKey link. Positive controls (pem_checks): the old
    README step 0 text ("the PE splice ring (Molex 19073-0132, ...") and the old S17 link must FAIL."""
    out, bad = [], 0
    root = os.path.join(HERE, "..")
    texts = texts or {d: open(os.path.join(root, d)).read() for d in STALE_DOCS}
    for d, txt in texts.items():
        for i, l in enumerate(txt.split("\n"), 1):
            if d.endswith("decisions.md") and "D58" not in l:
                continue
            for pn, new in STALE.items():
                if pn in l:
                    seg = l[max(0, l.index(pn) - 160): l.index(pn) + 40].lower()
                    if not any(h in seg for h in HIST):
                        bad += 1; out.append(f"  stale part {pn} in {d}:{i} (use {new}) FAIL")
            for pat, ctx, exc, new in STALE_RX:
                if not re.search(ctx, l, re.I):
                    continue
                for m in re.finditer(pat, l, re.I):
                    seg = l[max(0, m.start() - 160): m.end() + 40]
                    if not any(h in seg.lower() for h in HIST) and not re.search(exc, seg, re.I):
                        bad += 1; out.append(f"  stale '{m.group(0)}' in {d}:{i} (use {new}) FAIL"); break
    s17 = [l for l in texts.get("docs/hardware-bom.md", "").split("\n") if l.startswith("| S17 ")]
    ok = len(s17) == 1 and "digikey" in s17[0].lower() and "35605" in s17[0].split("](")[-1] if s17 else False
    bad += not ok; out.append(f"  hardware-bom S17 buy link names TE 35605: {'OK' if ok else 'FAIL'}")
    out.append(f"  stale part numbers in {len(texts)} build / order docs: " + ("none" if bad == (not ok) else "see above"))
    return bad, out
def stud_thread():
    """Front PE stud, worst case (tower17.stud_past at L - PEM_L_TOL): >= 1.4 past the nut, nut at DIN 980 h max. Positive controls: DIN 985 nyloc +
    washer (review-pebond3), DIN 6796 M4 (h 1.3, McMaster 91477A141) under an ISO 4032 (the review's option a), and DIN 980 h max over the old DIN
    6797 J must FAIL."""
    import tower17 as t
    rm = [t.RING_TMAX["pe_ring_F1"], t.RING_TMAX["pe_ring_F2"]]
    L = 12.0 - t.PEM_L_TOL
    now = t.stud_past(L, t.PT, rm, t.TW_T, t.BNUT_H)
    pcs = [("DIN 985 nyloc + DIN 6797 J (review-pebond3)", t.stud_past(L, t.PT, rm, 0.5, 5.0)), ("DIN 6796 M4 1.3 + ISO 4032 3.2", t.stud_past(L, t.PT, rm, 1.3, 3.2)),
           ("DIN 980 h max 4.2 + DIN 6797 J 0.5", t.stud_past(L, t.PT, rm, 0.5, 4.2))]
    bad = now < t.THREAD_PAST_MIN
    out = [f"  front stud FH-M4-12, worst case (L {L} = 12 - {t.PEM_L_TOL}, sheet +{t.SHEET_TOL}, SCS raise {t.SCS_STUD_RAISE:.2f}, coat {t.COAT_MAX}, rings {rm}, "
           f"washer {t.TW_T}, DIN 980 nut h max {t.BNUT_H}): {now:.2f} mm past the nut vs {t.THREAD_PAST_MIN} {'OK' if not bad else 'FAIL'} "
           f"(as bought, McMaster 93795A205 Ht {t.BNUT_H_BUY}: {t.stud_past(L, t.PT, rm, t.TW_T, t.BNUT_H_BUY):.2f}; full nut engaged: stud end past the nut top)"]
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
    pcs.append(("lid stud at 0.5 N·m (nyloc clamp 0.07)", pem_torque([l.replace("**0.9 N·m total", "**0.5 N·m total") if "[joint:bond-lid-stud]" in l else l for l in tq])[0] > b1))
    for nm, r in pcs:
        o1.append(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("--- PEM bond joints: torque.md vs PEM ratings, engagement vs PEM thread length (review-pebond M1, M2; pebond2 MINOR 2, 3)")
    print("\n".join(o1 + o2))
    b3, o3 = pe_harness_docs()
    doc = open(os.path.join(HERE, "..", "docs", "harnesses.md")).read()
    hp = [("harnesses.md without the w_pe_bf row", doc.replace("`w_pe_bf`", "w_pe_bf")),
          ("P8: '(M3 ring)' after pe_ring_RB removed", doc.replace("`pe_ring_RB` (M3 ring)", "`pe_ring_RB`")),
          ("P9: pe_ring_RB written as an M4 ring", doc.replace("`pe_ring_RB` (M3 ring)", "`pe_ring_RB` (M4 ring)")),
          ("splice ring part number removed", doc.replace("35605", "ring"))]
    for nm, d in hp:
        r = pe_harness_docs(d)[0] > b3
        pcs.append((nm, r))
        o3.append(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("\n".join(o3))
    b6, o6 = lock_check()
    for nm, lk in (("d16f770 front stud: ISO 4032 + DIN 6797 J", dict(bond_locks(), F=("tooth", "ISO 4032 M4 + DIN 6797 J M4"))),
                   ("d16f770 wall screw BF: DIN 6797 J M3 + M3", dict(bond_locks(), BF=("tooth", "DIN 6797 J M3 + ISO 7380 M3")))):
        r = lock_check(lk)[0] > b6; pcs.append((nm, r))
        o6.append(f"  positive control: {nm} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("--- lock type of every PE / bond joint (review-pebond4 M1)")
    print("\n".join(o6))
    b4, o4 = stale_docs(); b5, o5 = stud_thread()
    root = os.path.join(HERE, "..")
    base = {d: open(os.path.join(root, d)).read() for d in STALE_DOCS}
    sp = [("README step 0 naming the Molex splice ring", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. on its stud the PE splice ring (Molex 19073-0132, 12-10 AWG M4)"})),
          ("S17 linked to DigiKey 0190730132", dict(base, **{STALE_DOCS[1]: base[STALE_DOCS[1]].replace("/35605/", "/0190730132/")})),
          ("hardware-bom.md:194 as at d16f770", dict(base, **{STALE_DOCS[1]: base[STALE_DOCS[1]] + "\n| Front PE bond stud (SCS FH-M4-12: rings + DIN 6797 J + DIN 985 nyloc) | stud = SCS; S3, S2 |"})),
          ("harnesses.md:112 as at d16f770", dict(base, **{STALE_DOCS[3]: base[STALE_DOCS[3]] + "\n| A3 PE bonds | front stud FH-M4-12: DIN 6797 J M4 + nyloc, 1.5 N·m |"})),
          ("wall bond with a tooth washer", dict(base, **{STALE_DOCS[0]: base[STALE_DOCS[0]] + "\n0. ring, internal-tooth washer, ISO 7380 M3 x 4 into each wall clinch nut (S-M3-0)"}))]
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
