"""Cable sheets + BOM for NextPCB. This file is the single source: edit CABLES, then run
     TMPDIR=... ~/.venvs/cad/bin/python make_sheets.py --budget   (budget-quote bundle, pages stamped)
     TMPDIR=... ~/.venvs/cad/bin/python make_sheets.py            (release bundle: refused while anything is PROV/OPEN)
Every run first proves each check fires on a planted fault (selftest), then runs the checks on CABLES; any failure
stops the run before a file is written. sheets/Cxx.pdf are always written; all_cables.pdf + bom.csv only pass the gate."""
import csv, textwrap, os, collections, re, sys, copy, math, itertools, datetime, subprocess, hashlib, argparse
os.chdir(os.path.dirname(os.path.abspath(__file__)))
EXTRAS = ("C03", "C10", "C11", "C12", "C13", "C14", "C15", "C17")   # rev AI: priced as option B (every cable ready-made, for the one-night build); Chris decides on PCB-30, until then they stay HOME BUILD. Before: cables quoted as budget-only priced extras (extras/ in the quote zip). Rev X briefly carried C12-C14; Chris 18 Dec (via main-battery): "Okay, I think I'll have to order it and do it myself", so none
REV = "AI"   # AI = main-battery 1805 and 1925 (24 Dec, full CAD check clean at fc44f45f): lid earth stud at (123, 39) with four single Panduit PN18-8R-C rings instead of the shared TE 35605 splice, so C15 earth gets its own ring and C17 lid leads are 130 / 130 and the chassis lead 400; C15 with inlet, C16 with outlet and C17 are finished before they meet the pack; C02 B+ wire CNC Tech 1332-18 FEP (200 C) on a bare TE 34114 ring (170 C), length 162 unchanged; C03, C10-C15 and C17 priced as option B. AH = main-battery's routes of 24 Dec (harnesses.md 3b, real Panduit sleeves, corrected inverter sockets): new lengths C02 LOAD+ and GND, C10-C17; C13, C14 two wires per pole; no ferrules; C17 front M4 rings PN18-8R-C (insulated); C15 insulation test with the charger on. AG = C14 note: second ring is a Panduit PN10-8R-L on an M4 screw into the negative busbar (M5 bolt and nut deleted); no length changed. AF = distributor stock counts removed from the source notes (DigiKey API terms, public repo); no part, length or drawing content changed. AE = C14 note: second wire moves from node B to its own M5 bolt on the negative busbar; C13 note: rings at 237 and 315 deg; no part or length changed. AD = 10 AWG wire OD marked as listed, not measured; C13 and C14 notes name the pack-end choice (two PN10-56R-D per stud, one wire each); no part or length changed. AC = lengths of C06, C09, C13, C14, C16 VOID (24 Dec, main-battery): the model had the inverter's sockets in the wrong places and the inverter rises 3.0 mm; numbers left in place but stamped VOID, no other change. AB = C05 RELEASED (24 Dec): push-on current settled (UL 310 heating test, 3 A at 22 AWG, against the 0.2 A coil); no part or length changed on any cable. C13 / C14 BLOCKED (one PP45 contact drawn per pole, the inverter has two) and new check chk_positions; C06 / C09 / C16 marked for quotation only (the inverter end rises at least 3 mm). AA = main-battery run y (22 Dec): Molex piggyback deleted (overlapped pin 85), AC_SENSE 22 AWG crimped with C10 in one DNF10 on pin 30; real routes: C10 140, C11 320, C12 260, C13 310, C14 160; C05 PROVISIONAL (push-on rating). Z = main-battery full run n (20 Dec): all five 10 AWG leads on true 3 x OD arcs, relay not moved: C10 160, C11 350, C12 300, C14 180 (C13 340 unchanged); C05 coil - 170; C10 / C11 on the same 1332 FEP wire as C12-C14.
#           Y = MB-47 (19 Dec, main-battery harnesses.md) + 41R8 designed out (C12 330, C14 200 on PN10-56R-D; C11 route 275, 340): lid outlet Qualtek 738W-X2/35 with solder lugs ("Delete the fucking part": no WAGO, splice or tails); C16 ends strip 6 tinned; PE splice on the lid stud; C15 carries its own PE (380) to it; C17 lid tails 60 / 90 and chassis lead 310 (P18-8R-C); lid bond and charger PE leads gone.
#           X = X = Chris MB-44 (18 Dec, via main-battery): "crimping JSDs and minifits, I'm not going to do that. But crimping your splices, your rings, the high voltage stuff ... I'm completely fine with doing high voltage harnesses myself." Vendor set = the cables with Mini-Fit Jr / JST crimps: C02, C04, C06, C07, C08, C09 and C16 alone. C16 now ships with its outlet-side ends stripped (L/N 11 for WAGO, FG 12.7 for the JN418 G joint), no WAGOs, no G joint, no 14 AWG tails, no vendor HIPOT; Christopher makes the outlet joints with C17 at lid fit and runs the mains insulation test (main-battery build steps). C16 A2 route 69.9 -> 65 (main-battery d96ec21c, 17 Dec): still 120 + 150 = 270. New status HOME BUILD (Christopher builds, not quoted): C03, C15, C17; C10-C14 home-built too once the relay layout is settled. Ring swap agreed 12 Dec: R8_10 = Panduit PN10-56R-D (A41186 rev 14) on C11 and C13 (were F8_10, no catalog part), Klauke 41R8 90 deg tube lug on C12 and C14 (main-battery fit check nodeb_klauke_41R8.py), routes C12 176.1, C14 171.4 (main-battery cc97b7c1). chk_mains accepts an INSULATION TEST note as well as HIPOT. W = main-battery C16 WAGO solid fit (16 Dec, PCB-30): the 10 Dec spot put the +x WAGO inside the outlet body; the pair now stands side by side 0.8 apart, clear of the outlet body (tail reach 38 of 60, mains to LV >= 8.5, fuse lift-out PASS); leads stay 270 (new route shorter, the extra goes into the 150 lid loop), tails 60 -> 65 (min-length: route 38 + WAGO and IDC offsets + 10 = 60, ordered min 62). C18 box-air NTC REMOVED: the BMS board has no J9 (Chris B31 2026-11-30: "Sensor on board taking over is good", J209 cut, TH1301 does box air); new check chk_board: every BMS end must name a header on bms.kicad_pcb with that pin count. V = Chris PCB-30 "B" (2026-12-16: two vendor sets on the new sheets, re-quote): C16 L/N joints WAGO 221-412 lever connectors (data sheet 10.12.2026: 24-12 AWG solid, stranded, fine-stranded; UL 486C 600 V 20 A; strip 11) replace the Molex 19164-0043 step-down splices (Molex silent on solid wire); keep-out y < 42 (5191 lift-out), levers closed, tied to the A2 bundle (main-battery lid fit 10 Dec). New C18 box-air NTC (TEWA TT02-10KC8-T105-1500, DigiKey 1912-1041-ND, main-battery P17 2026-12-15): vendor buys it, cuts the leads to 200, crimps Mini-Fit into J9; single-core OD measured, heat-shrink build-up under the grip if < 1.30. Maker crimp and strip values on the Mini-Fit, PN18 and PV1 sheets: Mini-Fit 39-00-0038 crimp height 1.00-1.10 (18) / 0.80-0.90 (22) / 0.78-0.88 (24 AWG), strip 3.0-3.3, production applicator (Molex ATS 638190901 rev A); Panduit PN18 strip 5.6 +0.8/-0 (A41543 note 6); PV1 solder <= 30 W, <= 345 C, 2-3 s (E-Switch). U = main-battery PE bond fix 2336165 (clean): w_pe_bf cut 110 (route 50.8), front ring Panduit P18-8R-C UNINSULATED (A41263 rev 07) replaces PN18-8R-C (sleeve over the light pipe); front stud nut DIN 980V is pack hardware, not harness. T = whole vendor-built set for one quote (team lead 2026-12-04): C02, C06, C08, C15 released too (Alpha 3051/3075, Panduit PN18-56R-C M8 rings, JST XHP-2, L-com ACPWRC-C13LR from its drawing rev C: 14-18 AWG, 15 A 250 V); C15 + C16 + C17 = one lid harness, C17 charger PE landed in the C13 by the vendor; C05, C10-C14 left out (relay layout under review; 10 AWG wire under the PP45 4.45 mm insulation limit and the charger/inverter terminals not verified). S = NextPCB 2026-12-04 "Action Required" (supplied parts C04/C09 incomplete; C07/C16/C17 parts not exact): C04, C07, C09, C16, C17 RELEASED with exact maker MPNs (wires Alpha Wire 3051 / 3075 / 541401; rings Panduit PN18-6R-C / PN18-8R-C, splice ring TE 35605; G splice Panduit JN418-212-DN; boot Qualtek Q5-3X-3/16 on the PV1 lugs). C04 = J4 plug + 2 x 22 AWG stripped 9.5 + tinned (CWT-9002 is Chris's step, not supplied). C17 to D58 as amended by review-pebond (7a3ba00): PE splice = TE 35605 M4 ring on the front FH-M4-12 stud (4 x 18 AWG), wall/rear-plate bonds on S-M3-0 nuts (M3 rings), lid lead 220. New chk_release: a RELEASED cable must be release-ready and carry no PROV/OPEN/BLOCKED word. --quote writes quote/harness-quote-S.zip. R = lengths confirmed from main-battery post-merge tag v17-lid5 (986fb83, clean): A1 117.8 unchanged (L/N 320); C17 inlet PE now ends at the 6100-3 PE lug behind the body, route 47.9 -> 100 + 150 loop = 250 (was 270 with the 11.3 gap ⚠️, now gone). Q = Chris MB-23 "Decision: A. The part is 3 dollars? Yea option a" (main-battery 93d893c, tag v17-rear-inlet, merged): inlet Schurter 6100-3 = 3-144-633, mounted from INSIDE the lid (screw flange), solder terminals 3.5 x 0.8 (Schurter typ_6100-3.pdf (01.10.2025) p.4). C15 + C17 (+ C16 at the outlet G splice) ship as ONE vendor-built lid harness: vendor buys the inlet, hooks + solders + boots L/N/PE (Qualtek Q5-3X-1/4), fits the C13, HIPOT 1500 V AC + 20 N pull on the inlet joints + continuity. TIN1061 customer-solder ends and the loose inlet/boot lines dropped (TIN1061 kept as the chk_custsolder selftest fixture). New TERMS SLD6100 (lug 3.5 x 0.8 p.4; hole not dimensioned: drawn hole on p.3 is the generic tab drawing, scaled 1.8 line-centre ⚠️; wire range not stated, blocks release). Lengths unchanged from P (A1 117.8 -> L/N 320; harness17_paths.json at 30a6031 identical) pending main-battery post-merge confirmation; ⚠️ 6100-3 is ~2.3 deeper (E 20.5 behind the flange + 2.5) and its PE lug sits ~4 off the L/N row (1061: 10.8) while main-battery reused the 1061 joint envelope: within the 150 loop, not re-cut. P = C15 L/N re-cut from main-battery tag v17-lid4 (3f69143, 2026-12-03, clean run): A1 now ends in the L/N joints, route 117.8 -> 170 + 150 loop = 320 each (were 340/350 with straight-line gaps); the last few mm to each eyelet sit inside the joint block (covered by the 6 mm strip); other lid routes unchanged (w_a1_pe 42.4, A2 47.7, A3 outlet 84.1, lid bond 27.7; inlet PE 48.9 per main-battery, sheet keeps 48.8 + 11.3 gap ⚠️). O = lid review 4 blocker B1 (main-battery docs/lid-parts.md B1, README "Lid mains wiring order", 987e8e8): the snap-in 6162.0005 installs from the front and A1's molded C13 (36 x 26 x 22) cannot pass the 19.7 x 29.9 cut-out, so the vendor cannot ship the inlet soldered on. C15 L/N and C17 inlet PE now end stripped 6 and tinned (TERMS TIN1061, customer solder); Qualtek Q5-3X-1/4 boots 3 + 2 spare loose in C15's bag; inlet 6162.0005 a loose part Chris buys; vendor HIPOT kept on the cable before shipping, pull test dropped; new check chk_custsolder (assembly note + loose-parts line + no vendor pull/solder claim on a customer-solder end) with 3 planted faults. Lengths unchanged from N. N = lid leads re-cut from main-battery tag v17-lid3 (90a8502, 2026-12-03, full run CLEAN, lid closed) cad/harness17_paths.json, rule unchanged (route + 50 up to 10, + 150 lid loop): C15 all three leads into the A1 bundle (no L breakout, no flags): N 340 (route 131.8 = A1 120.6 to the inlet +y face + 11.2 under the body to the N eyelet ⚠️ straight line), L 350 (145.8 = 120.6 + 25.2 ⚠️), PE 180 in-pack (125.9 = A1 bundle 76.7 to the breakout + 6.8 jump ⚠️ + w_a1_pe 42.4, now modelled); C16 leads 270 (69.9 = A2 47.7 to the outlet underside + 22.2 to the splices on the outlet -y face ⚠️), solid tails 60 on the -y face (route 30 ⚠️); C17 inlet PE 270 (60.1 = 48.8 + 11.3 to the PE eyelet ⚠️), outlet PE 310 (109.6 = 84.1 + 25.5 to the G splice ⚠️), lid bond 230 (27.7), lid stud (167.5, 60); C07 300 (93.8); C04 cites v17-lid3, unchanged. M = C04 no longer consigned (main-battery 2026-12-03, Chris MB-18 "Just choose! Contactor coil, you own that"): J4 plug + 2 x 22 AWG adapter, 130 +10/-0, ends stripped 9.5 and tinned; at pack assembly Chris cuts the GV14 leads to 175 and joins them with TE CWT-9002 SolderSleeves (heat gun); new check chk_sleeve (total CMA in the sleeve range, insulation into the sleeve, wire temp, stranded); C07 button final PV1F240SS silver. L = inlet Schurter 6162.0005 (1061 short solder eyelets, main-battery 2026-12-03 evening): C15 ships as an inlet assembly (vendor hooks, solders and boots L/N, and C17's inlet PE), Qualtek Q5-3X-1/4 boots, eyelet from Schurter PCN 21996 (lug 0701.0112, 3.6 x 5.5, slot 2.0 x 2.7 scaled), pull + hipot test; new check chk_eyelet (conductor vs eyelet, boot over joint and onto insulation, boot V/C); flag fixtures kept for the selftest only. Lengths unchanged (v17-lid2). K = lid review 3 (2026-12-03): summary-text check (lengths, flag directions, ring counts, superseded phrases, README rev/status vs wire data); flag-clearance check from TE C-520128 rev Y body geometry and the 1061 tab positions measured from the p.2 vectors (L -7 / PE 0 / N +7 along the row, PE row 10.8 off L/N); C17 inlet PE flag exits -y (main-battery 1a1f4d4), 5.4 clear of L. Lengths unchanged (v17-lid2). J = lid leads re-cut from main-battery tag v17-lid2 (835412b, 2026-12-03, full run CLEAN, lid closed) cad/harness17_paths.json: A1 bundle 128.2 (C13 -> N flag, +y), L breaks out at bundle s 102.5 then w_a1_ac_L 76.7 (-y); A2 49.0; A3 59.8 / 87.1 / 26.9; H4 93.7; inlet tab row along y, faces normal to x, flags N +y, L -y, PE +y (A3 flag conflict closed by the data, check kept); PE jumper ring TE 165297 rejected (1.5-2.5 mm2, CD 165297 rev D2) -> TE 2-34108-2 (22-16 AWG, M4); lid stud (166, 60). I = lid leads re-cut in one pass from main-battery tag v17-lid-reviewed (b1139c6, 2026-12-03, lid closed) cad/harness17_paths.json: A1 128.6 (+10 flag tails), A2 48.9, A3 63.8 / 87.4 / 28.7, H4 93.8; PE splice moved to the chassis PE lug (5 x 18 AWG) with a 60 mm jumper to the M4 ring; lid stud (160.5, 60); A1 flag leads now leave along -x / +x (C15 conflict closed); C15 PE 170 in-pack from the A1 route (113.1 ⚠️ est., 2026-12-03). H = C16 outlet Qualtek 739W-X2/45 (IDC, 14 AWG solid only; main-battery pick): 14 AWG solid tails <= 60 from the IDC slots, Molex 19164-0043 Perma-Seal step-down splices on L/N, ground tail + C16 FG + C17 outlet PE in one closed-end splice; fit check knows solid/stranded and mixed splices (2026-12-03). G = C16 outlet search (no 0.8 mm-tab snap-in 5-15R found): 739W-X2/04 kept with a BENCH pull-test + panel-range note (2026-12-03). F = inlet Schurter 6162.0010 (1061), outlet tab 4.8 x 0.4 (Qualtek rev C detail) -> TE .187 x .020 receptacles 2-520182-2 / 3-520151-2, tab thickness check, flag-lead-vs-tab-plane check (2026-12-03). E = C15/C17 inlet ends on TE 2-520128-2 90 deg flag receptacles (route A1/A3 v17-lid-clean), receptacle-orientation check, A1/A3 lengths from harness17_paths.json (2026-12-03). D = lid parts (Schurter 6162.0025 inlet, Qualtek 739W-X2/04 outlet, E-Switch PV1F240SS button soldered), lid PE bond, FASTON tab-size check (2026-12-03). C = C = W3 on conductor length, min-length check, B+ 150 (2026-12-03). B = bump on every change to CABLES or the sheet text. A = sheets of 2026-12-01..03 (before the DFM review)
DATE = datetime.date.today().isoformat()
# Cables whose length must not be used: stamped on the sheet, flagged in bom.csv, and no quote or release package is written while one is
# listed. Take a cable out only when its length has been set again from a main-battery route to the corrected socket (README, rev AC).
VOID = ()   # rev AH released 24 Dec: main-battery's full pack check round 3 (03:43 Vancouver) is clean. Cables named here are held: stamped, and refused by --quote
VOID_TXT = "ON HOLD: DO NOT CUT OR ORDER"

# ---------------------------------------------------------------- wire classes (one UL style per class)
# od = (min, max) mm of the wire as bought; amp = chassis-wiring ampacity, single wire in air (estimate, PowerStream/
# NASA chassis table) -- the check uses it as the wire limit.
WIRES = {
 "S22": dict(awg=22, ul="UL1569", v=300, t=105, od=(1.50, 1.70), amp=7, txt="UL1569 22 AWG, 300 V 105 C PVC, OD 1.6 +/-0.1"),
 "S20": dict(awg=20, ul="UL1569", v=300, t=105, od=(1.70, 1.90), amp=11, txt="UL1569 20 AWG, 300 V 105 C PVC, OD 1.8 +/-0.1"),
 "P18": dict(awg=18, ul="UL1015", v=600, t=105, od=(2.60, 2.95), cond=(1.02, 1.30), amp=16, txt="UL1015 18 AWG, 600 V 105 C PVC, OD 2.6-2.95"),
 "S14": dict(awg=14, ul="UL1015", v=600, t=105, od=(3.10, 3.45), amp=32, solid=True, txt="UL1015 14 AWG SOLID, 600 V 105 C, OD 3.1-3.45 ⚠️"),
 "F10": dict(awg=10, ul="UL1332", v=300, t=200, od=(3.60, 3.75), od_flag="listed 3.68, ⚠️ not measured", amp=55, mpn=True,
             txt="CNC Tech 1332-10 FEP: 10 AWG 41/26 tinned Cu, UL1332 300 V 200 C, OD 3.68 listed (⚠️ measure on arrival)",
             src="DigiKey CA 2026-12-18 (helper pricing, /home/claude/pcb-work/homebuild/prices.md): CNC Tech 1332-10-1-0100-001-1-TS black / -004 red, 10 AWG 41/0.0159 in tinned Cu, FEP, UL1332, 300 V, 200 C, OD 3.68 mm per DigiKey parameters (⚠️ datasheet not read: measure on arrival, must be 3.05-4.45); sold per foot (Digi-Spool). Replaces the UL3321 class on C12-C14 (rev X, 18 Dec): no buyable UL3321 10 AWG meets OD <= 4.45 (found 4.6-4.75 mm); 300 V is ample on a 12.8 V pack"),
 "P10": dict(awg=10, ul="UL3321", v=600, t=150, od=(4.20, 4.45), amp=55, txt="UL3321 10 AWG fine-strand, 600 V 150 C XLPE, OD <= 4.45 (UL1015 10 AWG too fat for PP45)"),
 "A22": dict(awg=22, ul="UL1007/1569", v=300, t=105, od=(1.52, 1.62), cond=(0.72, 0.80), amp=7, mpn=True,
             txt="Alpha Wire 3051: 22 AWG 7/30, UL1569 300 V 105 C, OD 1.57",
             src="DigiKey API ProductInformation V4 2026-12-04: Alpha Wire 3051 BK005 / RD005 / BL005, 22 AWG 7/30 tinned Cu, PVC 0.41 wall, OD 0.062 in (1.57 mm), 300 V, -40..105 C, UL Style 1007/1569, Active; Alpha spec sheet 3051"),
 "A18": dict(awg=18, ul="UL1015", v=600, t=105, od=(2.75, 2.90), cond=(1.10, 1.30), amp=16, mpn=True,
             txt="Alpha Wire 3075: 18 AWG 16/30, UL1015 600 V 105 C, OD 2.82",
             src="DigiKey API 2026-12-04: Alpha Wire 3075 BK005 / WH005 / GY005 (green/yellow), 18 AWG 16/30 tinned Cu, PVC 0.81 wall, OD 0.111 in (2.82 mm), 600 V, -20..105 C, UL Style 1015, Active; conductor 16 x 0.254 bunched ~1.18 mm"),
 "H18": dict(awg=18, ul="UL1332", v=300, t=200, od=(1.75, 1.95), od_flag="listed 1.85, ⚠️ not measured", cond=(1.02, 1.30), cma_wire=1679, amp=16, mpn=True,
             txt="CNC Tech 1332-18-1-0500-004-1-S: 18 AWG 19 strands nickel-coated Cu, red FEP, UL1332 300 V 200 C, OD 1.85",
             src="DigiKey CA page 26737548, read 24 Dec 2026: 19 strands, nickel-coated copper, FEP, UL1332, 300 V, 200 C, OD 1.85, CAD 2.35 a foot, in stock; OD band +/-0.1 set by us; 1,679 CMA calculated. C02 B+ only: its ring sits on the main fuse, 128 to 132 C after a 300 A burst (docs/power-train.md), above the 105 C of Alpha 3075"),
 "A14S": dict(awg=14, ul="THHN/THWN", v=600, t=90, od=(2.55, 2.70), amp=32, solid=True, mpn=True,
             txt="Alpha Wire 541401: 14 AWG SOLID, THHN 600 V 90 C, OD 2.62",
             src="DigiKey API 2026-12-04: Alpha Wire 541401 BK005 / WH005 / GR005, 14 AWG solid bare Cu, OD 0.103 in (2.62 mm), 600 V, -40..90 C, UL THHN/THWN, Active. Building-wire class, the wire NEMA 5-15R IDC outlets take; the only 600 V 14 AWG solid hook-up stocked (UL1015 14 AWG solid not stocked at DigiKey 2026-12-04)"),
 "T24": dict(part_lead=True, awg=24, ul=None, v=None, t=105, od=None, amp=None, txt="NTC probe's own lead: TEWA TT02 2 x AWG24 TPE, single-core OD not published"),
 "F26": dict(part_lead=True, awg=26, ul="UL1007", v=300, t=80, od=(1.20, 1.40), amp=2.2, txt="fan's own lead: UL1007 26 AWG, 300 V 80 C"),
 "GV":  dict(part_lead=True, awg=None, ul=None, v=None, t=None, od=None, amp=None, txt="GV14's own coil lead (Sensata GV14 rev 28-Apr-2022 p.5: flying leads 38 cm, red X1+ / black X2-; gauge, OD and insulation not stated)"),
}
WIRE_SRC = ("UL1569 22/20 AWG OD: maker table 1.60/1.80 +/-0.1 mm (search 2026-12-03). UL1015 18 AWG OD 2.64-2.9 mm (Prysmian, IEWC, "
            "Alpha 0.111 in, Helukabel 2.9). UL3321 10 AWG OD 0.170 in = 4.32 mm (Southwire spec 53005, one source). "
            "SameSky CFM-80CF datasheet 09/12/2024 p.5 for the fan lead. UL1015 14 AWG solid OD: 1.63 mm conductor + UL1015 0.8 mm wall = 3.23 ⚠️ calc, no maker sheet read. "
            "18 AWG stranded conductor OD (cond): 1.02 solid-equivalent to 1.30 for 16 x 30 AWG (0.254 mm) bunched ⚠️ calc, no maker sheet read; used only by the solder-eyelet check.")
