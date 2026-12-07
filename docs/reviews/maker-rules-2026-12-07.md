Verdict: FAIL (0 BLOCKER, 6 MAJOR, 8 MINOR open). Scope: makers'-installation-rules table + check, commit f4494cc (fe0c6d6 PEM edge row seen too)

# Review: makers' installation rules (docs/maker-rules.md, cad/makers17.py)

Reviewer: fresh-context mech-review subagent, 2026-12-07. Nothing written to the design.

Scope and criteria
- Owner rule (Chris, 2026-12-06): every datasheet layout section, land/hole pattern, torque, bend radius, keep-out and thermal-pad rule of each IC, connector and bought part is a cited row (quote, doc rev/page, our value, PASS/FAIL); the release check fails if a part has no row.
- The table's own rules (maker-rules.md header): a PASS needs a complete source; values marked ⚠️ are unconfirmed.
- Sources read: the local maker PDFs (`pdftotext -layout`; PEM p. 13 and NPB-360 p. 6 also rendered and read as images); `versions/v17-option-d/scs_dxf/lid.dxf` (ezdxf); `cad/tower17.py`; `docs/torque.md`; `docs/hardware-bom.md`; `docs/bom.md`; `lanes/pcb/cables/`.
- Runs: `makers17.py` → PASS, 23 OPEN; `--release` → FAIL on the 23 OPEN (as designed); the 3 positive controls fire.

Counts: 10 PASS rows re-read against the maker PDF. 7 hold as written, 1 holds once corrected (inlet cut-out, see m1), and 2 are not supported (CHARGER L=5, see M1; SB175 lock nuts holds, see m2). The GV14 and EVE rows are NOT CHECKED (see the list at the end).

## PASS rows re-read

| Row | Maker's text found | Our value checked | Verdict |
|---|---|---|---|
| INVERTER base M3 penetration | NTS-400P-SPEC 2026-03-26 p. 6: "(M3) φ3.5", "2.5mm(Max.)" ✓ | M3 × 5 (D10) − 3.175 deck 2 = 1.825 ≤ 2.5 ✓ | PASS |
| FAN screw type and torque | CFM-80CF rev 1.04 09/12/2024 p. 5, CFM-8015CF drawing: "Self-tapping Screw M5 JIS B1122 Type 2 7.5 kgf-cm" ✓ (p. 6 is the 8020: M4.8, 5.5 kgf-cm; the right page is cited) | S9 M5 × 10, ≤ 0.74 N·m ✓ | PASS (the Ø4.50 hole is in the drawing, not in the text: not checked) |
| INLET panel thickness | typ_6100-3 01.10.2025 p. 1: "Panel Thickness S Screw: max 8 mm, max 3 mm with [locking brackets]" ✓ | 1.6 mm lid, no locking bracket ✓ | PASS |
| INLET screw torque | p. 1 "Mounting screw torque max 0.5 Nm" ✓ (p. 3 says "max 0.1 Nm" for the IP54 sealing-kit variant, which isn't used) | 0.4 N·m ✓ | PASS |
| INLET rear-mount cut-out | p. 3, note 2) "mounting from rear-side": 21 +0.2/0 × 28.5 +0.2/0, max R3, Ø3.5 / M3 holes at 40 ± 0.2 | lid DXF: 21.3 × 28.8 bare, which is 21.04–21.20 × 28.54–28.70 after 0.05–0.13 mm coat per side ✓ inside tolerance; pitch 40.0 ✓; holes **Ø4.0**, not Ø3.5 (m1) | PASS, but the row quotes no dimensions |
| SB175 180BBS nuts | DS-SB175 REV C6 p. 2: "Part number 180BBS includes lock nuts. Locknuts must be ordered separately for 180BBS-BK." ✓ | supplied nuts; hardware-bom J16 contradicts this (m2) | PASS |
| SHELL-HW PE screws into S-M3-0 | PEM CL p. 13, metric table: row "M2 / M2.5 / M3", shank 0, 5052-H34: pushout 280 N, torque-out **0.9 N·m** ✓ (that row is shared by M2–M3) | 0.4 ≤ 0.6 × 0.9 = 0.54 N·m ✓ | PASS |
| SHELL-HW screw thread fit | PEM CL p. 2: "Class 3A/4h fit or no smaller than Class 2A/6g" ✓ | ISO 7380 6g ✓ | PASS |
| PEM S-M3 sheet and hole | PEM CL p. 5: "M3 x 0.5 S … 1 0.97 … 4.22 … 4.8" ✓ (shank code 1 row, the conservative one) | 1.6 / 3.175 ≥ 0.97 ✓ | PASS |
| CHARGER side screws | NPB-360-SPEC 2026-07-06 **p. 6 is "Accessory List / Installation Diagram"** for MEAN WELL's optional bracket PGG2MHS012D: "M3*4" (exploded view) and "4*M3 L=5" (photo callout under the bracket screws) | the row reads "L=5" as the maximum depth into the case, with ⚠️ in our value | **Not supported as written** (M1) |

