# Adversarial manufacturability review: BMS rev C, LED REV B, sense flex, cables (2026-12-03, ~08:30-09:40 UTC)

Reviewer: pcb-dfm-adversarial. I wrote none of this. Nothing in the design was changed (cable script run on a copy in `cab/`).
- **Inputs:** fab zips as the fab receives them (unzipped into `zbms/`, `zled/`, `zflex/`), release_check.py, make_sheets.py, fab-notes, flex fab README, harnesses.md (main-battery).
- **Scripts here:**
  - `closure.py`: outline closure.
  - `gg.py`: release_check's Gerber reader, copied with its arc bug fixed.
  - `silk4.py`: silk against exposed copper.
  - `paste.py`: paste against EPAD holes, J601 bottom mask, slots.
  - `xl.py`: xlsx against csv.
  - `arc.py`: proves the arc bug.

## MAJOR
| # | Item | Evidence | Fix | Check that should have caught it |
|---|---|---|---|---|
| A1 | **Flex neck tolerance lets through a neck that fails its own time target.** The special request says 0.10 ± 0.02 mm. The fan-study review (M2) says 100 ms holds only at ≤ 0.108 mm: 0.12 mm gives T4-T5 121 ms. | flex/fab/README.md special request item 3; fan-study/README.md M2 | Either ask for 0.09 +0.015/-0.02 mm, or accept and record the slower time at 0.12 (that's main-battery's target to waive). Ask for the panel measurement and reject panels above 0.108. | dfm_gates.py: add a gate that runs neck_time on the upper limit of the stated tolerance |
| A2 | **Flex tip thickness: the NextPCB form and the note disagree, and the note goes below Hirose's minimum.** The cart form has PI stiffener 0.2. With 0.114 base plus about 0.03 adhesive that comes to about 0.34-0.36, inside 0.30 ± 0.05 only at its top edge. The note asks for 0.30 ± 0.03 and a stiffener plus adhesive of about 0.185, i.e. PI about 0.15, which is below the catalog's "set the stiffener thickness to 0.188 min". Hirose's own FPC stack is PI 175 + adhesive 30 = 293 total, built on an adhesive-based base, so ours (adhesiveless) needs less. "Data conflicts: Ask" means a hold. | FH12 catalog (Nov 2026) p. 9-13 ("Recommended FPC" and "FPC construction"); cart read-back | Set the form itself to the stiffener that gives 0.30 (PI 0.175 if offered, which gives about 0.32). Widen the note to ± 0.05 (Hirose's figure). Make the form and the note say the same thing. | Cart read-back: compare form fields with the note's numbers |
| A3 | **FH12 insertion: the ear stop is real, and the true depth is still unknown.** The slot is D = 6.57 for 12 contacts. That equals the largest FPC width Hirose allows (B 6.50 ± 0.07), so any widening inside the housing jams. Our tip widens past 6.57 at about 3.1 mm from its end, so the flex stops at about 3.1 mm instead of the 3.5 placeholder. The catalog gives "3.5 MIN" (contact exposure; ours is 3.95 ✓) and "4.5 MIN" (stiffener length) but no insertion depth. Hirose.com returns 403; LCSC C88360 has only the same catalog. Whether contact happens at 3.1 mm is NOT VERIFIED. | catalog p. 6 table D, p. 9; tail.py D_INS = 3.5 | Make the tip a straight 6.50 for ≥ 4.5 mm (Hirose's stiffener minimum) with the ears behind that, so the ear never enters the slot. Or measure a real FH12 (LCSC C88360, $0.44): two parts plus a 0.3 mm FFC give the stop depth in 10 minutes. | dfm_gates "J201 tip vs FH12": test width ≤ 6.57 over 4.5 mm, not only over the D_INS placeholder |
| A4 | **The B+ cable length window may be empty (estimate).** The sheet measures from the housing mating face to the ring hole centre. The model route (harnesses.md l. 118) runs from the connector exit to the ring barrel. Needed length is about 113 (or 116: harnesses.md l. 89 and l. 142 disagree) + about 9.6 Mini-Fit housing ⚠️ + about 13-16 ring barrel end to hole centre ⚠️, i.e. **about 136-142 mm**. The order is 135 -0/+5 (135-140), so slack is between -7 and +4 mm. W3 is counted to the hole centre, so it also counts the housing and ring tongue (about 20-25 mm of non-wire) as unfused wire. | make_sheets.py C02; harnesses.md l. 89, 118, 142 | Define W3 on unfused conductor length (crimp to crimp) plus board copper. B+ can then be ordered at about 150 from face to hole and still pass (about 150 - 24 + 35 ≈ 161 ≤ 178). Measure the real housing and ring before release. | chk_w3: compute from the conductor length (datum offsets per terminal), and add a minimum-length check: route + datum offsets + slack ≤ ordered min |
| A5 | **release_check.py doesn't check what the fab receives.** (a) It reads `fab/gerbers/`, never the zip that gets uploaded. A stale zip passes; today they are byte-identical, which I checked by hand. (b) It compares the xlsx against the csv only by designators and quantity. MPN, maker and the xlsx CPL coordinates are never compared, so a stale xlsx with an old MPN or old positions passes. Today the xlsx CPL equals the csv (checked by me) and one MPN differs: J601 `USB4105GFA` vs csv `USB4105-GF-A` (intended, PCB-19). (c) The carts ASA10 (BMS), ASA11 (LED) and ASA9 (flex) hold files from before the DFM fixes. fab-notes l. 225 still says "md5-identical to the repo", and ASA10's note says "K1101: leave its pads empty", which now contradicts the paste pre-tin. Nothing marks those carts superseded. | release_check.py check 1 and the gdir glob; fab-notes l. 223-225 | Unzip the zip in the check and compare it against `gerbers/`, or check the zip itself. Compare the xlsx MPN, maker and every CPL field with the csv (allow-list J601). Add "ASA10 / ASA11 / ASA9 superseded by the DFM fixes: don't pay" to the notes. | release_check: new check 7, "zip = gerbers, xlsx = csv field by field" |

## MINOR
| # | Item | Evidence | Fix / check |
|---|---|---|---|
| B1 | **Arc bug in release_check's `gerber_geom`.** gerbonara 1.6.3 primitives store the arc centre as an absolute point; the code adds x1 again. Every arc becomes a stroke with a radius of hundreds of mm. LED silk arcs came out as R 266-316 mm instead of 0.06 mm. There are no arcs in today's copper or mask Gerbers (all Flash, Line and Region; counted), so today's PASS stands. But one arc track or arc-edged pad on copper or mask would poison the gap check: it could hide gaps by merging islands or invent them. | `arc.py` output | Use `cx, cy = p.cx, p.cy; r = hypot(p.x1-cx, p.y1-cy)`, and add a planted fault with one arc track. |
| B2 | **Rails go in free text, while the forms say "single pieces / no rails".** On a conflict a fab follows the form, and quotes are priced as single boards. | fab-notes order notes vs. cart read-backs | Set panel/rails in the form (NextPCB "panel by NextPCB", or 1×1 with 5 mm rails), then re-read the price. |
| B3 | **MSL handling is missing from the re-upload notes.** BMS: U501 (ESP32-S3 module) is MSL 3 in fab-notes l. 30 but not in the "Order notes" block. LED: the pixel bake/72 h line (l. 6) is not in the 12-03 order note, and OPSCO gives no MSL (l. 75). | fab-notes | Add "U501 MSL 3: bake per J-STD-033 if the floor life is exceeded" and "pixels: moisture-sensitive, use within 72 h of opening or bake 60 °C 24 h". release_check claims: add an MSL line checked against a parts list. |
| B4 | **FR4 ring stiffener hole 3.4 = finished plated hole 3.4.** There is no allowance for stiffener registration (± 0.1-0.2 typical ⚠️), so the edge can intrude into the 3.4 bore while M3 has only 0.2 mm radial clearance. User.1 is strokes only: outline plus circles, no fills. Fine as a drawing; the note covers it. | flex-PTH.drl T2 3.4; README | Drill the stiffener 3.8. |
| B5 | **U501 EPAD vias open on top and tented on the bottom.** Solder wicks into the 12 Ø0.2 holes and the bottom tents trap flux gas (blow-outs, voids). The note tells the fab not to plug them. | fab-notes l. 18 | Untent on the bottom (open both sides) or ask for plugged and capped. Don't leave them half-tented. |
| B6 | **PCBWay BOM format.** The clip line "F201,F202" has qty 4 against 2 designators. PCBWay's checker counts designators and will query it. CPL F201/F202 is the fuse centroid, not the clip positions (THT, so hand or selective solder anyway). | bms-bom.csv l. 21 | For PCBWay, write "F201-A,F201-B,F202-A,F202-B" or a note column. |
| B7 | **The hand-fit table still lists U301 (WQFN-HR) as "hand: paste + hot air or plate".** That's against Chris's 12-03 rule (no WQFN by hand). It's superseded in practice but still readable as an option. | fab-notes l. 105 | Strike U301 from the hand options. |
| B8 | **K1101 "hot air or a hotplate".** A hotplate under a fully populated 213 mm 4-layer board re-melts every joint. | fab-notes l. 30 | Say hot air only (low flow, shield Q1101/Q1102). |

## NOTE
- **NextPCB parser failure (estimate):** gerbonara and KiCad read every file without error, and all three outlines close (BMS 8 segments, LED 20, flex 1029, 0 open ends).
  - The flex zip (0.56 MB) parsed. LED (3.7 MB, F_Cu 3.2 MB) and BMS (4.5 MB including two drill-map PDFs) failed.
  - NextPCB's own page said "Gerber analysis was still running" on the LED (fab-notes l. 66). That points to size or timeout, not a syntax fault.
  - Suspects: LED zone vertex count (F_Cu 3.2 MB from 38 regions); BMS F_Silk 1.4 MB of stroked text; the PDFs inside the BMS zip; LED in negative page coordinates.
  - Cheap fixes: drop the PDFs from the zip; plot the LED with the board-corner origin; coarsen the zone max-error (for example 0.01); retry.
  - Effect today: options are entered by hand and the hole density and test-point counts read 0 (price only).
- **Flex job file:** Finish none, "SolderMask" 0.01, dielectric 0.11, User.1-3 only as "Other,User". A CAM that trusts the job file sees a rigid-style 0.2 board. The README carries the truth.
  - NextPCB parsed 110.6 because the outline centreline is 110.62; the 110.7 includes the line width. Harmless.
- **Cables:**
  - Gate bypasses:
    - chk_w3 keys on the exact net names "B+" and "LOAD+": a rename skips it silently.
    - chk_tol's regex doesn't match "±5" or "+/-5".
    - chk_ring checks against a STUD table typed in the same file. It reads its own inputs (rule 2); the stud sizes came from the bluesea.com check, but node A/B M8 and the M3/M4 screws are unsourced.
    - chk_fit skips the OD check whenever the AWG is unknown.
    - W3_COPPER 35/31 is typed in, and LOAD+ copper is "to re-measure for layout A".
    - Selftest passes 8/8 on my copy, and the bom.csv output is identical.
  - Mains (C15-C17): UL1015 600 V, insulated QC, HIPOT and separation are all present.
    - The PE bond (C17, 2 × 18 AWG, 0.82 mm²) isn't checked against IEC 62368-1 protective-bonding sizing for a 15/20 A branch. 18 AWG may need the bonding test or ≥ 1.5 mm² (estimate).
    - "Insulated nylon" ring plus adhesive heat shrink over the barrel is contradictory: choose a bare ring plus heat shrink.

## Verified clean (from the files the fab receives)
- **BMS zip:** all 16 files byte-identical to fab/gerbers.
- **LED zip:** byte-identical as well.
- **Silk on exposed copper:** 0.000 mm² on BMS F, LED F and LED B (arc-correct reader).
- **J601 and other PTH ≥ 0.6:** every one has a bottom-mask opening. J601 slots are G85, 0.6 × 0.8 / 1.1 travel.
- **U501:** no paste on any of the 14 Ø0.2 holes.
- **K1101:** paste present (pre-tin, as claimed).
- **Flex coverlay:**
  - F opening at J201 is −0.16…3.99 mm from the tip, 6.5 wide.
  - Rings open at 6.9 on F.
  - B coverlay is solid. That's correct: contacts and rings are on F, stiffeners on B.
- **Job files:** BMS 4L 1.6, ENIG, black/white, 1 oz inner. LED 2L 1.6, ENIG, black.
- **NextPCB CPL xlsx:** equals the csv on every row, both boards.

## Not checked
- The real FH12 stop depth (A3).
- Real Mini-Fit housing and M8 ring dimensions (A4).
- NextPCB's flex laser tolerance and 0.10 mm etch capability (still unconfirmed by them).
- Stencil thickness and apertures for U301 against TI's drawing.
- Keystone 3517 hole size.
- PCBWay's BOM parser behaviour.
- SK6805 sourcing at PCBWay.