# Wires without solid=True are stranded. A terminal's cond = "solid" (only solid), "stranded" (only stranded) or "any" (default).

# ---------------------------------------------------------------- terminal table
# awg = (thickest, thinnest); od = (min, max) insulation OD it grips; a = max A (None: not read);
# datum = where the length is measured at that end; hole = ring hole size; None anywhere = not verified (blocks release)
TERMS = {
 "MFJ":  dict(d="Molex 39-00-0038 (tin)", awg=(18, 24), od=(1.30, 3.10), a=9, datum="housing", src="element14 1462545 / Farnell listing, 600 V; Molex PS-5556 not read", off=(14.3, 17.6), off_src="Molex 55560000-SD rev D (A1, 2018-06-17): 39-00-0038 overall 14.7 +/-0.4 from insulation-grip end to contact tip ✓; + 0-2.5 recess of the contact behind the 5557 mating face ⚠️ estimate (5557 housing drawing not read)"),
 "XH":   dict(d="JST SXH-001T-P0.6", awg=(22, 28), od=(0.9, 1.9), a=3, datum="housing", src="LCSC C140573, Buerklin", off=(9.0, 13.0), off_src="⚠️ estimate (SXH-001T-P0.6 / XHP drawings not read)"),
 "VH":   dict(d="JST SVH-21T-P1.1", awg=(18, 22), od=(1.7, 3.0), a=10, datum="housing", src="Buerklin, JLCPCB, Farnell (OD); DigiKey API 2026-12-04: JST VH system (B6P-VH header) 10 A, 250 V; SVH-21T-P1.1 18-22 AWG, VHR-6N Active; NTS-400P-SPEC 2026-03-26 names VHR + SVH-21T-P1.1 for CN500", off=(13.0, 19.0), off_src="⚠️ estimate (SVH-21T-P1.1 / VHR drawings not read)"),
 "PP45": dict(d="Anderson 261G2-LPBK", awg=(10, 14), od=(0, 4.45), a=45, datum="housing", src="Anderson PP15-45 data via search", off=(22.0, 33.0), off_src="⚠️ estimate: 1327 housing 24.6 long (model), 261G2 contact position not read"),
 "R8_18": dict(d="ring: insulated nylon, tinned Cu, closed barrel, 5/16 in (M8) hole, 22-18 AWG, MPN OPEN", awg=(18, 22), od=(0, 3.4), a=None, datum="ring", hole="M8", src="class spec, vendor proposes MPN", off=(13.0, 17.0), off_src="⚠️ estimate: hole centre to rear of the conductor barrel; DFM review 13-16, CAD ring L = 17 (harness17.py); MPN open"),
 "R8_10": dict(d="Panduit PN10-56R-D ring, 5/16 (M8), 12-10 AWG; strip 7.1 +0.8/-0, Panduit CT-1550 tool", awg=(10, 12), od=(3.05, 5.72), a=None, datum="ring", hole="M8", src="Panduit PN10-56R-D drawing A41186 rev 14 sh. 1: #12-10 AWG stranded and solid Cu; insulation 3.05-5.72; hole H 8.4; L 30.7, W 13.2; strip 7.1 +0.8/-0; tools CT-1550/1551 (not UL/CSA with #10 solid), CT-2500", off=(23.3, 24.9), off_src="Panduit A41186 rev 14: M (hole centre to sleeve end) 24.1"),
 "KL41R8": dict(d="Klauke 41R8 90 deg up-turned tubular lug, 6 mm2, M8, tinned Cu; strip 9 (barrel depth), Klauke K05 hex crimp tool", awg=(10, 10), od=(0, 9.9), a=None, datum="ring", hole="M8", src="Klauke main catalogue 2014 p.36 row '41R8 ... M8 ... 3,5 9 14 8,4 6,5 10,0 13' (bore 3.5, depth 9, b 14, hole 8.4, barrel OD 6.5, c1 10.0, l3 13); Klauke STEP 41R8.stp (2020-09-18): t 1.40, barrel axis 16.25 from the hole, barrel top 14.8 above the ring centre plane. ⚠️ maker states class 2 stranding; UL3321 is finer: first-article pull. Source Cablectrix UK (no DigiKey part)", off=(14.1, 15.5), off_src="Klauke STEP: the wire leaves the barrel top 14.1-15.5 above the ring faces (90 deg up-turned)"),
 "STRIP6T": dict(d="strip 6, tinned (solder-dipped), no terminal", awg=(16, 22), od=(0, 9.9), a=None, datum="strip",
               src="for soldering onto the Qualtek 738W-X2/35 outlet's tin-plated solder lugs at lid assembly (MB-47, main-battery harnesses.md A2, 19 Dec); tinning is right for a solder joint (it is banned only under clamps and screws); 6 mm = the lug's hook-and-wrap length ⚠️ lug hole not dimensioned on the Qualtek drawing",
               off=(5.5, 6.5), off_src="datum = stripped tip; strip 6"),
 "SLD738": dict(d="Qualtek 738W-X2/35 outlet G lug: solder, two 18 AWG (C16 FG + C17 outlet PE), no boot", awg=(16, 20), od=(0, 3.4), a=10, datum="eyelet", cond="stranded",
               eyelet=dict(w=None, h=None, lug_w=4.8, lug_t=0.6, boot=None, ok=True, noboot_src="earth lug: at PE potential, like the lid it sits in, so no shock or short hazard to insulate (main-battery README step 17c: G bare; L / N get Q2-F3X-1/4, 6.4 expanded >= joint 5.77 + 0.3, on C16's ends)",
                           hole_src="Qualtek 738W-X2/35 drawing p.1 (drawn R. Nuti 11-03-16, no revision letter): tin-plated brass solder lugs t 0.6; width, length and hole not dimensioned; 4.8 wide from main-battery's scaled model (docs/maker-rules.md INLET rows) ⚠️. Hook through the hole if it clears 1.5, otherwise wrap >= 180 deg round the lug (IPC/WHMA-A-620 class 2, both accepted)"),
               src="Qualtek 738W-X2/35 drawing p.1 (DigiKey PDF read by main-battery 2026-12-19): NEMA 5-15R, snap-in panel 0.8-2.0, cut-out 24.5 x 24.5 +0.2/0, solder lugs, 15 A 125 VAC, UL / cUL; G lug only on these sheets (L / N are joined by Christopher at lid assembly per main-battery's README step 17a)",
               off=(4.0, 8.0), off_src="datum = lug tip; joint on the lug ⚠️ lug length not dimensioned"),
 "STRIP11": dict(d="strip 11, not tinned, no terminal", awg=(12, 24), od=(0, 9.9), a=None, datum="strip", src="for the WAGO 221-412 the customer fits (data sheet 10.12.2026: strip 11); no solder under a clamp (IPC/WHMA-A-620)", off=(10.5, 11.5), off_src="datum = stripped tip; strip 11"),
 "STRIP13": dict(d="strip 12.7, not tinned, no terminal", awg=(12, 18), od=(0, 4.19), a=None, datum="strip", src="for the Panduit JN418-212-DN joint the customer makes (drawing N41343BA/08: strip 12.7 +0.8/-0)", off=(12.2, 13.5), off_src="datum = stripped tip; strip 12.7"),
 "F8_10": dict(d="FLAG ring (tongue at 90 deg to barrel, wire leaves upward): insulated nylon, tinned Cu, closed barrel, 5/16 in (M8) hole, 12-10 AWG, MPN OPEN", awg=(10, 12), od=(0, 6.4), a=None, datum="ring", hole="M8", src="class spec, vendor proposes MPN", off=(10.0, 22.0), off_src="⚠️ estimate: flag ring, hole centre to barrel end along the wire, MPN open"),
 "R3_22": dict(d="ring: insulated nylon, tinned Cu, closed barrel, M3 hole, 22-18 AWG, MPN OPEN", awg=(18, 22), od=(0, 3.4), a=None, datum="ring", hole="M3", src="class spec", off=(8.0, 14.0), off_src="⚠️ estimate: M3 ring 22-18 AWG, MPN open"),
 "R4_22": dict(d="ring: insulated nylon, tinned Cu, closed barrel, M4 hole, 22-18 AWG, MPN OPEN", awg=(18, 22), od=(0, 3.4), a=None, datum="ring", hole="M4", src="class spec", off=(9.0, 15.0), off_src="⚠️ estimate: M4 ring 22-18 AWG, MPN open"),
 "R4_34108": dict(d="ring: TE 2-34108-2 SOLISTRAND, non-insulated, tinned Cu, brazed closed barrel, #8 / M4 stud, 22-16 AWG", awg=(16, 22), od=(0, 4.0), a=None, datum="ring", hole="M4", src="DigiKey API ProductInformation V4 2026-12-03: 2-34108-2 'SOLIS R 22-16 COMM 22-18 MIL 8', 16-22 AWG, M4 stud, non-insulated, $0.19 ⚠️ TE drawing not read; od = no insulation grip, heat shrink over the barrel", off=(9.0, 15.0), off_src="⚠️ estimate: #8 ring 22-16 AWG, TE drawing not read"),
 "R4_165297": dict(d="ring: TE 165297 SOLISTRAND DIN 46234, non-insulated, M4, 1.5-2.5 mm2 (16-14 AWG) - REJECTED for 18 AWG", awg=(14, 16), od=(0, 4.0), a=None, datum="ring", hole="M4", src="TE customer drawing CD 165297 rev D2 (te.com, read 2026-12-03): wire size 1.5-2.5 mm2, hole 4.30 +0.18/-0 for M4 stud, width 8.00, length 12.0, barrel 5.0, t 0.80, Cu ASTM B152 tin plated; TE page: 16-14 AWG", off=(8.0, 12.0), off_src="CD 165297 rev D2: 12.0 overall - 8.00/2"),
 "R4_14": dict(d="ring: insulated nylon, tinned Cu, closed barrel, M4 hole, 16-14 AWG (2 x 18 AWG in one barrel), MPN OPEN", awg=(14, 16), od=(0, 4.4), a=None, datum="ring", hole="M4", src="class spec", nwire=2, off=(10.0, 17.0), off_src="⚠️ estimate: M4 ring 16-14 AWG, MPN open"),
 "FER10": dict(d="Panduit FSD82-12-C insulated ferrule, 10 AWG (6 mm2), pin 12; strip 15.9, Panduit CT-1002 tool", awg=(10, 10), od=(0, 6.1), a=None, datum="ferrule", src="Panduit FSD82-12-C drawing A41667 (N41667BA/30) sh. 2: 10 AWG [6,00] yellow, wire classes G, H, I, K, M; max insulation 6.1; strip 15.9 +0.8/-0; L 20.0, pin 12.0; CT-1003 not a UL listed combination. ⚠️ UL3321 strand class vs G-M not checked; charger block fit per CHG_TB (test-fit)", off=(19.5, 20.5), off_src="Panduit A41667: overall length 20.0, datum = ferrule tip"),
 "QC18": dict(d="Panduit DNF18-250FIB-M receptacle, 0.250 (6.3 x 0.8 mm), fully insulated, 22-18 AWG; strip 7.1", awg=(18, 22), od=(0, 3.6), a=3.0, datum="faston", tab="6.3x0.8", src="Panduit drawing A41196 / N10923BA rev 20 (2019-10-17): tab 0.250 x 0.032, 22-18 AWG stranded, insulation max 3.6, strip 7.1, L 21.3 +/-0.8; UL Listed (E78522), no current printed; UL 310 heating test runs 22 AWG at 3 A (table in TE 108-2043 rev D, Figure 1: .250 size, 20 C max rise, per UL 310)", off=(20.5, 22.1), off_src="Panduit A41196 rev 20: overall length 21.3 +/-0.8, taken as tip to sleeve end"),
 "QC10": dict(d="Panduit DNF10-250FIB-D receptacle, 0.250 (6.3 x 0.8 mm), fully insulated, 12-10 AWG; strip 9.5", awg=(10, 12), od=(0, 6.0), a=None, datum="faston", tab="6.3x0.8", src="Panduit drawing A41196 / N10923BA rev 20 (2019-10-17): tab 0.250 x 0.032, 12-10 AWG stranded, insulation max 6.0, strip 9.5, L 24.4 +/-0.8; no current rating given", off=(23.6, 25.2), off_src="Panduit A41196 rev 20: overall length 24.4 +/-0.8, taken as tip to sleeve end"),
 "QC63_18": dict(d="TE 2-520184-2 FASTON .250 x .032 (6.3 x 0.8 mm) receptacle, fully insulated nylon, 22-18 AWG", awg=(18, 22), od=(0, 3.4), a=None, datum="faston", tab="6.3x0.8",
               src="DigiKey A27817-ND via main-battery docs/lid-parts.md (API 2026-12-03); TE drawing not read: OD grip and A unread", off=(17.0, 22.0), off_src="⚠️ estimate: DigiKey overall 21.7 mm, tip to barrel end"),
 "QF63_18": dict(d="TE 2-520128-2 90 deg FLAG .250 x .032 receptacle, fully insulated, 22-18 AWG", awg=(18, 22), od=(0, 4.19), a=None, datum="flag", tab="6.3x0.8", orient="flag", cond="stranded",
               src="TE customer drawing C-520128 rev Y (ECR-13-004343, 30 Jul 2013) notes 1-3: fits 0.81 x 6.35 tab, 0.3-0.9 mm2 (22-18 AWG) stranded only, strip 7.94, insulation OD <= 4.19; TE 108-2043 Rev F3 (12 Jun 2024) 3.3: 600 V AC, 105 C; current rating not read",
               off=(9.0, 11.0), off_src="TE C-520128 rev Y: 14.73 overall along the wire axis (funnel mouth to the far edge of the body); tab centreline (tab dimple) 4.9 from the far edge ⚠️ scaled -> 9.8 to the funnel mouth; range 9-11",
               body=dict(fwd=4.9, back=9.8, t=(1.2, 3.6), funnel=(3.9, 5.97, 1.2),
                         src="TE C-520128 rev Y (read 2026-12-03 from the TE PDF, 1:1 vector drawing): main view = tab face-on, wire axis in the tab plane at 90 deg to insertion; along the wire 14.73 (dim) with the tab dimple 4.9 from the far edge (scaled ⚠️); across the tab plane housing 4.75 (dim), tab 1.2 from one face / 3.6 from the other (end view, scaled ⚠️); insulation-guide funnel 5.97 (dim) over the last 5.9 to the mouth (scaled ⚠️), wire axis 1.2 to the 3.6 side (scaled ⚠️); along insertion 16.14 (dim)")),
 "QC48_20_18": dict(d="TE 2-520182-2 FASTON .187 x .020 (4.8 x 0.5) receptacle, insulated, 22-18 AWG", awg=(18, 22), od=(0, 3.43), a=None, datum="faston", tab="4.8x0.5",
               src="TE customer drawing C-520182 rev P (ECR-13-004343, 30 Jul 2013) notes 1-3: mates .020 +/-.001 x .187 tab, strip 7.14 (.281), insulation <= 3.43 (.135) dia; TE 108-2043; DigiKey A27804-ND $0.35 (1) (API 2026-12-03); current rating not read",
               off=(17.0, 22.0), off_src="TE C-520182 rev P: .855 (21.7) overall; tip to barrel end est. 17-22"),
 "QC48_20_14x2": dict(d="TE 3-520151-2 FASTON .187 x .020 (4.8 x 0.5) receptacle, insulated, 16-14 AWG, 2 x 18 AWG in it", awg=(14, 16), od=(0, 6.6), a=None, datum="faston", tab="4.8x0.5",
               nwire=2, src="TE customer drawing C-520151 rev N (ECR-13-004343, 30 Jul 2013) notes 1-3: mates .020 +/-.001 x .187 tab, strip 7.14 (.281), insulation <= 6.6 (.260) dia; TE 108-2043; DigiKey A27815-ND $0.41 (1) (API 2026-12-03); 2 x 18 AWG = 3,250 CM inside 16-14 range (16 AWG 2,580 - 14 AWG 4,110) ⚠️ two-wire crimp per TE 114-2123 not read",
               off=(18.0, 23.5), off_src="TE C-520151 rev N: .935 (23.7) overall; tip to barrel end est. 18-23.5"),
 "QC48_18": dict(d="TE 2-520194-2 FASTON .187 x .032 (4.8 x 0.8 mm) receptacle, fully insulated, 22-18 AWG", awg=(18, 22), od=(0, 3.4), a=None, datum="faston", tab="4.8x0.8",
               src="DigiKey A27806-ND via main-battery docs/lid-parts.md (API 2026-12-03); TE drawing not read", off=(15.0, 21.0), off_src="⚠️ estimate: .187 insulated receptacle, TE drawing not read"),
 "IDC739": dict(d="Qualtek 739W-X2/45 IDC slot (14 AWG SOLID only; the customer presses in)", awg=(14, 14), od=(2.0, 3.5), a=15, datum="idc", cond="solid",
               src="Qualtek drawing 739W-X2/45 (sheet '739wx245', drawn R. Nuti 01-06-15, revision block empty, 1 page): 'USE 14AWG SOLID COPPER WIRE ONLY', 'PRODUCT SHIPPED UNASSEMBLED', 15 A 125 VAC, UL/cUL, panel 0.8-2.0, terminals brass t = 0.4; rear view: WHT (N) | GN (G) | BK (L, '125V AC') left to right. Insulation OD and insertion tool not stated: od (2.0, 3.5) is set to building-wire 14 AWG solid (THHN 2.62, the wire these outlets take); Chris presses the tails in at lid assembly (his step, not the vendor's) with the outlet's own back cover",
               off=(0.0, 0.0), off_src="datum is the IDC slot itself (wire passes through; stub past the slot trimmed flush ⚠️)"),
 "BSD_14": dict(d="Molex 19164-0043 step-down splice, 14-16 side", awg=(14, 16), od=(0, 4.95), a=None, datum="bsplice", cond="any",
               src="Molex part page 191640043 (SBA-631, read 2026-12-03): step down 14/16 to 18/22 AWG, 600 V max, -10 to +105 C, wire insulation dia 4.95 max, closed barrel, Cu tin; Perma-Seal heat-shrink insulation. ⚠️ sales drawing / PS-19902-011-001 not read: solid-wire acceptance and adhesive lining unconfirmed. DigiKey WM2964-ND $2.09 (1) (API 2026-12-03)",
               off=(8.0, 14.0), off_src="⚠️ estimate: splice centre (wire stop) to the shrink end, Molex drawing not read"),
 "BSD_18": dict(d="Molex 19164-0043 step-down splice, 18-22 side", awg=(18, 22), od=(0, 4.95), a=None, datum="bsplice", cond="any",
               src="as BSD_14 (Molex 191640043 part page 2026-12-03)", off=(8.0, 14.0), off_src="⚠️ estimate, as BSD_14"),
 "WAGO221": dict(d="WAGO 221-412 lever connector, 2 clamps (one wire per clamp)", awg=(12, 24), od=(0, 9.9), a=20, datum="wago", cond="any",
               src="WAGO 221-412 data sheet, version 10.12.2026, pp. 2-4: per clamp solid / stranded / fine-stranded 24-12 AWG (0.2-4 mm2; fine-stranded from 0.14); UL 600 V 20 A, cULus UL 486C E69654; strip length 11 mm; 13.1 x 8.3 x 18.6; T85. No insulation grip: od is not a limit (insulation stops at the clamp entry)",
               off=(11.0, 12.0), off_src="WAGO 221-412: strip 11; datum = the clamp's wire stop, insulation end 11-12 from it"),
 "SPL_G": dict(d="Panduit JN418-212-DN G joint (14 + 2 x 18)", awg=(12, 18), od=(0, 4.19), a=None, datum="splice",
               mix=(14, 18, 18), cond="any", cma=(1974, 7894),
               src="Panduit customer drawing JN418-212 (N41343BA/08): combination chart row '#14 AWG, 1 wire' takes 2-6 x #18 AWG; UL/CSA for solid or stranded Cu #18-#12, 105 C, 600 V; strip 12.7 +0.8/-0; ID 4.19, length 23.6; product sheet 1.0-4.0 mm2 (1,974-7,894 CM): 1 x 14 + 2 x 18 = 7,358 CM. DigiKey API 2026-12-04: JN418-212-DN Active, $0.67",
               off=(20.0, 24.0), off_src="Panduit JN418-212: overall 23.6, wire enters at the open end; datum = closed tip"),
 "SPL_PE": dict(d="PE splice: insulated closed-end splice, 5 x 18 AWG (14-10 AWG class), MPN OPEN", awg=(10, 14), od=(0, 4.0),
               a=None, datum="splice", nwire=5, src="class spec, vendor proposes MPN; 5 x 18 AWG = 8,120 CM inside 14-10 (4,110-10,380)", off=(10.0, 16.0), off_src="⚠️ estimate: closed-end splice, closed tip to barrel mouth, MPN open"),
 "SLD6100": dict(d="6100-3 lug: solder + boot (Q5-3X-1/4)", awg=(16, 20), od=(0, 3.4), a=10, datum="eyelet", cond="stranded",
               eyelet=dict(w=(1.6, 2.0), h=None, lug_w=3.5, lug_t=0.8, boot="Q53X_14", ok=True,
                           hole_src="Lug 3.5 x 0.8 dimensioned (Schurter typ_6100-3.pdf 01.10.2025 p.4). Hole not dimensioned: p.3 side view, generic tab, round hole 1.82 line-centre (46 px at 800 dpi), read +/-0.2 -> (1.6, 2.0). The joint does not depend on it: an 18 AWG conductor (<= 1.30) hooks through a >= 1.5 hole, otherwise the vendor wraps it >= 180 deg round the 3.5 x 0.8 lug (IPC/WHMA-A-620 class 2, both forms accepted); either way the same Q5-3X-1/4 boot covers it"),
               src="Schurter typ_6100-3.pdf (01.10.2025): p.4 order table 3-144-633 = screw flange, 'Solder terminals 3.5 x 0.8 mm', IP40, class I; p.3 E = 20.5 (solder) behind the flange, flange 48 x 23 x 2.5, holes 3.5 / M3 at 40, rear-side cut-out 28.5 x 21 +0.2; p.1 IEC 10 A / UL-CSA 15 A 250 VAC. "
                   "Pitch (p.3 front view, scaled): L-N 14.0, PE lug about 4 off the L/N row (IEC 60320 C14 pin layout). Wire range not stated by Schurter: 16-20 AWG stranded is set here from the 3.5 x 0.8 lug and the 15 A rating (18 AWG used). DigiKey 486-3-144-633-ND $2.73 (1) (main-battery API 2026-12-03)",
               off=(1.0, 4.0), off_src="lug hole to the insulation end: hook + 1-2 mm gap; vendor strips 6 +1/-0"),
 "TIN1061": dict(d="stripped 6 +1/-0 + tinned (customer solder to 6162.0005 eyelet)", awg=None, od=None, a=10, datum="tinned",
               customer=True, part="Schurter 6162.0005", strip=(6.0, 7.0),   # rev Q: no live cable uses it; chk_custsolder selftest fixture (custify)
               strip_src="⚠️ Schurter states no strip length or wire range (typ 1061 datasheet 21.09.2026; PCN 21996). Derived: insulation gap 1-2 (IPC/WHMA-A-620 hook terminal) + 1.7 through the eyelet + >= 180 deg wrap round the 0.8 lug bar ≈ 5-6; 6 +1/-0, Chris trims any excess after soldering. Tin the strip, solder not wicked under the insulation.",
               eyelet=dict(w=(1.7, 2.0), h=(2.4, 2.7), lug_w=3.6, lug_t=0.8, lug_l=5.5, hole_c=2.2, boot="Q53X_14"),
               src="Schurter typ 1061 datasheet 21.09.2026 p.4: 6162.0005 = 1061-X-2220-A-300, L / N / PE 'solder terminal short (L = 4.8 mm)', p.2 E = 23.7 (20.7 behind the panel); IEC 10 A / 250 VAC. "
                   "Schurter PCN 21996 (15.05.2012, via DigiKey 486-4413-ND media): 6162.0003/.0005 lug changed to 'solder terminal short 5.5x3.6 (0701.0112)', drawing dims 3.6 (lug width) and 5.5 (lug length above the terminal base). "
                   "Eyelet slot scaled from that raster (150 ppi, 8.9 px/mm from 3.6 -> 8.89, 5.5 -> 8.91, flange 34.6 -> 8.76 px/mm): 2.0 x 2.7 line-centre, >= 1.7 clear across, centre 2.2 from the lug tip ⚠️ scaled; lug thickness 0.8 ⚠️ not dimensioned; wire range not stated (blocks release)",
               off=(6.0, 7.0), off_src="strip 6 +1/-0 (datum = tinned tip; conservative: the route ends at the eyelet centre, which the hooked tip reaches)"),
 "SOLDER": dict(d="soldered to the switch's own solder lug (E-Switch PV1 '2 - Solder' terminal), adhesive-lined heat shrink over each lug; no receptacle", awg=None, od=None, a=None, datum="lug",
               src="E-Switch PV1 datasheet 8.27.2025 p.1 order code (terminal 2 = solder); lug hole size and wire range not stated", off=(0.0, 5.0), off_src="⚠️ estimate: 0-5 mm of wire through and around the lug"),
 "STRIP95": dict(d="free end: strip 9.5 +/-0.5, twist, pre-tin (no terminal)", awg=(16, 26), od=(0, 9.9), a=None, datum="strip",
               src="strip 9.5 from TE RPIP-824-00 rev G 4.2.1 (wire-splice strip for the CWT-9002 Chris fits); tinning: IPC/WHMA-A-620 class 2, solder not wicked past 1 mm under the insulation",
               off=(9.0, 10.0), off_src="datum = stripped tip; strip 9.5 +/-0.5"),
 "LUG_PV1": dict(d="PV1F240SS solder lug 2.80 x 0.50, hole 1.15: VENDOR solders, Qualtek Q5-3X-3/16 boot", awg=(22, 26), od=(0, 1.9), a=2, datum="lug", cond="stranded",
               eyelet=dict(w=(1.15, 1.15), h=None, lug_w=2.80, lug_t=0.50, boot="Q53X_316", ok=True,
                           hole_src="E-Switch PV1 datasheet (8.27.2025) p.2 'Solder Termination' drawing: lug 2.80 [.110] wide, 0.50 [.020] thick, hole 1.15 [.045], lugs 11.30 apart"),
               src="E-Switch PV1 datasheet 8.27.2025 p.1 order code PV1F240SS = flat actuator, 2 solder, Off-(On), 2 A 36 V DC, silver; p.2 solder lug 2.80 x 0.50, hole 1.15; DigiKey API 2026-12-04: PV1F240SS Active, 'Solder, Quick Connect 0.110 in (2.8 mm)', 2 A DC 48 V",
               off=(0.0, 3.0), off_src="lug hole centre to the insulation end: hook + insulation gap <= 2 (IPC/WHMA-A-620)"),
 "R3_PN": dict(d="Panduit PN18-6R-C ring, #6 on M3", awg=(18, 22), od=(0, 4.1), a=None, datum="ring", hole="M3",
               src="Panduit A41543 rev 15A (15 Jun 2026), opened 24 Dec: stud #6, hole 3.8, 22-18 AWG, strip 5.6 +0.8/-0, wire entry 4.1 min, L 20.1, W 6.4, copper 0.8, nylon, 600 V, 105 C, UL E52164; DigiKey API 2026-12-04: PN18-6R-C Active, $1.52",
               off=(15.5, 18.5), off_src="Panduit A41543 rev 15A (15 Jun 2026), opened 24 Dec: M (hole centre to sleeve end) 17.0 +/-1.5"),
 "R4_PN": dict(d="Panduit PN18-8R-C ring, #8 on M4", awg=(18, 22), od=(0, 4.1), a=None, datum="ring", hole="M4",
               src="Panduit A41543 rev 15A (15 Jun 2026), opened 24 Dec: stud #8 / M4, hole 4.3, 22-18 AWG, strip 5.6 +0.8/-0, wire entry 4.1 min, L 21.6, W 7.9, copper 0.8. Replaces the bare P18-8R-C, chosen only to clear a light pipe that was deleted 4 Dec; same red-die crimp as the M3 rings",
               off=(16.3, 19.3), off_src="Panduit A41543 rev 15A (15 Jun 2026), opened 24 Dec: M (hole centre to sleeve end) 17.8 +/-1.5"),
 "R4_10": dict(d="Panduit PN10-8R-L ring, #8 on M4, 12-10 AWG; strip 7.1 +0.8/-0", awg=(10, 12), od=(3.05, 5.72), a=None, datum="ring", hole="M4",
               src="Panduit PN10-xR drawing (PartDrawings.pdf for PN10-8R-L, opened 24 Dec): stud #8, hole 4.3, L 26.9, W 9.4, M 22.3 +/-1.0, copper 1.02, #12-10 AWG stranded and solid, strip 7.1 +0.8/-0; insulation range taken from the same family's PN10-56R",
               off=(21.3, 23.3), off_src="Panduit: M (hole centre to sleeve end) 22.3 +/-1.0"),
 "STRIP12": dict(d="bare strands, strip 12 to 13, not tinned, no ferrule (charger M4 clamp)", awg=(10, 10), od=(0, 9.9), a=None, datum="strip",
               src="Dinkle DT-66-C11W sheet v1.1 (2025-03-08) pp. 2-3: strip 12-13, 18-8 AWG solid or stranded; main-battery's reading of the charger drawing, 24 Dec", off=(12.0, 13.0), off_src="datum = stripped tip; strip 12-13"),
 "R4_TE35605": dict(d="TE 35605 M4 ring = PE splice (4 x 18 AWG)", awg=(10, 12), od=(0, 7.62), a=None, datum="ring", hole="M4", nwire=4, cma=(5180, 13100),
               src="TE customer drawing C-35605 rev F (read in the browser 2026-12-04): tongue material thickness 1.02 +/-0.05 [.040 +/-.002] (note 3), ring width 9.53 [.375], hole 4.34 +/-0.08 [.171 +/-.003] for #8 stud, overall 29.77 max, insulation dia 4.32-7.62 (note 2), sleeve 24.94 max; TE product page 35605: PIDG ring, 12-10 AWG, 5180-13100 CMA (2.62-6.64 mm2), stud #8, hole 4.34 [.171], insulation dia 4.32-7.62, 300 V, 0-105 C, closed barrel, tin, length 29.77, tongue 1.02. TE 114-2157 rev G (03 May 11) s.1: PIDG terminals accept combinations of wire sizes and of solid and stranded wire. 4 x 18 AWG = 6,496 CM nominal (4 x 16/30 = 6,432 actual) inside 5,180-13,100; four 2.82 insulations bundle to 6.8 dia, inside the 7.62 sleeve (TE 35787, sleeve <= 5.84, rejected for that reason). DigiKey API 2026-12-04: 35605 Active, $1.65",
               off=(23.0, 26.0), off_src="TE: overall 29.77, width 9.53 -> hole centre to the sleeve end 29.77 - 4.77 = 25.0"),
 "R8_PN": dict(d="Panduit PN18-56R-C ring, 5/16 (M8), 22-18 AWG", awg=(18, 22), od=(0, 3.7), a=None, datum="ring", hole="M8",
               src="Panduit PN18-56R-C product sheet: stud hole 5/16 in (8 mm), 22-18 AWG, strip 5.6, max wire insulation 3.7, 1000 V max, cULus E52164, CSA LR31212, nylon grip sleeve; DigiKey API 2026-12-04: PN18-56R-C Active, length 27.69, width 11.68, tongue 0.81, $1.72",
               off=(15.0, 23.3), off_src="low (W3): hole centre to the rear of the conductor barrel, ~15.9 by DigiKey's overall length ⚠️ not dimensioned by Panduit, 15 used; high (minimum length): sleeve end, Panduit A41543 rev 15A M 21.8 +/-1.5 (the sheet also prints 0.84 in = 21.3)"),
 "R8_TE": dict(d="TE 34114 SOLISTRAND ring, bare tinned copper, 5/16 (M8), 22-16 AWG", awg=(16, 22), od=(0, 9.9), a=None, datum="ring", hole="M8", cma=(509, 3260),
             src="TE customer drawing C-34114 rev D3 (28APR2022): stud hole 8.331 +/-0.127, width 11.913, overall 21.742 max, tongue 0.787 +/-0.051, barrel OD 3.581 max, bore 1.549 min, 509-3260 CMA, tin plated, 170 C max, UL E13288, CSA LR7189; no insulation support, so no insulation OD limit; CAD 0.68, in stock, 24 Dec 2026",
             off=(11.1, 16.8), off_src="TE C-34114 rev D3: low = hole centre to the front of the barrel, 11.099 min; high = hole centre to the barrel end, 15.697 max, + 1.1 insulation gap"),
 "STRIP_C10": dict(d="free end: strip 19 to 20, do not solder-dip, no terminal", awg=(22, 22), od=(0, 1.7), a=None, datum="strip", src="twice the 9.5 strip length of the DNF10-250FIB (Panduit A41196 rev 20), folded back on itself so the 10 AWG die grips it (main-battery build review, 24 Dec); no solder in a crimp (IPC/WHMA-A-620)", off=(18.5, 24.0), off_src="⚠️ estimate: the model route ends at the receptacle back end; the fold sits 9-14 inside it, plus 9.5-10 folded back"),
 "STRIP8": dict(d="strip 8, not tinned (C15 C13 PE screw)", awg=(16, 20), od=(0, 9.9), a=None, datum="strip",
               src="no solder under a clamp screw (IEC 60999-1 / IPC/WHMA-A-620 screw-terminal practice: tinned strands cold-flow and loosen); strip 8 covers a C13 field-wireable clamp, trimmed at fitting",
               off=(7.5, 8.5), off_src="datum = stripped tip; strip 8"),
 "SS9002": dict(d="TE Raychem SolderSleeve CWT-9002 wire-to-wire splice (red rings), to the GV14 coil lead; Chris installs it at pack assembly", awg=None, od=None, a=None, datum="sleeve", cond="stranded",
               sleeve=dict(cma=(1250, 3500), ida=2.7, wire_t=85, mate="GV", mate_awg=(16, 22),
                           mate_src="⚠️ GV14 lead gauge not stated by Sensata (GV14 rev 28-Apr-2022); assumed 22-16 AWG (signal-wiring.md: 20 AWG silicone, from the GX14/MX14 sisters, unconfirmed). Chris reads the print on the lead before cutting: 24 AWG or finer -> CWT-9001 (450-1500 CMA)",
                           src="TE customer drawing CWT-900X rev 11 (ECO-20-009993, July 2020), table + notes: CWT-9002 red, L 42.0 max, bore 2.7 min (0.105), total conductor 0.8-2.0 mm2 / 1250-3500 CMA, Sn/Pb-free solder type CD18 with ROM1 flux, low-temperature version, for tin-plated or bare stranded Cu wire rated >= +85 C, -55..+125 C. "
                               "TE RPIP-824-00 rev G (26-Jun-18) p.1: Steinel HL1802E + PR-25 reflector, 650 +-50 F (343 C); 4.2: strip 9.5, overlap >= 6.0, solder ring gone and fillet >= 4.5 visible. DigiKey CWT-9002-ND $0.81 (1) / $0.687 (10) (API 2026-12-03)"),
               src="TE CWT-900X rev 11", off=(9.0, 10.0), off_src="TE RPIP-824-00 rev G 4.2.1: wire-splice strip 9.5 (+-0.5 per the strip table)"),
 "PART": dict(d="part (own lead, as supplied)", awg=None, od=None, a=None, datum="part", src="-", off=(0.0, 0.0), off_src="part lead as supplied: datum is the lead itself"),
 "PARTN": dict(d="probe (own leads, vendor cuts to length)", awg=(24, 24), od=(0, 9.9), a=None, datum="parttrim", src="TEWA TT02-10KC8-T105-1500 Rev 00 (24.09.2015) p.1: 2 x AWG24 TPE leads 1500 +/-30, -40..105 C", off=(0.0, 0.0), off_src="datum is where the lead leaves the probe tip"),
 "PARTT": dict(d="part (own lead, vendor trims to length)", awg=(26, 26), od=(1.2, 1.4), a=None, datum="parttrim", src="SameSky CFM-80CF p.5", off=(0.0, 0.0), off_src="datum is where the lead leaves the part body"),
 "STRIP": dict(d="strip + tin", awg=None, od=None, a=None, datum="strip", src="-", off=(3.0, 5.0), off_src="strip length 4 mm PROPOSED"),
 "SCREW": dict(d="L-com ACPWRC-C13LR screw clamp (14-18 AWG), strip about 8 (L-com gives no figure: all strands under the clamp, none showing outside), not tinned", awg=(14, 18), od=(0, 4.0), a=15, datum="strip",
               src="L-com drawing ACPWRC-C13LR_2D rev C (ECO-14374, 03/27/2025) notes 1-2: 15 A max / 250 V~ (USA); cable size 3C x 0.75-1.50 mm2, 3C x 14-18 AWG; UL / CSA / KEMA-KEUR / SAA / JET. DigiKey ACPWRC-C13LR Active, screw termination, right angle",
               off=(6.0, 10.0), off_src="strip to the C13 screw clamps: conductor 6-10 inside the body (L-com gives no strip length; trim at fitting)"),
 "OPEN": dict(d="OPEN", awg=None, od=None, a=None, datum="open", src="-", off=None, off_src="terminal not chosen"),
 "NONE": dict(d="none", awg=None, od=None, a=None, datum="none", src="-", off=None, off_src="-"),
}
# off = (lo, hi) mm from the length datum to the end of the conductor (where free wire leaves the terminal).
# W3 uses lo (longest possible wire); the min-length check uses hi (most length eaten by the terminal). None = unknown.
DATUM = {"housing": "housing mating face", "ring": "ring hole centre", "ferrule": "ferrule tip", "faston": "receptacle tip (front end)",
         "flag": "flag receptacle: tab centreline (wire-axis distance)",
         "part": "as supplied (part's own lead, not cut)", "parttrim": "where the lead leaves the part body", "strip": "stripped conductor tip",
         "open": "TBD with the part", "none": "-",
         "splice": "closed-end splice tip", "sleeve": "stripped conductor tip (strip 9.5 for the solder sleeve)", "bsplice": "butt-splice centre (wire stop)", "wago": "WAGO 221 clamp wire stop (strip 11)", "idc": "outlet IDC slot", "lug": "switch solder-lug hole", "eyelet": "solder-lug hole centre", "tinned": "stripped + tinned conductor tip (the customer solders it to the inlet eyelet)"}