## MAJOR

**M1. PASS rows that rest on unconfirmed or misread values. The check lets ⚠️ through in "Maker's words" and "Our value".**
- Where:
  - CHARGER / case side screws: MEAN WELL's "4*M3 L=5" is the screw length with *their* bracket. It is not a maximum depth into the case, and it is not on a "mechanical" page.
  - GV14 / stud thread past the nut: "≈ 15.9 mm (scaled; not dimensioned)".
  - CELL / EOL swelling: "⚠️ end-plate local stress not modelled". The rods are only part of the fixture that has to take the 30 kN.
- Rule: the table's own header ("an unread source can't pass", "⚠️ = unconfirmed") and the owner rule (the maker's words against our value).
- Failure: a nut that doesn't fully engage on a 400 A contactor stud, or an end plate that yields at end-of-life swelling, would show as PASS.
- Fix:
  - CHARGER: reword to "MEAN WELL's arrangement: M3 L=5 through bracket PGG2MHS012D (thickness ⚠️); ours: M3 × 5 through the 1.6 mm chg_bracket → penetration ≤ MEAN WELL's whenever their bracket is ≤ 1.6 mm". Leave it OPEN until that bracket thickness is read, and cite p. 6 "Installation Diagram".
  - GV14: OPEN until a dimensioned stud length is read (Sensata drawing or a measurement on the delivered part).
  - CELL: OPEN until the end-plate check at 30 kN exists.
- Check that should catch it: in `check()`, reject `⚠️`, `scaled` or `not dimensioned` in `words` or `ours` when the verdict is PASS. Positive control: plant a PASS row with "⚠️" in our value and confirm it is rejected.

**M2. The parser misses bought lines. Three planted faults slipped through, and no control covers the parser.**
- Where: `makers17.py` `bought_lines()`.
- Test: in a scratch copy, I planted:
  - (a) `| S20 | Spacer ~~nylon~~ aluminium M3 × 8 |…` in hardware-bom (a partly struck line);
  - (b) `| P26a | planted sub-line part |…` in bom.md (an ID with a suffix);
  - (c) `2 SO-M3-6 standoffs, 1 PFHV-M3-8` in a bom_v17.py SCS line.
- Result: all 3 were accepted ("92 bought lines", unchanged).
- Also missed: **bom.md "Boards" B1–B3** (BMS rev C, front LED board, sense flex) are never read. The owner rule names ICs and connectors first, and nothing in the register points at pcb's release check (`bms/hw/gen/release_check.py` step L, per lanes/pcb/HANDOFF.md).
- Causes:
  - `"~~" in desc` drops the whole line if any part of it is struck;
  - `P\d+` and `[A-Z]\d+` reject suffixed IDs;
  - the PEM regex knows only S/FH/F/CLS/SP;
  - the three positive controls call `check()` with planted dicts, so they never run `bought_lines()`.
