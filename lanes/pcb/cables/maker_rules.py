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
MX = "Molex SD 55560000-SD rev A3 (2021-04-14), sh. 2"
MXA = "Molex ATS 638190901 rev A (2018-04-24) ⚠️ distributor-hosted copy"
XHC = "JST XH catalogue (no rev printed, PDF 2025-07-30)"
VHC = "JST VH catalogue (no rev printed, PDF 2026-01-09)"
PN = "Panduit drawing A41543 rev 15A (06-15-26), sh. 1"
BSD = "Molex SD-19164-029 rev B (2024-06-21), table"
FSD = "Panduit FSD82-12-C: drawing A41667 (N41667BA/30), sh. 2"
PN10 = "Panduit PN10-56R-D: drawing A41186 rev 14, sh. 1"
DNF10 = "Panduit DNF10-250FIB-D: drawing A41196 rev 20 (10/17/2019), sh. 1"
DNF = "Panduit DNF18-250FIB-M: drawing A41196 rev 20 (10/17/2019), sh. 1"
# key -> list of (rule, maker's words, source or None if not read, kind, lo, hi)
#   kind: "awg" (thickest, thinnest AWG), "od" (min, max insulation OD mm), "cma" (min, max circular mils of all
#   conductors in the barrel), "note" (no number: verdict given by hand in lo)
RULES = {
 "MFJ": [("Wire size range", "\"18-24\"", MX, "awg", 18, 24),
         ("Insulation OD range", "\"INS. RANGE ⌀ (1.3-3.1)\"", MX, "od", 1.30, 3.10),
         ("Crimp tooling / crimp height", "hand tool 63819-0901: crimp height 1.00-1.10 (18 AWG), 0.80-0.90 (22 AWG); strip 3.00-3.30; IPC-620 class 2 needs insulation OD 1.70-2.30 with this tool",
          MXA + ", pp. 1, 3", "note", "OPEN", "sheets don't yet state crimp height or strip 3.0-3.3; A18 2.75-2.9, P18 2.6-2.95, A22 1.52-1.62 are outside the hand tool's 1.70-2.30, so the vendor must use a production applicator whose spec covers them (ask in the quote)")],
 "XH":  [("Wire size range", "\"SXH-001T-P0.6 #28 to #22 (0.08 to 0.33) 0.9 to 1.9\"", XHC + ", p. 3", "awg", 22, 28),
         ("Insulation OD range", "same row: 0.9 to 1.9 mm", XHC + ", p. 3", "od", 0.9, 1.9),
         ("Contact variant", "SXH-001T-P0.6N is #26-#22, OD 1.3-1.9 (p. 3)", XHC + ", p. 3", "note", "PASS", "sheets name SXH-001T-P0.6 (not -P0.6N); F26 OD 1.2-1.4 would fail the -N variant")],
 "VH":  [("Wire size range", "\"SVH-21T-P1.1 #22 to #18 (0.33 to 0.83) 1.7 to 3.0\"", VHC + ", p. 2", "awg", 18, 22),
         ("Insulation OD range", "1.7 to 3.0; \"When using the retainer mountable type housing ... φ 1.7 to φ 2.2\"", VHC + ", p. 2", "od", 1.7, 3.0),
         ("Housing type", "VHR-6N is the N type; retainer type is VHRR-nN (no 6-way)", VHC + ", p. 2 housing table", "note", "PASS", "VHR-6N, so the 1.7-3.0 range applies, not 1.7-2.2")],
 "PP45": [("Wire size range, 261G2-LPBK", "\"Open 14 to 10 K * 2.1 to 5.3 … 261G2-LPBK\"", PP + ", p. 2 (contact table)", "awg", 10, 14),
          ("Max wire insulation diameter", "\"Max. Wire Insulation Diameter 0.175 in 4.450 mm\"", PP + ", p. 9 (mechanical)", "od", 0, 4.45),
          ("Strand class", "\"K * - For #10 AWG class K stranded wire or smaller. For larger wires use superflex contacts.\"", PP + ", p. 2", "note", "OPEN", "C13, C14: CNC Tech 1332-10 has 41 strands of 26 AWG; class K has 30 AWG strands, so ours are coarser and Anderson doesn't say if that is allowed ⚠️: ask the vendor, and pull-test a sample")],
 "R4_TE35605": [("Insulation diameter range", "insulation dia 4.32-7.62 (note 2)", "TE customer drawing C-35605 rev F, p. 1, note 2", "note", "PASS", "4 x 2.82 OD wires pack to 2.414 x 2.82 = 6.81 (calculated), inside 7.62"),
                ("Wire range (total CMA in one barrel)", "\"CIRCULAR MIL AREA: 2.63mm² -6.64mm² (5180-13100)\"", "TE customer drawing C-35605 rev F, sh. 1 title block", "cma", 5180, 13100),
                ("Wire combinations in one PIDG barrel", "PIDG terminals accept combinations of wire sizes and of solid and stranded wire", "TE 114-2157 rev G (03 May 11), §1", "note", "PASS", "4 x 18 AWG stranded in one barrel")],
 "R4_PN": [("Wire size range", "\"#22-18 AWG [0,5-1,5 mm2] SOLID OR STRANDED COPPER WIRE.\" (note 5A)", PN, "awg", 18, 22),
           ("Insulation entry", "\"Ø.160 [4,1] MIN REF.\"", PN, "od", 0, 4.1),
           ("Strip length", "\"WIRE STRIP LENGTH: 7/32\\\" +1/32 -0 [5,6mm +0,8 -0]\" (note 6)", PN, "note", "PASS", "strip 5.6 to 6.4 is on sheets C15 and C17")],
 "R4_10": [("Wire size", "\"#12-10 AWG [4,0-6,0 mm2] STRANDED AND SOLID COPPER\"", "Panduit PN10-8R-L part drawing, note 1C", "awg", 10, 12),
           ("Strip length", "\"WIRE STRIP LENGTH: 9/32\\\" [7,1 mm +0,8 -0]\" (note 3)", "Panduit PN10-8R-L part drawing, note 3", "note", "PASS", "strip 7.1 +0.8/-0 is on sheet C14")],
 "STRIP12": [("Strip length and conductor", "strip 12-13, 18-8 AWG solid or stranded", "Dinkle DT-66-C11W sheet v1.1 (2025-03-08), pp. 2-3 ⚠️ sibling of the charger's DT-66-B11W-02", "note", "PASS", "C10, C12: strip 12 to 13, not tinned")],
 "R3_PN": [("Wire size range", "\"#22-18 AWG [0,5-1,5 mm2] SOLID OR STRANDED COPPER WIRE.\" (note 5A)", PN, "awg", 18, 22),
           ("Insulation entry", "\"Ø.160 [4,1] MIN REF.\" (no max-insulation line on the drawing; web page 4.1)", PN, "od", 0, 4.1),
           ("Strip length", "\"WIRE STRIP LENGTH: 7/32\\\" +1/32 -0 [5,6mm +0,8 -0]\" (note 6)", PN, "note", "PASS", "strip 5.6 to 6.4 is on sheets C03 and C17")],
 "R8_PN": [("Wire size range", "\"#22-18 AWG [0,5-1,5 mm2] SOLID OR STRANDED COPPER WIRE.\" (note 5A)", PN, "awg", 18, 22),
           ("Insulation entry", "\"Ø.160 [4,1] MIN REF.\" (web page also lists 3.8 ⚠️; A18 max 2.9 fits both)", PN, "od", 0, 3.8),
           ("Strip length", "5.6 +0.8/-0 (note 6)", PN, "note", "PASS", "strip 5.6 to 6.4 is on sheet C02 (MAKER VALUES)")],
 "R8_TE": [("Wire range (CMA)", "\"509-3260\" CMA, 22-16 AWG", "TE customer drawing C-34114 rev D3 (28APR2022), sh. 1", "cma", 509, 3260),
           ("Temperature", "170 C max", "TE customer drawing C-34114 rev D3 (28APR2022), sh. 1", "note", "PASS", "128 to 132 C at the fuse top after a 300 A burst (main-battery's heat model)"),
           ("Strip length and tool", "not on the customer drawing", None, "note", "OPEN", "the vendor strips and crimps to TE's SOLISTRAND instructions; sample pull and millivolt drop on sheet C02")],
 "SPL_G": [("Wire combination", "combination chart row '#14 AWG, 1 wire' takes 2-6 x #18 AWG; solid or stranded Cu #18-#12",
            "Panduit customer drawing JN418-212 (N41343BA/08), p. 1", "note", "PASS", "1 x 14 AWG solid + 2 x 18 AWG stranded")],
 "BSD_14": [("Wire size range, B end", "\"191640043 | SBA-631 | ... | 22-18 | 16-14\"", BSD, "awg", 14, 16),
            ("Max insulation OD", "\"MIWD .195 (4.95)\" (note 5: maximum wire insulation diameter)", BSD, "od", 0, 4.95),
            ("Solid wire accepted", "not stated in SD-19164-029 rev B, PS-19902-011 or PS-19902-013, or on the part page", BSD, "note", "OPEN", "A14S is 14 AWG SOLID (C16 L and N tails): maker silent, so not approved. Replacement chosen: WAGO 221-412 (rows below); sheet C16 changes at the next sheet rev, held while the PCBWay rev U quote is open")],
 "BSD_18": [("Wire size range, A end", "\"191640043 | SBA-631 | ... | 22-18 | 16-14\"", BSD, "awg", 18, 22),
            ("Max insulation OD", "\"MIWD .195 (4.95)\"", BSD, "od", 0, 4.95)],
 "IDC739": [("Wire type", "\"USE 14AWG SOLID COPPER WIRE ONLY\"", "Qualtek drawing 739W-X2/45 (no revision printed, drawn 01-06-15), p. 1", "awg", 14, 14),
            ("Solid conductor", "\"USE 14AWG SOLID COPPER WIRE ONLY\"", "Qualtek drawing 739W-X2/45 (no revision printed, drawn 01-06-15), p. 1", "note", "PASS", "Alpha 541401 14 AWG solid")],
 "SLD6100": [("Solder terminal size", "'Solder terminals 3.5 x 0.8 mm'", "Schurter typ_6100-3 (01.10.2025), p. 4", "note", "PASS", "vendor solders 18 AWG (conductor ~1.2) to a 3.5 x 0.8 lug"),
             ("Wire range", "not published by Schurter", None, "note", "OPEN", "16-20 AWG set by us from the lug and 15 A")],
 "SCREW": [("Wire size range", "\"3C x 14-18 AWG\" (notes 1-2)", "L-com drawing ACPWRC-C13LR_2D rev C (ECO-14374, 03/27/2025), p. 1", "awg", 14, 18)],
 "LUG_PV1": [("Solder lug", "solder lug 2.80 x 0.50, hole 1.15", "E-Switch PV1 datasheet 8.27.2025, p. 2", "note", "PASS", "22 AWG (conductor 0.76) through the 1.15 hole, vendor solders"),
             ("Soldering conditions", "PV1 datasheet gives none; E-Switch guide: \"soldering irons of 30 watt maximum with a tip temperature of 345°C (650°F) for 2-3 seconds\"", "E-Switch Recommended Soldering Guidelines (PDF 2022-07-26), p. 1 ⚠️ company-wide, not PV1-specific", "note", "OPEN", "sheet C07 doesn't state it yet: add '≤ 30 W iron, ≤ 345 °C, 2-3 s' to LUG_PV1 at the next sheet rev (held while the PCBWay rev U quote is open)")],
 "PB10": [("Wire size range", "\"WIRE SIZE IS #14-#10 AWG.\" (note 3)", "TE customer drawing C-62253 rev H (27NOV2012)", "awg", 10, 14),
          ("Insulation range", "\"INSULATION RANGE IS 3.81-5.08 [.150-.200] DIA.\" (note 4)", "TE customer drawing C-62253 rev H (27NOV2012)", "od", 3.81, 5.08)],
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
 ("C5 PLT1M-C", "Max bundle diameter", "\"PLT1M ... .87 (22)\"", "Panduit PLT series drawing W10001CA rev 36A (10.02.24)", "largest modelled bundle not measured ⚠️", "OPEN", ""),
 ("C5 PLT1M-C", "Installation tool and tension", "tools GTS-E, GS2B-E, PTS, PPTS, STS2; GTS-E dial 1-3 for 2.5 mm-wide ties", "Panduit PLT1M-M datasheet; GTS-E instructions PA27725A01 rev 03 (9-2017), chart A-B", "hand tightened, flush cut: no tension control ⚠️ use GTS-E at 1-3 at pack assembly", "OPEN", ""),
 ("P25 Mini-Fit Jr 39-01-2020/2040/2060", "Mating half, terminals, live mating", "\"PART MATES WITH MOLEX PLUG #5559,#172762-0*** AND HEADERS #5566, #5569.\" (note 5); \"FEMALE TERMINAL #5556\" (note 6); \"NOT TO BE MATED OR UNMATED WHILE CIRCUITS ARE LIVE\" (note 8)", "Molex SD-5557-003 rev K1 (2024-03-04)", "BMS J202-J208 are 5569 headers (Molex 55690002-SD, layout-guidelines.md); in the mates-with list; 39-00-0038 is a 5556 terminal; plugged with the pack off (assembly order)", "PASS", ""),
 ("P25 JST XHP-2 / XHP-3", "Mating half", "XHP-2/-3 housings and B2B/B3B-XH-A headers in one series table (no explicit mates-with sentence)", XHC + ", pp. 4-5", "XHP-2 to the BMS fan/aux header, XHP-3 to the fan (C06, C09)", "PASS", ""),
 ("P25 JST VHR-6N", "Mating half", "NTS-400P CN500 takes VHR + SVH-21T-P1.1; VH catalogue lists VHR-6N with B6P-VH", "MEAN WELL NTS-400P-SPEC 2026-03-26, p. ⚠️; " + VHC + ", pp. 2-3", "C16 to the inverter CN500", "OPEN", ""),
 ("P25 Anderson 1327 / 1327G6 (PP45)", "Mating and contact retention", "standard housings \"Will not mate with finger proof housings\"; \"Min. Contact / Spring Retention Force | 20 | 90\" (lbf | N); contact \"snaps over the end of the retaining spring ... Tug slightly\"", "Anderson DS-PP1545 rev 12 (2026-0059); assembly sheet 1S1072 REV 14, p. 2", "C13 red, C14 black: standard 1327/1327G6 both sides (not FP); tug test on each contact at the vendor", "PASS", ""),
 ("C16 L/N joint WAGO 221-412 (replaces BSD_14/BSD_18 at next sheet rev)", "Conductor range, per clamp", "\"Solid conductor 0.2 … 4 mm² / 24 … 12 AWG\"; \"Stranded conductor 0.2 … 4 mm² / 24 … 12 AWG\"; \"Fine-stranded conductor 0.14 … 4 mm² / 24 … 12 AWG\"", "WAGO 221-412 data sheet, version 10.12.2026, p. 3", "A14S 14 AWG solid in one clamp, A18 18 AWG stranded in the other (one conductor per clamp, 2 clamps)", "PASS", ""),
 ("C16 L/N joint WAGO 221-412", "Ratings", "UL: \"Rated voltage (UL) 600 V\", \"Rated current UL 20 A\"; IEC 450 V / 32 A; cULus UL 486C E69654; T85, 105 °C continuous", "WAGO 221-412 data sheet, version 10.12.2026, pp. 2-4", "120 VAC, 4 A (400 W / 110 V); lid ambient < 85 °C", "PASS", ""),
 ("C16 L/N joint WAGO 221-412", "Strip length and fit", "\"Strip length 11 mm\"; 13.1 x 8.3 x 18.6 mm (w x h x d)", "WAGO 221-412 data sheet, version 10.12.2026, p. 3", "vendor strips 11 and closes the lever; lid fit confirmed by main-battery 10 Dec (v17 STL voxel check: 28 x 10 x 21 free side by side at ~(131, 56, 304.5); keep out of y < 42 over the 5191 lift-out and the strap-top nut; levers closed before the lid shuts; tied to the A2 bundle)", "PASS", ""),
 ("P24", "Vendor wire, lugs, heat shrink", "MPNs picked 2026-12-12: FER10 Panduit FSD82-12-C, R8_10 PN10-56R-D, QC10 DNF10-250FIB-D, QC18 DNF18-250FIB-M (PB10 TE 62253-2 earlier); F8_10 none", None, "cables C05, C10-C14 BLOCKED / PROVISIONAL; sheets take the MPNs at the next rev", "OPEN", ""),
 ("F8_10 M8 flag ring, 12-10 AWG", "Part number exists", "no catalog M8 (5/16 in) flag for 12-10 AWG (DigiKey API, TE 36269-36274 stop at 1/4 in, JST FG5.5 to #10; 2 web searches); none needed now", None, "C11, C13 (2151 studs): straight Panduit PN10-56R-D (main-battery OK 12 Dec). C12, C14 (node B): Klauke 41R8 (below). F8_10 leaves the sheets at the next rev", "PASS", ""),
 ("Node B lug Klauke 41R8 (C12 P2, C14 P4)", "Fit at node B", "90 deg tubular lug, 6 mm2, M8, tinned Cu: b 14, c1 10.0, l3 13, d4 6.5, d2 8.4 (\"41R8 ... M8 ... 3,5 9 14 8,4 6,5 10,0 13\"); STEP: t 1.40, barrel axis 16.25, top 14.8", "Klauke main catalogue 2014, p. 36; Klauke STEP 41R8.stp (2020-09-18)", "main-battery 12 Dec, cad/checks/nodeb_klauke_41R8.py: full v17 build with both lugs, no interference; + copper 40.0 (>= 10), chassis 16.3 (>= 7); P2 barrel to P4 tongue 0.87 (same node); length change < 2", "PASS", ""),
 ("Node B lug Klauke 41R8", "Conductor class", "\"For multi-stranded round shaped conductors e.g. VDE 0295 Class 2\"", "Klauke main catalogue 2014, p. 36", "UL3321 10 AWG is finer stranded than class 2 ⚠️: ask Klauke, or the crimp die / first-article pull test must show it", "OPEN", ""),
 ("Node B lug Klauke 41R8", "Listing, tool, source", "cULus logo on the web page, no file number; catalogue die chart K05 hex or K5 indent for 6-50 mm2", "Klauke series page (read 2026-12-12); main catalogue 2014", "UL file and die not confirmed ⚠️; buy: Cablectrix UK GBP 20.42 / 50 (2026-12-12); no DigiKey part", "OPEN", ""),
 # Box-air NTC picked by main-battery 15 Dec (bom P17, H4 lid/front harness to BMS J9); values as main-battery read them, not yet re-read by pcb
 ("P17 TEWA TT02-10KC8-T105-1500 (H4 box-air NTC, to J9)", "Lead gauge in the Mini-Fit terminal", "2 x AWG24 TPE leads 1.5 m; Molex 39-00-0038/0039 \"18-24\" AWG",
  "TEWA TT02 Rev 00 (24.09.2015), p. 1 (read by main-battery); " + MX, "AWG24, inside 18-24: crimp straight into J9, no splice; cut to 200 mm, strip the outer jacket", "PASS", ""),
 ("P17 TEWA TT02-10KC8-T105-1500", "Single-core insulation OD in the insulation grip", "TEWA doesn't publish it; Molex \"INS. RANGE ⌀ (1.3-3.1)\"",
  "TEWA TT02 Rev 00 (24.09.2015), p. 1: not stated; " + MX, "unknown ⚠️: the vendor measures it >= 1.30, or builds it up with heat shrink under the insulation grip (put on the sheet at the next rev)", "OPEN", ""),
 ("P17 TEWA TT02-10KC8-T105-1500", "B value matches firmware", "10 k +/-1 %, B25/85 3435 K +/-1 %",
  "TEWA TT02 Rev 00 (24.09.2015), p. 1 (read by main-battery)", "firmware lanes/firmware/fw/core/pc_temp.c B = 3435.0 (10 k, B 3435): matches", "PASS", ""),
]
RULES.update({
 # MPNs picked 2026-12-12 (helper pcb-terminal-mpns; key values re-read by pcb from the Panduit PDFs). C05 and C10-C14 are
 # outside the rev U quote; make_sheets.py TERMS take these MPNs at the next sheet rev (held until the PCBWay quote, PCB-30).
 "FER10": [("Wire size", "\"10 | [6,00] | YELLOW | G, H, I, K, M\" (wire classes)", FSD, "awg", 10, 10),
           ("Insulation OD", "MAX. WIRE INSUL. DIA. \"0.24 [6,1]\"", FSD, "od", 0.0, 6.1),
           ("Strip, pin, tool", "strip 5/8 [15,9] +1/32 -0; L 20.0, pin 12.0; tools CT-1002 etc., \"++TOOL/PART NOT A UL LISTED COMBINATION\" for CT-1003", FSD, "note", "OPEN",
            "UL3321 10 AWG strand class vs G/H/I/K/M not checked ⚠️; NPB-360-12TB terminal pin length / strip not read ⚠️; sheet must say strip 15.9, tool CT-1002 (not CT-1003)")],
 "R8_10": [("Wire size", "\"#12-10 AWG [4,0-6,0 mm2] STRANDED AND SOLID COPPER\"", PN10, "awg", 10, 12),
           ("Insulation OD", "\"Ø .120 [3,05] MIN WIRE INSULATION\"; \"Ø .225 [5,72] MAX WIRE INSULATION\"", PN10, "od", 3.05, 5.72),
           ("Hole, length, strip, tool", "5/16 in, H .33 [8,4]; L 30.7, W 13.2, M (hole centre to sleeve end) .95 [24,1]; \"WIRE STRIP LENGTH: 9/32\" [7,1 mm +0,8 -0]\"; tools CT-1550/1551 (\"NOT UL/CSA WITH #10AWG SOLID\"), CT-2500", PN10, "note", "OPEN",
            "M8 stud fits. 2151 studs (C11 P1b, C13 P3): main-battery 12 Dec says straight rings fit; harness17 models them straight (lugS, hole-to-wire 30 / 24, ring Ø17), so this replaces F8_10 there. Node B (C12, C14): NOT this part (main-battery 12 Dec sweep: a straight or flag ring hits the SB175, deck 2, the shunt PCB or the wall at every exit angle); C14 needs a 90 deg up-turned ring, MPN open. Strip 7.1 not on the sheets yet")],
 "QC10": [("Tab size", "\".250 X .032 [6,3 X 0,8]\"", DNF10, "note", "PASS", "relay tabs 6.3 x 0.8 (TE V23134)"),
          ("Wire size", "\"12-10 | 4,0-6,0 | YELLOW\"; \"STRANDED COPPER WIRE ONLY\"", DNF10, "awg", 10, 12),
          ("Insulation OD", "INSUL. DIA. \".22 [6,0]\" (no minimum given)", DNF10, "od", 0, 6.0),
          ("Current, strip, tool", "no current rating stated; strip 3/8 [9,5] +1/32 -0; tools CT-1550 / CT-1551", DNF10, "note", "OPEN",
           "20 A through one 0.250 receptacle not rated by Panduit ⚠️ (C11 is BLOCKED on this and on the relay position anyway)")],
 "QC18": [("Tab size", "\".250 X .032 [6,3 X 0,8]\"", DNF, "note", "PASS", "relay 85/86 tabs and the 62253-2 piggyback male tab, 6.3 x 0.8"),
          ("Wire size", "\"22-18 | 0,5-1,0 | RED\"; \"STRANDED COPPER WIRE ONLY\"", DNF, "awg", 18, 22),
          ("Insulation OD", "MAX. WIRE INSUL. DIA. \".14 [3,6]\" (no minimum given)", DNF, "od", 0.0, 3.6),
          ("Strip and tool", "strip 9/32 [7,1] +1/32 -0; UL tools CT-1525, CT-2500", DNF, "note", "OPEN", "strip 7.1 and tool not yet on sheet C05")],
})
NOT_CHOSEN = ("F8_10", "FER10")   # FER10: 24 Dec, bare strands go straight into the charger clamp
MPN_PICK = {"R8_10": "Panduit PN10-56R-D", "QC10": "Panduit DNF10-250FIB-D", "QC18": "Panduit DNF18-250FIB-M"}
SKIP = ("NONE", "STRIP", "PARTT", "PART", "OPEN", "STRIP8", "STRIP6T", "STRIP_C10", "SS9002")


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
        part = f"{key} {MPN_PICK[key]}" if key in MPN_PICK else f"{key} {T.get('d', key).split(',')[0][:40]}"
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
                    v = W.get("od"); ours.append((f"{wk} OD {v[0]}-{v[1]}" + (f" ({W['od_flag']})" if W.get("od_flag") else "")) if v else f"{wk} OD ?"); ok = bool(v) and lo <= v[0] and v[1] <= hi
                else:  # cma: total circular mils in the barrel; 18 AWG wires only (nominal 1,624 unless the wire states its own)
                    n = T.get("nwire", 1); v = n * W.get("cma_wire", 1624); ours.append(f"{n} x {wk} = {v} CMA"); ok = W.get("awg") == 18 and lo <= v <= hi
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
