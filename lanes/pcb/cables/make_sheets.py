"""Cable sheets + BOM for NextPCB. This file is the single source: edit CABLES, then run
     TMPDIR=... ~/.venvs/cad/bin/python make_sheets.py --budget   (budget-quote bundle, pages stamped)
     TMPDIR=... ~/.venvs/cad/bin/python make_sheets.py            (release bundle: refused while anything is PROV/OPEN)
Every run first proves each check fires on a planted fault (selftest), then runs the checks on CABLES; any failure
stops the run before a file is written. sheets/Cxx.pdf are always written; all_cables.pdf + bom.csv only pass the gate."""
import csv, textwrap, os, collections, re, sys, copy, math, itertools, datetime, subprocess, hashlib, argparse
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REV = "R"   # R = lengths confirmed from main-battery post-merge tag v17-lid5 (986fb83, clean): A1 117.8 unchanged (L/N 320); C17 inlet PE now ends at the 6100-3 PE lug behind the body, route 47.9 -> 100 + 150 loop = 250 (was 270 with the 11.3 gap ⚠️, now gone). Q = Chris MB-23 "Decision: A. The part is 3 dollars? Yea option a" (main-battery 93d893c, tag v17-rear-inlet, merged): inlet Schurter 6100-3 = 3-144-633, mounted from INSIDE the lid (screw flange), solder terminals 3.5 x 0.8 (Schurter typ_6100-3.pdf (01.10.2025) p.4). C15 + C17 (+ C16 at the outlet G splice) ship as ONE vendor-built lid harness: vendor buys the inlet, hooks + solders + boots L/N/PE (Qualtek Q5-3X-1/4), fits the C13, HIPOT 1500 V AC + 20 N pull on the inlet joints + continuity. TIN1061 customer-solder ends and the loose inlet/boot lines dropped (TIN1061 kept as the chk_custsolder selftest fixture). New TERMS SLD6100 (lug 3.5 x 0.8 p.4; hole not dimensioned: drawn hole on p.3 is the generic tab drawing, scaled 1.8 line-centre ⚠️; wire range not stated, blocks release). Lengths unchanged from P (A1 117.8 -> L/N 320; harness17_paths.json at 30a6031 identical) pending main-battery post-merge confirmation; ⚠️ 6100-3 is ~2.3 deeper (E 20.5 behind the flange + 2.5) and its PE lug sits ~4 off the L/N row (1061: 10.8) while main-battery reused the 1061 joint envelope: within the 150 loop, not re-cut. P = C15 L/N re-cut from main-battery tag v17-lid4 (3f69143, 2026-12-03, clean run): A1 now ends in the L/N joints, route 117.8 -> 170 + 150 loop = 320 each (were 340/350 with straight-line gaps); the last few mm to each eyelet sit inside the joint block (covered by the 6 mm strip); other lid routes unchanged (w_a1_pe 42.4, A2 47.7, A3 outlet 84.1, lid bond 27.7; inlet PE 48.9 per main-battery, sheet keeps 48.8 + 11.3 gap ⚠️). O = lid review 4 blocker B1 (main-battery docs/lid-parts.md B1, README "Lid mains wiring order", 987e8e8): the snap-in 6162.0005 installs from the front and A1's molded C13 (36 x 26 x 22) cannot pass the 19.7 x 29.9 cut-out, so the vendor cannot ship the inlet soldered on. C15 L/N and C17 inlet PE now end stripped 6 and tinned (TERMS TIN1061, customer solder); Qualtek Q5-3X-1/4 boots 3 + 2 spare loose in C15's bag; inlet 6162.0005 a loose part Chris buys; vendor HIPOT kept on the cable before shipping, pull test dropped; new check chk_custsolder (assembly note + loose-parts line + no vendor pull/solder claim on a customer-solder end) with 3 planted faults. Lengths unchanged from N. N = lid leads re-cut from main-battery tag v17-lid3 (90a8502, 2026-12-03, full run CLEAN, lid closed) cad/harness17_paths.json, rule unchanged (route + 50 up to 10, + 150 lid loop): C15 all three leads into the A1 bundle (no L breakout, no flags): N 340 (route 131.8 = A1 120.6 to the inlet +y face + 11.2 under the body to the N eyelet ⚠️ straight line), L 350 (145.8 = 120.6 + 25.2 ⚠️), PE 180 in-pack (125.9 = A1 bundle 76.7 to the breakout + 6.8 jump ⚠️ + w_a1_pe 42.4, now modelled); C16 leads 270 (69.9 = A2 47.7 to the outlet underside + 22.2 to the splices on the outlet -y face ⚠️), solid tails 60 on the -y face (route 30 ⚠️); C17 inlet PE 270 (60.1 = 48.8 + 11.3 to the PE eyelet ⚠️), outlet PE 310 (109.6 = 84.1 + 25.5 to the G splice ⚠️), lid bond 230 (27.7), lid stud (167.5, 60); C07 300 (93.8); C04 cites v17-lid3, unchanged. M = C04 no longer consigned (main-battery 2026-12-03, Chris MB-18 "Just choose! Contactor coil, you own that"): J4 plug + 2 x 22 AWG adapter, 130 +10/-0, ends stripped 9.5 and tinned; at pack assembly Chris cuts the GV14 leads to 175 and joins them with TE CWT-9002 SolderSleeves (heat gun); new check chk_sleeve (total CMA in the sleeve range, insulation into the sleeve, wire temp, stranded); C07 button final PV1F240SS silver. L = inlet Schurter 6162.0005 (1061 short solder eyelets, main-battery 2026-12-03 evening): C15 ships as an inlet assembly (vendor hooks, solders and boots L/N, and C17's inlet PE), Qualtek Q5-3X-1/4 boots, eyelet from Schurter PCN 21996 (lug 0701.0112, 3.6 x 5.5, slot 2.0 x 2.7 scaled), pull + hipot test; new check chk_eyelet (conductor vs eyelet, boot over joint and onto insulation, boot V/C); flag fixtures kept for the selftest only. Lengths unchanged (v17-lid2). K = lid review 3 (2026-12-03): summary-text check (lengths, flag directions, ring counts, superseded phrases, README rev/status vs wire data); flag-clearance check from TE C-520128 rev Y body geometry and the 1061 tab positions measured from the p.2 vectors (L -7 / PE 0 / N +7 along the row, PE row 10.8 off L/N); C17 inlet PE flag exits -y (main-battery 1a1f4d4), 5.4 clear of L. Lengths unchanged (v17-lid2). J = lid leads re-cut from main-battery tag v17-lid2 (835412b, 2026-12-03, full run CLEAN, lid closed) cad/harness17_paths.json: A1 bundle 128.2 (C13 -> N flag, +y), L breaks out at bundle s 102.5 then w_a1_ac_L 76.7 (-y); A2 49.0; A3 59.8 / 87.1 / 26.9; H4 93.7; inlet tab row along y, faces normal to x, flags N +y, L -y, PE +y (A3 flag conflict closed by the data, check kept); PE jumper ring TE 165297 rejected (1.5-2.5 mm2, CD 165297 rev D2) -> TE 2-34108-2 (22-16 AWG, M4); lid stud (166, 60). I = lid leads re-cut in one pass from main-battery tag v17-lid-reviewed (b1139c6, 2026-12-03, lid closed) cad/harness17_paths.json: A1 128.6 (+10 flag tails), A2 48.9, A3 63.8 / 87.4 / 28.7, H4 93.8; PE splice moved to the chassis PE lug (5 x 18 AWG) with a 60 mm jumper to the M4 ring; lid stud (160.5, 60); A1 flag leads now leave along -x / +x (C15 conflict closed); C15 PE 170 in-pack from the A1 route (113.1 ⚠️ est., 2026-12-03). H = C16 outlet Qualtek 739W-X2/45 (IDC, 14 AWG solid only; main-battery pick): 14 AWG solid tails <= 60 from the IDC slots, Molex 19164-0043 Perma-Seal step-down splices on L/N, ground tail + C16 FG + C17 outlet PE in one closed-end splice; fit check knows solid/stranded and mixed splices (2026-12-03). G = C16 outlet search (no 0.8 mm-tab snap-in 5-15R found): 739W-X2/04 kept with a BENCH pull-test + panel-range note (2026-12-03). F = inlet Schurter 6162.0010 (1061), outlet tab 4.8 x 0.4 (Qualtek rev C detail) -> TE .187 x .020 receptacles 2-520182-2 / 3-520151-2, tab thickness check, flag-lead-vs-tab-plane check (2026-12-03). E = C15/C17 inlet ends on TE 2-520128-2 90 deg flag receptacles (route A1/A3 v17-lid-clean), receptacle-orientation check, A1/A3 lengths from harness17_paths.json (2026-12-03). D = lid parts (Schurter 6162.0025 inlet, Qualtek 739W-X2/04 outlet, E-Switch PV1F240SS button soldered), lid PE bond, FASTON tab-size check (2026-12-03). C = C = W3 on conductor length, min-length check, B+ 150 (2026-12-03). B = bump on every change to CABLES or the sheet text. A = sheets of 2026-12-01..03 (before the DFM review)
DATE = datetime.date.today().isoformat()