- Fix:
  - skip a line only when the ID cell, or the whole description, is struck;
  - accept `[A-Z]{1,2}\d+[a-z]?`;
  - read every first-column ID in each bom.md table, Boards included;
  - widen the PEM regex to `[A-Z]{1,5}-M\d(\.\d)?-\d+`, or fail on any SCS line that mentions hardware but yields no PN;
  - add a Register entry `BOARDS | bom:B1, bom:B2, bom:B3 | DELEGATED | bms/hw/gen/release_check.py` (the sense flex too, if pcb's check covers it ⚠️);
  - add a parser control: write a temp BOM containing (a), (b) and (c) and assert that each one is an orphan.

**M3. DELEGATED is checked for existence only, and the delegated folder holds no cited rows.**
- Where: PP45 and HARNESS-PARTS → `lanes/pcb/cables`.
- What's there: README, bom.csv, make_sheets.py, the sheets and the quote. Its self-tested checks cover terminal fit (AWG, insulation OD and so on). There is no per-part table of maker rule / quote / doc rev / page / PASS-FAIL, e.g. for PP45 crimp, contact retention or mating.
- Why it matters: PP45 is the inverter's DC mate, on the power path.
- `makers17.py` passes any path that exists (`os.path.exists(note.split()[0])`).
- Fix:
  - delegate to a specific file that holds rows in this format, or to pcb's release check that enforces them;
  - make makers17 require the delegated target to be a file, and grep it for each covered part's MPN (e.g. "1327", "39-01-2020").
- Control: delegate a planted entry to an existing file that doesn't name the MPN, and confirm it fails.

**M4. GV14 (power path): obvious maker rules are missing.**
- Present: stud torque, stud length (M1) and position.
- Missing:
  - how the contactor may be supported. The design hangs it upside-down from its own M8 studs through Cu + G10 (contactor-mounting.md §5, M6) and uses no flange screws. Does Sensata allow the power studs to carry the contactor's weight and the plug loads?
  - flange mounting screw size and torque, if the flange is used;
  - coil terminal or connector mating, and its lead bend (the C04 adapter in lanes/pcb/cables);
  - the minimum conductor or busbar cross-section / contact area at the studs, if Sensata gives one.
- Source to read: Sensata GV14 datasheet or drawing (installation / mounting notes). My download from sensata.com returned an HTML page, so it is not verified here.
- Fix: add these rows, each cited, or OPEN with the document named.

**M5. Blue Sea 5191 / 2151 (power path): both rows are OPEN on a search summary, and the mounting-hole row is missing.**
- The blocks are bolted on **M10** through the hole Blue Sea sizes for a battery-terminal stud.
- The repo disagrees with itself on that hole:
  - Ø10.3 in docs/fuse-optifuse.md (3/8 in);
  - "hole 12.0 ⚠️ (scaled)" in docs/contactor-mounting.md:231.
- No row compares the maker's stud size and hole with the M10 bolt and the DIN 439 thin nut.
- Missing as well: the fuse stack order (block stud → fuse → lug → supplied nut) and the insulating cover, if Blue Sea specifies them.
- Fix:
  - open bluesea.com 5191 and 2151 (instructions PDF or spec table) and cite it;
  - add the rows "stud size / mounting hole vs M10" and "stack order";
  - turn the two torque rows to PASS only from the opened page.

**M6. SB175 (output connector, power path) has 1 PASS and 1 OPEN. The installation rules are missing.**
- No row for:
  - 6810G1 housing mounting: hole size, bolt and torque (the design bolts the housing to G10 cheeks, contactor-mounting.md:136);
  - inserting the busbar contact into the housing, and its latch / retention;
  - the 180BBS busbar contact drawing ("See Busbar contact drawing on website", DS-SB175 C6 p. 2), which holds the stud torque and the busbar hole;
  - mating clearance / handle pull space (plugaudit17 sweeps the plug, but there is no maker row behind it).
- Fix: read the 180BBS busbar contact drawing and the 6810G1 housing drawing from andersonpower.com, and add the rows.

## MINOR
- **m1, INLET:**
  - the maker drawing gives Ø3.5 / M3 flange holes; ours are Ø4.0 (3.74–3.90 coated). It is a deliberate coat allowance, but the row should say so as a deviation, with its reason;
  - quote the cut-out dimensions and tolerance in the row (21 +0.2 × 28.5 +0.2, R ≤ 3, 40 ± 0.2);
  - "cut-out per lid-parts.md" points at a doc that still describes the Schurter 6010 / 1061 snap-ins, not the 6100-3.
- **m2, SB175:** the row says "J16 nylocs are spares", but hardware-bom J16 lists 2 fitted ("SB175 180BBS studs | 2 | 4"). Decide which nut goes on, and fix one of the two.
- **m3, CELL terminal-nut row (OPEN):** "our value 1.5 N·m dry" is stale. torque.md says that figure was for the old M4 pole screws, and gives an interim 4 N·m on the M6 studs.
- **m4, Check column:**
  - `file.py:TOKEN` only proves the token exists, not that the file compares our value with the maker's; e.g. `tower17.py:charger_screws` is the geometry function, not a check;
  - the header says the row's check "verifies" it. Reword that, or point the token at an assert that holds the maker's number.
- **m5, docs vs code:** the header says qty-0 lines are skipped; the code doesn't skip them. That's harmless today (F1–F3 are covered), but fix the text.
- **m6, TOOLS:** the whole "Tools and build stand" section maps to one key (`hw-section:…`), so any installed part added there passes as EXEMPT. Key it per line (its F1–F4 clash with the fuse F1–F3; renumber them T1–T4) and register them individually.
- **m7, CONVERTER-HW nyloc row (PASS):**
  - our value is "per torque.md, ≥ 0.3 N·m clamp margin", with no number against the 0.9 / 50 % limit;
  - the source is fasteners.eu, a secondary summary of ISO 2320.
  - Give the number, and cite the standard (or mark the row "secondary").
- **m8, CHARGER "Base has no mounting holes":** it cites p. 6, but p. 6 shows no base view. The base is on p. 5 (Mechanical Specification). Re-cite it.

## Register statuses
- CORDS EXEMPT: OK (plugaudit covers clearance).
- TAPE and CONSUMABLES EXEMPT: OK.
- SHUNT NO-DOC: OK (it fails at release, as intended).
- NTC and BUMPERS NOT-CHOSEN: OK.
- PP45 and HARNESS-PARTS DELEGATED: see M3.
- Missing entry: BOARDS (M2).

## Not verified
- GV14 rows (Sensata drawing Rev 28-Apr-2022 p. 3): the PDF isn't local, and the download returned HTML. Settle it with the Sensata GV14 datasheet PDF.
- CELL EOL row (EVE PBRI-LF105-D06-01 rev E Table 17): no PDF on the VM.
- MRBF-FUSE Blue Sea 5178 FAQ quote: the page wasn't opened.
- ANTENNA pigtail length (Linx rev D p. 1): no PDF on the VM.
- Fan Ø4.50 hole and NPB-360 base view: they are in drawing graphics I didn't measure.
- PEM S-M3 shank-code-0 dimensions row (p. 5): only the code-1 row extracted. The PASS uses code 1, which is conservative.
- fe0c6d6 PEM C/L-to-edge (`pem_edge17.py`): not re-measured. Note that PEM note 4 sends proximity to *bends* to the C/L To Edge tech sheet. The row measures to cut edges and to one bend line (lid); the body-half S-M3-0 distances to bends aren't stated.

## Re-check 2026-12-07 (fix commit 8da9155)

Verdict: PASS (0 BLOCKER, 0 MAJOR open; 2 MINOR open, not blocking)

Scope: only the 6 MAJOR and 8 MINOR findings above; the rest of the table was not re-reviewed.

Run: `makers17.py` → PASS: 105 bought lines, 30 entries, 51 rows (16 PASS, 35 OPEN). All 7 positive controls fire. `--release` fails on the 40 OPEN items, as designed.

| Finding | Status | Evidence |
|---|---|---|
| M1: PASS on unconfirmed values | **Fixed** | CHARGER side screws, GV14 stud length and CELL EOL are now OPEN. The CHARGER row now reads "L=5" as the screw length with MEAN WELL's bracket. `check()` rejects ⚠️ in a PASS row's quote, source or our value, and a new control proves it. |
| M2: parser blind spots | **Fixed** for the planted cases | B-lines are read: BOARDS is registered and covers bom:B1–B3. The parser takes suffixed IDs and skips a line only when its whole name is struck out. The PEM regex is generic. Three parser controls run `bought_lines()` on planted text. My own extra plants: `S9b` and `SOS-M3-10ZI` were caught; three others were missed (n1). |
| M3: DELEGATED checked for existence only | **Fixed** (conservatively) | DELEGATED now fails `--release`. PP45 is promoted to RULES with 2 rows: NTS-400P p. 6 names the 1327 / 261G2-LPBK mate, and the crimp row is OPEN. |
| M4: GV14 missing rows | **Fixed** | 4 OPEN rows added: support from the studs, flange screws, coil mating, conductor face. |
| M5: Blue Sea missing rows | **Fixed** | 2 OPEN rows added: stud/hole vs M10 (it names the Ø10.3 / 12.0 conflict), and stack order + cover. |
| M6: SB175 missing rows | **Fixed** | 3 OPEN rows added: housing mounting, contact insertion/retention, mating clearance. The torque row names drawing 1S6498. |
| m1: inlet | **Fixed** | The row quotes 21 +0.2 × 28.5 +0.2, R ≤ 3, Ø3.5 at 40 ± 0.2, and records the Ø4.0 deviation with its reason. |
| m2: SB175 J16 | **Fixed** | Consistent with hardware-bom J16: 2 nylocs + J15 washers fitted, the supplied lock nuts kept as spares. Note: the PASS row now says only that the maker supplies nuts, not how ours meet a maker rule. That's fine for now; the torque row is OPEN. |
| m3: cell torque value | **Fixed** | Reads "interim 4 N·m (the 1.5 was the old M4 pole screw)". |
| m4: Check column overclaims | **Fixed** | The header now says a geometry function counts only as "measured". |
| m5: qty-0 text | **Fixed** | The qty-0 text was dropped. |
| m6: Tools section | **Fixed** | Keyed per line, T1–T8 and BS1–BS4; the F-ID clash is gone. |
| m7: CONVERTER-HW nyloc | **Fixed** | Now OPEN, with the source marked "secondary summary". |
| m8: CHARGER base re-cite | **Open, MINOR** | I rendered NPB-360 p. 5 and read it: it shows only the top view and the two end views. There is **no base view**, so "base view shows none" is unsupported. Reword it to "MEAN WELL shows no base holes (p. 5 top/end views); its only mounting is the side bracket (p. 6 Installation Diagram)", or make it OPEN. |

### New MINOR

**n1. The parser still misses three BOM formats that a future edit could introduce.** I planted each in the text passed to `bought_lines()`; none of the three is in the BOMs today.
- a unified-thread PEM number, `CLS-440-1`: the regex requires `-M`;
- a bom.md row with any ID letter other than P or B, e.g. `E1`;
- a hardware-bom row with a bold ID, `**S21**`.

Fix:
- in the bom.md and hardware-bom.md tables, treat any table row with a qty-like column and an ID-like first cell (`\**[A-Z]{1,3}\d+[a-z]?\**`) as bought, and fail on unrecognised ID prefixes;
- widen the PEM regex to unified numbers: `[A-Z]{1,6}\d?-(?:M\d+(?:\.\d+)?|\d{3,4})-\d+[A-Z]*`;
- add one control per format.

### Still OPEN (by design, they fail `--release`)
- The GV14, Blue Sea, SB175, PP45 and CELL rows. These are the maker documents to read before assembly or ordering.
- The DELEGATED entries BOARDS and HARNESS-PARTS. They stay open until pcb's rows exist in this format, or until makers17 links to pcb's release check step L.
