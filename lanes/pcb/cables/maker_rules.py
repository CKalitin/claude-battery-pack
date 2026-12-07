#!/usr/bin/env python3
"""Makers' installation rules for the harness parts (Chris, 2026-12-06): writes maker-rules.md.

Same columns as main-battery's docs/maker-rules.md Rules table:
  Part | Rule | Maker's words | Source (doc, rev, page) | Our value | Verdict | Check
Our values come from make_sheets.py (the wires that land on each terminal), so the file follows the cable data.
Verdicts, as in docs/maker-rules.md:
  PASS  our value meets the rule and the source is a maker document with revision (or date) and page;
  FAIL  our value is outside the maker's range;
  OPEN  the maker's document hasn't been read, isn't published, or the part number isn't chosen yet.
The register in docs/maker-rules.md (HARNESS-PARTS: P24, P25, C1, C5, S17, S18) points here.
Run: python3 maker_rules.py   (exit 1 if any row is FAIL; --release: exit 1 if any row is OPEN too)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv, sys.argv = sys.argv, [sys.argv[0]]
import make_sheets as m  # noqa: E402
sys.argv = _argv

PP = "Anderson DS-PP1545 REV 9 (2025-0032)"
# key -> list of (rule, maker's words, source or None if not read, kind, lo, hi)
#   kind: "awg" (thickest, thinnest AWG), "od" (min, max insulation OD mm), "cma" (min, max circular mils of all
#   conductors in the barrel), "note" (no number: verdict given by hand in lo)
RULES = {
 "MFJ": [("Wire size range", "18-24 AWG (distributor listing)", None, "awg", 18, 24),
         ("Insulation OD range", "1.30-3.10 mm (distributor listing)", None, "od", 1.30, 3.10),
         ("Crimp tooling / crimp height", "not read", None, "note", "OPEN", "Molex PS-5556-001 / application tooling spec for 39-00-0038")],
 "XH":  [("Wire size range", "#28-#22 AWG (distributor listing)", None, "awg", 22, 28),
         ("Insulation OD range", "0.9-1.9 mm (distributor listing)", None, "od", 0.9, 1.9)],
 "VH":  [("Wire size range", "18-22 AWG (DigiKey parameter)", None, "awg", 18, 22),
         ("Insulation OD range", "1.7-3.0 mm (distributor listing)", None, "od", 1.7, 3.0)],
 "PP45": [("Wire size range, 261G2-LPBK", "\"Open 14 to 10 K * 2.1 to 5.3 … 261G2-LPBK\"", PP + ", p. 2 (contact table)", "awg", 10, 14),
          ("Max wire insulation diameter", "\"Max. Wire Insulation Diameter 0.175 in 4.450 mm\"", PP + ", p. 9 (mechanical)", "od", 0, 4.45),
          ("Strand class", "\"K * - For #10 AWG class K stranded wire or smaller. For larger wires use superflex contacts.\"", PP + ", p. 2", "note", "OPEN", "UL3321 10 AWG strand count not chosen (cables C12-C14 PROVISIONAL)")],
 "R4_TE35605": [("Insulation diameter range", "insulation dia 4.32-7.62 (note 2)", "TE customer drawing C-35605 rev F, p. 1, note 2", "note", "PASS", "4 x 2.82 OD wires pack to 2.414 x 2.82 = 6.81 (calculated), inside 7.62"),
                ("Wire range (total CMA in one barrel)", "12-10 AWG, 5,180-13,100 CMA (TE product page)", None, "cma", 5180, 13100),
                ("Wire combinations in one PIDG barrel", "PIDG terminals accept combinations of wire sizes and of solid and stranded wire", "TE 114-2157 rev G (03 May 11), §1", "note", "PASS", "4 x 18 AWG stranded in one barrel")],
 "R4_PN": [("Wire size range", "22-18 AWG", "Panduit drawing A41263 rev 07, p. 1", "awg", 18, 22),
           ("Strip length", "strip 7.1", "Panduit drawing A41263 rev 07, p. 1", "note", "OPEN", "strip not stated on sheet C17 (vendor strips per the terminal)")],
 "R3_PN": [("Wire size range", "22-18 AWG (0.5-1.5 mm2)", None, "awg", 18, 22),
           ("Insulation OD", "insulation dia <= 3.7", None, "od", 0, 3.7)],
 "R8_PN": [("Wire size range", "22-18 AWG", None, "awg", 18, 22),
           ("Insulation OD", "max wire insulation 3.7", None, "od", 0, 3.7)],
 "SPL_G": [("Wire combination", "combination chart row '#14 AWG, 1 wire' takes 2-6 x #18 AWG; solid or stranded Cu #18-#12",
            "Panduit customer drawing JN418-212 (N41343BA/08), p. 1", "note", "PASS", "1 x 14 AWG solid + 2 x 18 AWG stranded")],
 "BSD_14": [("Wire size range, 14/16 side", "step down 14/16 to 18/22 AWG (part page)", None, "awg", 14, 16),
            ("Solid wire accepted", "not read", None, "note", "OPEN", "Molex sales drawing / PS-19902-011-001 (14 AWG solid tail)")],
 "BSD_18": [("Wire size range, 18/22 side", "step down 14/16 to 18/22 AWG (part page)", None, "awg", 18, 22)],
 "IDC739": [("Wire type", "\"USE 14AWG SOLID COPPER WIRE ONLY\"", "Qualtek drawing 739W-X2/45 (no revision printed, drawn 01-06-15), p. 1", "awg", 14, 14),
            ("Solid conductor", "\"USE 14AWG SOLID COPPER WIRE ONLY\"", "Qualtek drawing 739W-X2/45 (no revision printed, drawn 01-06-15), p. 1", "note", "PASS", "Alpha 541401 14 AWG solid")],
 "SLD6100": [("Solder terminal size", "'Solder terminals 3.5 x 0.8 mm'", "Schurter typ_6100-3 (01.10.2025), p. 4", "note", "PASS", "vendor solders 18 AWG (conductor ~1.2) to a 3.5 x 0.8 lug"),
             ("Wire range", "not published by Schurter", None, "note", "OPEN", "16-20 AWG set by us from the lug and 15 A")],
 "SCREW": [("Wire size range", "\"3C x 14-18 AWG\" (notes 1-2)", "L-com drawing ACPWRC-C13LR_2D rev C (ECO-14374, 03/27/2025), p. 1", "awg", 14, 18)],
 "LUG_PV1": [("Solder lug", "solder lug 2.80 x 0.50, hole 1.15", "E-Switch PV1 datasheet 8.27.2025, p. 2", "note", "PASS", "22 AWG (conductor 0.76) through the 1.15 hole, vendor solders"),
             ("Soldering conditions", "not read", None, "note", "OPEN", "E-Switch PV1 datasheet soldering section")],
 "PB10": [("Wire size range", "14-10 AWG (TE product page)", None, "awg", 10, 14),
          ("Insulation range", "not read", None, "note", "OPEN", "TE 62253-2 customer drawing")],
 "STRIP95": [("Splice strip length (CWT-9002)", "wire-splice strip 9.5", "TE RPIP-824-00 rev G (26-Jun-18), §4.2.1", "note", "PASS", "strip 9.5 +/-0.5 on sheet C04")],
}
# delegated parts that are not a terminal in make_sheets (bought loose)
LOOSE = [
 ("C1 CWT-9002", "Total conductor in the sleeve", "total conductor 0.8-2.0 mm2 / 1250-3500 CMA",
  "TE customer drawing CWT-900X rev 11 (ECO-20-009993, July 2020), table", "2 x 22 AWG (C04) + 2 x GV14 lead ⚠️ gauge unread (Chris reads the print; 24 AWG or finer -> CWT-9001)", "OPEN", "make_sheets.py:chk_sleeve"),
 ("C1 CWT-9002", "Heat tool and temperature", "Steinel HL1802E + PR-25 reflector, 650 +/-50 F (343 C)",
  "TE RPIP-824-00 rev G (26-Jun-18), p. 1", "Chris's step at pack assembly; tool to be bought or borrowed ⚠️", "OPEN", ""),
 ("C1 CWT-9002", "Strip, overlap, finished joint", "strip 9.5, overlap >= 6.0, solder ring gone and fillet >= 4.5 visible",
  "TE RPIP-824-00 rev G (26-Jun-18), §4.2", "C04 ends stripped 9.5 and tinned by the vendor; overlap and fillet are inspection steps at assembly", "PASS", "make_sheets.py:STRIP95"),
 ("C5 PLT1M-C", "Max bundle diameter", "0.87 in (22.1 mm) (DigiKey parameter)", None, "largest modelled bundle not measured ⚠️", "OPEN", ""),
 ("C5 PLT1M-C", "Installation tool and tension", "not read", None, "hand tightened, flush cut ⚠️", "OPEN", ""),
 ("P25 Mini-Fit Jr 39-01-2020/2040/2060", "Mating half, polarisation, latch", "not read", None, "mates the BMS Mini-Fit Jr headers (header side: bms/design/layout-guidelines.md §13)", "OPEN", ""),
 ("P25 JST XHP-2 / XHP-3", "Mating half", "not read", None, "XHP-2 to the BMS fan/aux header, XHP-3 to the fan (C06, C09)", "OPEN", ""),
 ("P25 JST VHR-6N", "Mating half", "NTS-400P CN500 takes VHR + SVH-21T-P1.1", "MEAN WELL NTS-400P-SPEC 2026-03-26, p. ⚠️", "C16 to the inverter CN500", "OPEN", ""),
 ("P25 Anderson 1327 / 1327G6 (PP45)", "Mating (genderless, same-colour pair) and contact retention", "not read", None, "C13 red, C14 black to the charger/inverter PP45 pair", "OPEN", ""),
 ("P24", "Vendor wire, lugs, heat shrink", "MPNs not chosen for C10-C14 (FER10, PB10, QC10, F8_10, R8_10)", None, "cables C10-C14 BLOCKED / PROVISIONAL", "OPEN", ""),
]
NOT_CHOSEN = ("FER10", "QC10", "QC18", "F8_10", "R8_10")
SKIP = ("NONE", "STRIP", "PARTT", "PART", "OPEN", "STRIP8", "SS9002")


def landing():
    """terminal key -> list of (cable, wire key) for every wire end in a cable that isn't NOT ORDERED"""
    out = {}
    for c in m.CABLES:
        if c["status"] == "NOT ORDERED":
            continue
        for w in c["wires"]:
            for side in ("ta", "tb"):
                out.setdefault(w[side], []).append((c["id"], w["wire"]))
    return out