# Stud / screw sizes come from this source table, not from the cable rows: each entry carries its citation.
# pack_pos = pack-positive copper: every wire landing there must declare unfused=True/False (W3 cannot be skipped by omission).
STUD_SRC = {
 "5191 strap-top stud": dict(size="M8", pack_pos=True, src="Blue Sea 5191 product page bluesea.com/products/5191: studs 5/16 in (M8) (DFM review 2026-12-03); docs/bom.md l.90"),
 "2151 stud":           dict(size="M8", pack_pos=True, src="Blue Sea 2151 / Philippi 5194-96 sheet: output studs 5/16 in (M8) (DFM review 2026-12-03); docs/bom.md l.90"),
 "negative busbar M4 screw": dict(size="M4", pack_pos=False, src="main-battery harnesses.md 3b (24 Dec): C14's second wire on its own M4 screw threaded into the negative busbar"),
 "node A nut":          dict(size="M8", pack_pos=False, src="docs/bom.md l.117: node A DIN 6921 M8 x 20 + DIN 934 nut"),
 "node B nut":          dict(size="M8", pack_pos=False, src="docs/bom.md l.118: node B ISO 4017 M8 x 25; shunt bolts M8 (owner 2026-11-28, v16-decisions D14)"),
 "BMS H201":            dict(size="M3", pack_pos=False, src="lanes/pcb/bms/hw/bms.kicad_pcb H201: MountingHole 3.2 mm M3, drill 3.2"),
 "rear-plate -y top screw":  dict(size="M4", pack_pos=False, src="spec/interface.md IMD chassis reference row (D44); ⚠️ docs/bom.md l.106 lists nylon M4 top screws for bays: an earth bond needs a metal screw"),
 "front-plate +y top screw": dict(size="M4", pack_pos=False, src="docs/harnesses.md A3 (D44); ⚠️ same nylon-screw question as above"),
 "lid FH-M4-12 PE stud": dict(size="M4", pack_pos=False, src="docs/harnesses.md A3 rows (main-battery 1805 and 1925, 24 Dec): lid PEM FH-M4-12 stud at (123, 39), four Panduit PN18-8R-C rings, from the lid: outlet 238 deg, inlet 69, C15 291, chassis 121; DIN 6796 M4 conical spring washer (McMaster 91477A141) + ISO 4035 M4 thin nut, 1.6 N.m"),
 "front-plate FH-M4-12 PE stud": dict(size="M4", pack_pos=False, src="docs/harnesses.md 'PE bond leads' table + A3 row (D58 as amended by review-pebond, main-battery 7a3ba00, 2026-12-04): front-plate PEM FH-M4-12 stud (y 75, z 324) = the PE lug; rings pe_ring_F1 (PE splice) + pe_ring_F2 (w_pe_bf), DIN 6797 J M4 + nyloc, 1.5 N m total"),
 "wall S-M3-0 nut":          dict(size="M3", pack_pos=False, src="docs/harnesses.md 'PE bond leads' (D58 amended, 7a3ba00): body walls PEM S-M3-0 clinch nuts (B front x 132, A rear x -120, B rear x -124, z 304), ISO 7380 M3 x 4, DIN 6797 J M3, 0.4 N m (docs/torque.md)"),
 "rear-plate S-M3-0 nut":    dict(size="M3", pack_pos=False, src="docs/harnesses.md 'PE bond leads' + v16-decisions D58 amendment M2 (7a3ba00): rear plate S-M3-0 clinch nuts head inward at y -49 / +49, z 324 (replaced the F-M4-2 flush nuts), ISO 7380 M3 x 5 (2 rings) / x 4 (1 ring), 0.4 N m"),
 "lid PE flush stud":        dict(size="M3", pack_pos=False, src="main-battery cad/tower17.py l.338 LID_BOND = (167.5, 60.0) (main-battery tag v17-lid3 (90a8502, 2026-12-03, full run CLEAN, lid closed)) + docs/lid-parts.md 2026-12-03: PEM FH-M3-10 flush stud; ⚠️ SCS stud spec unread"),
}
# FASTON tabs on parts: every FASTON receptacle must name the tab it goes on, and its size must match that tab (chk_tab).
# ok=False: size from the maker but the thickness is not dimensioned (blocks release, not a budget quote).
TAB_SRC = {
 # rev L: no cable lands on the 6162.0010 tabs any more (inlet is the solder 6162.0005); kept as the selftest's flag fixture (flagify).
 "Schurter 6162.0010 L/N/PE": dict(tab="6.3x0.8", ok=True, normal="x",
               src="Schurter typ 1061 datasheet (catalogue.schurter.com, dated 21.09.2026): p.4 Variants 6162.0010 = 1061-X-9990-A-300, L / N / ground 'Quick connect terminal (6.3 x 0.8 mm)', snap-in; p.1 panel S 0.8-1.5 / 1.6-2.0 mm; p.2 cutout 29.6 x 19.4 for 1.6-2.0 mm",
               pins={"L": (0.0, -7.0), "PE": (10.8, 0.0), "N": (0.0, 7.0)},   # (along the face normal = model x, along the row = model y) mm from the inlet axis, PE side +x
               geom="1061 datasheet 21.09.2026 p.2, measured from the PDF vector paths (pdftocairo -svg, scale 1.860 pt/mm from the 34.6 / 23 / 26 / 19.3 dims, all four agree to 0.2 %): "
                    "bottom view tab centres at -7.00 / 0.00 / +7.00 along the 34.6 axis (L-N pitch 14.0, PE midway; matches the front-face pins at +/-7.0), all three drawn face-on = faces normal to the 23 axis; "
                    "side view tab lines 0.80 thick at +5.40 and -5.40 from the body centreline: PE row 10.8 off the L/N row, on the face-PE-pin side (front-face pins: PE 4.0 off the L/N row, which is not the tab offset). "
                    "⚠️ positions scaled, not dimensioned; generic drawing (tabs drawn 4.8 wide). Model: tab row along y, faces normal to x (main-battery v17)"),
 "TE V23134 relay 85/86/87/30": dict(tab="6.3x0.8", ok=True, src="TE V23134 datasheet Rev 0217 p.3 drawing: 6.3 x 0.8 mm tabs"),
}
# Receptacle orientation the model route demands at an end (chk_orient). path / length from main-battery cad/harness17_paths.json.
ROUTE_SRC = {
 # rev L: both entries are the selftest's flag fixture (flagify), from the rev K QC-tab routes; no live cable uses them.
 "A1 inlet L/N": dict(orient="flag", exit="y",  path="w_a1_ac_in", length=128.2, src="main-battery tag v17-lid2 (835412b, 2026-12-03, full run CLEAN, lid closed) cad/harness17_paths.json: N flag exits +y into the A1 bundle w_a1_ac_in (128.2, C13 -> N tab); L flag exits -y on w_a1_ac_L (76.7, breakout (150, 30, 294.5) -> L tab, up and over the GV14)"),
 "A3 inlet PE":  dict(orient="flag", exit="y",  path="w_a3_pe_in", length=59.8, src="main-battery tag v17-lid2 (835412b) cad/harness17_paths.json w_a3_pe_in 59.8: PE splice -> inlet PE tab; flag exits -y beside L's (main-battery lid review 3, 1a1f4d4, docs/lid-parts.md M1)"),
}
W3_LIMIT = 178.0          # interface.md W3 (2026-12-03): unfused conductor = wire crimp to crimp + board copper <= 178 mm
MIN_SLACK = 10.0          # min-length check: slack the ordered minimum must leave over route + terminal offsets [mm]

# ---------------------------------------------------------------- cables
MF = {2: "39-01-2020", 4: "39-01-2040", 6: "39-01-2060", 8: "39-01-2080"}
H = lambda n, ref: f"Molex {MF[n]}, {n}-way Mini-Fit Jr (to {ref})"
DEF = "+10/-0"
def W(ap, net, bp, wire, col, L, ta, tb, amps, tol=DEF, prov=True, stud=(None, None), extra="", unfused=None, board_cu=None, route=None, tab=(None, None), bom_skip=(False, False), rte=(None, None), flag=None, alias=()):
    """flag = (tab pin, exit "+y"/"-y") for a 90 deg flag receptacle on a TAB_SRC tab with pins; alias = extra names the notes use for this wire (chk_text).
    unfused: True = W3 tap (board_cu = board copper to the fuse clip, mm); route = model route length, terminal exit to exit [mm]."""
    return dict(ap=ap, net=net, bp=bp, wire=wire, col=col, L=L, tol=tol, ta=ta, tb=tb, amps=amps, prov=prov, stud=stud, extra=extra,
                unfused=unfused, board_cu=board_cu, route=route, tab=tab, bom_skip=bom_skip, rte=rte, flag=flag, alias=tuple(alias))
E = lambda pins: dict(ap=pins, net="EMPTY", bp="-", wire=None, col="-", L=None, tol=None, ta="NONE", tb="NONE", amps=0, prov=False, stud=(None, None), extra="",
                     unfused=None, board_cu=None, route=None, tab=(None, None), bom_skip=(False, False), rte=(None, None), flag=None, alias=())
