# Makers' installation rules: one cited row per rule, per bought part

Rule (Chris, 2026-12-06, via pcb/ops): for every bought part, each maker's installation rule (torque, bend radius, cut-out, keep-out, hole
pattern, panel thickness, screw penetration, crimp/mating) is a **cited row**: the maker's words, the document with its revision and page, our
value, and PASS / FAIL. The rows are checked at every gate, and **the release check fails if a bought part has no row.** Choosing a part from its
datasheet does not count as checking how it is installed.

Checked by `cad/makers17.py` (part of `cad/full_run.sh`):
- Every bought line (`docs/bom.md` P-lines; `docs/hardware-bom.md` part lines, except struck-out and qty-0 lines; the PEM hardware in the SendCutSend cart in
  `cad/bom_v17.py`) must be covered by a **Register** entry. A line covered by no entry is a **FAIL** (orphan bought part).
- An entry with status `RULES` needs at least one row in **Rules**. Each row needs the maker's words, a source, our value and a verdict. A row's `Check` names the automated check that verifies it (`file.py:TOKEN`): the token
  must appear in that file, or the row FAILS (the check would be a dangling reference). A PASS or FAIL row's source must be complete (no ⚠️
  in place of the revision or page); an OPEN row names the document it still needs.
- Verdicts: `PASS` (our value meets the maker's rule), `FAIL`, and `OPEN` (the maker's value hasn't been read or isn't published). An OPEN row is
  printed as OPEN in the normal run and **fails the run with `--release`** (before any assembly or order step). Statuses `NOT-CHOSEN` and `NO-DOC` also fail `--release`.
- Positive controls (each must FAIL, printed at the end): a planted bought line with no entry, a RULES row with no page, and a row naming a check
  token that doesn't exist.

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
| PP45 | bom:P12 | DELEGATED | lanes/pcb/cables |
| INLET | bom:P13, hw:S10, hw:S11, hw:S12 | RULES | Schurter 6100-3 C14 inlet (the lid's Qualtek outlet and button are on pcb's lid harness sheets) |
| CORDS | bom:P14, bom:P15 | EXEMPT | plug-in cords; no fixed installation. Plug clearances are swept by plugaudit17.py |
| ANTENNA | bom:P16 | RULES | Linx ANT-2.4-LCW-RPS + CSI-RGFB-300-UFFR pigtail + 2 × Keystone 7687 washers |
| NTC | bom:P17 | NOT-CHOSEN | box-air NTC lead not picked (harnesses.md) |
| SHUNT | bom:P18, hw:J1, hw:J3, hw:J6, hw:J10 | NO-DOC | Tesla 1016792-00-C is a service part with no published drawing: dims and joints come from our own measurements (docs/tesla-shunt.md, all ⚠️) |
| ROD | bom:P19, hw:M2 | RULES | M6 316 rod + DIN 985 nylocs, module tie rods |
| BUMPERS | bom:P20, bom:P21, bom:P22 | NOT-CHOSEN | stick-on bumpers and edge trim not picked |
| TAPE | bom:P23, hw:C3 | EXEMPT | tape and film: no fastening rule beyond clean surfaces (C9) |
| HARNESS-PARTS | bom:P24, bom:P25, hw:C1, hw:C5, hw:S17, hw:S18 | DELEGATED | lanes/pcb/cables |
| CELL-HW | hw:M1 | RULES | split lock washers on the cell terminal nuts |
| MODULE-HW | hw:M3, hw:M4, hw:M5, hw:M6, hw:M7 | RULES | hold-down screws, captive thin nuts, Würth standoffs, shims |
| BAY-STRAP | hw:J4, hw:J9, hw:J11 | RULES | Z-strap foot M6 |
| NYLON | hw:D1, hw:D2, hw:D3, hw:D4, hw:D6, hw:D7 | RULES | nylon standoffs and screws (decks, bay, BMS posts) |
| CONVERTER-HW | hw:D5, hw:D9, hw:D10, hw:D11, hw:D12, hw:D13, hw:D14 | RULES | M3/M4 screws, nuts and washers at the converters, relay, flex taps, H201 |
| SHELL-HW | hw:S1, hw:S2, hw:S4, hw:S5, hw:S14, hw:S15, hw:S16, hw:S19 | RULES | plate, lid and PE bond screws, nuts, spring washers |
| LED-MOUNT | hw:S6, hw:S7, hw:S8 | RULES | LED board screws, Würth M-F standoffs, Harwin spacers |
| PEM | scs:S-M3-0, scs:FH-M4-12, scs:FH-M3-10 | RULES | PEM hardware SendCutSend installs |
| CONSUMABLES | hw:C2, hw:C7, hw:C8, hw:C9, hw:C10 | EXEMPT | no installed geometry; used per the label at assembly (where each goes: docs/torque.md) |
| TOOLS | hw-section:Tools and build stand | EXEMPT | tools and the build stand are not installed in the pack |