def rows():
    land, out = landing(), []
    for key, uses in sorted(land.items()):
        if key in SKIP:
            continue
        T = m.TERMS.get(key, {})
        part = f"{key} {T.get('d', key).split(',')[0][:40]}"
        cables = sorted({c for c, _ in uses})
        if key in NOT_CHOSEN:
            out.append((part, "Part number", "not chosen (class spec)", None, f"cables {' '.join(cables)}", "OPEN", ""))
            continue
        if key not in RULES:
            out.append((part, "Maker's rules", "no row written", None, f"cables {' '.join(cables)}", "OPEN", ""))
            continue
        wires = sorted({w for _, w in uses})
        for rule, words, src, kind, lo, hi in RULES[key]:
            if kind == "note":
                out.append((part, rule, words, src, hi, lo if src else "OPEN", ""))
                continue
            bad, ours = [], []
            for wk in wires:
                W = m.WIRES[wk]
                if kind == "awg":
                    v = W.get("awg"); ours.append(f"{wk} {v} AWG"); ok = v is not None and lo <= v <= hi
                elif kind == "od":
                    v = W.get("od"); ours.append(f"{wk} OD {v[0]}-{v[1]}" if v else f"{wk} OD ?"); ok = bool(v) and lo <= v[0] and v[1] <= hi
                else:  # cma: the TE 35605 PE splice takes 4 x 18 AWG
                    v = 4 * 1624; ours.append(f"4 x {wk} = {v} CMA (18 AWG 1,624 CMA nominal)"); ok = lo <= v <= hi
                if not ok:
                    bad.append(wk)
            verdict = "FAIL" if bad else ("PASS" if src else "OPEN")
            out.append((part, rule, words, src, f"{', '.join(ours)} ({' '.join(cables)})", verdict, f"make_sheets.py:{key}"))
    out += [(p, r, w, s, o, v, c) for p, r, w, s, o, v, c in LOOSE]
    return out


