# Makers' installation rules: one cited row per rule, per bought part

Rule (Chris, 2026-12-06, via pcb/ops): for every bought part, each maker's installation rule (torque, bend radius, cut-out, keep-out, hole
pattern, panel thickness, screw penetration, crimp/mating) is a **cited row**: the maker's words, the document with its revision and page, our
value, and PASS / FAIL. The rows are checked at every gate, and **the release check fails if a bought part has no row.** Choosing a part from its
datasheet does not count as checking how it is installed.

Checked by `cad/makers17.py` (part of `cad/full_run.sh`):
- Every bought line (`docs/bom.md` P- and B-lines; `docs/hardware-bom.md` part lines, except lines whose name is struck out whole; the PEM hardware in the SendCutSend cart in
  `cad/bom_v17.py`) must be covered by a **Register** entry. A line covered by no entry is a **FAIL** (orphan bought part).
- An entry with status `RULES` needs at least one row in **Rules**. Each row needs the maker's words, a source, our value and a verdict. A row's `Check` names where our value is computed or compared (`file.py:TOKEN`; a geometry function counts only as "measured from"): the token
  must appear in that file, or the row FAILS (a dangling reference). A PASS row may not carry ⚠️ in its quote, source or our value. A PASS or FAIL row's source must be complete (no ⚠️
  in place of the revision or page); an OPEN row names the document it still needs.