def C(id, name, status, a, b, wires, notes, label, sleeve, mains=False, loose=(), fit=(), mains_test="vendor", buy=()):
    """loose = [(item, qty, how)]: parts that travel with the cable but are not fitted by the vendor (qty 0 = counted on another cable)."""
    return dict(id=id, name=name, status=status, a=a, b=b, wires=wires, notes=notes, label=label, sleeve=sleeve, mains=mains, loose=list(loose), fit=list(fit), mains_test=mains_test, buy=list(buy))   # buy = [(complete part, qty)] the vendor buys that is not named at the start of an end text
TIE = "no sleeve; bundle tied, first tie <= 25 mm from each connector, then every 50 mm"
HIPOT = ("MAINS TEST (PROPOSED): HIPOT 1500 V AC 1 s, L and N joined to PE, trip <= 5 mA; earth continuity <= 0.1 ohm end to end; "
         "100 % of assemblies. Route and tie separate from all low-voltage wiring (W5).")
HIPOT_REL = ("MAINS TEST, every assembly: HIPOT 1500 V AC 1 s, L and N joined to PE, trip <= 5 mA; earth continuity <= 0.1 ohm end to end. "
             "Route and tie separate from all low-voltage wiring (W5).")
HOME_MAINS = ("INSULATION TEST, 500 V DC, L and N tied together to PE, NEVER between L and N. WHOEVER MAKES THE CABLE: C15 alone, and C16 alone with its outlet on, >= 100 Mohm each; earth continuity <= 0.1 ohm end to end at 10 A for 60 s. "
              "CUSTOMER, in the pack: charger on C15 >= 20 Mohm; outlet side with C16 unplugged from the inverter >= 100 Mohm. Never test with C16 plugged into the inverter: its surge parts conduct near 500 V. "
              "MEAN WELL rates the charger's input to earth at 500 V DC (NPB-360-SPEC 2026-07-06).")
EARTH = ("CUSTOMER: both rings go on bare metal, each under a conical spring washer.")
CHG_TB = ("Charger output block: bare 10 AWG strands, strip 12 to 13, NOT tinned, NO ferrule, straight into the M4 clamp from above, 1.5 N m (charger drawing). "
          "Source: Dinkle DT-66-C11W sheet v1.1 (2025-03-08) pp. 2-3, a sibling of MEAN WELL's DT-66-B11W-02 (⚠️ assumed the same): 18-8 AWG solid or stranded, strip 12-13, torque 1.2-1.7 N m.")
CABLES = [
C("C01", "Shunt, J2 (H1) - Chris already has this harness (3 Dec)", "NOT ORDERED", H(8, "J2"), "Stripped and tinned ends (strip 4 mm PROPOSED)",
  [W(str(i), n, n, "S22", c, 170, "MFJ", "STRIP", 0.1) for i, n, c in [(1,"VDD (+5V)","red"),(2,"PIN8 (BMS open)","violet"),(3,"MISO","blue"),(4,"SCK","yellow"),(5,"VSS (GND)","black"),(6,"NSS","white"),(7,"MOSI","green"),(8,"OC / PIN7","grey")]],
  ["NOT ORDERED: kept as a record only, left out of all_cables.pdf and bom.csv. Pin map: Chris 2026-11-30; BMS pads checked 2026-12-01."], "SHUNT J2", TIE),
C("C02", "Power taps, J3 (H2)", "RELEASED", H(6, "J3"), "Three separate ring tails, 5/16 = M8: B+ on a bare TE 34114, LOAD+ and GND on Panduit PN18-56R-C",
  [W("2","B+","5191 strap-top stud","H18","red (1332-18 -004)",162,"MFJ","R8_TE",5,tol="-0/+5",stud=(None,"5191 strap-top stud"),unfused=True,board_cu=35.0,route=116,prov=False),
   W("4","LOAD+","2151 inverter stud","A18","orange (3075 OR005)",150,"MFJ","R8_PN",2,tol="-0/+5",stud=(None,"2151 stud"),unfused=True,board_cu=31.0,route=95,prov=False),
   W("6","GND (node A)","node-A nut","A18","black (3075 BK005)",380,"MFJ","R8_PN",5,stud=(None,"node A nut"),route=321,prov=False), E("1, 3, 5")],
  ["VENDOR SCOPE: Molex 39-01-2060 + 3 x 39-00-0038 (pins 2, 4, 6; 1, 3, 5 empty). TWO DIFFERENT WIRES AND RINGS, do not swap or substitute: B+ (pin 2) is CNC Tech 1332-18-1-0500-004-1-S, red FEP 200 C, with a bare TE 34114 ring (170 C), because it sits on a hot fuse; LOAD+ and GND are Alpha Wire 3075 18 AWG with a Panduit PN18-56R-C ring each. Lengths from the J3 housing mating face to the ring HOLE CENTRE.",
   "B+ and LOAD+ are UNFUSED pack taps (fuses F201 5 A / F202 2 A are on the BMS board): their lengths are tight on purpose. Do not exceed the Length column.",
   "B+ ring: strip and crimp to TE's instruction for the 34114 (uninsulated SOLISTRAND, 22-16); state the strip length used. No heat shrink, sleeve or tape on it: the customer insulates it.",
   "B+ strands are nickel-coated: on 2 extra samples of each B+ crimp (Mini-Fit contact and TE 34114), measure the millivolt drop (for information, no limit), then pull to destruction (IPC/WHMA-A-620 class 2 value for 18 AWG); send the readings.",
   "Every ring end is rigid: do not bend the wire within 23 of the hole centre. TEST: continuity, 20 N pull per crimp."], "POWER J3  -  each tail: B+ / LOAD+ / GND. B+ label at least 40 from the ring hole centre (heat)", "no sleeve; ONE tie within 25 mm of the J3 housing and no other: the three tails go to different studs and stay separate"),
C("C03", "IMD chassis reference (H2b)", "HOME BUILD", "M3 ring (to BMS plated hole H201)", "M3 ring (rear-plate -y S-M3-0 bond nut, first ring)",
  [W("ring","CHASSIS","ring","A22","green/yellow (3051 GY005)",140,"R3_PN","R3_PN",0.1,stud=("BMS H201","rear-plate S-M3-0 nut"),route=90,prov=False)],
  ["BUILD: Alpha Wire 3051 22 AWG green/yellow (bought instead: CNC Tech 11047-22, 22 AWG 600 V 105 C, OD 1.6), 140 hole centre to hole centre, Panduit PN18-6R-C ring both ends (M3 screws), strip 5.6 to 6.4. TEST: continuity ring to ring <= 0.1 ohm; 20 N pull per ring. CUSTOMER: at the rear-plate ring the tongue points straight at the side wall; the lead turns back from there, bend radius >= 5.1, no bend inside the sleeve (18.5 from the hole). Length: route 90 between the sleeves (pack model, 24 Dec) + 2 x 18.5 + slack -> 140.", "One end is at H201, NOT at any J3 pin. J3-4 is LOAD+: building it there would put LOAD+ on the shell.", EARTH], "CHASSIS H201", "none (nylon-insulated rings)"),
C("C04", "GV14 coil adapter, J4 (H3)", "RELEASED", H(2, "J4"), "Two free ends, stripped 9.5 and pre-tinned, no terminal (the customer joins them to the GV14 coil leads at pack assembly)",
  [W("1","X1 (+)","free end","A22","red (3051 RD005)",130,"MFJ","STRIP95",0.23,route=80,prov=False),
   W("2","X2 (-)","free end","A22","black (3051 BK005)",130,"MFJ","STRIP95",0.23,route=80,prov=False)],
  ["VENDOR SCOPE: Molex 39-01-2020 housing + 2 x Molex 39-00-0038 crimps on Alpha Wire 3051 22 AWG (red pin 1, black pin 2), 130 (Length column) from the housing mating face to the stripped tip; free ends stripped 9.5, strands twisted and pre-tinned; nothing else fitted. Twist the pair 1 turn per 25 mm. Test: continuity pin to tip, no short between the two.",
   "Coil circuit, not pack copper: hold 0.23 A, pick-up 3.9 A for 75 ms (Sensata GV14 coil B), well inside 22 AWG and the 9 A Mini-Fit Jr crimp.",
   "Length: 130 from the housing mating face to the stripped tip.",
   "CUSTOMER STEP, NOT SUPPLIED: the customer cuts the GV14 coil leads and joins each to a free end with a TE CWT-9002 solder sleeve (TE RPIP-824-00 rev G) at pack assembly. The vendor does not supply or fit the sleeves or the contactor."], "GV14 COIL J4 (vendor's standard heat-shrink label)", TIE + "; free ends bare, stripped + tinned"),
C("C05", "Charger relay coil + AC sense, J6 (H3, H5)", "RELEASED", H(6, "J6"), "TE V23134-B1052-C642 tabs 86 / 85, 6.3 x 0.8 mm (TE Rev 0217 p.3); pin 5 to a free end",
  [W("1","COIL + (B+)","86","A22","red (3051 RD005)",140,"MFJ","QC18",0.2,route=85,tab=(None,"TE V23134 relay 85/86/87/30"),prov=False),
   W("3","COIL - (drive)","85","A22","blue (3051 BL005)",170,"MFJ","QC18",0.2,route=112,tab=(None,"TE V23134 relay 85/86/87/30"),prov=False),
   W("5","AC_SENSE","free end, label 30","A22","white (3051 WH005)",160,"MFJ","STRIP_C10",0.01,tol="-0/+5",unfused=True,board_cu=5.2,route=101,prov=False),
   E("2, 4, 6")],
  ["VENDOR SCOPE: Molex 39-01-2060 + 3 x 39-00-0038 (pins 1, 3, 5; 2, 4, 6 empty); Alpha Wire 3051 22 AWG. Pins 1 and 3: Panduit DNF18-250FIB-M receptacle (strip 7.1 to 7.9; Panduit lists its CT-1525 and CT-2500 tools) for relay pins 86 and 85. Pin 5 (AC_SENSE): free end stripped 19 to 20, do not solder-dip, no terminal. Ship it bare and unfolded: keep the factory twist and leave the cut insulation slug on the end as protection. With option B this end is crimped together with C10: see sheet C10. Otherwise the customer fits the terminal.",
   "AC_SENSE is unfused: do not exceed the Length column.",
   "Lengths: housing mating face to the push-on tip; AC_SENSE to the stripped tip. TEST: continuity; 20 N for 10 s on every crimp; push-ons also pulled to destruction on 2 extra sample crimps, >= 44.5 N (10 lbf at 22 AWG, UL 310 value as printed in TE 108-2043).",
   "Push-on current: 0.2 A coil. The DNF18-250FIB-M is UL Listed; the UL 310 heating test runs 22 AWG at 3 A (test table as printed in TE 108-2043 rev D).",
   "Yellow label RELAY J6; mark each tail 86 / 85 / 30. No fuse on the wire; 100 k is on the board."], "RELAY J6; tails 86 / 85 / 30", "no sleeve; ONE tie within 25 mm of the J6 housing and no other: the three tails go to different tabs; push-ons fully insulated; pin 5 end bare"),
C("C06", "Inverter remote, J7 (H3)", "RELEASED", H(2, "J7"), "JST XHP-2 (to NTS-400P CN301)",
  [W("1","INV_CN301_A","1","A22","white (3051 WH005)",170,"MFJ","XH",0.01,route=123,prov=False), W("2","INV_CN301_B","2","A22","brown (3051 BR005)",170,"MFJ","XH",0.01,route=123,prov=False)],
  ["VENDOR SCOPE: Molex 39-01-2020 + 2 x 39-00-0038 at J7; JST XHP-2 + 2 x SXH-001T-P0.6 at CN301; Alpha Wire 3051 22 AWG, pin 1 to pin 1, pin 2 to pin 2. Dry contact, polarity free (NTS-400P-SPEC 2026-03-26: CN301 JST, mating XHP + SXH-001T).",
   "Length: 170, housing mating face to housing mating face. TEST: continuity, 20 N pull per crimp."], "INV REMOTE J7", TIE),
C("C07", "Lid button, J8 (H4)", "RELEASED", H(2, "J8"), "Switch: E-Switch PV1F240SS (VENDOR buys it), Ø19 anti-vandal, solder lugs 2.80 x 0.50, hole 1.15; leads soldered + Qualtek Q5-3X-3/16 boot",
  [W("1","BTN","lug 1","A22","blue (3051 BL005)",300,"MFJ","LUG_PV1",0.01,route=93,prov=False),
   W("2","GND","lug 2","A22","black (3051 BK005)",300,"MFJ","LUG_PV1",0.01,route=93,prov=False)],
  ["VENDOR SCOPE: buy 1 x E-Switch PV1F240SS per set (DigiKey PV1F240SS, Active); Molex 39-01-2020 + 2 x 39-00-0038 at J8; Alpha Wire 3051 22 AWG blue to lug 1, black to lug 2 (dry contact, polarity free); slide a 12 mm Qualtek Q5-3X-3/16-01-QB48IN-25 boot on each lead, hook the stripped conductor (strip 3.5 to 4.5) through the 1.15 lug hole, solder per IPC/WHMA-A-620 class 2 (insulation gap <= 2), shrink the boot over lug + joint + >= 5 of insulation. Do not fit the switch into a panel; ship the nut loose on the switch.",
   "Length: 300, housing mating face to the lug hole. Supply the leads straight: do not coil or tie a loop.",
   "TEST: continuity J8-1 to J8-2 open at rest, closed (< 1 ohm) with the button pressed; 20 N pull for 10 s on each lead at the lug and at J8, joint must not move.",
   "Why solder lugs: keeps the button 30 mm deep under the lid. J8 passes about 0.15 mA when pressed, a dry circuit; silver contacts chosen."], "BUTTON J8", TIE+"; adhesive-lined boot over each soldered lug"),
C("C08", "LED board, J5 (H4)", "RELEASED", H(4, "BMS J5"), H(4, "LED board J1"),
  [W("1","5V switched","1","A22","red (3051 RD005)",160,"MFJ","MFJ",2.8,route=103,prov=False),W("2","DATA","2","A22","orange (3051 OR005)",160,"MFJ","MFJ",0.01,route=103,prov=False),
   W("3","GND","3","A22","black (3051 BK005)",160,"MFJ","MFJ",1.4,route=103,prov=False),W("4","GND","4","A22","black (3051 BK005)",160,"MFJ","MFJ",1.4,route=103,prov=False)],
  ["VENDOR SCOPE: Molex 39-01-2040 + 4 x 39-00-0038 at each end, 1:1 (pin n to pin n); Alpha Wire 3051 22 AWG. 5 V limit 2.78 A (BMS eFuse), GND split over pins 3 and 4.",
   "Length: 160, housing mating face to housing mating face. Orange label at both ends (mis-mate guard). TEST: continuity 1:1, no shorts, 20 N pull per crimp."], "LED ONLY, 2 x 2, J5", TIE),
C("C09", "Inverter fan (H6)", "RELEASED", "Fan: SameSky CFM-8015CF-130-301 (VENDOR buys it), 80 x 80 x 15.4, 12 V 0.26 A, 2-wire; own leads UL1007 26 AWG, 300 long (maker tolerance 10), bare ends (CFM-80CF datasheet 09/12/2024 p.5)", "JST XHP-3 (to NTS-400P CN100, JST B3B-XH-A)",
  [W("red","+12V","1","F26","red",110,"PARTT","XH",0.26,route=84,prov=False), W("black","-V","2","F26","black",110,"PARTT","XH",0.26,route=84,prov=False), E("-  (pin 3)")],
  ["VENDOR SCOPE: buy 1 x SameSky CFM-8015CF-130-301 per set (DigiKey, Active, 2026-12-04). Its leads end bare (datasheet p.5 drawing: 300 long, maker tolerance 10, no connector): trim both leads to 110 (Length column) from where they leave the fan frame, crimp JST SXH-001T-P0.6 (22-28 AWG) and insert in a JST XHP-3: red pin 1, black pin 2, pin 3 EMPTY.",
   "Mates: NTS-400P-SPEC 2026-03-26 'FAN Connector (CN100): JST B3B-XH-A', mating housing JST XHP, terminal JST SXH-001T; pin 1 fan +V, pin 2 fan -V, pin 3 PWM output (this fan has no PWM input, so pin 3 stays empty). CN100 gives 12 V / 0.4 A max.",
   "Length: 110, from where the leads leave the fan frame to the housing mating face.",
   "TEST: continuity, pin 1 = red, pin 2 = black; crimp pull: destructive test on 2 sample crimps per setup, >= 13 N (IPC/WHMA-A-620, 26 AWG); no proof pull above 10 N on production leads; fan spins on 12 V DC at pin 1 (+) / pin 2 (-)."], "FAN CN100", "none (fan's own leads)"),
C("C10", "P1a charger + to relay", "HOME BUILD", "Bare strands, strip 12 to 13 (NPB-360-12TB V+ screw terminal)", "Relay pin 30, 6.3 x 0.8 mm (with C05 AC_SENSE in the same push-on)",
  [W("V+","CHG +","30","F10","red (1332 -004)",130,"STRIP12","QC10",20,route=78,tab=(None,"TE V23134 relay 85/86/87/30"),prov=False)],
  [CHG_TB, "Relay end: Panduit DNF10-250FIB-D on pin 30, crimped on C10 (10 AWG) and C05's AC_SENSE (22 AWG) together. FOLD the 22 AWG's 19 of bare strands back on itself, so it is 9.5 long and counts double: a 10 AWG die barely grips a single 22 AWG. Copper 5.25 + 2 x 0.36 = 5.97 mm2 in the 4.0-6.0 mm2 barrel; insulation 3.68 + 1.57 = 5.25 against 6.0 max. Twist the fold together with the 10 AWG strands (Panduit A41196 note 6), all strands inside the barrel; use one tool for the samples and the real crimp (Panduit lists CT-1525, CT-2500, CT-100A / 160 / 260 / 600A). ⚠️ Panduit approves only equal pairs of 14, 16 or 18 AWG (A41196 note 6): first crimp 2 samples, folded the same way, and pull each wire on its own (10 AWG >= 356 N, 22 AWG >= 36 N, IPC/WHMA-A-620 Table 19-1, class 2); build only if both hold.",
   "BEFORE CRIMPING, slide 20 mm of Qualtek Q5-3X-3/8 (adhesive-lined, 9.0 supplied / 3.0 recovered) over both wires; after crimping, shrink it over both wires butted against the push-on sleeve, so the 22 AWG is not flexed at the crimp.",
   "CUSTOMER: ⚠️ no current rating from Panduit: at the first charge, after 30 min at 20 A, switch off and check the push-on for heat.",
   "Route 78 (pack model, 24 Dec). Length 130, stripped tip to receptacle tip. Cut the wire at the full Length, strip end A, lay it against the datum, trim, then crimp end B."], "P1a CHG+ RELAY 30", "20 mm Qualtek Q5-3X-3/8 over both wires behind the pin 30 push-on (strain relief for the 22 AWG)", fit=[("Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 9.0 / 3.0 mm, black", 20)]),
C("C11", "P1b relay to 2151 charger stud", "HOME BUILD", "Relay pin 87, 6.3 x 0.8 mm", "Ring Panduit PN10-56R-D (2151 charger stud, M8)",
  [W("87","CHG + fused","stud","F10","red (1332 -004)",390,"QC10","R8_10",20,stud=(None,"2151 stud"),unfused=False,route=321,prov=False,tab=("TE V23134 relay 85/86/87/30",None))],
  ["CUSTOMER: push it onto relay pin 87 before the relay is screwed down.",
   "Route 321, ring at 240 deg (pack model, 24 Dec). Length 390, receptacle tip to ring hole centre. Cut the wire at the full Length, crimp end A, lay it against the datum, trim, slide 20 mm of Qualtek Q5-3X-3/8 on (it can't pass the ring afterwards), then crimp end B and shrink it over the barrel."], "P1b RELAY 87", "adhesive-lined heat shrink over the ring barrel", fit=[("Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 9.0 / 3.0 mm, black", 20)]),
C("C12", "P2 charger -", "HOME BUILD", "Bare strands, strip 12 to 13 (NPB-360-12TB V- screw terminal)", "Ring Panduit PN10-56R-D (shunt node B, M8, bottom of the stack)",
  [W("V-","CHG -","node B","F10","black (1332 -001)",280,"STRIP12","R8_10",20,stud=(None,"node B nut"),route=227,prov=False)],
  [CHG_TB, "Straight PN10-56R-D at node B, C12 at the bottom at 345 deg, C14 on top. Route 227 (pack model, 24 Dec); it passes 1.0 outside the 18 mm socket on the node B nut. Length 280, stripped tip to ring hole centre. Cut the wire at the full Length, strip end A, lay it against the datum, trim, slide 20 mm of Qualtek Q5-3X-3/8 on, then crimp end B and shrink it over the barrel."], "P2 CHG-", "adhesive-lined heat shrink over the barrel", fit=[("Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 9.0 / 3.0 mm, black", 20)]),
C("C13", "P3 inverter +, two wires", "HOME BUILD", "2 x Anderson 1327 red, PP45 (both red contacts of the inverter's DC input)", "2 x ring Panduit PN10-56R-D (2151 inverter stud, M8)",
  [W("red, lower","INV + lower","stud","F10","red (1332 -004)",340,"PP45","R8_10",20.5,stud=(None,"2151 stud"),unfused=False,route=272,prov=False),
   W("red, upper","INV + upper","stud","F10","red (1332 -004)",280,"PP45","R8_10",20.5,stud=(None,"2151 stud"),unfused=False,route=211,prov=False)],
  ["Two separate 10 AWG wires, one per red contact: each contact has its own internal 40 A fuse, and the two are joined inside the inverter. Total 41 A, 50 A MRBF. MARK EACH WIRE: lower contact = the 340 wire, ring at 147 deg; upper contact = the 280 wire, ring at 203 deg.",
   "261G2-LPBK takes 14-10 AWG with insulation OD <= 4.45 mm: hence the thin-wall CNC Tech 1332 FEP (OD 3.68), not UL1015 (4.5-4.9). Strip to the depth of the contact barrel (⚠️ no strip length found in Anderson DS-PP1545 REV 9); Anderson tool 1309G3 / 1309G8, or a Powerpole crimper after a pull test on a sample.",
   "WIRE, accepted instead on C13 and C14 only: 105 strands of 30 AWG (105/30), tinned copper, same colour as the drawing, >= 300 V, >= 105 C, 3.05 to 4.45 over the insulation. Anderson lists class K strands (30 AWG) for the 261G2-LPBK and the 1332-10 has 41 strands of 26 AWG ⚠️: say which wire you use. SAMPLE, 1 per wire type: at 10 A, the drop from the contact to 50 behind the back end of the crimp at most 1 mV more than over the next 50 of plain wire; then pull to destruction, at least 356 N (our figure for 10 AWG; tell us if Anderson's differs), and send the value.",
   "CUSTOMER: try the housings on the inverter first.",
   "Routes 272 (lower) and 211 (upper), pack model, 24 Dec. Lengths from the housing mating face to the ring hole centre. Cut each wire at the full Length, crimp end A, lay it against the datum, trim, slide 20 mm of Qualtek Q5-3X-3/8 on (it can't pass the ring afterwards), then crimp end B and shrink it over the barrel."], "P3 INV+ LOWER / UPPER", "adhesive-lined heat shrink over each ring barrel", fit=[("Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 9.0 / 3.0 mm, black", 40)]),
C("C14", "P4 inverter -, two wires", "HOME BUILD", "2 x Anderson 1327G6 black, PP45 (both black contacts of the inverter's DC input)", "Ring Panduit PN10-56R-D (node B, M8, on C12's ring) and ring Panduit PN10-8R-L (M4 screw in the negative busbar)",
  [W("black, lower","INV - lower","node B","F10","black (1332 -001)",170,"PP45","R8_10",20.5,stud=(None,"node B nut"),route=95,prov=False),
   W("black, upper","INV - upper","busbar M4","F10","black (1332 -001)",290,"PP45","R4_10",20.5,stud=(None,"negative busbar M4 screw"),route=218,prov=False)],
  ["Two separate 10 AWG wires, one per black contact (own internal 40 A fuse each, joined inside the inverter). MARK EACH WIRE: lower contact = the 170 wire, M8 ring at node B at 110 deg, on top of C12's ring; upper contact = the 290 wire, M4 ring on its own screw in the negative busbar at -16 deg.",
   "WIRE, accepted instead on C13 and C14 only: 105 strands of 30 AWG (105/30), tinned copper, same colour as the drawing, >= 300 V, >= 105 C, 3.05 to 4.45 over the insulation. Anderson lists class K strands (30 AWG) for the 261G2-LPBK and the 1332-10 has 41 strands of 26 AWG ⚠️: say which wire you use. SAMPLE, 1 per wire type: at 10 A, the drop from the contact to 50 behind the back end of the crimp at most 1 mV more than over the next 50 of plain wire; then pull to destruction, at least 356 N (our figure for 10 AWG; tell us if Anderson's differs), and send the value.",
   "CUSTOMER: try the M4 screw in the PN10-8R-L and the housings on the inverter first.",
   "261G2-LPBK insulation OD <= 4.45 mm: hence the thin-wall CNC Tech 1332 FEP (OD 3.68). Strip to the depth of the contact barrel (⚠️ no strip length found in Anderson DS-PP1545 REV 9); Anderson tool 1309G3 / 1309G8, or a Powerpole crimper after a pull test on a sample.",
   "Routes 95 (lower) and 218 (upper), pack model, 24 Dec. Lengths from the housing mating face to the ring hole centre. Cut each wire at the full Length, crimp end A, lay it against the datum, trim, slide 20 mm of Qualtek Q5-3X-3/8 on (it can't pass the ring afterwards), then crimp end B and shrink it over the barrel."], "P4 INV- LOWER / UPPER", "adhesive-lined heat shrink over each ring barrel", fit=[("Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 9.0 / 3.0 mm, black", 40)]),
C("C15", "A1 mains in, 120 V", "HOME BUILD", "Inlet: Schurter 3-144-633 (6100-3); L / N soldered and booted on its 3.5 x 0.8 lugs (its earth lug: C17's inlet lead); earth on its own Panduit PN18-8R-C ring", "L-com ACPWRC-C13LR right-angle C13, screw clamps 14-18 AWG",
  [W("L","LINE","L","A18","black (3075 BK005)",350,"SLD6100","SCREW",5,extra="incl. 150 loop",route=147,prov=False),W("N","NEUTRAL","N","A18","white (3075 WH005)",350,"SLD6100","SCREW",5,extra="incl. 150 loop",route=147,prov=False),
   W("lid ring","PE","C13 PE screw","A18","green/yellow (3075 GY005)",460,"R4_PN","STRIP8",5,stud=("lid FH-M4-12 PE stud",None),extra="incl. 150 loop; tail past the bundle",route=190,alias=("w_a1_pe","A1 PE"),prov=False)],
  ["Wire, equal choice to Alpha 3075: CNC Tech 1015-18 black / white (UL1015 600 V 105 C, OD 2.79) and 3135-18 green/yellow silicone (UL3135 600 V 150 C, OD 2.72).",
   "MAINS. FINISHED ON THE BENCH, both ends, before it meets the pack: inlet and C13 on, ring crimped. Made together with C17's inlet lead, which is soldered to the same inlet.",
   "Inlet end: strip L and N 6, slide a 12 mm Qualtek Q5-3X-1/4 boot on, hook the conductor through the lug hole (wrap >= 180 deg round the 3.5 x 0.8 lug if the hole clears < 1.5: Schurter does not dimension the hole), solder IPC/WHMA-A-620 class 2, insulation gap <= 2, shrink the boot over lug + joint + >= 5 of insulation.",
   "Earth: its own wire from the C13 PE screw to its own ring on the lid's earth stud (third of four rings, 291 deg). Ring end: strip 5.6 to 6.4. C13 end: strip 8, not tinned, into the PE screw. It leaves the L/N bundle 24 before the inlet; route 190 in all. Longer than L and N, so earth goes taut last.",
   "C13 end: L to L, N to N, PE to the PE screw; no tinning under the screws. Slide 40 mm of Qualtek Q5-3X-3/8-01-QB48IN-25 over the three leads where the C13 cord clamp closes and shrink it, so the clamp grips a round jacket; the cord leaves sideways, and the jacket ends 3 or less outside the cord hole, because the wires bend at once; then 20 N pull on the jacket at the clamp.",
   "Length: L and N 350 = route 147 + 50 + 150 lid loop, inlet lug hole to the stripped tip in the C13; earth 460, ring hole centre to the stripped tip. TEST: 20 N pull 10 s on each inlet joint and on the ring, continuity L, N, PE end to end, then the mains test below. 5 A = charger input at 100 V.", HOME_MAINS], "A1 AC IN 120V", "NO TIES: the three wires must lie flat side by side (the customer ties them in the pack, separate from low-voltage wiring). 40 mm Qualtek Q5-3X-3/8 jacket at the C13 clamp only", mains=True, fit=[("Qualtek Q5-3X-3/8-01-QB48IN-25 heat shrink, 9.0 / 3.0 mm, black", 40)]),
C("C16", "A2 mains out, 120 V", "RELEASED", "JST VHR-6N (to NTS-400P CN500)", "Three free ends, stripped 6 and tinned, no terminal (the customer solders them onto the outlet's lugs)",
  [W("6","AC/L","L end","A18","black (3075 BK005)",280,"VH","STRIP6T",4,route=82,prov=False),W("4","AC/N","N end","A18","white (3075 WH005)",280,"VH","STRIP6T",4,route=81,prov=False),
   W("1","FG","FG end","A18","green/yellow (3075 GY005)",300,"VH","STRIP6T",4,route=90,prov=False),E("2, 3, 5")],
  ["MAINS. VENDOR SCOPE: JST VHR-6N + 3 x SVH-21T-P1.1 at CN500: pin 6 L black, pin 4 N white, pin 1 FG green/yellow; 2, 3, 5 empty (NTS-400P-SPEC p.6). Other end: three free ends, cut square, no terminal: strip 5.5 to 6.5 and tin (solder-dip) each end. Tie the three leads together every 50, last tie at least 60 from the stripped ends.",
   "Length: housing mating face to the stripped tip. L and N 280; FG 300, longer on purpose, so earth is the last to pull tight: as made, FG must be at least 15 longer than L and N (this comes on top of the Length column). Supply straight: do not coil or tie a loop.",
   "The customer makes the outlet joints and the mains tests (solders the three ends onto the outlet's lugs on the bench). If option B is ordered, the vendor solders and tests the outlet instead: see sheet C17.",
   "TEST (vendor): 100 % continuity and pin-to-pin, no shorts; 20 N pull for 10 s on every crimp. "], "A2 AC OUT 120V", "PVC sleeve not used; bundle tied, separate from low-voltage wiring", mains=True, mains_test="customer"),
C("C17", "A3 PE bond leads: lid stud, inlet, outlet, walls", "HOME BUILD", "Lid PEM FH-M4-12 stud: three Panduit PN18-8R-C rings, one per lead; M3 rings on the wall S-M3-0 nuts", "Schurter 3-144-633 inlet PE lug and outlet G lug (soldered); front-plate FH-M4-12 stud; bond nuts",
  [W("lid ring 4","PE chassis","front stud ring 1","A18","green/yellow (3075 GY005)",400,"R4_PN","R4_PN",5,stud=("lid FH-M4-12 PE stud","front-plate FH-M4-12 PE stud"),extra="incl. C15's loop + 20",route=145,alias=("chassis lead","w_a3_pe_ch"),prov=False),
   W("lid ring 1","PE outlet","outlet G lug","A18","green/yellow (3075 GY005)",130,"R4_PN","SLD738",5,stud=("lid FH-M4-12 PE stud",None),extra="lid to lid, no loop",route=90,alias=("outlet PE","w_a3_pe_out"),prov=False),
   W("lid ring 2","PE inlet","inlet PE lug","A18","green/yellow (3075 GY005)",130,"R4_PN","SLD6100",5,stud=("lid FH-M4-12 PE stud",None),extra="lid to lid, no loop",route=86,alias=("inlet PE","w_a3_pe_in"),prov=False),
W("BF ring","PE bond body B front","front stud ring 2","A18","green/yellow (3075 GY005)",125,"R3_PN","R4_PN",5,tol="-0/+5",stud=("wall S-M3-0 nut","front-plate FH-M4-12 PE stud"),extra="in-pack, no loop",route=72,alias=("w_pe_bf",),prov=False),
   W("AR ring","PE bond body A rear","rear -y ring 2","A18","green/yellow (3075 GY005)",120,"R3_PN","R3_PN",5,stud=("wall S-M3-0 nut","rear-plate S-M3-0 nut"),extra="in-pack, no loop",route=63,alias=("w_pe_la",),prov=False),
   W("BR ring","PE bond body B rear","rear +y ring","A18","green/yellow (3075 GY005)",120,"R3_PN","R3_PN",5,stud=("wall S-M3-0 nut","rear-plate S-M3-0 nut"),extra="in-pack, no loop",route=63,alias=("w_pe_lb",),prov=False)],
  ["Wire, equal choice to Alpha 3075: CNC Tech 3135-18 green/yellow silicone (UL3135 600 V 150 C, OD 2.72).",
   "MAINS EARTH. SIX SEPARATE LEADS, all finished on the bench. The inlet lead is made with C15 (same inlet), the outlet lead with C16 (same outlet). The customer fits the three bond leads and the chassis lead first.",
   "Rings: strip 5.6 to 6.4, one wire per ring. Lid stud, in this order from the lid, sleeve angles seen from inside: outlet at 238 deg, inlet at 69, C15's earth at 291, chassis lead at 121, each within 5 deg; no two sleeves touch. Then a DIN 6796 M4 conical spring washer and an ISO 4035 M4 thin nut, 1.6 N.m.",
   "Inlet PE end: strip 6, hook through the PE lug hole (or wrap round the 3.5 x 0.8 lug if the hole clears < 1.5), solder (IPC/WHMA-A-620 class 2), 12 mm Qualtek Q5-3X-1/4 boot. Outlet G end: strip 6, solder onto the Qualtek 738W-X2/35 G lug together with C16's FG end (two 18 AWG), no sleeve. C16's L and N ends: slide 15 of Qualtek Q2-F3X-1/4 onto each before soldering onto the L and N lugs, then shrink over lug and joint.",
   "Chassis lead: front-plate FH-M4-12 stud, first ring on the stud; the BF lead's ring goes second, at 46 deg (44 to 48), sleeves side by side. It is the only lid-to-body earth lead (the customer ties it to C15) and must never be the first lead to pull tight.",
   "Ring to ring: hole centre to hole centre. Outlet and inlet lead: ring hole centre to the lug hole centre. Routes run sleeve to sleeve; no bend inside a sleeve. Chassis lead 400: 27 more free loop than C15's L and N. BF lead 125: slack while the front plate stands 32.55 out.",
   "TEST: continuity <= 0.1 ohm end to end on every lead; 20 N pull for 10 s on every ring and solder joint; then the mains test below.",
   "Rings sit on bare-thread PEM hardware: ring, washer, nut or screw; no masking or tooth washer.", HOME_MAINS], "one name per lead: CHASSIS / OUTLET / INLET / BF / AR / BR", "NO TIES, no sleeve: loose leads (the customer ties them in the pack, separate from low-voltage wiring)", mains=True, buy=[("Qualtek 738W-X2/35 outlet (C16 and C17's outlet lead are soldered to it)", 1)], fit=[("Qualtek Q2-F3X-1/4 heat shrink, on C16's L and N at the outlet", 30)]),
]