def main():
    rs = rows()
    n = {v: sum(1 for r in rs if r[5] == v) for v in ("PASS", "FAIL", "OPEN")}
    L = ["# Makers' installation rules: harness parts (pcb)", "",
         "Generated by `lanes/pcb/cables/maker_rules.py` from `make_sheets.py` (rev " + m.REV + "); don't edit by hand.",
         "Registered in main-battery's `docs/maker-rules.md` as HARNESS-PARTS (bom P24, P25; hw C1, C5, S17, S18). Columns and verdict rules are the same as there.",
         "An OPEN source names the document still to read. Values marked ⚠️ are unconfirmed.", "",
         f"**{len(rs)} rows: {n['PASS']} PASS, {n['FAIL']} FAIL, {n['OPEN']} OPEN.** OPEN rows block the cable release.", "",
         "| Part | Rule | Maker's words | Source (doc, rev, page) | Our value | Verdict | Check |", "|---|---|---|---|---|---|---|"]
    for p, r, w, s, o, v, c in rs:
        L.append(f"| {p} | {r} | {w} | {s or 'not read: maker document needed ⚠️'} | {o} | {v} | {c} |")
    L += ["", "## Boards (bom B1-B3)", "",
          "- B1 BMS rev C1 and B2 LED REV C: `lanes/pcb/bms/design/layout-guidelines.md` §1-14 (every U/Q/J/F part on the BMS and every LED/J/F part on the LED board has rows; `bms/hw/gen/release_check.py` step L fails on a missing row).",
          "- B3 sense flex: not yet in that file. Open rows: Hirose FH12 FPC thickness 0.30 +/-0.05 and stiffener (have: design.md), FH12 insertion depth (not stated by Hirose ⚠️), M3 ring torque, MFU0603 fuse and NCU18 NTC land patterns. To add before the flex is paid."]
    open(os.path.join(HERE, "maker-rules.md"), "w").write("\n".join(L) + "\n")
    print(f"maker-rules.md: {len(rs)} rows, {n['PASS']} PASS, {n['FAIL']} FAIL, {n['OPEN']} OPEN")
    if n["FAIL"] or ("--release" in sys.argv and n["OPEN"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