# ---------------------------------------------------------------- wire classes (one UL style per class)
# od = (min, max) mm of the wire as bought; amp = chassis-wiring ampacity, single wire in air (estimate, PowerStream/
# NASA chassis table) -- the check uses it as the wire limit.
WIRES = {
 "S22": dict(awg=22, ul="UL1569", v=300, t=105, od=(1.50, 1.70), amp=7, txt="UL1569 22 AWG, 300 V 105 C PVC, OD 1.6 +/-0.1"),
 "S20": dict(awg=20, ul="UL1569", v=300, t=105, od=(1.70, 1.90), amp=11, txt="UL1569 20 AWG, 300 V 105 C PVC, OD 1.8 +/-0.1"),
 "P18": dict(awg=18, ul="UL1015", v=600, t=105, od=(2.60, 2.95), cond=(1.02, 1.30), amp=16, txt="UL1015 18 AWG, 600 V 105 C PVC, OD 2.6-2.95"),
 "S14": dict(awg=14, ul="UL1015", v=600, t=105, od=(3.10, 3.45), amp=32, solid=True, txt="UL1015 14 AWG SOLID, 600 V 105 C, OD 3.1-3.45 ⚠️"),
 "P10": dict(awg=10, ul="UL3321", v=600, t=150, od=(4.20, 4.45), amp=55, txt="UL3321 10 AWG fine-strand, 600 V 150 C XLPE, OD <= 4.45 (UL1015 10 AWG too fat for PP45)"),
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
 "VH":   dict(d="JST SVH-21T-P1.1", awg=(18, 22), od=(1.7, 3.0), a=None, datum="housing", src="Buerklin, JLCPCB, Farnell (OD); current not read", off=(13.0, 19.0), off_src="⚠️ estimate (SVH-21T-P1.1 / VHR drawings not read)"),
 "PP45": dict(d="Anderson 261G2-LPBK", awg=(10, 14), od=(0, 4.45), a=45, datum="housing", src="Anderson PP15-45 data via search", off=(22.0, 33.0), off_src="⚠️ estimate: 1327 housing 24.6 long (model), 261G2 contact position not read"),
 "R8_18": dict(d="ring: insulated nylon, tinned Cu, closed barrel, 5/16 in (M8) hole, 22-18 AWG, MPN OPEN", awg=(18, 22), od=(0, 3.4), a=None, datum="ring", hole="M8", src="class spec, vendor proposes MPN", off=(13.0, 17.0), off_src="⚠️ estimate: hole centre to rear of the conductor barrel; DFM review 13-16, CAD ring L = 17 (harness17.py); MPN open"),
 "R8_10": dict(d="ring: insulated nylon, tinned Cu, closed barrel, 5/16 in (M8) hole, 12-10 AWG, MPN OPEN", awg=(10, 12), od=(0, 6.4), a=None, datum="ring", hole="M8", src="class spec, vendor proposes MPN", off=(16.0, 22.0), off_src="⚠️ estimate: 12-10 AWG M8 ring, MPN open"),
 "F8_10": dict(d="FLAG ring (tongue at 90 deg to barrel, wire leaves upward): insulated nylon, tinned Cu, closed barrel, 5/16 in (M8) hole, 12-10 AWG, MPN OPEN", awg=(10, 12), od=(0, 6.4), a=None, datum="ring", hole="M8", src="class spec, vendor proposes MPN", off=(10.0, 22.0), off_src="⚠️ estimate: flag ring, hole centre to barrel end along the wire, MPN open"),
 "R3_22": dict(d="ring: insulated nylon, tinned Cu, closed barrel, M3 hole, 22-18 AWG, MPN OPEN", awg=(18, 22), od=(0, 3.4), a=None, datum="ring", hole="M3", src="class spec", off=(8.0, 14.0), off_src="⚠️ estimate: M3 ring 22-18 AWG, MPN open"),
 "R4_22": dict(d="ring: insulated nylon, tinned Cu, closed barrel, M4 hole, 22-18 AWG, MPN OPEN", awg=(18, 22), od=(0, 3.4), a=None, datum="ring", hole="M4", src="class spec", off=(9.0, 15.0), off_src="⚠️ estimate: M4 ring 22-18 AWG, MPN open"),
 "R4_34108": dict(d="ring: TE 2-34108-2 SOLISTRAND, non-insulated, tinned Cu, brazed closed barrel, #8 / M4 stud, 22-16 AWG", awg=(16, 22), od=(0, 4.0), a=None, datum="ring", hole="M4", src="DigiKey API ProductInformation V4 2026-12-03: 2-34108-2 'SOLIS R 22-16 COMM 22-18 MIL 8', 16-22 AWG, M4 stud, non-insulated, $0.19, 5,000 in stock ⚠️ TE drawing not read; od = no insulation grip, heat shrink over the barrel", off=(9.0, 15.0), off_src="⚠️ estimate: #8 ring 22-16 AWG, TE drawing not read"),
 "R4_165297": dict(d="ring: TE 165297 SOLISTRAND DIN 46234, non-insulated, M4, 1.5-2.5 mm2 (16-14 AWG) - REJECTED for 18 AWG", awg=(14, 16), od=(0, 4.0), a=None, datum="ring", hole="M4", src="TE customer drawing CD 165297 rev D2 (te.com, read 2026-12-03): wire size 1.5-2.5 mm2, hole 4.30 +0.18/-0 for M4 stud, width 8.00, length 12.0, barrel 5.0, t 0.80, Cu ASTM B152 tin plated; TE page: 16-14 AWG", off=(8.0, 12.0), off_src="CD 165297 rev D2: 12.0 overall - 8.00/2"),
 "R4_14": dict(d="ring: insulated nylon, tinned Cu, closed barrel, M4 hole, 16-14 AWG (2 x 18 AWG in one barrel), MPN OPEN", awg=(14, 16), od=(0, 4.4), a=None, datum="ring", hole="M4", src="class spec", nwire=2, off=(10.0, 17.0), off_src="⚠️ estimate: M4 ring 16-14 AWG, MPN open"),
 "FER10": dict(d="insulated bootlace ferrule, 6 mm2 (10 AWG), MPN OPEN", awg=(10, 10), od=(0, 5.0), a=None, datum="ferrule", src="class spec; charger terminal range unread (M7)", off=(18.0, 22.0), off_src="⚠️ estimate: 6 mm2 insulated ferrule, 12 mm pin + collar, MPN open"),
 "QC18": dict(d="FASTON 0.250 (6.3 x 0.8 mm) receptacle, fully insulated, 22-18 AWG, MPN OPEN", awg=(18, 22), od=(0, 3.4), a=None, datum="faston", tab="6.3x0.8", src="class spec", off=(18.0, 26.0), off_src="⚠️ estimate: insulated 0.250 receptacle 22-18 AWG, tip to barrel end, MPN open"),
 "PB10": dict(d="TE 62253-2 FASTON 250 PIGGYBACK receptacle, 14-10 AWG, uninsulated (fit insulating boot)", awg=(10, 14), od=None, a=None, datum="faston", tab="6.3x0.8", src="TE product page 62253-2 (search 2026-12-03); insulation range and A not read", off=(20.0, 28.0), off_src="⚠️ estimate: TE 62253-2 drawing not read"),
 "QC10": dict(d="FASTON 0.250 (6.3 x 0.8 mm) receptacle, 14-10 AWG, insulated or booted, MPN OPEN", awg=(10, 14), od=None, a=None, datum="faston", tab="6.3x0.8", src="class spec", off=(20.0, 30.0), off_src="⚠️ estimate: 0.250 receptacle 14-10 AWG, MPN open"),
 "QC63_18": dict(d="TE 2-520184-2 FASTON .250 x .032 (6.3 x 0.8 mm) receptacle, fully insulated nylon, 22-18 AWG", awg=(18, 22), od=(0, 3.4), a=None, datum="faston", tab="6.3x0.8",
               src="DigiKey A27817-ND via main-battery docs/lid-parts.md (API 2026-12-03); TE drawing not read: OD grip and A unread", off=(17.0, 22.0), off_src="⚠️ estimate: DigiKey overall 21.7 mm, tip to barrel end"),
 "QF63_18": dict(d="TE 2-520128-2 90 deg FLAG .250 x .032 receptacle, fully insulated, 22-18 AWG", awg=(18, 22), od=(0, 4.19), a=None, datum="flag", tab="6.3x0.8", orient="flag", cond="stranded",
               src="TE customer drawing C-520128 rev Y (ECR-13-004343, 30 Jul 2013) notes 1-3: fits 0.81 x 6.35 tab, 0.3-0.9 mm2 (22-18 AWG) stranded only, strip 7.94, insulation OD <= 4.19; TE 108-2043 Rev F3 (12 Jun 2024) 3.3: 600 V AC, 105 C; current rating not read",
               off=(9.0, 11.0), off_src="TE C-520128 rev Y: 14.73 overall along the wire axis (funnel mouth to the far edge of the body); tab centreline (tab dimple) 4.9 from the far edge ⚠️ scaled -> 9.8 to the funnel mouth; range 9-11",
               body=dict(fwd=4.9, back=9.8, t=(1.2, 3.6), funnel=(3.9, 5.97, 1.2),
                         src="TE C-520128 rev Y (read 2026-12-03 from the TE PDF, 1:1 vector drawing): main view = tab face-on, wire axis in the tab plane at 90 deg to insertion; along the wire 14.73 (dim) with the tab dimple 4.9 from the far edge (scaled ⚠️); across the tab plane housing 4.75 (dim), tab 1.2 from one face / 3.6 from the other (end view, scaled ⚠️); insulation-guide funnel 5.97 (dim) over the last 5.9 to the mouth (scaled ⚠️), wire axis 1.2 to the 3.6 side (scaled ⚠️); along insertion 16.14 (dim)")),
 "QC48_20_18": dict(d="TE 2-520182-2 FASTON .187 x .020 (4.8 x 0.5) receptacle, insulated, 22-18 AWG", awg=(18, 22), od=(0, 3.43), a=None, datum="faston", tab="4.8x0.5",
               src="TE customer drawing C-520182 rev P (ECR-13-004343, 30 Jul 2013) notes 1-3: mates .020 +/-.001 x .187 tab, strip 7.14 (.281), insulation <= 3.43 (.135) dia; TE 108-2043; DigiKey A27804-ND $0.35 (1), 118,971 in stock (API 2026-12-03); current rating not read",
               off=(17.0, 22.0), off_src="TE C-520182 rev P: .855 (21.7) overall; tip to barrel end est. 17-22"),
 "QC48_20_14x2": dict(d="TE 3-520151-2 FASTON .187 x .020 (4.8 x 0.5) receptacle, insulated, 16-14 AWG, 2 x 18 AWG in it", awg=(14, 16), od=(0, 6.6), a=None, datum="faston", tab="4.8x0.5",
               nwire=2, src="TE customer drawing C-520151 rev N (ECR-13-004343, 30 Jul 2013) notes 1-3: mates .020 +/-.001 x .187 tab, strip 7.14 (.281), insulation <= 6.6 (.260) dia; TE 108-2043; DigiKey A27815-ND $0.41 (1), 7,176 in stock (API 2026-12-03); 2 x 18 AWG = 3,250 CM inside 16-14 range (16 AWG 2,580 - 14 AWG 4,110) ⚠️ two-wire crimp per TE 114-2123 not read",
               off=(18.0, 23.5), off_src="TE C-520151 rev N: .935 (23.7) overall; tip to barrel end est. 18-23.5"),
 "QC48_18": dict(d="TE 2-520194-2 FASTON .187 x .032 (4.8 x 0.8 mm) receptacle, fully insulated, 22-18 AWG", awg=(18, 22), od=(0, 3.4), a=None, datum="faston", tab="4.8x0.8",
               src="DigiKey A27806-ND via main-battery docs/lid-parts.md (API 2026-12-03); TE drawing not read", off=(15.0, 21.0), off_src="⚠️ estimate: .187 insulated receptacle, TE drawing not read"),
 "IDC739": dict(d="Qualtek 739W-X2/45 IDC slot (14 AWG SOLID only; Chris presses in)", awg=(14, 14), od=None, a=15, datum="idc", cond="solid",
               src="Qualtek drawing 739W-X2/45 (sheet '739wx245', drawn R. Nuti 01-06-15, revision block empty, 1 page): 'USE 14AWG SOLID COPPER WIRE ONLY', 'PRODUCT SHIPPED UNASSEMBLED', 15 A 125 VAC, UL/cUL, panel 0.8-2.0, terminals brass t = 0.4; rear view: WHT (N) | GN (G) | BK (L, '125V AC') left to right. Insulation OD range, strip/no-strip and insertion tool NOT stated ⚠️",
               off=(0.0, 0.0), off_src="datum is the IDC slot itself (wire passes through; stub past the slot trimmed flush ⚠️)"),
 "BSD_14": dict(d="Molex 19164-0043 step-down splice, 14-16 side", awg=(14, 16), od=(0, 4.95), a=None, datum="bsplice", cond="any",
               src="Molex part page 191640043 (SBA-631, read 2026-12-03): step down 14/16 to 18/22 AWG, 600 V max, -10 to +105 C, wire insulation dia 4.95 max, closed barrel, Cu tin; Perma-Seal heat-shrink insulation. ⚠️ sales drawing / PS-19902-011-001 not read: solid-wire acceptance and adhesive lining unconfirmed. DigiKey WM2964-ND $2.09 (1), 9,594 stock (API 2026-12-03)",
               off=(8.0, 14.0), off_src="⚠️ estimate: splice centre (wire stop) to the shrink end, Molex drawing not read"),
 "BSD_18": dict(d="Molex 19164-0043 step-down splice, 18-22 side", awg=(18, 22), od=(0, 4.95), a=None, datum="bsplice", cond="any",
               src="as BSD_14 (Molex 191640043 part page 2026-12-03)", off=(8.0, 14.0), off_src="⚠️ estimate, as BSD_14"),
 "SPL_G": dict(d="outlet-ground closed-end splice, 14-10 AWG class (14 solid + 2 x 18), adhesive-lined shrink, MPN OPEN", awg=(10, 14), od=(0, 4.0), a=None, datum="splice",
               mix=(14, 18, 18), cond="any", src="class spec, vendor proposes MPN; 1 x 14 + 2 x 18 = 7,360 CM inside 14-10 (4,110-10,380)", off=(10.0, 16.0), off_src="⚠️ estimate, as SPL_PE"),
 "SPL_PE": dict(d="PE splice: insulated closed-end splice, 5 x 18 AWG (14-10 AWG class), MPN OPEN", awg=(10, 14), od=(0, 4.0),
               a=None, datum="splice", nwire=5, src="class spec, vendor proposes MPN; 5 x 18 AWG = 8,120 CM inside 14-10 (4,110-10,380)", off=(10.0, 16.0), off_src="⚠️ estimate: closed-end splice, closed tip to barrel mouth, MPN open"),
 "SLD6100": dict(d="6100-3 solder lug: VENDOR hooks, solders, boots (Qualtek Q5-3X-1/4)", awg=None, od=None, a=10, datum="eyelet",
               eyelet=dict(w=(1.6, 2.0), h=None, lug_w=3.5, lug_t=0.8, boot="Q53X_14", ok=False,
                           hole_src="⚠️ hole NOT dimensioned for the 3.5 x 0.8 solder lug. p.3 side view draws one generic tab (6.0 wide at 25.25 px/mm from the 48 flange, i.e. the 6.3 QC tab) with a round hole 1.82 line-centre (46 px at 800 dpi, both axes), read +/-0.2 -> (1.6, 2.0). Measure on the first article; if < 1.5 clear, the vendor wraps the lead round the lug (IPC/WHMA-A-620 pierced terminal) instead of through it"),
               src="Schurter typ_6100-3.pdf (01.10.2025): p.4 order table 3-144-633 = screw flange, 'Solder terminals 3.5 x 0.8 mm', IP40, class I; p.3 E = 20.5 (solder) behind the flange, flange 48 x 23 x 2.5, holes 3.5 / M3 at 40, rear-side cut-out 28.5 x 21 +0.2; p.1 IEC 10 A / UL-CSA 15 A 250 VAC. "
                   "Pitch (p.3 front view, scaled): L-N 14.0, PE lug about 4 off the L/N row ⚠️ (IEC 60320 C14 pin layout; terminals drawn generic). Wire range and strip length not stated ⚠️ (blocks release). DigiKey 486-3-144-633-ND $2.73 (1), 70 stock (main-battery API 2026-12-03)",
               off=(1.0, 4.0), off_src="⚠️ estimate: lug hole to the insulation end (hook + 1-2 mm gap); vendor strips about 6"),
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
 "SS9002": dict(d="TE Raychem SolderSleeve CWT-9002 wire-to-wire splice (red rings), to the GV14 coil lead; Chris installs it at pack assembly", awg=None, od=None, a=None, datum="sleeve", cond="stranded",
               sleeve=dict(cma=(1250, 3500), ida=2.7, wire_t=85, mate="GV", mate_awg=(16, 22),
                           mate_src="⚠️ GV14 lead gauge not stated by Sensata (GV14 rev 28-Apr-2022); assumed 22-16 AWG (signal-wiring.md: 20 AWG silicone, from the GX14/MX14 sisters, unconfirmed). Chris reads the print on the lead before cutting: 24 AWG or finer -> CWT-9001 (450-1500 CMA)",
                           src="TE customer drawing CWT-900X rev 11 (ECO-20-009993, July 2020), table + notes: CWT-9002 red, L 42.0 max, bore 2.7 min (0.105), total conductor 0.8-2.0 mm2 / 1250-3500 CMA, Sn/Pb-free solder type CD18 with ROM1 flux, low-temperature version, for tin-plated or bare stranded Cu wire rated >= +85 C, -55..+125 C. "
                               "TE RPIP-824-00 rev G (26-Jun-18) p.1: Steinel HL1802E + PR-25 reflector, 650 +-50 F (343 C); 4.2: strip 9.5, overlap >= 6.0, solder ring gone and fillet >= 4.5 visible. DigiKey CWT-9002-ND $0.81 (1) / $0.687 (10), 136,535 in stock (API 2026-12-03)"),
               src="TE CWT-900X rev 11", off=(9.0, 10.0), off_src="TE RPIP-824-00 rev G 4.2.1: wire-splice strip 9.5 (+-0.5 per the strip table)"),
 "PART": dict(d="part (own lead, as supplied)", awg=None, od=None, a=None, datum="part", src="-", off=(0.0, 0.0), off_src="part lead as supplied: datum is the lead itself"),
 "PARTT": dict(d="part (own lead, vendor trims to length)", awg=(26, 26), od=(1.2, 1.4), a=None, datum="parttrim", src="SameSky CFM-80CF p.5", off=(0.0, 0.0), off_src="datum is where the lead leaves the part body"),
 "STRIP": dict(d="strip + tin", awg=None, od=None, a=None, datum="strip", src="-", off=(3.0, 5.0), off_src="strip length 4 mm PROPOSED"),
 "SCREW": dict(d="C13 screw terminal (L-com ACPWRC-C13LR)", awg=None, od=None, a=None, datum="strip", src="L-com part not read", off=(6.0, 10.0), off_src="⚠️ estimate: strip length for the C13 screw terminal (L-com not read)"),
 "OPEN": dict(d="OPEN", awg=None, od=None, a=None, datum="open", src="-", off=None, off_src="terminal not chosen"),
 "NONE": dict(d="none", awg=None, od=None, a=None, datum="none", src="-", off=None, off_src="-"),
}
# off = (lo, hi) mm from the length datum to the end of the conductor (where free wire leaves the terminal).
# W3 uses lo (longest possible wire); the min-length check uses hi (most length eaten by the terminal). None = unknown.
DATUM = {"housing": "housing mating face", "ring": "ring hole centre", "ferrule": "ferrule tip", "faston": "receptacle tip (front end)",
         "flag": "flag receptacle: tab centreline (wire-axis distance)",
         "part": "as supplied (part's own lead, not cut)", "parttrim": "where the lead leaves the part body", "strip": "stripped conductor tip",
         "open": "TBD with the part", "none": "-",
         "splice": "closed-end splice tip", "sleeve": "stripped conductor tip (strip 9.5 for the solder sleeve)", "bsplice": "butt-splice centre (wire stop)", "idc": "outlet IDC slot", "lug": "switch solder-lug hole", "eyelet": "inlet solder-lug hole centre", "tinned": "stripped + tinned conductor tip (Chris solders it to the inlet eyelet)"}