C16_W = C("C16", "A2 mains out, 120 V", "RELEASED", "JST VHR-6N (to NTS-400P CN500)", "Lid outlet Qualtek 739W-X2/45 (NEMA 5-15R, IDC; the customer fits it): 14 AWG SOLID tails, spliced to 18 AWG stranded",
  [W("6","AC/L","L splice","A18","black (3075 BK005)",270,"VH","WAGO221",4,extra="incl. 150 loop",route=69.9,prov=False),W("4","AC/N","N splice","A18","white (3075 WH005)",270,"VH","WAGO221",4,extra="incl. 150 loop",route=69.9,prov=False),
   W("1","FG","G splice","A18","green/yellow (3075 GY005)",270,"VH","SPL_G",4,extra="incl. 150 loop",route=69.9,prov=False),E("2, 3, 5"),
   W("L splice","AC/L tail","BK slot","A14S","black (541401 BK005)",65,"WAGO221","IDC739",4,tol="+0/-3",extra="solid tail",route=38,bom_skip=(True,False),prov=False),
   W("N splice","AC/N tail","WHT slot","A14S","white (541401 WH005)",65,"WAGO221","IDC739",4,tol="+0/-3",extra="solid tail",route=38,bom_skip=(True,False),prov=False),
   W("G splice","G tail","GN slot","A14S","green (541401 GR005)",70,"SPL_G","IDC739",4,tol="+0/-3",extra="solid tail",route=30,bom_skip=(True,False),prov=False)],
  ["MAINS. VENDOR SCOPE: JST VHR-6N + 3 x SVH-21T-P1.1 at CN500: pin 6 L black, pin 4 N white, pin 1 FG green/yellow; 2, 3, 5 empty (NTS-400P-SPEC p.6). L, N: one WAGO 221-412 lever connector each (18 AWG lead in one clamp, 14 AWG solid tail in the other), strip 11, insert to the stop, lever closed. At lid assembly the two WAGOs stand side by side, 0.8 apart, levers closed, beside the outlet and clear of its body (never pressed against it); tie them to the lead bundle. G: one Panduit JN418-212-DN wire joint = G tail (14 AWG solid) + FG (18 AWG) + C17's outlet PE (18 AWG), strip 12.7. Splices staggered >= 15 mm, tied each side.",
   "Tails: Alpha Wire 541401 14 AWG solid, L and N 65, G 70 (Length column) from the WAGO wire stop / G joint tip to the cut end, insulation left ON, cut square, not stripped, not tinned. Outlet not supplied: the customer presses the tails into the Qualtek 739W-X2/45 IDC slots (rear WHT = N, GN = G, BK = L) at lid assembly. Lengths: kept at 120 + 150 lid loop = 270 from the 10 Dec route (A2 47.7 + 22.2 = 69.9); the 16 Dec WAGO spot is nearer the bundle, so the extra goes into the lid loop. Tails: route 38 (WAGO pair clear of the outlet body, main-battery solid fit 16 Dec) -> L/N 65 (route + WAGO and IDC offsets + 10); the G tail 70 (the JN418-212 joint takes 24 of it). 4 A = 400 W / 110 V.", "Ships JOINED to C17 (C17's outlet PE is crimped in this G joint): build, HIPOT and test C16 + C17 as one assembly; 20 N pull for 10 s on every crimp and on each conductor in each WAGO, and check through the clear housing that every conductor reaches the stop.", HIPOT_REL], "A2 AC OUT 120V", "PVC sleeve not used; bundle tied, separate from low-voltage wiring", mains=True)   # rev W C16, kept only as the selftest fixture for the IDC / step-down / mixed-splice plants

# ---------------------------------------------------------------- checks (each returns a list of error strings)
cm = lambda awg: (5 * 92 ** ((36 - awg) / 39)) ** 2   # circular mils
MFJ_NOTE = "Mini-Fit Jr 39-00-0038 crimps: strip 3.0-3.3; crimp height 1.00-1.10 on 18 AWG, 0.80-0.90 on 22 AWG, 0.78-0.88 on 24 AWG (reference values, Molex ATS 638190901 rev A; the production applicator's own Molex spec governs where it differs). Production applicator, not the hand tool 63819-0901."
PN_NOTE = "Panduit PN18 rings: strip 5.6 to 6.4 (Panduit A41543 note 6)."
PV1_NOTE = "PV1 solder lugs: iron <= 30 W, <= 345 C, 2-3 s per lug (E-Switch soldering guide)."
for _c in CABLES:
    _tk = {tk for w in _c["wires"] if w["net"] != "EMPTY" for _, tk, _ in ((0, w["ta"], 0), (1, w["tb"], 1))}
    if _c["status"] == "RELEASED":
        _mk = [n for k, n in ((_tk & {"MFJ"}, MFJ_NOTE), (_tk & {"R3_PN", "R8_PN"}, PN_NOTE), (_tk & {"LUG_PV1"}, PV1_NOTE)) if k]
        if _mk: _c["notes"].append("MAKER VALUES: " + " ".join(_mk))
def ends(w): return (("A", w["ta"], 0), ("B", w["tb"], 1))
def chk_fit(cs):
    e = []
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            wd = WIRES[w["wire"]]
            if (wd["awg"] is None or wd["od"] is None) and not wd.get("part_lead"):    # unknown wire: fail, never skip
                e.append(f"{c['id']} {w['net']}: wire {w['wire']} AWG or OD unknown (only a supplied part lead may be unread)")
                continue
            for side, tk, _ in ends(w):
                t = TERMS[tk]
                if t["awg"] is None or wd["awg"] is None: continue                       # part lead or terminal w/o range: release gate (unready)
                cond = t.get("cond", "any"); sol = bool(wd.get("solid"))
                if (cond == "solid" and not sol) or (cond == "stranded" and sol):
                    e.append(f"{c['id']} {w['net']} end {side}: {'solid' if sol else 'stranded'} wire in {t['d']} ({cond} only)")
                lo, hi = cm(t["awg"][1]), cm(t["awg"][0])
                if t.get("mix"):                                                       # mixed-gauge splice: this wire must be one of its declared wires
                    tot, txt = sum(cm(x) for x in t["mix"]), " + ".join(str(x) for x in t["mix"]) + " AWG"
                    if wd["awg"] not in t["mix"]: e.append(f"{c['id']} {w['net']} end {side}: {wd['awg']} AWG not among {t['d']} wires ({txt})")
                else:
                    n = t.get("nwire", 1); tot, txt = n * cm(wd["awg"]), f"{n} x {wd['awg']} AWG"
                if t.get("cma"): lo, hi = t["cma"]                                     # maker's circular-mil range governs when stated
                if not lo * 0.999 <= tot <= hi * 1.001:
                    e.append(f"{c['id']} {w['net']} end {side}: {txt} outside {t['d']} range {t['awg'][0]}-{t['awg'][1]} AWG")
                if t["od"] and wd["od"] and not (t["od"][0] <= wd["od"][0] and wd["od"][1] <= t["od"][1]):
                    e.append(f"{c['id']} {w['net']} end {side}: wire OD {wd['od']} outside {t['d']} OD {t['od']}")
    return e
def chk_current(cs):
    e = []
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            wd = WIRES[w["wire"]]
            if wd["amp"] is not None and w["amps"] > wd["amp"]: e.append(f"{c['id']} {w['net']}: {w['amps']} A > wire {wd['amp']} A")
            for side, tk, _ in ends(w):
                a = TERMS[tk]["a"]
                if a is not None and w["amps"] > a: e.append(f"{c['id']} {w['net']} end {side}: {w['amps']} A > {TERMS[tk]['d']} {a} A")
    return e
_N = r"\d+(?:\.\d+)?"
TOL_RE = re.compile(rf"(?:([+-]\s?{_N})\s?/\s?([+-]\s?{_N}))|(?:(?:\u00b1|\+\s?/\s?-|\+\s?-|-\s?/\s?\+)\s?({_N}))")
def ntol(s):
    """(plus, minus) from '+10/-0', '-0/+5', '±5', '+/-5', '+-5', '-/+5'; None if absent."""
    m = TOL_RE.search(s or "")
    if not m: return None
    if m.group(3) is not None: v = float(m.group(3)); return (v, v)
    v = sorted((float(x.replace(" ", "")) for x in m.groups()[:2]), reverse=True)
    return (abs(v[0]), abs(v[1]))   # (plus, minus)
def chk_tol(cs):
    e = []
    for c in cs:
        nets = [w for w in c["wires"] if w["net"] != "EMPTY"]
        for w in nets:
            if w["tol"] != "as supplied" and ntol(w["tol"]) is None: e.append(f"{c['id']} {w['net']}: no tolerance in the length column")
        text = " ".join(c["notes"] + [c["sleeve"], c["label"], c["a"], c["b"]])
        for m in TOL_RE.finditer(text):
            before = text[:m.start()]
            owner = max(nets, key=lambda w: before.rfind(w["net"]), default=None)
            if owner is None or before.rfind(owner["net"]) < 0:
                e.append(f"{c['id']}: note tolerance '{m.group(0)}' names no wire"); continue
            if ntol(m.group(0)) != ntol(owner["tol"]):
                e.append(f"{c['id']} {owner['net']}: note says {m.group(0)}, length column says {owner['tol']}")
    return e
def wire_len(w, which):
    """Ordered datum-to-datum length -> free-wire length. which='max': ordered max - smallest offsets (W3);
    returns None if a tolerance or an offset is unknown."""
    t = (0.0, 0.0) if w["tol"] == "as supplied" else ntol(w["tol"])
    oa, ob = TERMS[w["ta"]]["off"], TERMS[w["tb"]]["off"]
    if t is None or oa is None or ob is None or w["L"] is None: return None
    if which == "max": return w["L"] + t[0] - oa[0] - ob[0]
    return w["L"] - t[1]                                                    # ordered minimum (datum to datum)
W3_SUMS = {"C02": "B+ wire <= 141.6 + 35 = 176.6; LOAD+ wire <= 125.7 + 31 = 156.7", "C05": "AC_SENSE wire <= 132.2 + 5.2 = 137.4"}   # stated by hand, compared with the computed sums; kept off the vendor sheets
def chk_w3(cs):
    """W3 (interface.md 2026-12-03): unfused conductor = wire crimp to crimp + board copper <= W3_LIMIT. Keyed on the wire's
    own unfused flag; a wire on a pack-positive stud must declare the flag."""
    e = []
    for c in cs:
        notes = W3_SUMS.get(c["id"], "") + " " + " ".join(c["notes"])
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            if w["unfused"] is None and any(s in STUD_SRC and STUD_SRC[s]["pack_pos"] for s in w["stud"]):
                e.append(f"{c['id']} {w['net']}: lands on pack-positive copper but declares neither unfused=True nor unfused=False"); continue
            if not w["unfused"]: continue
            if w["board_cu"] is None: e.append(f"{c['id']} {w['net']}: unfused tap without a board_cu value"); continue
            wl = wire_len(w, "max")
            if wl is None: e.append(f"{c['id']} {w['net']}: unfused tap with unknown tolerance or terminal offset: W3 not provable"); continue
            tot = wl + w["board_cu"]
            if tot > W3_LIMIT: e.append(f"{c['id']} {w['net']}: W3 wire {wl:g} + board {w['board_cu']:g} = {tot:g} > {W3_LIMIT:g}")
            if not re.search(rf"{re.escape(w['net'])} wire <= {wl:g} \+ {w['board_cu']:g} = {tot:g}", notes):
                e.append(f"{c['id']} {w['net']}: notes do not state W3 sum '{w['net']} wire <= {wl:g} + {w['board_cu']:g} = {tot:g}'")
    return e
def min_len_rows(cs):
    """(cable, net, route, need, ordered min, ok) per wire; ok None = not checked (no route, or offsets/tolerance unknown)."""
    r = []
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            oa, ob = TERMS[w["ta"]]["off"], TERMS[w["tb"]]["off"]
            mn = wire_len(w, "min")
            if w["route"] is None or mn is None: r.append((c["id"], w["net"], w["route"], None, mn, None)); continue
            need = w["route"] + oa[1] + ob[1] + MIN_SLACK
            r.append((c["id"], w["net"], w["route"], need, mn, need <= mn))
    return r
def chk_minlen(cs):
    return [f"{cid} {net}: route {rt:g} + offsets + slack {MIN_SLACK:g} = {need:g} > ordered min {mn:g}"
            for cid, net, rt, need, mn, ok in min_len_rows(cs) if ok is False]
def chk_ring(cs):
    e = []
    for c in cs:
        for w in c["wires"]:
            for side, tk, i in ends(w):
                t = TERMS[tk]
                if t["datum"] != "ring": continue
                s = w["stud"][i]
                if s not in STUD_SRC: e.append(f"{c['id']} {w['net']} end {side}: ring with no stud in STUD_SRC ({s})")
                elif not STUD_SRC[s].get("src"): e.append(f"{c['id']} {w['net']} end {side}: stud {s} has no cited source")
                elif STUD_SRC[s]["size"] != t["hole"]: e.append(f"{c['id']} {w['net']} end {side}: {t['hole']} ring on {s} ({STUD_SRC[s]['size']})")
    return e
