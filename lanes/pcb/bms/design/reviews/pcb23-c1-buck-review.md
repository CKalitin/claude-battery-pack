# Review: BMS rev C1 5 V buck (PCB-23), U301 LMR604305 -> TPS62933DRLR

Reviewer: pcb-PCB-23-respin-review (fresh context, pcb-review skill). Date 2026-12-04.
Scope: only the rev C1 change at commit **c21c5779** (board md5 99b6d71f43d47105c6b9e6fcb45adf75), compared with c21c5779~1.
Stack-up: 4 layers, 1 oz outer and inner; F.Cu / In1 GND plane / In2 +BATT plane under the buck / B.Cu (fab-notes.md).
Criteria: TI SLUSEA4D (Aug 2022) requirements (abs max, pin table, EC table, §10, §12); buck-5v.md R1-R7; intent §4 sleep ≤ 10 µA typ; owner rules (hand-solderable, LCSC stock); in-house: NextPCB black mask web ≥ 0.127 mm, LESSONS (via arrays by calculation, min-width rules on power nets).

**Verdict: no blocker; 1 MAJOR (thermal at the rated 3 A not shown and the copper round the IC is thin for a no-pad SOT-583). The electrical design, pinout, footprint, netlist and fab set are correct. Fix M1 (vias and a corrected loss figure) before ordering, or record the accepted thermal limit in decisions.md.**

Counts: 0 BLOCKER, 1 MAJOR, 6 MINOR, 7 NOTE. 41 items judged (table at the end), 2 not judged (MP2338 datasheet not obtainable; R302 Yageo stock at LCSC not obtainable from the API).

## MAJOR

### M1. Thermal at 3 A continuous isn't shown; IC loss underestimated and the board's copper isn't the EVM's
- **Where:** U301 (239.3, 146.8), calc/buck_5v_tps62933.py "losses / thermal", buck-5v.md §C1.5 "Thermal", decisions.md B38 ("TJ ≈ 112 °C at 3 A continuous").
- **Rule:** SLUSEA4D §10.2.2.11: TJ ≤ 150 °C; TSD 165 °C typ (§8.5). §8.4 note 3: RθJA_EVM 60.2 °C/W is measured on TI's **2-layer, 2 oz** EVM; the JEDEC 112.2 °C/W "can not be used for design". R4 (Chris 2026-11-27): up to 3 A continuous. The LED load (2 A at the 10 W cap) plus 0.45 A logic can run for minutes, so 2.45 A is a continuous case, not a peak.
- **Loss is low:** the script models 0.87 W at 3 A / 14.6 V with an assumed 10 ns edge. TI's own measured curve (Fig 8-19, 3.3 V out, 1.2 MHz, VIN 12 V, 3 A) shows ≈ 89.5 % efficiency, so the total loss is ≈ 1.16 W. That leaves about 1.0 W in the IC after the inductor. At 5 V out from 14.6 V, with RDS(on) read from Fig 8-3/8-4 at TJ ≈ 125 °C (HS ≈ 110 mΩ, LS ≈ 42 mΩ): conduction 0.59 W plus switching/gate ≈ 0.6 W, so **≈ 1.2 W** (38 % above the script). At 2.45 A it is ≈ 0.88 W.
- **The board isn't the EVM:** the package has no exposed pad, so its heat leaves through the pins. Here:
  - VIN (pin 3) has one 0.28 mm × 1.5 mm track to C301;
  - GND (pin 4) is in the F.Cu pour, with only 2 GND vias within 2 mm: (238.55, 148.75) and (237.0, 149.19);
  - the pin-1 GND island (237.95-239.57, 145.13-146.30, 1.35 mm²) reaches the rest of GND only through the 0.2 mm RT track under the body;
  - one +BATT via near the IC (235.75, 145.2), where rev C had three.
- **TJ at 60 °C board air** (TA as in rev C buck-5v.md §5):

  | Load | IC loss | TJ, EVM RθJA 60.2 | TJ, JEDEC 112.2 (pessimistic bound) |
  |---|---|---|---|
  | 3.0 A (R4) | ≈ 1.2 W | 132 °C | 195 °C |
  | 2.45 A (LEDs at cap, continuous) | ≈ 0.88 W | 113 °C | 159 °C |
  | 1.2 A (typ) | ≈ 0.35 W | 81 °C | 99 °C |

  The truth lies between the columns. At the pessimistic bound, 3 A runs about 30 °C over TSD and 2.45 A about 9 °C over the 150 °C limit. Neither is shown to pass, and the "112 °C" in B38 is not a bound.