# Stud / screw sizes come from this source table, not from the cable rows: each entry carries its citation.
# pack_pos = pack-positive copper: every wire landing there must declare unfused=True/False (W3 cannot be skipped by omission).
STUD_SRC = {
 "5191 strap-top stud": dict(size="M8", pack_pos=True, src="Blue Sea 5191 product page bluesea.com/products/5191: studs 5/16 in (M8) (DFM review 2026-12-03); docs/bom.md l.90"),
 "2151 stud":           dict(size="M8", pack_pos=True, src="Blue Sea 2151 / Philippi 5194-96 sheet: output studs 5/16 in (M8) (DFM review 2026-12-03); docs/bom.md l.90"),
 "node A nut":          dict(size="M8", pack_pos=False, src="docs/bom.md l.117: node A DIN 6921 M8 x 20 + DIN 934 nut"),
 "node B nut":          dict(size="M8", pack_pos=False, src="docs/bom.md l.118: node B ISO 4017 M8 x 25; shunt bolts M8 (owner 2026-11-28, v16-decisions D14)"),
 "BMS H201":            dict(size="M3", pack_pos=False, src="lanes/pcb/bms/hw/bms.kicad_pcb H201: MountingHole 3.2 mm M3, drill 3.2"),
 "rear-plate -y top screw":  dict(size="M4", pack_pos=False, src="spec/interface.md IMD chassis reference row (D44); ⚠️ docs/bom.md l.106 lists nylon M4 top screws for bays: an earth bond needs a metal screw"),
 "front-plate +y top screw": dict(size="M4", pack_pos=False, src="docs/harnesses.md A3 (D44); ⚠️ same nylon-screw question as above"),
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
 "TE 62253-2 piggyback male tab": dict(tab="6.3x0.8", ok=False, src="TE 62253-2 is a FASTON 250 piggyback (product page, search 2026-12-03); .032 thickness of its male tab not read"),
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
def C(id, name, status, a, b, wires, notes, label, sleeve, mains=False, loose=()):
    """loose = [(item, qty, how)]: parts that travel with the cable but are not fitted by the vendor (qty 0 = counted on another cable)."""
    return dict(id=id, name=name, status=status, a=a, b=b, wires=wires, notes=notes, label=label, sleeve=sleeve, mains=mains, loose=list(loose))
TIE = "no sleeve; bundle tied, first tie <= 25 mm from each connector, then every 50 mm (harnesses.md 3b)"
HIPOT = ("MAINS TEST (PROPOSED): HIPOT 1500 V AC 1 s, L and N joined to PE, trip <= 5 mA; earth continuity <= 0.1 ohm end to end; "
         "100 % of assemblies. Route and tie separate from all low-voltage wiring (W5).")
EARTH = ("Earth ring lands on the powder-coated shell: mask the powder coat to bare metal under the ring (>= ring OD), or fit a "
         "serrated external-tooth washer under the ring; check continuity to the shell <= 0.1 ohm after assembly.")
CHG_TB = ("NPB-360-12TB terminal wire range is not stated in NPB-360-SPEC 2026-07-06 text: the 6 mm2 ferrule fit is unconfirmed "
          "(blocks build, not a budget quote).")
CABLES = [
C("C01", "Shunt, J2 (H1) - Chris already has this harness (3 Dec)", "NOT ORDERED", H(8, "J2"), "Stripped and tinned ends (strip 4 mm PROPOSED)",
  [W(str(i), n, n, "S22", c, 170, "MFJ", "STRIP", 0.1) for i, n, c in [(1,"VDD (+5V)","red"),(2,"PIN8 (BMS open)","violet"),(3,"MISO","blue"),(4,"SCK","yellow"),(5,"VSS (GND)","black"),(6,"NSS","white"),(7,"MOSI","green"),(8,"OC / PIN7","grey")]],
  ["NOT ORDERED: kept as a record only, left out of all_cables.pdf and bom.csv. Pin map: Chris 2026-11-30; BMS pads checked 2026-12-01."], "SHUNT J2", TIE),
C("C02", "Power taps, J3 (H2)", "PROVISIONAL", H(6, "J3"), "Three separate ring tails",
  [W("2","B+","5191 strap-top stud","P18","red",162,"MFJ","R8_18",5,tol="-0/+5",stud=(None,"5191 strap-top stud"),unfused=True,board_cu=35.0,route=116),
   W("4","LOAD+","2151 inverter stud","P18","red / white stripe",120,"MFJ","R8_18",2,tol="-0/+5",stud=(None,"2151 stud"),unfused=True,board_cu=31.0,route=71),
   W("6","GND (node A)","node-A nut","P18","black",340,"MFJ","R8_18",5,stud=(None,"node A nut"),route=284), E("1, 3, 5")],
  ["B+ and LOAD+ are UNFUSED pack taps up to the BMS board: B+ 162 -0/+5, LOAD+ 120 -0/+5, both measured from the J3 housing mating face to the ring HOLE CENTRE. "
   "W3 (interface.md, 2026-12-03): unfused conductor = wire crimp to crimp + board copper <= 178: B+ wire <= 139.7 + 35 = 174.7; LOAD+ wire <= 97.7 + 31 = 128.7 "
   "(wire = ordered max - housing face to crimp end 14.3 - ring hole to barrel end 13.0; LOAD+ board copper 31 to re-measure for layout A). "
   "Check the real M8 ring and 5557 housing before cutting.",
   "No inline fuse or holder on any wire (Chris 2026-12-01); fuses F201 5 A / F202 2 A are on the BMS board."], "POWER J3  -  red; each tail: B+ / LOAD+ / GND", TIE+"; adhesive-lined heat shrink over each ring barrel"),
C("C03", "IMD chassis reference (H2b)", "PROVISIONAL", "M3 ring (to BMS plated hole H201)", "M4 ring (rear-plate -y top screw)",
  [W("ring","CHASSIS","ring","S22","green/yellow",150,"R3_22","R4_22",0.1,stud=("BMS H201","rear-plate -y top screw"),route=93)],
  ["One end is at H201, NOT at any J3 pin. J3-4 is LOAD+: building it there would put LOAD+ on the shell.", EARTH], "CHASSIS H201", "adhesive-lined heat shrink over both barrels"),
C("C04", "GV14 coil adapter, J4 (H3)", "PROVISIONAL", H(2, "J4"), "Two free ends, stripped 9.5 and tinned; Chris joins them to the GV14's cut coil leads with TE CWT-9002 solder sleeves at pack assembly",
  [W("1","X1 (+)","GV14 red lead (sleeve)","S22","red",130,"MFJ","SS9002",0.23,route=80,bom_skip=(False,True)),
   W("2","X2 (-)","GV14 black lead (sleeve)","S22","black",130,"MFJ","SS9002",0.23,route=80,bom_skip=(False,True))],
  ["No GV14 consigned (main-battery 2026-12-03; Chris on MB-18: 'Just choose! Contactor coil, you own that'). The vendor builds only this adapter: J4 plug + two 22 AWG leads, free ends stripped 9.5 and tinned. Hold 0.23 A, pick-up 3.9 A for 75 ms (Sensata GV14 coil B). Not pack copper (W3 does not apply).",
   "Length: H3 coil route w_h3_coil 221 (main-battery cad/harness17_paths.json, tag v17-lid3 90a8502); splice centre at 80 from J4 along it, about 141 from the GV14 cap (main-battery docs/harnesses.md 297deea). Adapter = route 80 + Mini-Fit 17.6 + strip 10 + slack, rounded up to 130 (min-length margin +12.4).",
   "CHRIS AT PACK ASSEMBLY: cut each GV14 coil lead to 175 mm from where it leaves the contactor cap to the stripped tip (route 141 from the cap to the splice centre (v17-lid3) + 25 slack + strip 9.5; 34 over the route); cut long rather than short (0 to +5 mm). Read the print on the lead first: 24 AWG or finer -> use CWT-9001 instead.",
   "Splice per TE RPIP-824-00 rev G: strip 9.5, twist red-to-red / black-to-black with overlap >= 6, centre the CWT-9002 solder ring on the overlap, heat gun about 650 F (343 C; TE window 600-700 F, Steinel HL1802E + PR-25 reflector) until the ring has flowed and a fillet >= 4.5 shows through the clear sleeve and the end rings have sealed. Stagger the two splices >= 20 mm. No soldering iron.",
   "Sleeve: TE CWT-9002 (CWT-900X rev 11: 1250-3500 CMA; 22 + 20 AWG = 1,665). DigiKey CWT-9002-ND $0.81 (1), 136,535 in stock, 2026-12-03; buy 4 (2 + 2 spare): https://www.digikey.com/en/products/result?keywords=CWT-9002. No external diode on the coil: Sensata forbids one."], "GV14 COIL J4 (distinct colour)", TIE + "; free ends bare (Chris sleeves them)"),
C("C05", "Charger relay coil + AC sense, J6 (H3, H5)", "PROVISIONAL", H(6, "J6"), "TE V23134-B1052-C642 tabs, 6.3 x 0.8 mm (TE Rev 0217 p.3)",
  [W("1","COIL + (B+)","86","S20","yellow",160,"MFJ","QC18",0.2,route=104,tab=(None,"TE V23134 relay 85/86/87/30")),
   W("3","COIL - (drive)","85","S20","yellow / black stripe",160,"MFJ","QC18",0.2,route=100,tab=(None,"TE V23134 relay 85/86/87/30")),
   W("5","AC_SENSE","30 (on C10's piggyback tab)","P18","yellow / red stripe",175,"MFJ","QC18",0.01,tol="-0/+5",unfused=True,board_cu=5.2,route=119,tab=(None,"TE 62253-2 piggyback male tab")),
   E("2, 4, 6")],
  ["Pin 30: C10 (P1a, 20 A) carries the TE 62253-2 PIGGYBACK receptacle on the relay tab; AC_SENSE's plain 22-18 AWG receptacle goes on the piggyback's own male tab, so no charger current passes through this cable. Fit beside 85/86 is NOT measured.",
   "AC_SENSE is unfused (main-battery 2026-12-03: the 30 A MRBF upstream does not protect a thin sense lead). W3 (wire crimp to crimp + board copper <= 178): AC_SENSE wire <= 147.7 + 5.2 = 152.9 (board copper J206.5 to R1006 measured 5.2 mm).",
   "Mark each tail 86 / 85 / 30. No fuse on the wire; 100 k is on the board."], "RELAY J6 (yellow); tails 86 / 85 / 30", TIE+"; insulating boots on all receptacles"),
C("C06", "Inverter remote, J7 (H3)", "PROVISIONAL", H(2, "J7"), "JST XHP-2 (to NTS-400P CN301)",
  [W("1","INV_CN301_A","1","S22","white",170,"MFJ","XH",0.01,route=111), W("2","INV_CN301_B","2","S22","brown",170,"MFJ","XH",0.01,route=111)],
  ["Dry contact: polarity does not matter. Mates: NTS-400P-SPEC 2026-03-26.", "22 AWG, not the 20 AWG in harnesses.md H3: SXH-001T-P0.6 takes 22-28 AWG."], "INV REMOTE J7", TIE),
C("C07", "Lid button, J8 (H4)", "PROVISIONAL", H(2, "J8"), "Switch: E-Switch PV1F240SS (silver, final), Ø19, solder lugs; leads soldered + heat shrink",
  [W("1","BTN","lug 1","S22","blue",300,"MFJ","SOLDER",0.01,extra="incl. 150 loop",route=93.8), W("2","GND","lug 2","S22","black",300,"MFJ","SOLDER",0.01,extra="incl. 150 loop",route=93.8)],
  ["Length (rev N): H4 button route 93.8 (harness17_paths.json w_h4_btn, v17-lid3 90a8502, lid closed) + 50 = 143.8 -> 150 + 150 lid loop = 300.",
   "Leads soldered to the switch's two solder lugs (main-battery docs/lid-parts.md 2026-12-03: no receptacles, keeps the button 30 mm deep under the lid). Polarity does not matter (dry contact).",
   "The vendor needs the switch (bought by the vendor or consigned): the cable and the switch are one assembly, fitted into the lid through its Ø19 hole before the M19 nut.",
   "Switch FINAL: E-Switch PV1F240SS, Ø19 anti-vandal, SPST Off-(On), silver contacts, solder lugs (PV1 datasheet 8.27.2025; main-battery 2026-12-03). J208 passes only ≈ 0.15 mA when pressed (R419 100 k + BQ TS2 bias), a dry circuit: silver may tarnish over months; the fix if it shows is the rev D wetting capacitor (rev-d-backlog.md D8), not a switch change. Lug hole size / wire range not on the maker sheet (22 AWG assumed to fit) ⚠️."], "BUTTON J8", TIE+"; 150 mm service loop at the lid end; adhesive-lined heat shrink over each soldered lug"),
C("C08", "LED board, J5 (H4)", "PROVISIONAL", H(4, "BMS J5"), H(4, "LED board J1"),
  [W("1","5V switched","1","S22","red (orange tag)",150,"MFJ","MFJ",2.8,route=103),W("2","DATA","2","S22","orange",150,"MFJ","MFJ",0.01,route=103),
   W("3","GND","3","S22","black (orange tag)",150,"MFJ","MFJ",1.4,route=103),W("4","GND","4","S22","black (orange tag)",150,"MFJ","MFJ",1.4,route=103)],
  ["1:1, same circuit number at both ends (pads read from bms.kicad_pcb and led.kicad_pcb, 2026-12-01). 5 V limit 2.78 A (BMS eFuse), GND split over pins 3 and 4.",
   "150 ordered (main-battery 2026-12-03, re-cut for the min-length check: route 103 + terminals + 10 mm slack); colour and label carry the mis-mate risk with J3."], "LED ONLY, 2 x 2, J5 (orange)", TIE),
C("C09", "Inverter fan (H6)", "PROVISIONAL", "Fan: SameSky CFM-8015CF-130-301, 80 x 80 x 15, 12 V 0.26 A, 2-wire; own leads UL1007 26 AWG, 300 mm, maker tolerance 10 mm (CFM-80CF datasheet 09/12/2024 p.5). Vendor buys or Chris consigns.", "JST XHP-3 (to NTS-400P CN100)",
  [W("red","+12V","1","F26","red",110,"PARTT","XH",0.26,route=59), W("black","-V","2","F26","black",110,"PARTT","XH",0.26,route=59), E("-  (pin 3)")],
  ["Fan D54 (main-battery 2026-12-03): 80 mm fan centred on the rear plate; modelled lead 59 mm to CN100, so 110 ordered (model + 50).",
   "The vendor trims the fan's leads to 110 and crimps SXH-001T-P0.6 (28-22 AWG takes 26 AWG). W1 only bars Chris from cutting.",
   "CN100-3 is the inverter's PWM OUTPUT; this fan has no PWM input: cavity 3 stays EMPTY. CN100 is 12 V / 0.4 A max (NTS-400P-SPEC)."], "FAN CN100", "none"),
C("C10", "P1a charger + to relay", "BLOCKED", "Ferrule (NPB-360-12TB V+ screw terminal)", "Relay pin 30, 6.3 x 0.8 mm",
  [W("V+","CHG +","30","P10","red",210,"FER10","PB10",20,route=149,tab=(None,"TE V23134 relay 85/86/87/30"))],
  [CHG_TB, "Relay end: TE 62253-2 PIGGYBACK receptacle on pin 30; C05's AC_SENSE receptacle goes on its male tab. FASTON 0.250 rating at 20 A with 10 AWG not read.",
   "Review pass 10: the P1a/P1b FASTON pull is refused as drawn; main-battery may move the relay."], "P1a CHG+ RELAY 30", "insulating boot; heat shrink"),
C("C11", "P1b relay to 2151 charger stud", "BLOCKED", "Relay pin 87, 6.3 x 0.8 mm", "Flag ring (2151 charger stud)",
  [W("87","CHG + fused","stud","P10","red",335,"QC10","F8_10",20,stud=(None,"2151 stud"),unfused=False,route=269,tab=("TE V23134 relay 85/86/87/30",None))],
  ["2151 output studs M8 (5/16 in) per bluesea.com/products/5191 and the Philippi 5194-96 sheet (DFM review 2026-12-03).",
   "Same review pass 10 hold as C10 (bend 1.9 x OD at the FASTON)."], "P1b RELAY 87", "insulating boot; adhesive-lined heat shrink"),
C("C12", "P2 charger -", "PROVISIONAL", "Ferrule (NPB-360-12TB V- screw terminal)", "Flag ring (shunt node B, M8)",
  [W("V-","CHG -","node B","P10","black",225,"FER10","F8_10",20,stud=(None,"node B nut"),route=167)],
  [CHG_TB], "P2 CHG-", "adhesive-lined heat shrink over the barrel"),
C("C13", "P3 inverter +", "PROVISIONAL", "Anderson 1327 red, PP45", "Flag ring (2151 inverter stud)",
  [W("TB1 red","INV +","stud","P10","red",335,"PP45","F8_10",41,stud=(None,"2151 stud"),unfused=False,route=268)],
  ["Mates per NTS-400P-SPEC; TB1 not checked on the unit. 41 A, 50 A MRBF. 261G2-LPBK takes 14-10 AWG with insulation OD <= 4.45 mm: hence UL3321, not UL1015.",
   "Pass 10 bend: 1.4 x OD, listed, not fixed."], "P3 INV+", "adhesive-lined heat shrink over the ring barrel"),
C("C14", "P4 inverter -", "PROVISIONAL", "Anderson 1327G6 black, PP45", "Ring (shunt node B, M8)",
  [W("TB1 black","INV -","node B","P10","black",230,"PP45","R8_10",41,stud=(None,"node B nut"),route=160)],
  ["TB1 not checked on the unit. 261G2-LPBK insulation OD <= 4.45 mm: hence UL3321."], "P4 INV-", "adhesive-lined heat shrink over the ring barrel"),
C("C15", "A1 mains in, 120 V (lid harness with C17)", "PROVISIONAL", "Inlet: Schurter 3-144-633 (6100-3) IEC C14, rear-mount screw flange, solder lugs 3.5 x 0.8; VENDOR buys it, solders and boots L / N here and C17's inlet PE", "L-com ACPWRC-C13LR, right-angle C13, screw terminals",
  [W("L","LINE","L","P18","black",320,"SLD6100","SCREW",5,extra="incl. 150 loop",route=117.8),W("N","NEUTRAL","N","P18","white",320,"SLD6100","SCREW",5,extra="incl. 150 loop",route=117.8),
   W("PE","EARTH","PE","P18","green/yellow",180,"SPL_PE","SCREW",5,extra="in-pack, no loop",route=125.9,bom_skip=(True,False))],
  ["MAINS. LID HARNESS: C15 + C17 are ONE vendor-built assembly joined at the inlet (and C16 at the outlet G splice). Inlet Schurter 3-144-633 = 6100-3, solder terminals 3.5 x 0.8 mm (typ_6100-3.pdf 01.10.2025 p.4), mounted from INSIDE the lid (Chris MB-23 option A, main-battery 93d893c), so the vendor fits it before shipping. Lug hole not dimensioned ⚠️ (drawn 1.8, generic); 18 AWG passes (chk_eyelet).",
   "VENDOR (inlet joints): buy the inlet (DigiKey 486-3-144-633-ND); strip about 6 ⚠️ (Schurter gives no strip length), slide a 12 mm Qualtek Q5-3X-1/4 boot on, hook the stranded conductor (1.3 max) through the lug hole (or wrap round the lug if the hole is under 1.5), solder per IPC/WHMA-A-620, insulation gap to the lug <= 2, shrink the boot over lug + joint + >= 5 of insulation. L, N here; C17's inlet PE on the PE lug the same way. Tie the leads <= 30 from the inlet. Fit the C13 at the other end.",
   "TEST (PROPOSED), vendor, every assembly: HIPOT per the mains rule below on the whole lid harness (L+N joined, to PE; Schurter rates the 6100-3 > 2 kVAC L/N-PE, p.1); pull 20 N for 10 s on each inlet lead, joint must not move ⚠️ PROPOSED (no terminal pull rating from Schurter); continuity end to end; visual: wetted joints, no strands outside the boots.",
   "CHRIS AT LID ASSEMBLY (main-battery versions/v17-option-d/README.md 'Lid mains wiring order, superseded (Chris, MB-23)', 93d893c): (1) offer the inlet up from inside into the 28.5 x 21 cut-out; (2) 2 x ISO 7380 M3 x 10 button screws from outside, spring washer + nut inside, 0.4 N m; (3) press the C16 outlet's 14 AWG solid tails into its IDC slots; (4) bench check PE continuity, lid stud to PE lug < 0.1 ohm. No mains soldering by Chris.",
   "Lengths (rev Q = rev P, v17-lid4 3f69143; harness17_paths.json at 30a6031 unchanged; pending main-battery post-merge confirmation; route + 50 up to 10, + 150 lid loop on L/N): all three in the A1 bundle. A1 117.8 into the L/N joints: L 320, N 320 (route 117.8). ⚠️ 6100-3 lugs about 2.3 deeper than the 1061 the joint model was built on: inside the loop. PE: bundle 76.7 + jump 6.8 ⚠️ + w_a1_pe 42.4 to the PE splice: PE 180 in-pack, no loop (route 125.9).",
   "C13 part number is from harnesses.md, its 18 AWG fit not checked. 5 A = NPB-360 input at 100 V (est).", HIPOT], "A1 AC IN 120V", "jacket or sleeve OPEN; separate from low-voltage wiring", mains=True),
C("C16", "A2 mains out, 120 V", "PROVISIONAL", "JST VHR-6N (to NTS-400P CN500)", "Lid outlet Qualtek 739W-X2/45 (NEMA 5-15R, snap-in, IDC): 14 AWG SOLID tails, spliced to 18 AWG stranded",
  [W("6","AC/L","L splice","P18","black",270,"VH","BSD_18",4,extra="incl. 150 loop",route=69.9),W("4","AC/N","N splice","P18","white",270,"VH","BSD_18",4,extra="incl. 150 loop",route=69.9),
   W("1","FG","G splice","P18","green/yellow",270,"VH","SPL_G",4,extra="incl. 150 loop",route=69.9),E("2, 3, 5"),
   W("L splice","AC/L tail","BK slot","S14","black",60,"BSD_14","IDC739",4,tol="+0/-3",extra="solid tail",route=30,bom_skip=(True,False)),
   W("N splice","AC/N tail","WHT slot","S14","white",60,"BSD_14","IDC739",4,tol="+0/-3",extra="solid tail",route=30,bom_skip=(True,False)),
   W("G splice","G tail","GN slot","S14","green",60,"SPL_G","IDC739",4,tol="+0/-3",extra="solid tail",route=30,bom_skip=(True,False))],
  ["MAINS. Pinout NTS-400P p.6. Outlet Qualtek 739W-X2/45 (drawing 739wx245, 01-06-15): IDC, 14 AWG SOLID only, 15 A, shipped unassembled; rear view WHT = N, GN = G, BK = L.",
   "VENDOR cuts the solid tails, insulation left on at the slot end ⚠️, and does not fit the outlet. CHRIS at lid assembly: tails into slots, press the back cover home, snap in, check L/N/G.",
   "L, N: Molex 19164-0043 Perma-Seal step-down (600 V 105 C; ⚠️ solid wire, adhesive unconfirmed). G: one closed-end splice = G tail + FG + C17 outlet PE. Splices staggered >= 15 mm, tied to the lid-lead bundle each side.",
   "Lengths (rev N, v17-lid3 90a8502): A2 47.7 to the outlet underside + 22.2 ⚠️ to the splices on its -y face = route 69.9 -> 120 + 150 loop = 270. Tails: route 30 ⚠️. 4 A = 400 W / 110 V.", HIPOT], "A2 AC OUT 120V", "jacket or sleeve OPEN; separate from low-voltage wiring", mains=True),
C("C17", "A3 earth bonds + lid PE bond (lid harness with C15)", "PROVISIONAL", "PE splice at the chassis PE lug (front +y top screw), 5 x 18 AWG; M4 ring on that screw", "M4 ring; inlet PE soldered + booted on the 6100-3 PE lug by the VENDOR (C15 lid harness); C16 outlet-G splice; M3 ring on the lid PE stud",
  [W("splice","PE chassis","ring","P18","green/yellow",60,"SPL_PE","R4_34108",5,stud=(None,"front-plate +y top screw"),extra="in-pack, no loop",route=10,alias=("jumper","chassis wire")),
   W("splice","PE outlet","outlet G splice","P18","green/yellow",310,"SPL_PE","SPL_G",4,extra="incl. 150 loop",route=109.6,bom_skip=(True,True),alias=("outlet PE",)),
   W("splice","PE inlet","inlet PE lug","P18","green/yellow",250,"SPL_PE","SLD6100",5,extra="incl. 150 loop",route=47.9,bom_skip=(True,False),alias=("inlet PE","pigtail")),
   W("splice","PE lid bond","lid stud","P18","green/yellow",230,"SPL_PE","R3_22",5,stud=(None,"lid PE flush stud"),extra="incl. 150 loop",route=27.7,bom_skip=(True,False),alias=("lid bond",))],
  ["PE splice at the chassis PE lug: 5 x 18 AWG = 8,120 CM (C15 PE, jumper, inlet PE, outlet PE, lid bond). Lid bond: M3 ring on the FH-M3-10 stud (167.5, 60), tooth washer, nyloc. Chassis ring TE 2-34108-2 (bare: shrink the barrel).",
   "Lengths (rev R, confirmed from v17-lid5 986fb83; route + 50 up to 10, + 150 lid loop): jumper ~10 ⚠️ -> 60; inlet PE: route 47.9 (to the 6100-3 PE lug) -> 250; outlet PE: route 109.6 -> 310; lid bond 27.7 -> 230. ⚠️ 6100-3 PE lug about 4 off the L/N row (1061: 10.8) and about 2.3 deeper: inside the loop.",
   "Ships as ONE lid harness with C15 (rev Q, Chris MB-23 A): the VENDOR solders and boots the inlet PE on the 6100-3 PE lug (C15 note 2), HIPOT, 20 N pull and continuity on the assembly (C15 note 3). Chris fits the inlet with 2 x M3 and checks PE continuity lid stud to PE lug < 0.1 ohm (C15 note 4).",
   EARTH, HIPOT], "PE", "adhesive-lined heat shrink over the barrels; separate from low-voltage wiring", mains=True),
]

# ---------------------------------------------------------------- checks (each returns a list of error strings)
cm = lambda awg: (5 * 92 ** ((36 - awg) / 39)) ** 2   # circular mils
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
def chk_w3(cs):
    """W3 (interface.md 2026-12-03): unfused conductor = wire crimp to crimp + board copper <= W3_LIMIT. Keyed on the wire's
    own unfused flag; a wire on a pack-positive stud must declare the flag."""
    e = []
    for c in cs:
        notes = " ".join(c["notes"])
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
        if not any("HIPOT" in n for n in c["notes"]): e.append(f"{c['id']}: mains cable without HIPOT note")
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
BOOTS = {"Q53X_14": dict(d="Qualtek Q5-3X-1/4-01-QB48IN-25 boot, 3:1 adhesive-lined polyolefin, black, 12 mm cut per joint", sid=6.0, rid=2.0, wall=1.00, v=600, t=125, cut=12,
                         src="Qualtek Q5-3X datasheet (PDF dated 2017-02-02): 1/4 size 6.0 supplied min / 2.0 recovered max, total wall 1.00 min, -55..+125 C, UL E236137 / CSA 242540 125 C VW-1 600 V, 2500 V AC 1 min; DigiKey $3.81 per 4 ft, 3,219 stock (API 2026-12-03)")}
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
                if wd["cond"][1] + EYE_GAP > ey["w"][0]: e.append(f"{tag}: conductor {wd['cond'][1]} + {EYE_GAP} > eyelet clear {ey['w'][0]} ({tk})")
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
    m = re.search(r"Status: (\d+) ready, (\d+) provisional, (\d+) blocked", txt); meta["status"] = tuple(int(x) for x in m.groups()) if m else None
    sec = txt.split("## Decision per cable", 1)[-1].split("\n## ", 1)[0]
    for line in sec.splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        for cid in re.findall(r"C\d\d", cells[0]) if cells and re.match(r"C\d\d", cells[0]) else []: rows[cid].append(" | ".join(cells[1:]))
    return dict(rows=rows, **meta)
README = readme_rows()
SUPERSEDED = [("splice by the inlet", "the PE splice moved to the chassis PE lug in rev I"),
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
        st = collections.Counter("BLOCKED" if c["status"] == "BLOCKED" else ("ready" if not unready(c) else "PROVISIONAL") for c in cs if c["status"] != "NOT ORDERED")
        if README["status"] != (st["ready"], st["PROVISIONAL"], st["BLOCKED"]): e.append(f"README status line {README['status']} != data {(st['ready'], st['PROVISIONAL'], st['BLOCKED'])}")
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
def chk_gate(cs, budget):
    e = []
    for c in cs:
        if c["status"] == "NOT ORDERED": e.append(f"{c['id']}: NOT ORDERED cable in the upload bundle"); continue
        if not budget and unready(c): e.append(f"{c['id']}: not release-ready ({'; '.join(unready(c))}); use --budget for a quote-only bundle")
    return e
CHECKS = [("terminal fit (AWG, OD)", chk_fit), ("current vs wire and terminal", chk_current), ("one tolerance per wire", chk_tol),
          ("W3 unfused conductor", chk_w3), ("minimum length vs route", chk_minlen), ("ring hole vs stud", chk_ring), ("FASTON size vs part tab", chk_tab), ("receptacle orientation vs route", chk_orient), ("flag receptacles clear each other", chk_flag), ("wire vs solder eyelet and boot", chk_eyelet), ("solder sleeve vs wire pair", chk_sleeve), ("customer-solder ends: note, loose parts, no vendor joint", chk_custsolder), ("summary text vs wire data", chk_text), ("mains: >= 300 V wire, HIPOT note, separation", chk_mains)]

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
    def p_w3_note(cs): g(cs, "C02")["notes"][0] = g(cs, "C02")["notes"][0].replace("B+ wire <=", "B+ wire about")
    def p_min(cs): g(cs, "C08")["wires"][1]["L"] = 120                                                       # 103 + 35.2 + 10 > 120
    def p_min_tol(cs): g(cs, "C02")["wires"][2]["tol"] = "+0/-30"                                            # GND min 310 < 284 + 34.6 + 10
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
    def p_mains(cs): g(cs, "C16")["notes"] = [n for n in g(cs, "C16")["notes"] if "HIPOT" not in n]
    def p_mains2(cs): g(cs, "C15")["wires"][0]["wire"] = "LV"; WIRES["LV"] = dict(WIRES["P18"], v=60)
    def p_fl_pe(cs): TAB_SRC["Schurter 6162.0010 L/N/PE"]["pins"]["PE"] = (4.5, 0.0)                 # main-battery's mid-row reading: PE flag hits L's
    def p_fl_dir(cs): g(cs, "C17")["wires"][2]["flag"] = ("PE", "+y"); TAB_SRC["Schurter 6162.0010 L/N/PE"]["pins"]["PE"] = (5.0, 0.0)   # PE +y into N's body
    def p_fl_same(cs): g(cs, "C15")["wires"][1]["flag"] = ("L", "-y")                                    # two flags on one tab
    def p_fl_ax(cs): g(cs, "C15")["wires"][0]["flag"] = ("L", "+x")                                      # exit off the row axis
    def p_fl_none(cs): g(cs, "C15")["wires"][0]["flag"] = None                                           # flag with no declared exit
    def p_tx_len(cs): README["rows"]["C15"] = [README["rows"]["C15"][0] + " L/N 340"]                    # stale length in the README row
    def p_tx_len2(cs): g(cs, "C17")["notes"].append("lid bond 70 estimated")                               # stale length in a note
    def p_tx_dir(cs): README["rows"]["C15"] = [README["rows"]["C15"][0] + " L flag exits +y"]            # stale direction
    def p_tx_dir2(cs): g(cs, "C17")["notes"].append("Inlet PE flag exits +y.")
    def p_tx_ring(cs): README["rows"]["C17"] = [README["rows"]["C17"][0] + " M4 chassis ring (2 wires)"]  # stale ring count
    def p_tx_old(cs): g(cs, "C17")["notes"].append("closed-end PE splice by the inlet")                   # superseded position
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
    def p_tx_rev(cs): README["rev"] = "H"                                                                  # README not bumped with REV
    for f in (p_cs_note, p_cs_loose, p_cs_pull, p_cs_strip): f.pre = custify
    for f in (p_flagsol, p_tab_t2, p_flag, p_tab2, p_or, p_or2, p_or3, p_or4, p_or_src, p_fl_pe, p_fl_dir, p_fl_same, p_fl_ax, p_fl_none): f.pre = flagify
    plants = [(chk_custsolder, p_cs_note), (chk_custsolder, p_cs_loose), (chk_custsolder, p_cs_pull), (chk_custsolder, p_cs_strip), (chk_sleeve, p_ss_big), (chk_sleeve, p_ss_mate), (chk_sleeve, p_ss_src), (chk_sleeve, p_ss_t), (chk_eyelet, p_eye), (chk_eyelet, p_eye_c), (chk_eyelet, p_eye_s), (chk_eyelet, p_boot), (chk_eyelet, p_boot2), (chk_eyelet, p_boot3), (chk_eyelet, p_boot4), (chk_flag, p_fl_pe), (chk_flag, p_fl_dir), (chk_flag, p_fl_same), (chk_flag, p_fl_ax), (chk_flag, p_fl_none),
              (chk_text, p_tx_len), (chk_text, p_tx_len2), (chk_text, p_tx_dir), (chk_text, p_tx_dir2), (chk_text, p_tx_ring), (chk_text, p_tx_old), (chk_text, p_tx_rev),
              (chk_fit, p_fit), (chk_fit, p_fit_unk), (chk_fit, p_fit_unkod), (chk_current, p_cur), (chk_tol, p_tol), (chk_tol, p_tol_pm),
              (chk_tol, p_tol_pm2), (chk_tol, p_tol_pm3), (chk_tol, p_tol_col), (chk_w3, p_w3), (chk_w3, p_w3_cu), (chk_w3, p_w3_ren),
              (chk_w3, p_w3_off), (chk_w3, p_w3_note), (chk_minlen, p_min), (chk_minlen, p_min_tol), (chk_ring, p_ring), (chk_ring, p_ring_src),
              (chk_tab, p_tab), (chk_tab, p_tab_t), (chk_tab, p_tab_t2), (chk_orient, p_flag), (chk_tab, p_tab2), (chk_tab, p_tab_none), (chk_tab, p_tab_src), (chk_orient, p_or), (chk_orient, p_or2), (chk_orient, p_or3), (chk_orient, p_or4),
              (chk_orient, p_or_src), (chk_fit, p_spl), (chk_fit, p_ring165),
              (chk_fit, p_idc), (chk_fit, p_idc2), (chk_fit, p_bsd), (chk_fit, p_bsd2), (chk_fit, p_mix), (chk_fit, p_flagsol),
              (chk_mains, p_mains), (chk_mains, p_mains2)]
    cs = copy.deepcopy(CABLES); custify(cs); assert not chk_custsolder(cs), f"SELFTEST: customer-solder fixture not clean: {chk_custsolder(cs)[:2]}"
    assert not any(TERMS[tk].get('customer') for c in CABLES for w in c['wires'] if w['net'] != 'EMPTY' for _, tk, _ in ends(w)), 'rev Q: a live cable still has a customer-solder end'
    cs = copy.deepcopy(CABLES); base = {fn: set(fn(cs)) for fn in (chk_fit, chk_tab, chk_orient, chk_flag, chk_text)}; flagify(cs)   # the fixture itself must be clean
    for fn, b0 in base.items():
        extra = [x for x in fn(cs) if x not in b0 and not (fn is chk_text and "has no flag" in x)]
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
    assert chk_gate([g(cs, "C02")], budget=False), "SELFTEST: gate let a PROV cable into a release bundle"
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
COL = {"PROVISIONAL": "#b36b00", "BLOCKED": "#b00020", "NOT ORDERED": "#555555", "RELEASED": "#1a7f37"}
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
    tx(284, 13, c["status"], fontsize=13, weight="bold", color=COL[c["status"]], ha="right")
    if stamp: tx(148, 4, stamp, fontsize=10, weight="bold", color="#b00020", ha="center")
    tx(13, 21, f"Battery pack, 12.8 V, qty 1. REV {REV}, {DATE}, src git {gref} / sha {SRC_HASH}. Not to scale. Lengths in mm between the datums below. PROV = provisional, not released for build.", fontsize=8)
    ws = [w for w in c["wires"]]; n = len(ws); step = 8 if n < 6 else 5.2; y0 = 44
    for x, k, t in ((13, "a", "END A"), (214, "b", "END B")):
        ax.add_patch(Rectangle((x, 28), 70, 14 + step * n, fc="#f3f3f3", ec="k"))
        tx(x + 2, 29.5, wrap(t + ": " + c[k], 42), fontsize=6.5, weight="bold")
    for i, w in enumerate(ws):
        y = y0 + step * i
        tx(81, y, w["ap"], ha="right", va="center"); tx(216, y, w["bp"], va="center")
        if w["net"] == "EMPTY": tx(148, y, "no wire (cavities empty)", ha="center", va="center", fontsize=8); continue
        ax.plot([83, 214], [y, y], color=WC.get(w["col"].split()[0].split("/")[0], "k"), lw=2.2)
        tx(148, y - .6, f"{w['net']}   {length_txt(w)}", ha="center", va="bottom", fontsize=8)
    y = 48 + step * n + 2
    hdr = ["A pin", "Net", "B pin", "Wire (UL style)", "Colour", "Length", "A", "Terminal A", "Terminal B"]
    wd = [.05, .11, .10, .17, .09, .10, .04, .17, .17]; wc = [8, 19, 17, 30, 15, 17, 5, 30, 30]
    rows = []
    for w in ws:
        if w["net"] == "EMPTY": rows.append([w["ap"], "EMPTY", "-", "-", "-", "-", "-", "none", "none"]); continue
        rows.append([w["ap"], w["net"], w["bp"], WIRES[w["wire"]]["txt"], w["col"], length_txt(w), f"{w['amps']:g}", TERMS[w["ta"]]["d"], TERMS[w["tb"]]["d"]])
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
    fs, lh, ww = (7.4, 3.6, 190) if n < 7 else (6.4, 3.1, 220)   # dense sheets (7+ rows) get a smaller note font
    for head, body in [("Length datum", datum), ("Length tolerance", "The Length column governs: each wire's tolerance is stated there and no other tolerance applies."),
                       ("Label (heat-shrink, both ends)", c["label"]), ("Sleeve / strain relief (PROPOSED)", c["sleeve"]),
                       ("Test", "100 % continuity and pin-to-pin; IPC/WHMA-A-620 class 2 (PROPOSED)")]:
        s = wrap(body, ww * 140 // 190); tx(13, y, head + ":", fontsize=fs, weight="bold"); tx(72, y, s, fontsize=fs); y += lh * (1 + s.count("\n"))
    y += 1
    for k in c["notes"]:
        s = wrap("- " + k, ww); tx(13, y, s, fontsize=fs); y += lh * (1 + s.count("\n"))
    assert y < 201, (c["id"], y)
    return f

# ---------------------------------------------------------------- BOM
def bom(cs):
    B = collections.defaultdict(lambda: [0, []])
    def add(kind, item, q, cid):
        e = B[(kind, item)]; e[0] += q
        if cid not in e[1]: e[1].append(cid)
    for c in cs:
        for k in "ab":
            if c[k].startswith(("Molex", "JST", "Anderson", "L-com")): add("housing", c[k].split(" (to")[0], 1, c["id"])
            if c[k].startswith(("Fan:", "Consigned", "Switch:", "Inlet:")): add("consigned or vendor-bought part", c[k].split(";")[0].split(", Ø19")[0].replace("Consigned part: ", "").replace("Fan: ", "").replace("Switch: ", "").replace("Inlet: ", ""), 1, c["id"])
        for w in c["wires"]:
            if w["net"] == "EMPTY": continue
            for _, tk, i in ends(w):
                if TERMS[tk].get("customer"): continue                                   # stripped + tinned: boots and the part are loose lines
                if tk in TERMS and TERMS[tk].get("eyelet"):
                    b = BOOTS[TERMS[tk]["eyelet"]["boot"]]; add("boot (mm of tube)", b["d"], b["cut"], c["id"]); continue
                if tk in ("PART", "PARTT", "NONE", "STRIP", "SCREW", "SOLDER", "IDC739") or w["bom_skip"][i]: continue   # shared barrel: counted once
                if tk == "R4_14" and w is not c["wires"][0]: continue            # C17: one shared barrel
                item = f"unselected, lid part OPEN ({c['id']} {w['net']})" if tk == "OPEN" else TERMS[tk]["d"]
                add("terminal", item, 1, c["id"])
            if WIRES[w["wire"]]["awg"] and w["wire"] != "F26": add("wire (mm)", f"{WIRES[w['wire']]['txt']}, {w['col']}", w["L"], c["id"])
        for item, q, how in c.get("loose", []):
            if q: add("loose, " + ("Chris buys (not supplied)" if how.startswith("CHRIS") else "vendor bags with the cable"), item, q, c["id"])
    SRC = [("14 AWG SOLID", "Qualtek 739W-X2/45 drawing: 14 AWG solid only; UL1015 14 AWG solid OD calc 1.63 + 2 x 0.8 ⚠️"), ("Molex 39", "Mini-Fit Jr 5557/5556 per harnesses.md s3; Active on DigiKey 2026-12-01"), ("JST", "NTS-400P-SPEC 2026-03-26; Active on DigiKey 2026-12-01"),
           ("Anderson", "NTS-400P-SPEC 2026-03-26; PP15-45 data via search"), ("L-com", "harnesses.md A1; not checked"), ("Sensata", "GV14 datasheet; spec/interface.md"),
           ("SameSky", "CFM-80CF datasheet 09/12/2024"), ("TE 62253-2", "TE product page (search 2026-12-03); insulation range and A not read"), ("UL1569", "maker table 1.60/1.80 mm +/-0.1 (search 2026-12-03) ⚠️"), ("UL1015", "Prysmian, IEWC, Alpha, Helukabel sheets 2.64-2.9 mm (search 2026-12-03)"), ("UL3321", "Southwire spec 53005: 0.170 in OD, one source ⚠️"),
           ("TE 2-520184-2", "DigiKey A27817-ND (main-battery lid-parts.md, API 2026-12-03)"), ("TE 2-520194-2", "DigiKey A27806-ND (main-battery lid-parts.md, API 2026-12-03)"), ("Molex 19164-0043", "Molex part page 191640043 (2026-12-03): 600 V, 105 C, ins. dia <= 4.95; DigiKey WM2964-ND $2.09 (1) / $1.773 (10), 9,594 stock, API 2026-12-03; sales drawing not read ⚠️"),
           ("Schurter 3-144-633", "Schurter typ_6100-3.pdf (01.10.2025) p.1/p.3/p.4 (solder 3.5 x 0.8, rear-side cut-out 28.5 x 21); DigiKey 486-3-144-633-ND $2.73 (1), 70 stock (main-battery API 2026-12-03); VENDOR buys and solders (Chris MB-23 A)"),
           ("Schurter 6162.0005", "Schurter typ 1061 datasheet 21.09.2026 p.2/p.4; PCN 21996 (2012) lug 0701.0112; DigiKey 486-4413-ND $3.07 (1), 96 stock, API 2026-12-03"),
           ("Qualtek Q5-3X", "Qualtek Q5-3X datasheet (rev 2017-02-02): 6.0 / 2.0 mm, wall 1.00, -55..125 C, UL E236137 125 C VW-1 600 V; DigiKey Q5-3X-1/4-01-QB48IN-25 $3.81 per 4 ft, 3,219 stock, API 2026-12-03"),
           ("E-Switch", "PV1 datasheet 8.27.2025; PV1F240SS silver, final (main-battery 2026-12-03)")]
    rows = []
    for (k, i), (q, cs_) in sorted(B.items()):
        op = "OPEN" in i or "unselected" in i
        src = next((s for p, s in SRC if p in i), "class spec; vendor proposes MPN" if op else "harnesses.md s3")
        st = "OPEN" if op else "not supplied" if "Chris buys" in k else ("PROVISIONAL length" if k.startswith("wire") else ("unconfirmed" if "L-com" in i else "selected"))
        rows.append([k, i, q, " ".join(cs_), st, src])
    return rows

# ---------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--budget", action="store_true", help="write a quote-only bundle even with PROV/OPEN/BLOCKED cables (NOT ORDERED never goes in)")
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