def chk_mains(cs):
    e = []
    for c in cs:
        if not c["mains"]: continue
        for w in c["wires"]:
            if w["net"] != "EMPTY" and (WIRES[w["wire"]]["v"] or 0) < 300: e.append(f"{c['id']} {w['net']}: mains wire rated < 300 V")
        if c.get("mains_test") == "customer":   # vendor-built lead whose joints and mains test the customer makes (rev X C16)
            if not any("customer makes" in n and "mains test" in n for n in c["notes"]): e.append(f"{c['id']}: customer-tested mains lead without a 'customer makes ... mains tests' note")
        elif not any("HIPOT" in n or "INSULATION TEST" in n for n in c["notes"]): e.append(f"{c['id']}: mains cable without HIPOT or INSULATION TEST note")
        if "separate from low-voltage" not in c["sleeve"]: e.append(f"{c['id']}: mains cable sleeve does not keep it separate from LV (W5)")
    return e
def chk_tab(cs):
    """Every FASTON receptacle names its tab in TAB_SRC (cited), and the receptacle's size matches that tab."""
    e = []
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            for side, tk, i in ends(w):
                t = TERMS[tk]; ref = w["tab"][i]
                if t["datum"] not in FASTON_DATUMS:
                    if ref: e.append(f"{c['id']} {w['net']} end {side}: names tab {ref} but {tk} is not a FASTON receptacle")
                    continue
                if ref not in TAB_SRC: e.append(f"{c['id']} {w['net']} end {side}: FASTON {tk} with no tab in TAB_SRC ({ref})")
                elif not TAB_SRC[ref].get("src"): e.append(f"{c['id']} {w['net']} end {side}: tab {ref} has no cited source")
                else:
                    tw, tt = (float(x) for x in TAB_SRC[ref]["tab"].split("x")); rw, rt = (float(x) for x in t["tab"].split("x"))
                    if tw != rw: e.append(f"{c['id']} {w['net']} end {side}: {t['tab']} receptacle {tk} on {ref} tab {TAB_SRC[ref]['tab']} (width)")
                    elif rt != min(x for x in RCPT_T if x >= tt): e.append(f"{c['id']} {w['net']} end {side}: {t['tab']} receptacle {tk} on {ref} tab {TAB_SRC[ref]['tab']} (thickness: needs {min(x for x in RCPT_T if x >= tt)})")
    return e
RCPT_T = (0.5, 0.8)   # FASTON receptacle thickness families (.020, .032): a tab takes the thinnest family not thinner than itself
FASTON_DATUMS = ("faston", "flag")
def chk_orient(cs):
    """Where the model route demands a receptacle orientation at an end (ROUTE_SRC, cited), the terminal there must be a FASTON
    receptacle of that orientation (straight or 90 deg flag). A cited route key the code does not know fails."""
    e = []
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            for side, tk, i in ends(w):
                k = w["rte"][i]
                if k is None: continue
                if k not in ROUTE_SRC: e.append(f"{c['id']} {w['net']} end {side}: route {k} not in ROUTE_SRC"); continue
                r = ROUTE_SRC[k]; t = TERMS[tk]
                if not r.get("src"): e.append(f"{c['id']} {w['net']} end {side}: route {k} has no cited source"); continue
                if t["datum"] not in FASTON_DATUMS: e.append(f"{c['id']} {w['net']} end {side}: route {k} demands a {r['orient']} receptacle, {tk} is not a FASTON"); continue
                o = t.get("orient", "straight")
                if o != r["orient"]: e.append(f"{c['id']} {w['net']} end {side}: {o} receptacle {tk} where route {k} demands {r['orient']}")
                tab = TAB_SRC.get(w["tab"][i] or "", {})
                if o == "flag" and r.get("exit") and tab.get("normal") and r["exit"] == tab["normal"] and (c["id"], k) not in FLAG_CONFLICT:
                    e.append(f"{c['id']} {w['net']} end {side}: flag lead along {r['exit']} (route {k}) but the tab face is normal to {tab['normal']}: a flag lead lies in the tab plane")
    return e
# Known flag-lead conflicts, reported to the route owner; each blocks release (unready) until the route or the part turns.
FLAG_CONFLICT = {}   # rev K: none (L -y, N +y, PE -y all clear: chk_flag)
FLAG_GAP = 1.0       # min clearance between two flag receptacles (bodies, funnels, leads) on one part [mm]
WIRE_RUN = 25.0      # length of lead modelled past the funnel mouth [mm]
def flag_boxes(t, pin, exit, od, h):
    """Rectangles (n0, n1, r0, r1) a flag receptacle and its lead fill in the tab's (face-normal n, row r) plane.
    h = +/-1: which face of the tab the receptacle's 3.6 side sits on (handedness unknown: both are tried)."""
    b = t["body"]; n, r = pin; e = 1 if exit[0] == "+" else -1; s = h * e      # turning the flag to the other exit puts its 3.6 side on the other face
    span = lambda a0, a1: (r + e * a0, r + e * a1) if e > 0 else (r + e * a1, r + e * a0)
    nb = sorted((n - s * b["t"][0], n + s * b["t"][1])); fo, fw, fa = b["funnel"]; ax = n + s * fa
    return [("body", nb[0], nb[1], *span(-b["fwd"], b["back"] - fo)),
            ("funnel", ax - fw / 2, ax + fw / 2, *span(b["back"] - fo, b["back"])),
            ("lead", ax - od / 2, ax + od / 2, *span(b["back"], b["back"] + WIRE_RUN))]
def box_gap(a, b):
    """Signed clearance of two rectangles: > 0 apart, < 0 overlap depth (the smaller of the two axes)."""
    gx = max(a[1] - b[2], b[1] - a[2]); gy = max(a[3] - b[4], b[3] - a[4])
    return math.hypot(gx, gy) if gx > 0 and gy > 0 else max(gx, gy)
def chk_flag(cs):
    """Flag receptacles on one part (TAB_SRC pins, cited) must clear each other: bodies, funnels and the first WIRE_RUN mm of lead,
    worst case over the receptacle's unknown handedness. Every flag on a pinned tab must name its pin and exit, along the row axis."""
    e = []; on = collections.defaultdict(list)
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            for side, tk, i in ends(w):
                t = TERMS[tk]; tab = TAB_SRC.get(w["tab"][i] or "", {})
                if t.get("orient") != "flag" or not tab.get("pins"): continue
                if not w["flag"]: e.append(f"{c['id']} {w['net']} end {side}: flag on {w['tab'][i]} without flag=(pin, exit)"); continue
                pin, ex = w["flag"]
                if pin not in tab["pins"]: e.append(f"{c['id']} {w['net']}: pin {pin} not on {w['tab'][i]}"); continue
                if ex not in ("+y", "-y"): e.append(f"{c['id']} {w['net']}: flag exit {ex} is not along the tab row (y)"); continue
                if "body" not in t: e.append(f"{c['id']} {w['net']}: {tk} has no body geometry"); continue
                on[w["tab"][i]].append((f"{c['id']} {w['net']} ({pin} {ex})", tab["pins"][pin], ex, t, WIRES[w["wire"]]["od"][1]))
    for ref, fl in on.items():
        for a, b in itertools.combinations(fl, 2):
            worst = min((box_gap(x, y), x[0], y[0]) for h in (1, -1) for x in flag_boxes(a[3], a[1], a[2], a[4], h) for y in flag_boxes(b[3], b[1], b[2], b[4], h))
            if worst[0] < FLAG_GAP: e.append(f"{ref}: {a[0]} {worst[1]} vs {b[0]} {worst[2]}: clearance {worst[0]:+.2f} mm < {FLAG_GAP}")
    return e
# Heat-shrink boots over solder joints: sid = supplied ID min, rid = recovered ID max, wall = recovered total wall min [mm].
BOOTS = {"Q53X_316": dict(d="Qualtek Q5-3X-3/16-01-QB48IN-25 boot, 3:1 adhesive-lined polyolefin, black, 12 mm cut per joint", sid=4.75, rid=1.52, wall=0.99, v=600, t=125, cut=12,
                         src="Qualtek Q5-3X datasheet (PDF dated 2017-02-02), 3/16 size: 4.75 supplied min / 1.52 recovered max, wall 0.99, -55..+125 C, UL E236137 125 C VW-1 600 V; DigiKey API 2026-12-04: Q5-3X-3/16-01-QB48IN-25 Active, $3.07 per 4 ft"),
         "Q53X_14": dict(d="Qualtek Q5-3X-1/4-01-QB48IN-25 boot, 3:1 adhesive-lined polyolefin, black, 12 mm cut per joint", sid=6.0, rid=2.0, wall=1.00, v=600, t=125, cut=12,
                         src="Qualtek Q5-3X datasheet (PDF dated 2017-02-02): 1/4 size 6.0 supplied min / 2.0 recovered max, total wall 1.00 min, -55..+125 C, UL E236137 / CSA 242540 125 C VW-1 600 V, 2500 V AC 1 min; DigiKey $3.81 per 4 ft (API 2026-12-03)")}
BOOT_GAP = 0.3       # supplied boot ID must clear the hooked joint's diagonal by this much [mm]
EYE_GAP = 0.2        # solder eyelet: clear hole width minus the conductor's max OD [mm]
def joint_env(t, wd):
    """Hooked solder joint cross-section (lug width, lug thickness + conductor both sides) and its diagonal [mm]."""
    ey = t["eyelet"]; th = ey["lug_t"] + 2 * wd["cond"][1]
    return ey["lug_w"], th, math.hypot(ey["lug_w"], th)
def chk_eyelet(cs):
    """Wire on a solder eyelet: its conductor (max OD, known) passes the eyelet's clear width with EYE_GAP; the boot (BOOTS, cited)
    goes over the hooked joint (supplied ID >= joint diagonal + BOOT_GAP), grips the insulation (recovered ID <= wire min OD) and is >= the wire's V and C."""
    e = []
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            for side, tk, _ in ends(w):
                t = TERMS[tk]; ey = t.get("eyelet")
                if not ey: continue
                wd = WIRES[w["wire"]]; tag = f"{c['id']} {w['net']} end {side}"
                if not wd.get("cond") or not wd.get("od"): e.append(f"{tag}: wire {w['wire']} has no conductor/insulation OD for the eyelet {tk}"); continue
                if wd.get("solid"): e.append(f"{tag}: solid wire hooked through {tk} (stranded only: the hook is wrapped)")
                if ey["w"] is None and "wrap" not in ey.get("hole_src", ""): e.append(f"{tag}: eyelet {tk} hole not dimensioned and no wrap-round fallback cited")
                if ey["w"] is not None and wd["cond"][1] + EYE_GAP > ey["w"][0]: e.append(f"{tag}: conductor {wd['cond'][1]} + {EYE_GAP} > eyelet clear {ey['w'][0]} ({tk})")
                if ey["boot"] is None:
                    if not ey.get("noboot_src"): e.append(f"{tag}: eyelet {tk} has no boot and no cited reason")
                    continue
                b = BOOTS.get(ey["boot"])
                if not b or not b.get("src"): e.append(f"{tag}: boot {ey['boot']} not in BOOTS or uncited"); continue
                lw, th, dg = joint_env(t, wd)
                if b["sid"] < dg + BOOT_GAP: e.append(f"{tag}: boot {ey['boot']} supplied ID {b['sid']} < joint diagonal {dg:.2f} + {BOOT_GAP}")
                if b["rid"] > wd["od"][0]: e.append(f"{tag}: boot {ey['boot']} recovers to {b['rid']}, does not grip insulation OD {wd['od'][0]}")
                if b["v"] < (wd["v"] or 0) or b["t"] < (wd["t"] or 0): e.append(f"{tag}: boot {b['v']} V / {b['t']} C below the wire's {wd['v']} V / {wd['t']} C")
    return e
def chk_sleeve(cs):
    """Wire on a solder-sleeve splice (TERMS sleeve=, cited): this wire + the mate lead (known gauge, or its declared assumed range, both
    extremes) sum inside the sleeve's total CMA; both insulations enter the bore; wire rated >= the sleeve's minimum; stranded only."""
    e = []
    for c in cs:
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            for side, tk, _ in ends(w):
                s = TERMS[tk].get("sleeve")
                if not s: continue
                tag = f"{c['id']} {w['net']} end {side}"; wd = WIRES[w["wire"]]
                if not s.get("src"): e.append(f"{tag}: sleeve {tk} uncited"); continue
                m = WIRES[s["mate"]]; mr = (m["awg"], m["awg"]) if m["awg"] else s.get("mate_awg")
                if not mr or (not m["awg"] and not s.get("mate_src")): e.append(f"{tag}: mate lead {s['mate']} gauge unknown and no cited assumed range"); continue
                lo, hi = cm(wd["awg"]) + cm(max(mr)), cm(wd["awg"]) + cm(min(mr))
                if lo < s["cma"][0] * 0.999 or hi > s["cma"][1] * 1.001:
                    e.append(f"{tag}: {wd['awg']} AWG + mate {mr[0]}-{mr[1]} AWG = {lo:.0f}-{hi:.0f} CMA outside {tk} {s['cma'][0]}-{s['cma'][1]}")
                for nm, x in ((w["wire"], wd), (s["mate"], m)):
                    if x["od"] and x["od"][1] > s["ida"]: e.append(f"{tag}: {nm} insulation OD {x['od'][1]} > {tk} bore {s['ida']}")
                if (wd["t"] or 0) < s["wire_t"]: e.append(f"{tag}: wire rated {wd['t']} C < {s['wire_t']} C ({tk})")
                if wd.get("solid"): e.append(f"{tag}: solid wire in {tk} (stranded only)")
    return e
CS_NOTE = ("CHRIS AT", "500 V DC", "PE continuity", "main-battery")   # a customer-solder assembly note must name who, the bench insulation test, PE continuity and its source
CS_VENDOR = re.compile(r"(?i)\bpull\s+\d+\s?N\b|VENDOR (?:solders|fits|builds)")   # vendor-made joint or pull test claimed where Chris makes the joint
def chk_custsolder(cs):
    """Every 'stripped+tinned (customer solder)' end (TERMS customer=True) needs: a cited strip length; an assembly note on its cable naming Chris,
    the 500 V DC insulation test, PE continuity and the source; a loose-parts line for the part it solders to and for its boot; and no note claiming
    a vendor-made joint or a pull test on it (the vendor never sees that joint)."""
    e = []
    for c in cs:
        ts = {tk for w in c["wires"] if w["net"] != "EMPTY" for _, tk, _ in ends(w) if TERMS[tk].get("customer")}
        for tk in sorted(ts):
            t = TERMS[tk]; tag = f"{c['id']} ({tk})"
            if not t.get("strip") or not t.get("strip_src"): e.append(f"{tag}: customer-solder end without a cited strip length")
            if not any(all(k in n for k in CS_NOTE) for n in c["notes"]): e.append(f"{tag}: customer-solder end without a 'CHRIS AT ... ASSEMBLY' note (500 V DC insulation test, PE continuity, source)")
            items = " | ".join(x[0] for x in c.get("loose", []))
            for need in (t.get("part"), BOOTS[t["eyelet"]["boot"]]["d"].split(" boot")[0].split("-01")[0] if t.get("eyelet") else None):
                if need and need not in items: e.append(f"{tag}: no loose-parts line for {need}")
            for k, n in enumerate(c["notes"]):
                if CS_VENDOR.search(n): e.append(f"{tag} note {k + 1}: claims a vendor joint or pull test on a customer-solder end ('{CS_VENDOR.search(n).group(0)}')")
    return e
def flag_report(cs):
    out = []; on = collections.defaultdict(list)
    for c in cs:
        for w in c["wires"]:
            if w["flag"]: on[w["tab"][0] or w["tab"][1]].append((f"{c['id']} {w['net']} ({w['flag'][0]} {w['flag'][1]})", TAB_SRC[w["tab"][0] or w["tab"][1]]["pins"][w["flag"][0]], w["flag"][1], TERMS[w["ta"] if w["tab"][0] else w["tb"]], WIRES[w["wire"]]["od"][1]))
    for ref, fl in on.items():
        for a, b in itertools.combinations(fl, 2):
            g = min(box_gap(x, y) for h in (1, -1) for x in flag_boxes(a[3], a[1], a[2], a[4], h) for y in flag_boxes(b[3], b[1], b[2], b[4], h))
            out.append(f"{a[0]} vs {b[0]}: worst clearance {g:+.2f} mm")
    return out

# ---------------------------------------------------------------- summary text vs wire data (chk_text)
# The README decision table restates each cable; it is read here so a stale number or direction there fails the run.
def readme_rows():
    rows = collections.defaultdict(list); meta = {}
    try: txt = open("README.md").read()
    except OSError: return dict(rows=rows, rev=None, status=None)
    m = re.search(r"^# Cable assemblies for NextPCB \(rev (\w+),", txt, re.M); meta["rev"] = m.group(1) if m else None
    m = re.search(r"Status: (\d+) ready for the vendor, (\d+) home build, (\d+) provisional, (\d+) blocked", txt); meta["status"] = tuple(int(x) for x in m.groups()) if m else None
    sec = txt.split("## Decision per cable", 1)[-1].split("\n## ", 1)[0]
    for line in sec.splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        for cid in re.findall(r"C\d\d", cells[0]) if cells and re.match(r"C\d\d", cells[0]) else []: rows[cid].append(" | ".join(cells[1:]))
    return dict(rows=rows, **meta)
README = readme_rows()
SUPERSEDED = [("19164-0043 step-down", "rev V: WAGO 221-412 on the C16 L/N joints (Molex does not approve solid wire)"), ("splice by the inlet", "the PE splice moved to the chassis PE lug in rev I"),
              ("L tail −x", "rev J: L's flag exits -y"), ("N tail +x", "rev J: N's flag exits +y"), ("L tail -x", "rev J: L's flag exits -y")]
_DIR = r"([+\-−]\s?[xyz])\b"
def aliases(c):
    """Names the text may use for each wire: pin names, net, alias=; a name two wires share is ambiguous and skipped."""
    cnt = collections.Counter(); per = []
    for w in c["wires"]:
        if w["net"] == "EMPTY": per.append(set()); continue
        a = {x for x in (w["ap"], w["bp"], w["net"], *w["alias"]) if x and x not in ("-", "splice", "ring")}; per.append(a); cnt.update(a)
    return {n: w for w, a in zip(c["wires"], per) for n in a if cnt[n] == 1}
def text_claims(c, txt):
    """(alias, kind, value) claims in txt: 'NAME 340' / 'A/B 340' lengths and 'NAME [flag|tail|lead] [exits|leaves along] -y' directions."""
    al = aliases(c); out = []
    if not al: return out
    names = "|".join(f"(?i:{re.escape(n)})" if len(n) > 2 else re.escape(n) for n in sorted(al, key=len, reverse=True))   # "Inlet PE" = "inlet PE"
    grp = rf"(?<![\w/\-])((?:{names})(?:\s?/\s?(?:{names}))*)"
    for m in re.finditer(grp + r"(?:\s+(?:wire|wires|lead|leads|pigtail|tail|tails))?\s+\(?(\d{2,4}(?:\.\d)?)(?![\d.]|\s?(?:AWG|V\b|A\b|mm2|C\b|%|x\b|W\b|CM))", txt):
        for n in re.split(r"\s?/\s?", m.group(1)): out.append((n, "len", float(m.group(2))))
    for m in re.finditer(grp + r"(?:'s)?(?:\s+(?:flag|tail|lead|wire))?(?:\s+(?:exits|leaves|runs))?(?:\s+along)?\s+" + _DIR, txt):
        for n in re.split(r"\s?/\s?", m.group(1)): out.append((n, "dir", m.group(2).replace("−", "-").replace(" ", "")))
    low = {k.lower(): k for k in al}
    return [(low[n.lower()], k, v, al[low[n.lower()]]) for n, k, v in out if n.lower() in low]
def chk_text(cs):
    """Every length or flag direction a cable's free text (ends, notes, README decision row) states for a named wire must match
    the wire data (ordered L, or the model route); ring wire counts must match; superseded phrases and a stale README rev fail."""
    e = []
    for c in cs:
        srcs = [("end A", c["a"]), ("end B", c["b"])] + [(f"note {k + 1}", n) for k, n in enumerate(c["notes"])] + [("README row", r) for r in README["rows"].get(c["id"], [])]
        for where, txt in srcs:
            for n, k, v, w in text_claims(c, txt):
                if k == "len" and w["L"] is not None and v not in {float(w["L"])} | ({round(w["route"], 1), float(round(w["route"]))} if w["route"] else set()):
                    e.append(f"{c['id']} {where}: says {n} {v:g}, wire {w['net']} is {w['L']} (route {w['route']})")
                if k == "dir" and w["flag"] and v != w["flag"][1]: e.append(f"{c['id']} {where}: says {n} {v}, wire {w['net']} flag exits {w['flag'][1]}")
                if k == "dir" and not w["flag"]: e.append(f"{c['id']} {where}: gives {n} a direction {v} but wire {w['net']} has no flag=(pin, exit)")
            for m in re.finditer(r"(M\d) (?:chassis )?ring \((\d+) wires?\)", txt):
                nr = sum(1 for w in c["wires"] if w["net"] != "EMPTY" for _, tk, _ in ends(w) if TERMS[tk].get("hole") == m.group(1))
                if nr != int(m.group(2)): e.append(f"{c['id']} {where}: says {m.group(1)} ring ({m.group(2)} wires), {nr} wire(s) land on an {m.group(1)} ring")
            for ph, why in SUPERSEDED:
                if ph in txt: e.append(f"{c['id']} {where}: '{ph}' is superseded ({why})")
    if README["rows"]:
        if README["rev"] != REV: e.append(f"README title rev {README['rev']} != REV {REV}")
        st = collections.Counter("BLOCKED" if c["status"] == "BLOCKED" else "HOME" if c["status"] == "HOME BUILD" else ("ready" if not unready(c) else "PROVISIONAL") for c in cs if c["status"] != "NOT ORDERED")
        if README["status"] != (st["ready"], st["HOME"], st["PROVISIONAL"], st["BLOCKED"]): e.append(f"README status line {README['status']} != data {(st['ready'], st['HOME'], st['PROVISIONAL'], st['BLOCKED'])}")
        for c in cs:
            if c["id"] not in README["rows"]: e.append(f"{c['id']}: no row in the README decision table")
    return e
def unready(c):
    """Reasons a cable is not release-ready (PROV length, OPEN/unread terminal or wire, status)."""
    r = []
    if c["status"] != "RELEASED": r.append(c["status"])
    if any(w["prov"] for w in c["wires"]): r.append("PROV length")
    if "OPEN" in c["a"] + c["b"]: r.append("OPEN end")
    for w in c["wires"]:
        if w["net"] == "EMPTY": continue
        for _, tk, _ in ends(w):
            t = TERMS[tk]
            if t.get("sleeve") and not WIRES[t["sleeve"]["mate"]]["awg"]: r.append(f"{w['net']}: mate lead gauge unread (sleeve {tk})"); continue
            if t.get("sleeve"): continue
            if t.get("eyelet") and t["eyelet"].get("ok") is False: r.append(f"{w['net']}: solder-lug hole not dimensioned ({tk})"); break
            if "OPEN" in t["d"] or (tk not in ("PART",) and (t["awg"] is None or t["od"] is None or (t["a"] is None and t["datum"] in ("housing",) + FASTON_DATUMS))):
                r.append(f"{w['net']}: terminal {tk} OPEN/unverified"); break
        if WIRES[w["wire"]]["awg"] is None: r.append(f"{w['net']}: wire unread")
        if any(x in TAB_SRC and not TAB_SRC[x]["ok"] for x in w["tab"]): r.append(f"{w['net']}: tab fit unverified")
        if any((c["id"], k) in FLAG_CONFLICT for k in w["rte"] if k): r.append(f"{w['net']}: flag lead direction conflicts with the route")
    return sorted(set(r))