- Verdicts: `PASS` (our value meets the maker's rule), `FAIL`, `DEVIATION` (rule not met, accepted by Chris: our value must quote his words and name the issue; makers17 rejects it otherwise), and `OPEN` (the maker's value hasn't been read or isn't published). An OPEN row is
  printed as OPEN in the normal run and **fails the run with `--release`** (before any assembly or order step). Statuses `NOT-CHOSEN`, `NO-DOC` and `DELEGATED` also fail `--release` (a delegated owner's rows are not checked here).
- Positive controls (each must be rejected, printed at the end): a planted bought line with no entry; planted BOM text the parser must still read
  (a partly struck hardware line, a suffixed P-ID, an SO- PEM number); a PASS row with no page; a PASS row with ⚠️ in our value; a dangling check token. Parser controls cover a suffixed ID, a non-P/B bom ID, a
  bold ID, a partly struck line, SO- and unified-thread (CLS-440-1) PEM numbers (review re-check n1).
- Review: docs/reviews/maker-rules-2026-12-07.md (fresh Opus, FAIL 6 MAJOR / 8 MINOR; all fixed in the table or turned into OPEN rows, 2026-12-07).

Statuses: `RULES` (rows below) · `EXEMPT` (no installed geometry or not installed; reason given) · `DELEGATED` (rules kept in another owner's
file, which must exist) · `NOT-CHOSEN` (no part picked yet, so no maker document) · `NO-DOC` (the maker publishes no installation document; what we use instead is named).

Values marked ⚠️ are unconfirmed. Started 2026-12-07 (main-battery) from the citations already in torque.md, hardware-bom.md, contactor-mounting.md,
converters.md and fasteners17.py, plus the maker PDFs on the VM (MEAN WELL NPB-360 and NTS-400P, Same Sky CFM-80CF, Schurter 6100-3, PEM S) and Anderson DS-SB175 rev C6.

## Register

| Part | Covers | Status | Note |
|---|---|---|---|
| CELL | bom:P1 | RULES | EVE LF105 with Docan's welded M6 studs |
| CHARGER | bom:P2 | RULES | MEAN WELL NPB-360-12TB |
| INVERTER | bom:P3 | RULES | MEAN WELL NTS-400P-112 |
| FAN | bom:P4, bom:P5, hw:S9 | RULES | Same Sky CFM-8015CF + its M5 thread-forming screws |
| GV14 | bom:P6, hw:J14 | RULES | Gigavac / Sensata GV141BAX + disc springs under the supplied nuts |
| MRBF-BLOCK | bom:P7, bom:P8, hw:J2, hw:J5, hw:J7, hw:J8 | RULES | Blue Sea 5191 and 2151, with their M10 mounting hardware |
| MRBF-FUSE | bom:P9, hw:F1, hw:F2, hw:F3 | RULES | MRBF 250 / 50 / 30 A + spares |
| RELAY | bom:P10 | RULES | TE V23134-B1052-C642 + 6.3 mm receptacles |
| SB175 | bom:P11, hw:J13, hw:J15, hw:J16 | RULES | Anderson 6810G1 housing + 2 × 180BBS busbar contacts, their stud hardware |
| PP45 | bom:P12 | RULES | Anderson PP45 1327 housing + contacts, inverter DC input (power path) |
| INLET | bom:P13, hw:S10, hw:S11, hw:S12 | RULES | Schurter 6100-3 C14 inlet (the lid's Qualtek outlet and button are on pcb's lid harness sheets) |
| CORDS | bom:P14, bom:P15 | EXEMPT | plug-in cords; no fixed installation. Plug clearances are swept by plugaudit17.py |
| ANTENNA | bom:P16 | RULES | Linx ANT-2.4-LCW-RPS + CSI-RGFB-300-UFFR pigtail + 2 × Keystone 7687 washers |
| NTC | bom:P17 | NOT-CHOSEN | box-air NTC lead not picked (harnesses.md) |
| SHUNT | bom:P18, hw:J1, hw:J3, hw:J6, hw:J10 | NO-DOC | Tesla 1016792-00-C is a service part with no published drawing: dims and joints come from our own measurements (docs/tesla-shunt.md, all ⚠️) |
| ROD | bom:P19, hw:M2 | RULES | M6 316 rod + DIN 985 nylocs, module tie rods |
| BUMPERS | bom:P20, bom:P21, bom:P22 | NOT-CHOSEN | stick-on bumpers and edge trim not picked |
| TAPE | bom:P23, hw:C3 | EXEMPT | tape and film: no fastening rule beyond clean surfaces (C9) |
| HARNESS-PARTS | bom:P24, bom:P25, hw:C1, hw:C5, hw:S17, hw:S18 | DELEGATED | lanes/pcb/cables/maker-rules.md (pcb, generated by lanes/pcb/cables/maker_rules.py, same columns; 7 Dec 48 rows: 13 PASS / 35 OPEN; its `--release` exits 1 while any row is OPEN) |
| BOARDS | bom:B1, bom:B2, bom:B3 | DELEGATED | lanes/pcb/bms/design/layout-guidelines.md (B1 BMS, B2 LED §1–14, enforced by pcb release_check step L; B3 flex in §15 (67761a0f): 13 rows, 7 PASS / 6 OPEN; fresh review of §15 pending before the flex is paid; flex tap = bare ISO 7380 M3 × 5 at 0.6 N·m max (torque.md [joint:flex-tap]); bench test OPEN) |
| CELL-HW | hw:M1 | RULES | split lock washers on the cell terminal nuts |
| MODULE-HW | hw:M3, hw:M4, hw:M5, hw:M6, hw:M7 | RULES | hold-down screws, captive thin nuts, Würth standoffs, shims |
| BAY-STRAP | hw:J4, hw:J9, hw:J11 | RULES | Z-strap foot M6 |
| NYLON | hw:D1, hw:D2, hw:D3, hw:D4, hw:D6, hw:D7 | RULES | nylon standoffs and screws (decks, bay, BMS posts) |
| CONVERTER-HW | hw:D5, hw:D9, hw:D10, hw:D11, hw:D12, hw:D13 | RULES | M3/M4 screws, nuts and washers at the converters, relay, flex taps, H201 |
| SHELL-HW | hw:S1, hw:S2, hw:S4, hw:S5, hw:S14, hw:S15, hw:S16, hw:S19 | RULES | plate, lid and PE bond screws, nuts, spring washers |
| LED-MOUNT | hw:S6, hw:S7, hw:S8 | RULES | LED board screws, Würth M-F standoffs, Harwin spacers |
| PEM | scs:S-M3-0, scs:FH-M4-12, scs:FH-M3-10 | RULES | PEM hardware SendCutSend installs |
| CONSUMABLES | hw:C2, hw:C7, hw:C8, hw:C9, hw:C10 | EXEMPT | no installed geometry; used per the label at assembly (where each goes: docs/torque.md) |
| TOOLS | hw:T1, hw:T2, hw:T3, hw:T5, hw:T6, hw:T7, hw:T8, hw:BS1, hw:BS2, hw:BS3, hw:BS4 | EXEMPT | tools and the build stand are not installed in the pack |

## Rules

| Part | Rule | Maker's words | Source (doc, rev, page) | Our value | Verdict | Check |
|---|---|---|---|---|---|---|
| CELL | Terminal nut torque | Docan publishes no nut torque for its welded M6 studs (test report MB-5: none). EVE: "Max Torque Force on Poles 6 N·m … Max torsion, non-loosen" (upper bound on the pole, not a tightening value) | EVE PBRI-LF105-D06-01 rev D (2022.11.08), §3.1 Table 3; rev E not re-read ⚠️ | interim 4 N·m (docs/torque.md), below EVE's 6 N·m pole limit; no Docan tightening value | OPEN | |
| CELL | EOL swelling force taken by the fixture | "Expansion Force BOL ≤ 3 kN, EOL ≤ 30 kN" | EVE PBRI-LF105-D06-01 rev D (2022.11.08), §8.3.2 Table 18, p. 32 (repo cited rev E "Table 17": table numbers differ by revision ⚠️) | 4 × M6 A4-70 rods, proof 36 kN ≥ 30 kN (D36); end plates at the nuts not modelled ⚠️ (review M1) | OPEN | |
| CELL | Fixture preload / compression | "Compression force 3 kN ~ 5 kN; Normal bearing maximum compression force 7 kN … cannot exceed 7 kN, otherwise the cell may be damaged"; Table 3 "Grouping Initial Preload 3000 N" | EVE PBRI-LF105-D06-01 rev D (2022.11.08), §8.2 Table 17, p. 30; §3.1 Table 3 (cells.md's "recommended 3–7 kN" merged range and max ⚠️) | rods set by stack length, not torque: preload not computed against 3–5 kN (max 7 kN) | OPEN | |
| CHARGER | Case side screws, M3, max depth into the case | "4*M3 L=5" is the screw length for MEAN WELL's optional bracket PGG2MHS012D, not a maximum depth (review M1); no max depth found | MEAN WELL NPB-360-SPEC 2026-07-06, p. 6 (bracket) | 3.0 mm into the case (measured from tower17.charger_screws) | OPEN | tower17.py:charger_screws |
| CHARGER | No base mounting: the only mounting shown is the side bracket | p. 5 shows top and end views only (no base view); p. 6 shows the optional side bracket PGG2MHS012D with "4*M3 L=5" | MEAN WELL NPB-360-SPEC 2026-07-06, p. 5 and p. 6 | held by our side brackets + feet, no base screws | PASS | |
| CHARGER | Output terminal block screw torque | not read | MEAN WELL NPB-360-SPEC 2026-07-06, p. ⚠️ | unknown (torque.md) | OPEN | |
| INVERTER | Base screws M3, max penetration | "φ3.5 (M3) … 2.5mm(Max.)" | MEAN WELL NTS-400P-SPEC 2026-03-26, p. 6 (mechanical) | M3 × 5 (D10) through 3.175 deck 2: 1.8 mm modelled, 1.825 by stack | PASS | tower17.py:inverter_screws |
| INVERTER | Air-flow end: "5cm" marked on the drawing | "Air flow direction … 5cm" ⚠️ meaning not stated | MEAN WELL NTS-400P-SPEC 2026-03-26, p. 6 | fan end faces the rear grid; gap per docs/cooling.md ⚠️ not compared to 5 cm | OPEN | |
| FAN | Screw type and torque | "Self-tapping Screw M5, JIS B1122 Type 2, 7.5 kgf-cm" (0.74 N·m) into Ø4.50 ± 0.3 holes | Same Sky CFM-80CF datasheet 09/12/2024 rev 1.04, p. 5 | M5 × 10 PT-type thread-former (S9), bite 0.18–0.25 mm, ≤ 0.74 N·m | PASS | fasteners17.py:BITE_BAND |
| GV14 | Stud nut torque | stainless M8 × 1.25 flanged nut supplied, 10 N·m max | Sensata GV14 drawing Rev 28-Apr-2022, p. 3 ("Upright Mount Power Connection") | 8 N·m (torque.md) | PASS | |
| GV14 | Stud thread past the nut | stud tip "72.5" (2.86 in), stud seat "55.7" (2.19 in): stud 16.8 mm, ±0.5 per dim | Sensata GV14 datasheet Rev 28-Apr-2022, p. 3 (upright view); converters.md reads the same (72.5 overall, 55.7 to stud seat) | 16.8 − (Cu 3.175 + disc 2.0 + nut 8.0) = 3.6 mm past the nut ≥ 1 pitch 1.25 even at −1 mm | PASS | |
| GV14 | Mounting position | upright / side / PCB, any position | Sensata GV14 drawing Rev 28-Apr-2022, p. 3 | upright, terminals down (contactor-mounting.md) | PASS | |
| GV14 | Support: may the body hang from its power studs? | mounting given only as "Upright Mounting / M5 or No. 10 Screws / Torque 1.7-4 Nm"; "Follow proper mounting instructions including torque values"; nothing allows the body to be carried by the M8 power studs | Sensata GV14 datasheet Rev 28-Apr-2022, p. 3 (upright view); p. 6 warnings | body carried by the studs on the bay copper; no flange screws, on Sensata's PCB-mount precedent (contactor-mounting.md; review gv14-mount conditional PASS); conditions C2–C4 in the v17 README. Accepted by Chris, MB-35 2026-12-07: "Sure go for it" | DEVIATION | |
| GV14 | Flange / mounting screws | "M5 or No. 10 Screws / Torque 1.7-4 Nm [15-35 in-lb]"; flange holes Ø5.8 at 68.3, "brass mounting inserts" | Sensata GV14 datasheet Rev 28-Apr-2022, p. 3 (upright view); p. 1 | flange not screwed (same deviation as the support row). Accepted by Chris, MB-35 2026-12-07: "Sure go for it" | DEVIATION | |
| GV14 | Coil connector mating | GV141BAX "A: Flying leads 38 cm (15 in)"; "Red Lead = X1(+) / Black Lead = X2(-)"; no connector supplied | Sensata GV14 datasheet Rev 28-Apr-2022, p. 3 (upright view); ordering options p. 5 | coil leads per C04 (pcb cable sheet): terminate the 38 cm leads, red to X1+ | PASS | |
| GV14 | Conductor at the studs (lug / bar contact face) | not read | Sensata GV14 datasheet, rev ⚠️, p. ⚠️ | 3.175 Cu bar flat on the terminal face | OPEN | |
| MRBF-BLOCK | Terminal stud torque | "Maximum Torque 75 in-lb (8.47 Nm)"; "Isolated stud design uses standard M8 hardware" | bluesea.com 5191 and 2151 product pages and dimensioned / mounting drawings (5191_drawing.jpg), read 2026-12-08 via Chrome, section "Specifications" and the dimensioned drawing (docs/reviews/maker-docs-extracts-2026-12-08.md), Specifications | 7.5 N·m | PASS | |
| MRBF-BLOCK | Stud size and mounting hole vs our M10 bolt | "Mounts on 3/8” terminal studs"; drawing: "Mounts on 3/8" (M10) terminal stud", one tab hole "Ø 0.375" / 9.525mm" (nominal stud size), no other mounting holes | bluesea.com 5191 and 2151 product pages and dimensioned / mounting drawings (5191_drawing.jpg), read 2026-12-08 via Chrome, section "Specifications" and the dimensioned drawing (docs/reviews/maker-docs-extracts-2026-12-08.md) | M10 bolt (J2 / J5) through the tab, the size Blue Sea names; our copper hole Ø10.5 also takes a 3/8-16 | PASS | |
| MRBF-BLOCK | Stack order on the stud (fuse, lugs, nut) and the insulating cover | not read | Blue Sea 5191 / 2151 instructions, rev ⚠️, p. ⚠️ | fuse on the block face, bar / ring above, supplied nut; cover not fitted ⚠️ | OPEN | |
| MRBF-BLOCK | Mounting bolt torque (M10) | none published; the block is held only on the terminal stud (no panel screws on the drawing); only "Maximum Torque 75 in-lb (8.47 Nm)" is given | bluesea.com 5191 and 2151 product pages and dimensioned / mounting drawings (5191_drawing.jpg), read 2026-12-08 via Chrome, section "Specifications" and the dimensioned drawing (docs/reviews/maker-docs-extracts-2026-12-08.md) | 8.47 N·m, not more ⚠️ | OPEN | |
| MRBF-FUSE | Mount only on a terminal fuse block | "Requires the use of Terminal Fuse Blocks PN 5191 or PN 2151 — do not mount the fuse directly to the battery terminal" | bluesea.com 5178 FAQ page, read 2026-12-07, section FAQ | 250 A on the 5191, 50 / 30 A on the 2151 | PASS | |
| MRBF-FUSE | Fuse tab torque | 12 N·m (Eaton, earlier notes, not re-read) | Eaton MRBF sheet, rev ⚠️, p. ⚠️ | 7.5 N·m (the Blue Sea stud governs) | OPEN | |
| RELAY | Mounting bracket and 6.3 mm tab mating | not read | TE V23134 F4 datasheet, rev ⚠️, p. ⚠️ | M4 bracket screw (D13 nyloc); receptacles ≈ 6.3 ⚠️ | OPEN | |
| SB175 | 180BBS stud nuts | "180BBS includes lock nuts" (¼-20) | Anderson DS-SB175 REV C6, p. 2 (ordering) | hardware-bom J16 fits 2 nylocs + J15 washers on the studs; the supplied ¼-20 lock nuts are the spares (same thread) | PASS | |
| SB175 | 180BBS stud torque | "180 BBS … SB175 … 70 in-lbs." (≈ 7.9 N·m); "Do not grip nose of contact while tightening" | Anderson 1S6498 "Bus Bar Contact Assembly Instructions" ASM-BBAR REV0, p. 1, read 2026-12-08 | 7.9 N·m on the supplied lock nut | PASS | |
| SB175 | Housing mounting (panel / bracket) | "Insert the contact into the D-shaped mounting hole in the bus bar … Tighten the lock nut … Slide the connector housing over the contacts until the nose(s) of the contact(s) snap firmly over the spring(s)"; SB175: J 26.77, K 26.77 MIN, D-hole ØL 9.53, M 8.20 | Anderson 1S6498 "Bus Bar Contact Assembly Instructions" ASM-BBAR REV0, p. 1, read 2026-12-08 | housing held by the two 180BBS contacts; bus_mod_pos / bus_mod_neg D-holes Ø9.53 × 8.20 at 26.8 pitch (bay17 SB_D, SB_FLAT; clearance17 check "SB175 D-hole 9.53 x 8.20 ok") | PASS | |
| SB175 | D-hole flat direction vs the housing | sketch shows both D flats on the same side; which side faces the housing latch is not stated | Anderson 1S6498 ASM-BBAR REV0, p. 1, "Mounting Dimensions" sketch | both flats toward +y (bay17 dhole); wrong side only turns the housing 180°, no cut change ⚠️ check on the real part at assembly | OPEN | |
| SB175 | 180BBS contact insertion and retention in the 6810G1 housing | not read | Anderson DS-SB175 REV C6, p. ⚠️ | per housing drawing ⚠️ | OPEN | |
| SB175 | Mating clearance in front of the housing | housing slides on from the contact noses (no clearance figure given) | Anderson 1S6498 "Bus Bar Contact Assembly Instructions" ASM-BBAR REV0, p. 1, read 2026-12-08 | mating face 88.9 above the bar, above the lid top; the plug mates from above with nothing over the lid (v17 clearance.txt) | PASS | |
| INLET | Panel thickness, screw mount | "Panel Thickness S: Screw: max 8 mm" | Schurter 6100-3 datasheet (typ_6100-3, 01.10.2025), p. 1, Technical Data | lid 1.6 mm | PASS | |
| INLET | Mounting screw torque | "Mounting screw torque max 0.5 Nm" | Schurter 6100-3 datasheet (typ_6100-3, 01.10.2025), p. 1, Technical Data | 0.4 N·m (hardware-bom S11) | PASS | |
| INLET | Cut-out for screw-on mounting from the rear side | cut-out 21 +0.2 × 28.5 +0.2, R ≤ 3, flange holes Ø3.5 (M3) at 40 ± 0.2 | Schurter 6100-3 datasheet (typ_6100-3, 01.10.2025), p. 3, Dimensions | lid DXF cut-out 21.3 × 28.8 bare, inside the window after coat (review re-measured); flange holes Ø4.0 bare = 3.74–3.90 coated, a deliberate deviation from Ø3.5 so M3 clears after coat (LESSONS 5), pitch 40 held | PASS | fasteners17.py:M3 inlet flange |
| PP45 | Mating housing and terminal named by the inverter maker | "Anderson 1327 & 1327G6 or equivalent … Mating Housing 1327 or equivalent, Terminal 261G2-LPBK" | MEAN WELL NTS-400P-SPEC 2026-03-26, p. 6 | 1327 + 1327G6 housings (bom P12); contact part number not fixed ⚠️ | OPEN | |
| PP45 | Contact crimp: wire range and tool | not read | Anderson PP45 / 261G2 contact sheet, rev ⚠️, p. ⚠️ | 8–10 AWG inverter lead (vendor harness) ⚠️ | OPEN | |
| ANTENNA | Pigtail length and route | 300 ± 4.5 mm from the U.FL plug to the jack | Linx CSI-RGFB-ccc-UFFR drawing rev D, p. 1 | route 285 + 15 mm rigid tail (spec/interface.md) | PASS | features17.py:antenna |
| ANTENNA | Coax minimum bend radius | not read | Linx CSI-RGFB-ccc-UFFR drawing rev D, p. ⚠️ | 4.7 mm in harness17_paths.json, 5.9 in docs ⚠️ (review-c2 MINOR) | OPEN | |
| ANTENNA | Antenna-to-jack torque | 7–10 in-lb by hand, hold the jack hex | Linx ANT-2.4-LCW-RPS datasheet, rev ⚠️, p. ⚠️ | hand + 8 mm wrench on the jack (README step 18) | OPEN | |
| ROD | Nyloc first-assembly prevailing torque | ISO 2320 all-metal max M3 0.43, M4 0.9 N·m (no M6 row read) | ISO 2320:2015 tables (fasteners.eu), read 2026-12-04, table 1 | rods set by stack length; nuts run down by hand ⚠️ | OPEN | |
| CELL-HW | Split washer under the terminal nut | DIN 127 A2 split washer (standard part) | DIN 127, rev ⚠️, p. ⚠️ | M6 split washer; audit M5 prefers serrated flange or Nord-Lock ⚠️ | OPEN | |
| MODULE-HW | Würth M-F standoff male thread into the end-plate nut | Würth 971250477: male thread 8 mm | Würth 971250477 datasheet, rev ⚠️, p. 1 | 8 mm into the M4 jam nut pockets + 0.5 shim (M6) | OPEN | |
| BAY-STRAP | M6 foot joint torque | no maker value (generic M6) | none (in-house calc, docs/torque.md) | 8 N·m ⚠️ | OPEN | |
| NYLON | Nylon standoff/screw torque | not published by Keystone / Davies / Essentra / Würth for these parts | Keystone 25535, Davies SH1003-J, Essentra CBTS150A sheets, rev ⚠️, p. ⚠️ | finger tight + ¼ turn | OPEN | |
| NYLON | Essentra CBTS150A thread depth vs M3 × 8 | thread depth not read | Essentra CBTS150A drawing, rev ⚠️, p. ⚠️ | 6.4 mm screw engagement needed | OPEN | |
| CONVERTER-HW | Nyloc prevailing torque at the relay bracket (M4) | ISO 2320 all-metal max M4 0.9 N·m; nylon-insert max 50 % | ISO 2320:2015 tables (fasteners.eu, secondary summary), read 2026-12-04, table 1 | relay bracket screw torque unknown (torque.md row "C13 cord clamps, relay bracket screw"), so no margin computed | OPEN | fasteners17.py:PREV_MAX |
| SHELL-HW | PE bond screws into S-M3-0 | torque-out 0.9 N·m in 5052-H34; limit min(rec, 0.6 × torque-out) | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), perf. table (5052-H34), p. 13 | 0.4 N·m, Wiha ±6 % | PASS | fasteners17.py:PEM_LIMITS |
| SHELL-HW | Front PE stud nut on FH-M4-12 | rec. nut torque 2.1, torque-out 2.9 N·m (1.6 mm aluminium) | PEM FH-M4-12 product page, read 2026-12-04, performance table | 1.6 N·m | PASS | fasteners17.py:FH-M4-12 |
| SHELL-HW | Screws into PEM nuts: thread fit | "Screws … should be Class 3A/4h fit or no smaller than Class 2A/6g" | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), p. 2 (Installation) | ISO 7380 A2, 6g | PASS | |
| LED-MOUNT | Würth M-F standoff male length vs end-plate tap | 971100324: male 6 mm | Würth 971100324 datasheet, rev ⚠️, p. 1 | 6 mm ≤ 7.95 mm tap depth | OPEN | |
| PEM | S-M3 hole and minimum sheet | "M3 x 0.5 S … 1 … 0.97 … 4.22": shank code 1 row, min sheet 0.97, hole 4.22 (the shank-0 row didn't extract; code 0 is the thinner-sheet size, so 0.97 is the stricter bound) | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), dimensions table, p. 5 | 5052 sheet 1.6 mm (body) and 3.175 (rear plate) ≥ 0.97; hole from SendCutSend's PEM table (live cart 2026-12-04, no DFM warning) | PASS | fasteners17.py:clinch nut M3 |
| PEM | S-M3 hole centre to sheet edge | "Min. Dist. Hole C/L To Edge … 4.8" (code 1 row); near bends see PEM Tech Sheet C/L To Edge | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), dimensions table + note 4, p. 5 | measured on the release DXFs 2026-12-07 (`cad/pem_edge17.py`): C/L to cut edge ≥ 17.42 mm (body halves, 9 nuts), 29.64 (rear plate, 2) | PASS | pem_edge17.py:S-M3-0 |
| PEM | S-M3 hole near a bend | "The fastener must be located outside the bend radius, so that the sheet is flat … may be installed as close to the bend as the installation tooling will allow"; also "all holes should be punched after bending" (SCS cuts flat: accepted deviation, holes ≥ 9.97 mm from the bend, far outside the radius; inspect roundness on first parts) | PEM Tech Sheet "C/L To Edge", Rev 4/19, p. 1 | ≥ 9.97 mm hole centre to the nearest bend line (`cad/pem_edge17.py`) | PASS | pem_edge17.py:bend |
| PEM | FH-M3-10 / FH-M4-12 in 1.6 mm 5052 | FH metric table: M3 "Min. Sheet Thickness 1 … Hole 3 (+0.08) … Min. Dist. Hole C/L to Edge 5.6"; M4 "1 … 4 … 7.2"; for sheet "HRB 80 / HB 150 or less"; nut torque FH-M3 1.1 N·m, FH-M4 2.1 N·m (1.6 mm aluminium, product pages read 2026-12-07) | PEM Bulletin FH (© 2026, PDF of 2026-11-12), metric dimensions table (p. FH-5), hardness note (p. FH-3) | 1.6 mm lid (FH-M3-10), 3.175 front plate (FH-M4-12) ≥ 1.0; C/L to edge 7.49 ≥ 5.6 and 20.00 ≥ 7.2; 8.65 to the bend line (outside the radius); 5052 below HB 150; SCS installs from its own PEM hole table | PASS | |