- **Fix (cheap, same layout):**
  1. Add GND vias (0.3/0.6, as the board's other GND vias) in the F.Cu pour next to pin 4: at least 3 within 1.5 mm of the pad, wherever DRC allows (the pour between (237.4…239.4, 147.9…148.6) has room).
  2. Add 2 GND vias in the pin-1 island (e.g. near (238.4, 145.55) and (239.1, 145.45), checked against R301.1 / EN by DRC). They also tie RT/pin 1 to the plane.
  3. Restore a second +BATT via next to (235.75, 145.2). Per LESSONS, one via on a power net: the DC input is 1.67 A at 10 V / 3 A.
  4. If the room allows, widen the VIN track to ≥ 0.5 mm once it leaves the pad.
  5. Replace the loss model in the script with TI's measured efficiency (Fig 8-19, or WEBENCH at 14.6 V → 5 V, 1.2 MHz). Restate TJ as a range (EVM to JEDEC) in buck-5v.md §C1.5 and B38.
  6. Keep the bench item: case temperature at 2.5 A and 3 A in the closed box. TI's "TPS62933 Thermal Performance with SOT583 Package" report (cited in §10.2.2.8, not yet read) gives RθJA against copper area; read it to size the copper.
- **To do:** fix 1-5, or record in decisions.md that 3 A continuous is not supported above some TA. The designer decides; only Chris accepts a reduced R4.

## MINOR

### m1. R302 MPN may not be stocked where NextPCB buys
- **Where:** fab/bms-bom.csv line 35 (R302, Yageo RC0603FR-0752K3L).
- **Evidence:**
  - buck-5v.md §C1.7 itself names the LCSC equivalent as UNI-ROYAL 0603WAF5232T5E (C23198, 180,700 in stock, LCSC API 2026-12-04).
  - The Yageo part's LCSC listing could not be found (search API unavailable).
  - PCB-19 already hit a 12-20-day delay on non-stocked Yageo/Vishay resistors at NextPCB, and lead time is the reason for rev C1.
- **Fix:** put an LCSC-stocked 52.3k 1 % 0603 on the BOM, or mark the line "equivalent allowed: 52.3 kΩ 1 % 0603 thick film". To do.

### m2. fab-notes.md rev C1 header has a placeholder instead of the board md5
- **Where:** hw/fab-notes.md line 3: "board md5 **BOARD_MD5**". The actual md5 is 99b6d71f43d47105c6b9e6fcb45adf75.
- **Effect:** the release header can't tie the files to a board. release_check.py doesn't test this line, so it passed.
- **Fix:** fill it in, and the zip md5 too. Optionally make release_check fail on "BOARD_MD5". To do.

### m3. Paste on the lengthened pads is 45 % longer than TI's stencil
- **Where:** bms.pretty/SOT-583-8_HandSolder.kicad_mod: pads 0.97 × 0.28 with F.Paste on the full pad.
- **Rule:** TI DRL0008A stencil (4224486/G p.3) is 0.67 × 0.30 at 0.1 mm.
- **Effect:**
  - paste area is 0.272 mm², against TI's 0.201 mm² (+35 %);
  - 0.5 mm of it lies beyond the lead toe (lead tip ≤ 0.85 mm from centre, pad end 1.375 mm);
  - risk: solder balls, or a bridge across the 0.22 mm copper gaps, at 0.5 mm pitch.
- **Fix:** keep the long copper (it's for the iron) but limit the paste to the inner 0.67 mm, i.e. TI's footprint (x from ±0.405 to ±1.075), for example with a separate paste-only pad or a negative paste margin on the outer end. To do if cheap.

### m4. Total +5V output capacitance is about 2× TI's typical figure and its loop isn't checked
- **Where:** the +5V net carries C305, C306 and C1202 (U1201's input), 3 × 22 µF 16 V 1206, so about 42 µF effective at 5 V. The script counts only 28 µF.
- **Rule:** §10.2.2.8. Table 10-2 gives 20 µF typical / 10 µF minimum for 5 V at 1.2 MHz. "Large values of output capacitance can adversely affect the start-up behavior … as well as the loop stability. … careful study of start-up at full load and loop stability must be performed."
- **Effect:** lower crossover and slower transient response. Start-up is fine: 42 µF × 5 V / 5.8 ms = 36 mA.
- **Fix:**
  - count C1202 in the script;
  - read the SOT583 thermal/COUT application report for the maximum COUT;
  - add a bring-up row: load step 0.5 to 2.5 A, and a Bode plot if possible.

  To do.

### m5. The load-transient budget doesn't fit inside R5 at the DC corner
- **Where:** calc: worst DC VOUT is 4.795 V. Eq 21 is sized for a 250 mV deviation at a 1.5 A step.
- **Effect:** 4.795 − 0.25 = 4.545 V, which is 155 mV under R5's 4.7 V (Tesla shunt). The DC corner leaves only 95 mV for transients.
- **In practice:** the LED step comes through U1201's soft-start, so the real step is slower, and 28-42 µF beats the Eq 21 minimum.
- **Fix:** size Eq 21 for a 95 mV deviation, or state the real step and its slew in the script. Bench row as in m4.

### m5b. Sheet 3 readability
- **Where:** render/schematic.pdf p.3.
  - R302's value "52.3k" runs into the C305 symbol.
  - C307's "47n 50V" sits on the SS wire.
- **Fix:** move the two value fields (s03_power.py). Cheap.

## NOTE
- **N1. Shutdown current figure.** Fig 8-2 reads ≈ 2.2 µA at 25 °C and ≈ 2.35 µA at 60 °C (VIN 12 V), not 2.0. That puts the board sleep at ≈ 6.1-6.3 µA typical, still under the 10 µA typical target (intent §4). R2 (≤ 2 µA guaranteed) came from the team lead, not Chris, and B38 records the relaxation. Nothing to do beyond the bench measurement already listed.
- **N2. Candidate search.**
  - Also checked: TPS54302 (SOT-23-6, LCSC 61,689; SLVSDG6C IOFF 2 µA typ, no max) and TPS54308 (2 µA typ, FCCM). Neither beats TPS62933, and neither is in the table.
  - MP2338GTL: datasheet not obtainable here, so not judged. The author also didn't read it.
  - I found no leaded, stocked 3 A part with a guaranteed ≤ 2 µA maximum other than SY8303 (its 25 °C-only preliminary datasheet was rejected, and I agree).
  - No better part was missed. Optionally add TPS54302 to §C1.2 as "same typ-only shutdown, 400 kHz, bigger L".
- **N3. CPL rotation.** U301 is at 0° with pin 1 top-left, the same as KiCad's standard SOT-583-8 and its 3D model (IPC-7351 zero). NextPCB will see a custom footprint name, so its operator sets the rotation from the drawing. fab-notes lists "U301 pin 1" in the polarity checks, and the pin-1 triangle is outside the body at (−0.9, −1.3) local. Ask for the DFM placement image and check pin 1 there.
- **N4. FB sense point moved.** In rev C it was at the output caps; now it is at the +5V via (245.2, 146.9) on the D302 feed, about 10 mm from C305/C306 along 0.8 mm B.Cu. That path carries only the LDO current, so the shift is a few mV. Fine; a separate VOUT trace to R302 as §12.1 asks.
- **N5. Necks below the net class.**
  - SW leaves pin 5 at 0.28 mm for 0.45 mm (class PWR_2A, 0.8).
  - VIN leaves pin 3 at 0.28 mm for 1.36 mm (class PWR_05A, 0.4).
  - The pad width (0.28) limits both. 1 oz: ≈ 1.6 and 4.9 squares ≈ 0.8 and 2.5 mΩ, 7 and 11 mW at 3 A RMS / 2.1 A RMS.
  - No `track_width (min …)` rule exists for these nets (LESSONS). Acceptable as drawn; widening VIN is covered by M1.
- **N6. FB and SS tracks are 0.2 mm.** §12.1 recommends > 10 mil (0.254 mm) "for heat dissipation" only. No electrical effect.
- **N7. Input bulk cap placement.** C301 (100 nF) sits at the pins (loop ≈ 1.8 × 0.8 mm), as §12.1 asks. C302 (4.7 µF) is 4 mm from pin 3, and C303 is reached only through via (230.0, 146.03) and the In2 plane. The same topology as rev C. TI recommends 10 µF typ at the pins; we have 3.3 µF effective close by. VIN ripple at 3 A is 95 mV with both caps or 190 mV with C302 alone, well inside the headroom from 24.4 V to the 32 V abs max. Nothing to do.

## What was checked (judged items)
| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Pinout 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB vs Table 7-1 (SS variant, not P/O) | PASS | netlist export; SLUSEA4D p.3-4 |
| 2 | RT to GND → 1.2 MHz (1.0-1.35) | PASS | §8.5 |
| 3 | VIN abs max 32 V vs 24.4 V TVS clamp; rec 30 V | PASS, 7.6 V margin | §8.1, §8.3 |
| 4 | SW 32 V DC, 33 V < 10 ns | PASS | §8.1 |
| 5 | EN abs 6 V, rec 5.5 V: 3.0 V on; 4.55 V if REG1 set to 5 V | PASS | §8.1/8.3 |
| 6 | EN on 3.0 V > 1.28 V max rise | PASS | §8.5 |
| 7 | EN off: Ip 0.7 µA × 100k = 70 mV (script's 210 mV with Ih is conservative) < 1.1 V | PASS | §8.5 |
| 8 | BST 100 nF 50 V X7R (≥ 16 V, X5R+) | PASS | §10.2.2.5 |
| 9 | SS 47 nF ≥ 6.8 nF; tSS 5.8-8.4 ms | PASS (recomputed) | Eq 6, ISS 4.5-6.5 µA |
| 10 | FB/BST/SS/RT abs 6 V | PASS (all ≤ 5.5 V nodes) | §8.1 |
| 11 | VOUT 4.984 nominal, 4.795-5.178 V worst (VFB 784-816 mV, 1 %, IFB 0.15 µA) | PASS, 95 mV above 4.7 V | recomputed |
| 12 | tON min: 152 ns at 24.4 V / 1.35 MHz (143 ns with +6 % spread) > 70 ns | PASS | §8.5, fspread |
| 13 | tOFF min: 370 ns at 10 V > 140 ns | PASS | §8.5 |
| 14 | Ripple 0.63-1.00 A p-p (K 0.21-0.33); worst 1.51 A | PASS | Eq 15 |
| 15 | L Isat 8 A typ (−20 % L) vs IHS_LIMIT max 5.8 A; Irms 5 A vs 3.01 A | PASS | SRP5030TA datasheet; §10.2.2.7 |
| 16 | IHS_LIMIT min 4.2 A > IL peak 3.42 A; valley 2.9 A min → 3.22 A DC at 10 V | PASS, 7 % | §8.5 |
| 17 | COUT ≥ Table 10-2 min 10 µF eff, ≥ Eq 21 15.1 µF | PASS (m4: upper side not studied) | Table 10-2 |
| 18 | CIN ripple 95 mV, RMS 1.5 A over two 1206 | PASS | Eq 22-23 |
| 19 | Thermal at 3 A / 2.45 A continuous | **FAIL to show** (M1) | §8.4, Fig 8-19 |
| 20 | Sleep: typ 2.2-2.35 µA, board ≈ 6.2 µA typ ≤ 10 | PASS typ; no max exists | Fig 8-2 (N1) |
| 21 | Footprint vs DRL0008A: pitch 0.5, pad centres ±0.89 (TI ±0.74 +0.15), inner edge 0.405 = TI, outer 1.375 = TI +0.3 | PASS | 4224486/G p.2 |
| 22 | Pin numbering CCW, pin 1 top-left, same as KiCad SOT-583-8 and its 3D model | PASS | /usr/share/kicad … SOT-583-8.kicad_mod |
| 23 | Pad width 0.28 vs lead 0.17-0.27; copper gap 0.22 | PASS | drawing p.1 |
| 24 | Mask web 0.5 − 0.28 − 2 × 0.03 = 0.16 ≥ 0.127; Gerber check 0 below 0.127 | PASS | release_check §4 |
| 25 | Paste | MINOR (m3) | |
| 26 | Courtyard ±1.63 × ±1.30 (0.255 beyond pads, 0.2 beyond body) | PASS | |
| 27 | Silk: pin-1 mark outside body, refs beside parts, no silk on pads | PASS | render of F.SilkS/F.Cu crop; DRC 0 silk warnings |
| 28 | Via in pad near U301 | PASS, none (release_check: U501 only) | |
| 29 | Input HF loop C301 at pins | PASS (N7 for bulk) | layout render |
| 30 | SW copper short, away from FB | PASS | layout render |
| 31 | BST loop short, ≥ 10 mil | PASS (0.28 mm) | |
| 32 | FB divider at the pin, separate VOUT trace, In1 GND under | PASS | |
| 33 | RT/SS near the IC | PASS | |
| 34 | GND pins full-connected to pour | PASS (pin 4 ≈ 1.5 mm-wide pour connection; pin 1 island, M1) | zone fill check |
| 35 | DRC `--severity-all --schematic-parity --refill-zones` on a copy | PASS: 0 errors, 0 unconnected, 0 parity, 3 old lib_footprint_mismatch warnings (J206, J203, U501) | scratch drc.json |
| 36 | DRU: removed RAK0009A rules unused; no remaining U301 exceptions | PASS | diff |
| 37 | Net-class pattern Net-(U301-BST) matches the net name | PASS | netlist |
| 38 | Netlist diff vs c21c5779~1: only U301 pins, R302, R303, C307, C304 net rename | PASS | scratch netp.py |
| 39 | Board diff outside x 228-250, y 140-160: 0 track/via changes, zones identical, only the rev text | PASS | scratch diff |
| 40 | BOM/CPL rows U301, R302, R303, C307 (xlsx = csv); CPL frame offset consistent (x − 99.95, 165.05 − y) | PASS (m1 sourcing, N3 rotation) | release_check PASS 180/67 |
| 41 | LCSC stock TPS62933DRLR C3200405: 21,455 at USD 0.473 | PASS | LCSC API 2026-12-04 ~20:15 UTC |

Not judged: MP2338 shutdown spec (datasheet not downloadable); LCSC stock of Yageo RC0603FR-0752K3L (search API unavailable).

## Pass 2 (2026-12-04, commit 5ff8c536, board md5 4b18438b7da2b60c6a36a3d9bdf6e45b)
Scope: only the fixes for M1, m1-m5b. I re-checked each on the artifacts myself, not from the fix notes.

**Verdict pass 2: no BLOCKER or MAJOR remains.** M1 is closed as a board issue: copper added and the limit recorded in B38. One owner/firmware follow-up is left (P2-1). It is not a board defect.

| Finding | Check done | Result |
|---|---|---|
| M1 copper | Read from the board: GND vias 0.3/0.6 at (239.2, 148.2), (238.65, 148.85), (237.85, 148.95) beside pin 4 in the F.Cu pour; (238.6, 145.45) in the pin-1 island, joined by a 0.28 mm stub; under-body pin 1-4 link now 0.3 mm (0.255 mm to the signal pads, above the 0.2 rule); +BATT vias at (235.75, 145.2) and (236.5, 145.5). Zone render checked | PASS |
| M1 loss / TJ | calc .out: 1.19 W at 3 A → 131-193 °C; 0.88 W at 2.45 A → 113-159 °C; 0.33 W at 1.2 A → 80-97 °C. Matches my estimate (≈ 1.2 / 0.88 W) | PASS |
| M1 limit | B38 and buck-5v.md §C1.7: "3 A continuous at 60 °C board air is not shown", bench at 2.5 A and 3 A, LED continuous at the 5 W default until then | Recorded (see P2-1) |
| m1 | bms-bom.csv and NextPCB xlsx R302 = UNI-ROYAL 0603WAF5232T5E; LCSC C23198 180,700 in stock (API, 2026-12-04) | PASS |
| m2 | fab-notes.md header md5 4b18438b… = md5sum of bms.kicad_pcb | PASS |
| m3 | Footprint: copper pads F.Cu+F.Mask only, separate F.Paste pads 0.67 × 0.28 at ±0.74, i.e. TI's stencil span 0.405-1.075. In the regenerated zip's F_Paste Gerber, the 8 U301 flashes are 0.67 × 0.28 at x 138.61 / 140.09 | PASS |
| m4 / m5 | calc: +5V ≈ 42 µF eff, flagged for bench; 1.5 A step dip ≈ 90 mV → 4.705 V vs 4.7 V (5 mV margin, assumes the step stays slow), bench item | PASS as bench items |
| m5b | Sheet 3 at 300 dpi: R302 "52.3k" and C307 "47n 50V" are clear of other symbols and wires | PASS |
| DRC on a copy | `--severity-all --schematic-parity --refill-zones`: 0 errors, 0 unconnected, 0 parity; 3 known lib_footprint_mismatch warnings (J206, J203, U501) | PASS |
| release_check bms | PASS: 67 BOM lines, 180 CPL rows, mask webs 0 below 0.127, copper 0 below 0.2, holes 0 below 0.25 | PASS |

**P2-1 (NOTE, owner and firmware follow-up):**
- R4 ("up to 3 A continuous") is Chris's requirement (2026-11-27). The board now meets it only for bursts until the bench test passes.
- B38 calls the limit "accepted", but only Chris can accept a reduced R4. Put it to him in the PCB-23 issue, or let the bench result settle it.
- The "LED continuous at 5 W default" safeguard isn't in any firmware yet: `bms/fw` has only `selftest/`. Add it to the firmware requirements so it isn't lost.

**P2-2 (NOTE):**
- `bms-gerbers.zip` is gitignored, so commit 5ff8c536 doesn't contain it.
- The copy on disk (md5 b0681510…, 20:24) is the one regenerated from board 4b18438b.
- Upload that file, not an older download.