REL_WORD = re.compile(r"\b(PROV(?:ISIONAL)?|PROPOSED|BLOCKED|OPEN)\b")   # words a RELEASED cable may not carry anywhere (sheet text, its terminals, wires, BOM rows)
def rel_texts(c):
    """Every string a released cable's sheet or BOM rows show: cable fields, notes, wires, the terminals and wire classes it uses, its BOM rows."""
    out = [("name", c["name"]), ("end A", c["a"]), ("end B", c["b"]), ("label", c["label"]), ("sleeve", c["sleeve"])] + [(f"note {k + 1}", n) for k, n in enumerate(c["notes"])]
    for w in c["wires"]:
        out += [(f"wire {w['net']}", " ".join(str(x) for x in (w["ap"], w["bp"], w["net"], w["col"], w["extra"], length_txt(w))))]
        if w["net"] == "EMPTY": continue
        out += [(f"wire class {w['wire']}", WIRES[w["wire"]]["txt"])] + [(f"terminal {tk}", TERMS[tk]["d"]) for _, tk, _ in ends(w)]
    out += [(f"loose {i}", i) for i, q, how in c.get("loose", [])]
    return out
BMS_PCB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bms", "hw", "bms.kicad_pcb")
def bms_headers():
    """{ "J3": pin count } from the ordered BMS board: footprint J20n = harness name Jn; pins = numbered pads."""
    import re as _re
    txt = open(BMS_PCB).read(); out = {}
    for blk in txt.split("(footprint ")[1:]:
        m = _re.search(r'\(property "Reference" "J20(\d)"', blk)
        if m: out["J" + m.group(1)] = len(set(_re.findall(r'\(pad "(\d+)"', blk)))
    return out
def chk_board(cs, hdr=None):
    """Every end that plugs into the BMS (Mini-Fit 'to Jn' / 'to BMS Jn') must name a header on the board with the same pin count."""
    import re as _re
    hdr = bms_headers() if hdr is None else hdr; bad = []
    for c in cs:
        if c["status"] in ("NOT ORDERED",): continue
        for end in (c["a"], c["b"]):
            m = _re.search(r"(\d+)-way Mini-Fit Jr \(to (?:BMS )?(J\d)\)", end)
            if not m: continue
            n, j = int(m.group(1)), m.group(2)
            if j not in hdr: bad.append(f"{c['id']}: {j} is not on the BMS board ({BMS_PCB.split('/')[-1]}: {sorted(hdr)})")
            elif hdr[j] != n: bad.append(f"{c['id']}: {j} has {hdr[j]} pins on the board, cable plug {n}-way")
    return bad
DEVPOS = [   # device connectors: every position is either mated by one of our contacts or listed idle with the reason. n = positions on the DEVICE, from the maker, never from our own cable
    dict(dev="NTS-400P DC input, red +V", n=2, cable="C13", side=None, idle={}, src="NTS-400P-SPEC 2026-03-26 p.3 'FUSE (Internal) 40A*2', p.6 left end view 2 x 2 housings; photos (main-battery final build review, 24 Dec)"),
    dict(dev="NTS-400P DC input, black -V", n=2, cable="C14", side=None, idle={}, src="same"),
    dict(dev="NTS-400P CN500", n=6, cable="C16", side="ap", idle={2: "NC", 3: "NC", 5: "NC"}, src="NTS-400P-SPEC p.6, JST B6P-VH"),
    dict(dev="NTS-400P CN301", n=2, cable="C06", side="bp", idle={}, src="NTS-400P-SPEC p.6, JST S2B-XH-A"),
    dict(dev="NTS-400P CN100", n=3, cable="C09", side="bp", idle={3: "PWM output, the fan has no PWM input"}, src="NTS-400P-SPEC p.7, JST B3B-XH-A"),
]
def chk_positions(cs):
    """Every position of a device's connector is mated by one of our contacts or listed idle. A BLOCKED cable is skipped: it can't be built. BMS ends: chk_board."""
    e = []
    for d in DEVPOS:
        c = next((c for c in cs if c["id"] == d["cable"]), None)
        if not d["src"]: e.append(f"{d['cable']} {d['dev']}: no source for its {d['n']} positions")
        if c is None or c["status"] in ("BLOCKED", "NOT ORDERED"): continue
        ws = [w for w in c["wires"] if w["net"] != "EMPTY"]
        if d["side"] is None:
            if len(ws) + len(d["idle"]) != d["n"]: e.append(f"{c['id']} {d['dev']}: {d['n']} contacts on the device, {len(ws)} mated, {len(d['idle'])} listed idle")
            continue
        got = sorted([int(w[d["side"]]) for w in ws if str(w[d["side"]]).isdigit()] + list(d["idle"]))
        if got != list(range(1, d["n"] + 1)): e.append(f"{c['id']} {d['dev']}: mated + idle positions {got} != 1 to {d['n']}")
    return e
def chk_release(cs):
    """A RELEASED cable must be release-ready (unready() empty) and no text on it, its terminals, wire classes or its BOM rows may say PROV / PROVISIONAL / BLOCKED / OPEN."""
    e = []
    for c in cs:
        if c["status"] != "RELEASED": continue
        if unready(c): e.append(f"{c['id']}: RELEASED but not release-ready ({'; '.join(unready(c))})")
        for w in c["wires"]:
            if w["net"] != "EMPTY" and not WIRES[w["wire"]].get("mpn") and not WIRES[w["wire"]].get("part_lead"): e.append(f"{c['id']} {w['net']}: wire class {w['wire']} has no exact maker MPN")
        for where, txt in rel_texts(c):
            m = REL_WORD.search(txt)
            if m: e.append(f"{c['id']} {where}: RELEASED cable says '{m.group(1)}'")
        for row in bom([c]):
            m = REL_WORD.search(" ".join(str(x) for x in row[:5]))
            if m: e.append(f"{c['id']} BOM row '{row[1][:50]}': says '{m.group(1)}' ({row[4]})")
    return e
def chk_gate(cs, budget):
    e = []
    for c in cs:
        if c["status"] == "NOT ORDERED": e.append(f"{c['id']}: NOT ORDERED cable in the upload bundle"); continue
        if not budget and c["id"] in VOID: e.append(f"{c['id']}: length VOID")
        if not budget and unready(c): e.append(f"{c['id']}: not release-ready ({'; '.join(unready(c))}); use --budget for a quote-only bundle")
    return e
CHECKS = [("terminal fit (AWG, OD)", chk_fit), ("current vs wire and terminal", chk_current), ("one tolerance per wire", chk_tol),
          ("W3 unfused conductor", chk_w3), ("minimum length vs route", chk_minlen), ("ring hole vs stud", chk_ring), ("FASTON size vs part tab", chk_tab), ("receptacle orientation vs route", chk_orient), ("flag receptacles clear each other", chk_flag), ("wire vs solder eyelet and boot", chk_eyelet), ("solder sleeve vs wire pair", chk_sleeve), ("released cables: ready, no PROV/OPEN/BLOCKED", chk_release), ("customer-solder ends: note, loose parts, no vendor joint", chk_custsolder), ("summary text vs wire data", chk_text), ("mains: >= 300 V wire, HIPOT note, separation", chk_mains), ("BMS ends name a header on the board", chk_board), ("device connector positions vs mated contacts", chk_positions)]

def selftest():
    """Plant one fault per check in a copy of CABLES; each check must catch it."""
    g = lambda cs, i: next(c for c in cs if c["id"] == i)
    def flagify(cs):   # fixture: the rev K layout (6162.0010 QC tabs, TE flags L -y / N +y / PE -y) on a copy, for the flag/orient/tab plants
        for cid, k, pin, ex, side in (("C15", 0, "L", "-y", 0), ("C15", 1, "N", "+y", 0), ("C17", 2, "PE", "-y", 1)):
            w = g(cs, cid)["wires"][k]; w["ta" if side == 0 else "tb"] = "QF63_18"; w["flag"] = (pin, ex)
            w["tab"] = ("Schurter 6162.0010 L/N/PE", None) if side == 0 else (None, "Schurter 6162.0010 L/N/PE")
            w["rte"] = ("A1 inlet L/N", None) if side == 0 else (None, "A3 inlet PE")
    def p_eye(cs): WIRES["P12X"] = dict(WIRES["P18"], awg=12, cond=(2.0, 2.2), od=(3.3, 3.6)); g(cs, "C15")["wires"][0]["wire"] = "P12X"   # 12 AWG conductor through the 1.7 eyelet
    def p_eye_c(cs): WIRES["P18N"] = {k: v for k, v in WIRES["P18"].items() if k != "cond"}; g(cs, "C15")["wires"][1]["wire"] = "P18N"   # conductor OD unknown
    def p_eye_s(cs): WIRES["S18X"] = dict(WIRES["P18"], solid=True); g(cs, "C17")["wires"][2]["wire"] = "S18X"                      # solid wire hooked through
    def p_boot(cs): BOOTS["Q53X_14"] = dict(BOOTS["Q53X_14"], sid=4.8, rid=1.5)                                                   # 3/16 boot will not pass the joint
    def p_boot2(cs): BOOTS["Q53X_14"] = dict(BOOTS["Q53X_14"], sid=9.0, rid=3.0)                                                  # 3/8 boot will not grip 2.6 insulation
    def p_boot3(cs): BOOTS["Q53X_14"] = dict(BOOTS["Q53X_14"], v=300)                                                             # 300 V boot on 600 V mains wire
    def p_boot4(cs): BOOTS["Q53X_14"] = dict(BOOTS["Q53X_14"], src="")                                                            # uncited boot
    def p_fit(cs): g(cs, "C13")["wires"][0]["wire"] = "P18X"; WIRES["P18X"] = dict(WIRES["P10"], od=(4.5, 4.9))   # UL1015 10 AWG in PP45
    def p_fit_unk(cs): g(cs, "C06")["wires"][0]["wire"] = "UNK"; WIRES["UNK"] = dict(WIRES["S22"], awg=None)   # unread wire, not a part lead
    def p_fit_unkod(cs): g(cs, "C06")["wires"][0]["wire"] = "UNK2"; WIRES["UNK2"] = dict(WIRES["S22"], od=None)
    def p_cur(cs): g(cs, "C06")["wires"][0]["amps"] = 4                                                      # 4 A through a 3 A XH crimp
    def p_tol(cs): g(cs, "C02")["notes"][0] += " B+ length +0/-5 mm."                                        # the B1 conflict
    def p_tol_pm(cs): g(cs, "C02")["notes"][0] += " B+ length \u00b15 mm."                                    # bypass: ± form
    def p_tol_pm2(cs): g(cs, "C02")["notes"][0] += " B+ length +/-5 mm."                                     # bypass: +/- form
    def p_tol_pm3(cs): g(cs, "C02")["notes"][0] += " B+ length +-5 mm."                                      # bypass: +- form
    def p_tol_col(cs): g(cs, "C08")["wires"][0]["tol"] = "\u00b15"; g(cs, "C08")["notes"][0] += " 5V switched +10/-0."  # column ± vs note
    def p_w3(cs): g(cs, "C02")["wires"][0]["tol"] = "+25/-0"                                                  # 175 - 27.3 + 35 > 178
    def p_w3_cu(cs): g(cs, "C02")["wires"][0]["board_cu"] = 60.0                                              # board copper grows
    def p_w3_ren(cs): w = g(cs, "C02")["wires"][0]; w["net"] = "VBAT"; w["unfused"] = None                     # rename + flag dropped
    def p_w3_off(cs): TERMS["R8_18X"] = dict(TERMS["R8_18"], off=(0.0, 17.0)); g(cs, "C02")["wires"][0]["tb"] = "R8_18X"  # shorter ring
    def p_w3_note(cs): g(cs, "C02")["wires"][0]["board_cu"] = 36.0   # still under the limit, but the stated sum is now stale
    def p_min(cs): g(cs, "C08")["wires"][1]["L"] = 120                                                       # 103 + 35.2 + 10 > 120
    def p_min_tol(cs): g(cs, "C02")["wires"][2]["tol"] = "+0/-30"                                            # GND min 350 < 321 + 40.9 + 10
    def p_ring(cs): g(cs, "C02")["wires"][0]["tb"] = "R4_22"                                                  # M4 ring on an M8 stud
    def p_ring_src(cs): STUD_SRC["2151 stud"] = dict(STUD_SRC["2151 stud"], src="")                          # uncited stud size
    def p_tab(cs): g(cs, "C05")["wires"][0]["tb"] = "QC48_18"                                                # 4.8 receptacle on the 6.3 relay tab
    def p_tab_t(cs): TERMS["QC63_20Y"] = dict(TERMS["QC18"], tab="6.3x0.5"); g(cs, "C05")["wires"][0]["tb"] = "QC63_20Y"  # .020 receptacle on the 0.8 relay tab
    def p_idc(cs): WIRES["S14X"] = dict(WIRES["S14"], solid=False); g(cs, "C16")["wires"][4]["wire"] = "S14X"   # stranded 14 AWG into the solid-only IDC
    def p_idc2(cs): g(cs, "C16")["wires"][4]["wire"] = "P18"                                                  # 18 AWG stranded straight into the IDC
    def p_bsd(cs): g(cs, "C16")["wires"][0]["tb"] = "BSD_14"                                                  # 18 AWG lead in the 14-16 side of the step-down
    def p_bsd2(cs): g(cs, "C16")["wires"][4]["ta"] = "BSD_18"                                                 # 14 AWG tail in the 18-22 side
    def p_mix(cs): TERMS["SPL_GX"] = dict(TERMS["SPL_G"], mix=(14, 18, 18, 18, 18, 18)); g(cs, "C16")["wires"][2]["tb"] = "SPL_GX"  # 5 x 18 + 14 in the ground splice
    def p_flagsol(cs): g(cs, "C15")["wires"][0]["wire"] = "S14X"; WIRES["S14X"] = dict(WIRES["S14"], awg=18)  # solid wire in the stranded-only TE flag
    def p_tab_t2(cs): TERMS["QC63_20X"] = dict(TERMS["QF63_18"], tab="6.3x0.5"); g(cs, "C15")["wires"][0]["ta"] = "QC63_20X"  # .020 flag on the 0.8 inlet tab
    def p_flag(cs): ROUTE_SRC["A1 inlet L/N"] = dict(ROUTE_SRC["A1 inlet L/N"], exit="x")                    # flag lead along the tab-face normal, unlisted
    def p_tab2(cs): g(cs, "C15")["wires"][0]["ta"] = "QC48_18"                                               # 4.8 receptacle on the 6.3 inlet tab
    def p_tab_none(cs): g(cs, "C05")["wires"][0]["tab"] = (None, None)                                        # FASTON with no named tab
    def p_tab_src(cs): TAB_SRC["TE V23134 relay 85/86/87/30"] = dict(TAB_SRC["TE V23134 relay 85/86/87/30"], src="")  # uncited tab size
    def p_or(cs): g(cs, "C15")["wires"][0]["ta"] = "QC63_18"                                                 # straight receptacle where A1 demands a flag
    def p_or2(cs): g(cs, "C17")["wires"][2]["tb"] = "QC63_18"                                                # straight on the inlet PE tab (A3 flag)
    def p_or3(cs): ROUTE_SRC["X straight"] = dict(orient="straight", src="planted"); g(cs, "C15")["wires"][0]["rte"] = ("X straight", None)  # flag where a route wants straight
    def p_or4(cs): g(cs, "C15")["wires"][1]["ta"] = "SCREW"                                                  # not a FASTON at all
    def p_or_src(cs): ROUTE_SRC["A1 inlet L/N"] = dict(ROUTE_SRC["A1 inlet L/N"], src="")                    # uncited route demand
    def p_ring165(cs): g(cs, "C17")["wires"][0]["tb"] = "R4_165297"                                          # 18 AWG in the 1.5-2.5 mm2 TE 165297 barrel
    def p_spl(cs): g(cs, "C17")["wires"][0]["ta"] = "SPL_PE5"; TERMS["SPL_PE5"] = dict(TERMS["SPL_PE"], nwire=7)  # 7 x 18 AWG in the PE splice
    def p_brd(cs): g(cs, "C06")["a"] = H(2, "J9")                                                          # header cut from the board (the C18 trap)
    def p_pos(cs): g(cs, "C13")["wires"].pop()                                                     # rev AA: one contact on a two-contact pole
    def p_pos2(cs): c = g(cs, "C16"); c["wires"] = [w for w in c["wires"] if w["ap"] != "4"]                  # N contact missing at CN500
    def p_brd2(cs): g(cs, "C06")["a"] = H(4, "J7")                                                         # plug pin count vs board header
    def p_mains(cs): g(cs, "C17")["notes"] = [n for n in g(cs, "C17")["notes"] if "HIPOT" not in n and "INSULATION TEST" not in n]
    def p_mains3(cs): g(cs, "C16")["notes"] = [n for n in g(cs, "C16")["notes"] if "customer makes" not in n]
    def p_mains2(cs): g(cs, "C15")["wires"][0]["wire"] = "LV"; WIRES["LV"] = dict(WIRES["P18"], v=60)
    def p_fl_pe(cs): TAB_SRC["Schurter 6162.0010 L/N/PE"]["pins"]["PE"] = (4.5, 0.0)                 # main-battery's mid-row reading: PE flag hits L's
    def p_fl_dir(cs): g(cs, "C17")["wires"][2]["flag"] = ("PE", "+y"); TAB_SRC["Schurter 6162.0010 L/N/PE"]["pins"]["PE"] = (5.0, 0.0)   # PE +y into N's body
    def p_fl_same(cs): g(cs, "C15")["wires"][1]["flag"] = ("L", "-y")                                    # two flags on one tab
    def p_fl_ax(cs): g(cs, "C15")["wires"][0]["flag"] = ("L", "+x")                                      # exit off the row axis
    def p_fl_none(cs): g(cs, "C15")["wires"][0]["flag"] = None                                           # flag with no declared exit
    def p_tx_len(cs): README["rows"]["C15"] = [README["rows"]["C15"][0] + " L/N 340"]                    # stale length in the README row
    def p_tx_len2(cs): g(cs, "C17")["notes"].append("chassis lead 70 estimated")                           # stale length in a note
    def p_tx_dir(cs): README["rows"]["C15"] = [README["rows"]["C15"][0] + " L flag exits +y"]            # stale direction
    def p_tx_dir2(cs): g(cs, "C17")["notes"].append("Inlet PE flag exits +y.")
    def p_tx_ring(cs): README["rows"]["C17"] = [README["rows"]["C17"][0] + " M4 chassis ring (2 wires)"]  # stale ring count
    def p_tx_old(cs): g(cs, "C17")["notes"].append("closed-end PE splice by the inlet")                   # superseded position
    def sleeveify(cs):   # fixture: the rev M-R C04 (free ends into TE CWT-9002 solder sleeves on the GV14 leads) on a copy, for the chk_sleeve plants
        for w in g(cs, "C04")["wires"]: w["tb"] = "SS9002"; w["wire"] = "S22"
    def p_ss_big(cs): g(cs, "C04")["wires"][0]["wire"] = "P10"                                                 # 10 AWG into the CWT-9002
    def p_ss_mate(cs): TERMS["SS9002"]["sleeve"] = dict(TERMS["SS9002"]["sleeve"], mate_awg=(22, 24))            # GV14 lead 24 AWG: 22 + 24 under 1250 CMA
    def p_ss_src(cs): TERMS["SS9002"]["sleeve"] = dict(TERMS["SS9002"]["sleeve"], mate_src="")                    # assumed mate gauge, uncited
    def p_ss_t(cs): WIRES["S22C"] = dict(WIRES["S22"], t=80); g(cs, "C04")["wires"][1]["wire"] = "S22C"            # 80 C wire under TE's 85 C minimum
    def custify(cs):   # fixture: the rev O/P layout (inlet ends stripped+tinned, Chris solders, inlet + boots loose) on a copy, for the chk_custsolder plants
        note = "CHRIS AT LID ASSEMBLY (main-battery README 'Lid mains wiring order', 987e8e8): boot, hook, solder, shrink; bench check 500 V DC L/N to PE >= 10 Mohm, PE continuity lid stud to PE lug < 0.1 ohm."
        for cid, ks in (("C15", ((0, "ta"), (1, "ta"))), ("C17", ((2, "tb"),))):
            c = g(cs, cid); c["notes"] = [n for n in c["notes"] if not CS_VENDOR.search(n)] + [note]
            for k, side in ks: c["wires"][k][side] = "TIN1061"
        g(cs, "C15")["loose"] = [("Qualtek Q5-3X-1/4-01-QB48IN-25 boot, 12 mm cut (3 + 2 spare)", 5, "VENDOR cuts and bags with C15"), ("Schurter 6162.0005 inlet (IEC C14, solder eyelets)", 1, "CHRIS buys")]
        g(cs, "C17")["loose"] = [("Qualtek Q5-3X-1/4-01-QB48IN-25 boot, 12 mm cut", 0, "1 of the 5 in C15's bag"), ("Schurter 6162.0005 inlet (IEC C14, solder eyelets)", 0, "CHRIS buys; counted on C15")]
    def p_cs_note(cs): g(cs, "C17")["notes"] = [n for n in g(cs, "C17")["notes"] if "CHRIS AT" not in n]               # tinned inlet PE, no assembly note
    def p_cs_loose(cs): g(cs, "C15")["loose"] = [x for x in g(cs, "C15")["loose"] if "Qualtek" not in x[0]]          # boots not bagged
    def p_cs_pull(cs): g(cs, "C15")["notes"].append("pull 20 N for 10 s on each soldered lead")                       # vendor pull test on Chris's joint
    def p_cs_strip(cs): TERMS["TIN1061"] = dict(TERMS["TIN1061"], strip_src="")                                      # uncited strip length
    def p_rel_word(cs): g(cs, "C04")["notes"].append("strip length PROV until the first article")              # stray PROV word on a released sheet
    def p_rel_prov(cs): g(cs, "C07")["wires"][0]["prov"] = True                                                 # provisional length on a released cable
    def p_rel_term(cs): g(cs, "C02")["wires"][0]["tb"] = "R8_18"                                               # class-spec ring (MPN OPEN) on a released cable
    def p_rel_prop(cs): g(cs, "C09")["notes"].append("TEST (PROPOSED): spin check")                           # PROPOSED wording on a released sheet
    def p_rel_bom(cs): g(cs, "C16")["wires"][0]["wire"] = "P18"                                                 # class-spec wire: BOM row says PROVISIONAL length
    def p_tx_rev(cs): README["rev"] = "H"                                                                  # README not bumped with REV
    def jointify(cs):   # fixture: the rev W C16 (WAGO, G joint, 14 AWG solid tails into the IDC) for the solid/step-down/mixed-splice plants
        k = next(n for n, c in enumerate(cs) if c["id"] == "C16"); cs[k] = copy.deepcopy(C16_W)
    for f in (p_idc, p_idc2, p_bsd, p_bsd2, p_mix): f.pre = jointify
    for f in (p_cs_note, p_cs_loose, p_cs_pull, p_cs_strip): f.pre = custify
    for f in (p_ss_big, p_ss_mate, p_ss_src, p_ss_t): f.pre = sleeveify
    for f in (p_flagsol, p_tab_t2, p_flag, p_tab2, p_or, p_or2, p_or3, p_or4, p_or_src, p_fl_pe, p_fl_dir, p_fl_same, p_fl_ax, p_fl_none): f.pre = flagify
    plants = [(chk_positions, p_pos), (chk_positions, p_pos2), (chk_board, p_brd), (chk_board, p_brd2), (chk_custsolder, p_cs_note), (chk_custsolder, p_cs_loose), (chk_custsolder, p_cs_pull), (chk_custsolder, p_cs_strip), (chk_sleeve, p_ss_big), (chk_sleeve, p_ss_mate), (chk_sleeve, p_ss_src), (chk_sleeve, p_ss_t), (chk_eyelet, p_eye), (chk_eyelet, p_eye_c), (chk_eyelet, p_eye_s), (chk_eyelet, p_boot), (chk_eyelet, p_boot2), (chk_eyelet, p_boot3), (chk_eyelet, p_boot4), (chk_flag, p_fl_pe), (chk_flag, p_fl_dir), (chk_flag, p_fl_same), (chk_flag, p_fl_ax), (chk_flag, p_fl_none),
              (chk_text, p_tx_len), (chk_text, p_tx_len2), (chk_text, p_tx_dir), (chk_text, p_tx_dir2), (chk_text, p_tx_ring), (chk_text, p_tx_old), (chk_text, p_tx_rev),
              (chk_fit, p_fit), (chk_fit, p_fit_unk), (chk_fit, p_fit_unkod), (chk_current, p_cur), (chk_tol, p_tol), (chk_tol, p_tol_pm),
              (chk_tol, p_tol_pm2), (chk_tol, p_tol_pm3), (chk_tol, p_tol_col), (chk_w3, p_w3), (chk_w3, p_w3_cu), (chk_w3, p_w3_ren),
              (chk_w3, p_w3_off), (chk_w3, p_w3_note), (chk_minlen, p_min), (chk_minlen, p_min_tol), (chk_ring, p_ring), (chk_ring, p_ring_src),
              (chk_tab, p_tab), (chk_tab, p_tab_t), (chk_tab, p_tab_t2), (chk_orient, p_flag), (chk_tab, p_tab2), (chk_tab, p_tab_none), (chk_tab, p_tab_src), (chk_orient, p_or), (chk_orient, p_or2), (chk_orient, p_or3), (chk_orient, p_or4),
              (chk_orient, p_or_src), (chk_fit, p_spl), (chk_fit, p_ring165),
              (chk_fit, p_idc), (chk_fit, p_idc2), (chk_fit, p_bsd), (chk_fit, p_bsd2), (chk_fit, p_mix), (chk_fit, p_flagsol),
              (chk_mains, p_mains), (chk_mains, p_mains2), (chk_mains, p_mains3),
              (chk_release, p_rel_word), (chk_release, p_rel_prov), (chk_release, p_rel_term), (chk_release, p_rel_prop), (chk_release, p_rel_bom)]
    cs = copy.deepcopy(CABLES); sleeveify(cs); assert not chk_sleeve(cs), f"SELFTEST: solder-sleeve fixture not clean: {chk_sleeve(cs)[:2]}"
    cs = copy.deepcopy(CABLES); jointify(cs); assert not chk_fit(cs), f"SELFTEST: rev W C16 joint fixture not clean: {chk_fit(cs)[:2]}"
    cs = copy.deepcopy(CABLES); custify(cs); assert not chk_custsolder(cs), f"SELFTEST: customer-solder fixture not clean: {chk_custsolder(cs)[:2]}"
    assert not any(TERMS[tk].get('customer') for c in CABLES for w in c['wires'] if w['net'] != 'EMPTY' for _, tk, _ in ends(w)), 'rev Q: a live cable still has a customer-solder end'
    cs = copy.deepcopy(CABLES); base = {fn: set(fn(cs)) for fn in (chk_fit, chk_tab, chk_orient, chk_flag, chk_text)}; flagify(cs)   # the fixture itself must be clean
    for fn, b0 in base.items():
        extra = [x for x in fn(cs) if x not in b0 and not (fn is chk_text and ("has no flag" in x or "README status line" in x))]   # the fixture swaps released ends for flags
        assert not extra, f"SELFTEST: flag fixture not clean under {fn.__name__}: {extra[:2]}"
    boots0 = copy.deepcopy(BOOTS); stud0 = copy.deepcopy(STUD_SRC); tab0 = copy.deepcopy(TAB_SRC); rte0 = copy.deepcopy(ROUTE_SRC); fc0 = dict(FLAG_CONFLICT); terms0 = copy.deepcopy(TERMS); rd0 = copy.deepcopy(README)
    assert ntol("\u00b15") == ntol("+/-5") == ntol("+-5") == ntol("+ / - 5") == (5.0, 5.0) and ntol("-0/+5") == (5.0, 0.0), "SELFTEST: ntol forms"
    out = []
    for fn, plant in plants:
        cs = copy.deepcopy(CABLES); getattr(plant, "pre", lambda cs: None)(cs); base = set(fn(cs)); plant(cs); errs = [x for x in fn(cs) if x not in base]
        BOOTS.clear(); BOOTS.update(copy.deepcopy(boots0))
        STUD_SRC.clear(); STUD_SRC.update(copy.deepcopy(stud0)); TAB_SRC.clear(); TAB_SRC.update(copy.deepcopy(tab0)); ROUTE_SRC.clear(); ROUTE_SRC.update(copy.deepcopy(rte0))
        FLAG_CONFLICT.clear(); FLAG_CONFLICT.update(fc0); TERMS.clear(); TERMS.update(copy.deepcopy(terms0)); README.clear(); README.update(copy.deepcopy(rd0))
        assert errs, f"SELFTEST: {fn.__name__} did not catch {plant.__name__}"
        out.append(f"{fn.__name__} caught {plant.__name__}: {errs[0]}")
    cs = copy.deepcopy(CABLES)                                       # gate: C01 (NOT ORDERED) must be refused even with --budget
    assert chk_gate(cs, budget=True), "SELFTEST: gate let NOT ORDERED C01 through"
    assert chk_gate([g(cs, "C12")], budget=False), "SELFTEST: gate let a PROV cable into a release bundle"
    if "C06" in VOID: assert any("length VOID" in x for x in chk_gate([g(cs, "C06")], budget=False)), "SELFTEST: gate let a VOID length into a quote or release package"; out.append("chk_gate caught C06 length VOID without --budget")
    out.append("chk_gate caught C01 NOT ORDERED with --budget and C02 PROV without --budget")
    for k in ("S22C", "P18X", "LV", "UNK", "UNK2", "S14X", "P12X", "P18N", "S18X"): WIRES.pop(k, None)
    TERMS.pop("R8_18X", None); TERMS.pop("SPL_PE5", None); TERMS.pop("QC63_20Y", None); TERMS.pop("SPL_GX", None)
    return out