## Rules

| Part | Rule | Maker's words | Source (doc, rev, page) | Our value | Verdict | Check |
|---|---|---|---|---|---|---|
| CELL | Terminal nut torque | none published by Docan for its welded M6 studs; EVE gives 8 N·m "anti-torsion" on the pole, not a tightening value | EVE 105 Ah spec (reseller copy), rev ⚠️, p. ⚠️ (search summary only) | 1.5 N·m dry (docs/torque.md, calc) | OPEN | |
| CELL | EOL swelling force taken by the fixture | "EOL swelling force ≤ 30 kN in a rigid fixture" | EVE PBRI-LF105-D06-01 rev E (2023-05-31), Table 17 | 4 × M6 A4-70 rods, proof 36 kN (D36) ⚠️ end-plate local stress not modelled | PASS | |
| CELL | Fixture preload / compression | not read | EVE PBRI-LF105-D06-01 rev E, section ⚠️ | module rods set by stack length, not torque | OPEN | |
| CHARGER | Case side screws, M3, max length into the case | "4*M3 L=5" | MEAN WELL NPB-360-SPEC 2026-07-06, p. 6 (mechanical) | 3.0 mm into the case (tower17.charger_screws) ⚠️ reading L=5 as the tapped depth | PASS | tower17.py:charger_screws |
| CHARGER | Base has no mounting holes | p. 6 base view shows none | MEAN WELL NPB-360-SPEC 2026-07-06, p. 6 | held by the side brackets + feet, no base screws | PASS | |
| CHARGER | Output terminal block screw torque | not read | MEAN WELL NPB-360-SPEC 2026-07-06, p. ⚠️ | unknown (torque.md) | OPEN | |
| INVERTER | Base screws M3, max penetration | "φ3.5 (M3) … 2.5mm(Max.)" | MEAN WELL NTS-400P-SPEC 2026-03-26, p. 6 (mechanical) | M3 × 5 (D10) through 3.175 deck 2: 1.8 mm modelled, 1.825 by stack | PASS | tower17.py:inverter_screws |
| INVERTER | Air-flow end: "5cm" marked on the drawing | "Air flow direction … 5cm" ⚠️ meaning not stated | MEAN WELL NTS-400P-SPEC 2026-03-26, p. 6 | fan end faces the rear grid; gap per docs/cooling.md ⚠️ not compared to 5 cm | OPEN | |
| FAN | Screw type and torque | "Self-tapping Screw M5, JIS B1122 Type 2, 7.5 kgf-cm" (0.74 N·m) into Ø4.50 ± 0.3 holes | Same Sky CFM-80CF datasheet 09/12/2024 rev 1.04, p. 5 | M5 × 10 PT-type thread-former (S9), bite 0.18–0.25 mm, ≤ 0.74 N·m | PASS | fasteners17.py:BITE_BAND |
| GV14 | Stud nut torque | stainless M8 × 1.25 flanged nut supplied, 10 N·m max | Sensata GV14 drawing Rev 28-Apr-2022, p. 3 ("Upright Mount Power Connection") | 8 N·m (torque.md) | PASS | |
| GV14 | Stud thread past the nut | stud ≈ 15.9 mm above the terminal face (scaled; not dimensioned) | Sensata GV14 drawing Rev 28-Apr-2022, p. 3 | 2.5–2.7 mm past the nut (2 pitches) with Cu 3.175 + disc 2.0 + nut 8.0 | PASS | |
| GV14 | Mounting position | upright / side / PCB, any position | Sensata GV14 drawing Rev 28-Apr-2022, p. 3 | upright, terminals down (contactor-mounting.md) | PASS | |
| MRBF-BLOCK | Terminal stud torque | "75 in-lb" (8.47 N·m), use the supplied nuts | bluesea.com 5191 and 2151 product pages, read ≈ 2026-11-25, section "Specifications" (search summary, page not opened) | 7.5 N·m | OPEN | |
| MRBF-BLOCK | Mounting bolt torque (M10) | none published | Blue Sea 5191 / 2151 product pages, section "Specifications" | 8.47 N·m, not more ⚠️ | OPEN | |
| MRBF-FUSE | Mount only on a terminal fuse block | "Requires the use of Terminal Fuse Blocks PN 5191 or PN 2151 — do not mount the fuse directly to the battery terminal" | bluesea.com 5178 FAQ page, read 2026-12-07, section FAQ | 250 A on the 5191, 50 / 30 A on the 2151 | PASS | |
| MRBF-FUSE | Fuse tab torque | 12 N·m (Eaton, earlier notes, not re-read) | Eaton MRBF sheet, rev ⚠️, p. ⚠️ | 7.5 N·m (the Blue Sea stud governs) | OPEN | |
| RELAY | Mounting bracket and 6.3 mm tab mating | not read | TE V23134 F4 datasheet, rev ⚠️, p. ⚠️ | M4 bracket screw (D13 nyloc); receptacles ≈ 6.3 ⚠️ | OPEN | |
| SB175 | 180BBS stud nuts | "180BBS includes lock nuts" (¼-20) | Anderson DS-SB175 REV C6, p. 2 (ordering) | supplied nuts used; J16 nylocs are spares | PASS | |
| SB175 | 180BBS stud torque | none in the datasheet ("see busbar contact drawing on website") | Anderson DS-SB175 REV C6, p. 2 | unknown (torque.md) | OPEN | |
| INLET | Panel thickness, screw mount | "Panel Thickness S: Screw: max 8 mm" | Schurter 6100-3 datasheet (typ_6100-3, 01.10.2025), p. 1, Technical Data | lid 1.6 mm | PASS | |
| INLET | Mounting screw torque | "Mounting screw torque max 0.5 Nm" | Schurter 6100-3 datasheet (typ_6100-3, 01.10.2025), p. 1, Technical Data | 0.4 N·m (hardware-bom S11) | PASS | |
| INLET | Cut-out for screw-on mounting from the rear side | cut-out drawing "mounting from rear-side" | Schurter 6100-3 datasheet (typ_6100-3, 01.10.2025), p. 3, Dimensions | Ø4.0 flange holes (coat allowance, LESSONS 5); cut-out per lid-parts.md | PASS | fasteners17.py:M3 inlet flange |
| ANTENNA | Pigtail length and route | 300 ± 4.5 mm from the U.FL plug to the jack | Linx CSI-RGFB-ccc-UFFR drawing rev D, p. 1 | route 285 + 15 mm rigid tail (spec/interface.md) | PASS | features17.py:antenna |
| ANTENNA | Coax minimum bend radius | not read | Linx CSI-RGFB-ccc-UFFR drawing rev D, p. ⚠️ | 4.7 mm in harness17_paths.json, 5.9 in docs ⚠️ (review-c2 MINOR) | OPEN | |
| ANTENNA | Antenna-to-jack torque | 7–10 in-lb by hand, hold the jack hex | Linx ANT-2.4-LCW-RPS datasheet, rev ⚠️, p. ⚠️ | hand + 8 mm wrench on the jack (README step 18) | OPEN | |
| ROD | Nyloc first-assembly prevailing torque | ISO 2320 all-metal max M3 0.43, M4 0.9 N·m (no M6 row read) | ISO 2320:2015 tables (fasteners.eu), read 2026-12-04, table 1 | rods set by stack length; nuts run down by hand ⚠️ | OPEN | |
| CELL-HW | Split washer under the terminal nut | DIN 127 A2 split washer (standard part) | DIN 127, rev ⚠️, p. ⚠️ | M6 split washer; audit M5 prefers serrated flange or Nord-Lock ⚠️ | OPEN | |
| MODULE-HW | Würth M-F standoff male thread into the end-plate nut | Würth 971250477: male thread 8 mm | Würth 971250477 datasheet, rev ⚠️, p. 1 | 8 mm into the M4 jam nut pockets + 0.5 shim (M6) | OPEN | |
| BAY-STRAP | M6 foot joint torque | no maker value (generic M6) | none (in-house calc, docs/torque.md) | 8 N·m ⚠️ | OPEN | |
| NYLON | Nylon standoff/screw torque | not published by Keystone / Davies / Essentra / Würth for these parts | Keystone 25535, Davies SH1003-J, Essentra CBTS150A sheets, rev ⚠️, p. ⚠️ | finger tight + ¼ turn | OPEN | |
| NYLON | Essentra CBTS150A thread depth vs M3 × 8 | thread depth not read | Essentra CBTS150A drawing, rev ⚠️, p. ⚠️ | 6.4 mm screw engagement needed | OPEN | |
| CONVERTER-HW | Nyloc prevailing torque at the relay bracket (M4) | ISO 2320 all-metal max M4 0.9 N·m; nylon-insert max 50 % | ISO 2320:2015 tables (fasteners.eu), read 2026-12-04, table 1 | per torque.md, ≥ 0.3 N·m clamp margin | PASS | fasteners17.py:PREV_MAX |
| SHELL-HW | PE bond screws into S-M3-0 | torque-out 0.9 N·m in 5052-H34; limit min(rec, 0.6 × torque-out) | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), perf. table (5052-H34), p. 13 | 0.4 N·m, Wiha ±6 % | PASS | fasteners17.py:PEM_LIMITS |
| SHELL-HW | Front PE stud nut on FH-M4-12 | rec. nut torque 2.1, torque-out 2.9 N·m (1.6 mm aluminium) | PEM FH-M4-12 product page, read 2026-12-04, performance table | 1.6 N·m | PASS | fasteners17.py:FH-M4-12 |
| SHELL-HW | Screws into PEM nuts: thread fit | "Screws … should be Class 3A/4h fit or no smaller than Class 2A/6g" | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), p. 2 (Installation) | ISO 7380 A2, 6g | PASS | |
| LED-MOUNT | Würth M-F standoff male length vs end-plate tap | 971100324: male 6 mm | Würth 971100324 datasheet, rev ⚠️, p. 1 | 6 mm ≤ 7.95 mm tap depth | OPEN | |
| PEM | S-M3 hole and minimum sheet | "M3 x 0.5 S … 1 … 0.97 … 4.22": shank code 1 row, min sheet 0.97, hole 4.22 (the code-0 row didn't extract ⚠️) | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), dimensions table, p. 5 | 5052 sheet 1.6 mm (body) and 3.175 (rear plate) ≥ 0.97; hole from SendCutSend's PEM table (live cart 2026-12-04, no DFM warning) | PASS | fasteners17.py:clinch nut M3 |
| PEM | S-M3 hole centre to sheet edge | "Min. Dist. Hole C/L To Edge … 4.8" (code 1 row); near bends see PEM Tech Sheet C/L To Edge | PEM Bulletin CL (S/CLS, © 2026, PDF of 2026-11-12), dimensions table + note 4, p. 5 | measured on the release DXFs 2026-12-07 (`cad/pem_edge17.py`): C/L to cut edge ≥ 17.42 mm (body halves, 9 nuts), 29.64 (rear plate, 2); to the nearest bend line ≥ 9.97 mm (PEM's near-bend rule is in Tech Sheet C/L To Edge, not read ⚠️) | PASS | pem_edge17.py:S-M3-0 |
| PEM | FH-M3-10 / FH-M4-12 in 1.6 mm 5052 | min sheet 1.0 mm (FH), hole per PEM table | PEM FH datasheet, rev ⚠️, p. ⚠️ | 1.6 mm lid (FH-M3-10), 3.175 front plate (FH-M4-12); C/L to cut edge 7.49 (lid, 8.65 to the bend line) and 20.00 (front plate), `cad/pem_edge17.py`; SCS cart no DFM warning | OPEN | |