# ---------------------------------------------------------------- sheet drawing
def git_ref():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "."], capture_output=True, text=True).stdout.strip()
        return h + ("+mod" if dirty else "")
    except Exception: return "nogit"
SRC_HASH = hashlib.sha1(open(__file__, "rb").read()).hexdigest()[:7]
COL = {"HOME BUILD": "#1f4e9c", "PROVISIONAL": "#b36b00", "BLOCKED": "#b00020", "NOT ORDERED": "#555555", "RELEASED": "#1a7f37"}
WC = dict(red="#d22", black="#111", white="#bbb", yellow="#d8b400", green="#1a8f3c", blue="#2457c5", violet="#8040b0", grey="#888", brown="#7a4a22", orange="#f07800")
wrap = lambda s, n: "\n".join(textwrap.wrap(s, n)) or s
def length_txt(w):
    if w["L"] is None: return "-"
    s = f"{w['L']} {w['tol']}" + (f" {w['extra']}" if w["extra"] else "")
    return s + (" PROV" if w["prov"] else "")
def sheet(c, stamp, gref):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    f = plt.figure(figsize=(11.69, 8.27)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 297); ax.set_ylim(210, 0); ax.axis("off")
    tx = lambda x, y, s, **k: ax.text(x, y, s, va=k.pop("va", "top"), **{"fontsize": 9, **k})
    ax.add_patch(Rectangle((8, 8), 281, 194, fill=False, lw=1))
    tx(13, 12, f"{c['id']}  {c['name']}", fontsize=16, weight="bold")
    void = c["id"] in VOID; st = "NOT RELEASED" if void and c["status"] == "RELEASED" else "OPTION B" if (stamp or "").startswith("OPTION B") else c["status"]
    tx(284, 11.5, st, fontsize=13, weight="bold", color="#b00020" if void else COL[c["status"]], ha="right")
    if void: tx(284, 16.8, VOID_TXT, fontsize=9, weight="bold", color="#b00020", ha="right")
    if stamp: tx(148, 4, stamp, fontsize=10, weight="bold", color="#b00020", ha="center")
    tx(13, 21, f"Battery pack, 12.8 V, qty 1 per set. REV {REV}, {DATE}, src git {gref} / sha {SRC_HASH}. Not to scale. Lengths in mm between the datums below." + ("" if c["status"] == "RELEASED" else (" OPTION B: price only." if c["id"] in EXTRAS else " HOME BUILD: not in the vendor quote.") if c["status"] == "HOME BUILD" else " PROV = provisional, not released for build."), fontsize=8)
    ws = [w for w in c["wires"]]; n = len(ws); step = 8 if n < 6 else 5.2; y0 = 44
    for x, k, t in ((13, "a", "END A"), (214, "b", "END B")):
        ax.add_patch(Rectangle((x, 28), 70, 14 + step * n, fc="#f3f3f3", ec="k"))
        tx(x + 2, 29.5, wrap(t + ": " + c[k], 42), fontsize=6.5, weight="bold")
    for i, w in enumerate(ws):
        y = y0 + step * i
        tx(81, y, w["ap"], ha="right", va="center"); tx(216, y, w["bp"], va="center")
        if w["net"] == "EMPTY": tx(148, y, "no wire (cavities empty)", ha="center", va="center", fontsize=8); continue
        ax.plot([83, 214], [y, y], color=WC.get(w["col"].split()[0].split("/")[0], "k"), lw=2.2)
        tx(148, y - .6, f"{w['net']}   {length_txt(w)}" + ("  VOID" if c["id"] in VOID else ""), ha="center", va="bottom", fontsize=8)
    y = 48 + step * n + 2
    hdr = ["A pin", "Net", "B pin", "Wire (UL style)", "Colour", "Length", "Amps", "Terminal A", "Terminal B"]
    wd = [.05, .11, .10, .17, .09, .10, .04, .17, .17]; wc = [8, 19, 17, 30, 15, 17, 5, 30, 30]
    rows = []
    for w in ws:
        if w["net"] == "EMPTY": rows.append([w["ap"], "EMPTY", "-", "-", "-", "-", "-", "none", "none"]); continue
        rows.append([w["ap"], w["net"], w["bp"], WIRES[w["wire"]]["txt"], w["col"], length_txt(w) + (" VOID" if c["id"] in VOID else ""), f"{w['amps']:g}", TERMS[w["ta"]]["d"], TERMS[w["tb"]]["d"]])
    rows = [[wrap(v, k) for v, k in zip(r, wc)] for r in rows]
    hs = [5] + [3.1 * max(v.count("\n") + 1 for v in r) + 1.6 for r in rows]
    for r, h in zip([hdr] + rows, hs):
        x = 13
        for v, w_ in zip(r, wd):
            ax.add_patch(Rectangle((x, y), w_ * 271, h, fc="#ddd" if r is hdr else "w", ec="#666", lw=.6))
            tx(x + 1, y + 1, v, fontsize=6.4, weight="bold" if r is hdr else "normal"); x += w_ * 271
        y += h
    y += 3
    da = sorted({TERMS[w["ta"]]["datum"] for w in ws if w["net"] != "EMPTY"}); db = sorted({TERMS[w["tb"]]["datum"] for w in ws if w["net"] != "EMPTY"})
    datum = "End A: " + " / ".join(DATUM[d] for d in da) + ";  End B: " + " / ".join(DATUM[d] for d in db) + \
            ".  (Housings: mating face; rings: hole centre; ferrules: tip; FASTON: receptacle tip; flag FASTON: tab centreline; part leads: as supplied.)"
    tiers = [(7.4, 3.6, 190), (6.4, 3.1, 220), (5.9, 2.85, 240), (5.5, 2.65, 255), (5.2, 2.5, 270)][0 if n < 7 else 1:]   # dense sheets get a smaller note font
    heads = [datum, "x" * 90, c["label"], c["sleeve"], "x" * 70]
    for fs, lh, ww in tiers:                                                            # smallest tier only if the notes would overflow
        yy = y + 1 + sum(lh * (1 + wrap(b_, ww * 140 // 190).count("\n")) for b_ in heads) + sum(lh * (1 + wrap("- " + k, ww).count("\n")) for k in c["notes"])
        if yy < 201: break
    for head, body in [("Length datum", datum), ("Length tolerance", "The Length column governs: each wire's tolerance is stated there and no other tolerance applies."),
                       ("Label (heat-shrink, both ends)", c["label"]), ("Sleeve / strain relief" + ("" if c["status"] in ("RELEASED", "HOME BUILD") else " (PROPOSED)"), c["sleeve"]),
                       ("Test", "100 % continuity and pin-to-pin; IPC/WHMA-A-620 class 2" + ("" if c["status"] in ("RELEASED", "HOME BUILD") else " (PROPOSED)"))]:
        s = wrap(body, ww * 140 // 190); tx(13, y, head + ":", fontsize=fs, weight="bold"); tx(72, y, s, fontsize=fs); y += lh * (1 + s.count("\n"))
    y += 1
    for k in c["notes"]:
        s = wrap("- " + k, ww); tx(13, y, s, fontsize=fs); y += lh * (1 + s.count("\n"))
    assert y < 201, (c["id"], y)
    return f

# ---------------------------------------------------------------- BOM
STATUS_OF = {}
def bom(cs):
    STATUS_OF.update({c['id']: c['status'] for c in cs})
    B = collections.defaultdict(lambda: [0, []])
    def add(kind, item, q, cid):
        e = B[(kind, item)]; e[0] += q
        if cid not in e[1]: e[1].append(cid)
    for c in cs:
        for k in "ab":
            if c[k].startswith(("Molex", "JST", "Anderson", "L-com")): add("housing", c[k].split(" (to")[0], 1, c["id"])
            m2 = re.match(r"(\d+) x (Anderson [\w/]+ \w+)", c[k])
            if m2: add("housing", m2.group(2) + ", PP45", int(m2.group(1)), c["id"])
            if c[k].startswith(("Fan:", "Consigned", "Switch:", "Inlet:", "Probe:")): add("complete part, vendor buys", c[k].split(";")[0].split(", Ø19")[0].split(", 10 k")[0].replace("Consigned part: ", "").replace("Probe: ", "").replace("Fan: ", "").replace("Switch: ", "").replace("Inlet: ", ""), 1, c["id"])
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            for _, tk, i in ends(w):
                if TERMS[tk].get("customer"): continue                                   # stripped + tinned: boots and the part are loose lines
                if tk in TERMS and TERMS[tk].get("eyelet"):
                    if TERMS[tk]["eyelet"]["boot"]: b = BOOTS[TERMS[tk]["eyelet"]["boot"]]; add("boot (mm of tube)", b["d"], b["cut"], c["id"])
                    continue
                if tk in ("PART", "PARTT", "PARTN", "NONE", "STRIP", "STRIP95", "STRIP8", "STRIP6T", "STRIP11", "STRIP13", "STRIP_C10", "STRIP12", "SCREW", "SOLDER", "IDC739") or w["bom_skip"][i]: continue   # shared barrel: counted once
                if tk == "R4_14" and w is not c["wires"][0]: continue            # C17: one shared barrel
                item = f"unselected, lid part OPEN ({c['id']} {w['net']})" if tk == "OPEN" else TERMS[tk]["d"]
                add("terminal", item, 1, c["id"])
            if WIRES[w["wire"]]["awg"] and not WIRES[w["wire"]].get("part_lead"): add("wire (mm)", f"{WIRES[w['wire']]['txt']}, {w['col']}", w["L"], c["id"])
        for item, q in c.get("buy", []): add("complete part, vendor buys", item, q, c["id"])
        for item, q in c.get("fit", []): add("heat shrink, vendor fits (mm of tube)", item, q, c["id"])   # vendor-fitted parts named only in notes
        for item, q, how in c.get("loose", []):
            if q: add("loose, " + ("Chris buys (not supplied)" if how.startswith("CHRIS") else "vendor bags with the cable"), item, q, c["id"])
    SRC = [("14 AWG SOLID", "Qualtek 739W-X2/45 drawing: 14 AWG solid only; UL1015 14 AWG solid OD calc 1.63 + 2 x 0.8 ⚠️"), ("Molex 39", "Mini-Fit Jr 5557/5556 per harnesses.md s3; Active on DigiKey 2026-12-01"), ("JST", "NTS-400P-SPEC 2026-03-26; Active on DigiKey 2026-12-01"),
           ("Anderson", "Anderson DS-PP1545 rev 12; NTS-400P-SPEC 2026-03-26"), ("L-com", "L-com drawing ACPWRC-C13LR_2D rev C (ECO-14374, 03/27/2025): 15 A 250 V, 3C x 14-18 AWG; DigiKey Active"), ("Sensata", "GV14 datasheet; spec/interface.md"),
           ("SameSky", "CFM-80CF datasheet 09/12/2024"), ("Panduit DNF-250FIB", "Panduit drawing A41196 / N10923BA rev 20"), ("UL3321", "Southwire spec 53005: 0.170 in OD, one source ⚠️"), ("UL1569", "maker table 1.60/1.80 mm +/-0.1 (search 2026-12-03) ⚠️"), ("UL1015", "Prysmian, IEWC, Alpha, Helukabel sheets 2.64-2.9 mm (search 2026-12-03)"),
           ("TE 2-520184-2", "DigiKey A27817-ND (main-battery lid-parts.md, API 2026-12-03)"), ("TE 2-520194-2", "DigiKey A27806-ND (main-battery lid-parts.md, API 2026-12-03)"), ("Molex 19164-0043", "Molex part page 191640043 (2026-12-03): 600 V, 105 C, ins. dia <= 4.95; DigiKey WM2964-ND $2.09 (1) / $1.773 (10), API 2026-12-03; sales drawing not read ⚠️"),
           ("Schurter 3-144-633", "Schurter typ_6100-3.pdf (01.10.2025) p.1/p.3/p.4 (solder 3.5 x 0.8, rear-side cut-out 28.5 x 21); DigiKey 486-3-144-633-ND $2.73 (1) (main-battery API 2026-12-03); VENDOR buys and solders (Chris MB-23 A)"),
           ("Schurter 6162.0005", "Schurter typ 1061 datasheet 21.09.2026 p.2/p.4; PCN 21996 (2012) lug 0701.0112; DigiKey 486-4413-ND $3.07 (1), API 2026-12-03"),
           ("Qualtek Q5-3X", "Qualtek Q5-3X datasheet (rev 2017-02-02); DigiKey API 2026-12-04 Q5-3X-3/8-01-QB48IN-25 Active, 8.99 / 3.00 mm, $4.19 per 4 ft; 1/4 size: 6.0 / 2.0 mm, wall 1.00, -55..125 C, UL E236137 125 C VW-1 600 V; DigiKey Q5-3X-1/4-01-QB48IN-25 $3.81 per 4 ft, API 2026-12-03"),
           ("E-Switch", "PV1 datasheet 8.27.2025; PV1F240SS silver, final (main-battery 2026-12-03)")]
    rows = []
    for (k, i), (q, cs_) in sorted(B.items()):
        op = "OPEN" in i or "unselected" in i
        own = next((t["src"] for t in TERMS.values() if t["d"] == i), None) or next((b["src"] for b in BOOTS.values() if b["d"] == i), None) \
              or next((wd["src"] for wd in WIRES.values() if wd.get("src") and i.startswith(wd["txt"])), None)
        src = own or next((s for p, s in SRC if p in i), "class spec; vendor proposes MPN" if op else "harnesses.md s3")
        rel = all(STATUS_OF.get(x) == "RELEASED" for x in cs_) and (not k.startswith("wire") or any(wd.get("mpn") and i.startswith(wd["txt"]) for wd in WIRES.values()))
        st = "OPEN" if op else "not supplied" if "Chris buys" in k else (("selected" if rel else "PROVISIONAL length") if k.startswith("wire") else "selected")
        if k.startswith("wire") and any(x in VOID for x in cs_): st = "VOID length: " + " ".join(x for x in cs_ if x in VOID)
        rows.append([k, i, q, " ".join(cs_), st, src])
    return rows

# ---------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--budget", action="store_true", help="write a quote-only bundle even with PROV/OPEN/BLOCKED cables (NOT ORDERED never goes in)")
    ap.add_argument("--quote", action="store_true", help="also write quote/harness-quote-<REV>.zip: the RELEASED cables' sheets, their BOM and quote/README-quote.md")
    a = ap.parse_args()
    for line in selftest(): print("selftest:", line)
    for line in flag_report(CABLES): print("flag clearance:", line)
    for cid, net, rt, need, mn, ok in min_len_rows(CABLES):
        print(f"min-length: {cid} {net:16s} " + (f"route {rt:g} -> need {need:g} vs ordered min {mn:g}: {'ok' if ok else 'FAIL'} (margin {mn - need:+g})"
              if ok is not None else f"not checked (route {rt}, ordered min {mn})"))
    errs = [f"[{name}] {x}" for name, fn in CHECKS for x in fn(CABLES)]
    if errs: print("CHECKS FAILED:\n  " + "\n  ".join(errs)); sys.exit(1)
    print(f"checks: {len(CHECKS)} passed on {len(CABLES)} cables")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    gref = git_ref()
    for c in CABLES:
        f = sheet(c, None, gref); f.savefig(f"sheets/{c['id']}.pdf"); plt.close(f)
    bundle = [c for c in CABLES if c["status"] != "NOT ORDERED"]
    gerr = chk_gate(bundle, a.budget)
    if gerr: print("UPLOAD BUNDLE REFUSED (sheets/ written, all_cables.pdf + bom.csv not):\n  " + "\n  ".join(gerr)); sys.exit(2)
    stamp = "BUDGET QUOTE ONLY - NOT FOR BUILD (provisional lengths, open parts)" if a.budget and any(unready(c) for c in bundle) else None
    with PdfPages("all_cables.pdf") as pp:
        for c in bundle:
            f = sheet(c, stamp, gref); pp.savefig(f); plt.close(f)
    with open("bom.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["type", "item", "quantity", "cables", "status", "source"]); w.writerows(bom(bundle))
    print(f"wrote all_cables.pdf ({len(bundle)} sheets{', BUDGET stamp' if stamp else ''}) and bom.csv; REV {REV}, git {gref}, sha {SRC_HASH}")
    if a.quote:
        import zipfile, shutil
        rel = [c for c in CABLES if c["status"] == "RELEASED"]
        qe = chk_gate(rel, budget=False) + chk_release(rel)
        if not rel or qe: print("QUOTE BUNDLE REFUSED:\n  " + "\n  ".join(qe or ["no RELEASED cable"])); sys.exit(2)
        qd = f"quote/harness-quote-{REV}"; shutil.rmtree(qd, ignore_errors=True); os.makedirs(qd)
        with PdfPages(f"{qd}/harness-sheets-{REV}.pdf") as pp:
            for c in rel:
                f = sheet(c, None, gref); pp.savefig(f); f.savefig(f"{qd}/{c['id']}.pdf"); plt.close(f)
        with open(f"{qd}/bom.csv", "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["type", "item", "quantity per set (wire: finished length, no cutting allowance)", "cables"]); w.writerows([r[:4] for r in bom(rel)])   # the vendor copy carries no status, source or price
        ext = [c for c in CABLES if c["id"] in EXTRAS]
        xe = chk_gate(ext, budget=True)
        if xe: print("QUOTE EXTRAS REFUSED:\n  " + "\n  ".join(xe)); sys.exit(2)
        if ext:
            os.makedirs(f"{qd}/extras"); xs = "OPTION B - FOR A PRICE ONLY, DO NOT BUILD"
            with PdfPages(f"{qd}/extras/harness-option-B-{REV}.pdf") as pp:
                for c in ext:
                    f = sheet(c, xs, gref); pp.savefig(f); f.savefig(f"{qd}/extras/{c['id']}.pdf"); plt.close(f)
            with open(f"{qd}/extras/bom-extras.csv", "w", newline="") as fh:
                w = csv.writer(fh); w.writerow(["type", "item", "quantity per set (wire: finished length, no cutting allowance)", "cables"]); w.writerows([r[:4] for r in bom(ext)])
        shutil.copy("quote/README-quote.md", f"{qd}/README.md")
        zp = f"quote/harness-quote-{REV}.zip"
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for root, _, fns in sorted(os.walk(qd)):
                for fn in sorted(fns): z.write(f"{root}/{fn}", f"harness-quote-{REV}/{os.path.relpath(f'{root}/{fn}', qd)}")
        shutil.rmtree(qd)
        print(f"wrote {zp}: {', '.join(c['id'] for c in rel)}" + (f"; option B {', '.join(c['id'] for c in ext)}" if ext else ""))
