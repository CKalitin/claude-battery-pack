# BMS board rev C1: fab and assembly notes (PCBWay / NextPCB turnkey PCBA)

**Rev C1 (2026-12-04, PCB-23; Chris: "I wouldn't mind a respin to delete the WQFN"):** board md5 **4b18438b7da2b60c6a36a3d9bdf6e45b** (see the release block below for the file md5s). Only the 5 V buck changed: **U301 LMR604305SBRAKRQ1 (WQFN-HR-9, 7-18 days at NextPCB) -> TI TPS62933DRLR (SOT-583, leaded, LCSC C3200405, in stock)**, on a hand-solderable land (`bms:SOT-583-8_HandSolder`: TI DRL0008A pads lengthened 0.3 mm outward, 0.28 wide, mask margin 0.03). New: **R303** 10k (FB bottom) and **C307** 47n (soft start); **R302** is now 52.3k (FB top, was the 33k RT resistor). RT is tied to GND (1.2 MHz). L301, C301-C306, R301, R307 unchanged parts; C301, C304, R301, R302 moved a little. Board text "BMS rev C1 2026-12". Design: `../design/parts/buck-5v.md` §C1, values by `../design/calc/buck_5v_tps62933.py`. **Every cart item holding rev C files (md5 d58df629) is superseded by this set.** Everything below is rev C text, updated where U301 matters.

Board `bms.kicad_pcb` md5 **d58df629f6736d71e1016774b4d4643e** (2026-12-03 ~09:05 UTC, adversarial DFM fixes: U501 EPAD vias open on the bottom mask too (B_Mask +12 openings, B_Silkscreen clipped there); zip without drill-map PDFs (zip md5 3e4aad63); clip BOM line text "2 clips per fuse"; every other Gerber identical. Before that md5 1adaebb3 (2026-12-03, rigid DFM fixes: mask margin on U401/J201/J601, silk ≥ 0.15 mm; **copper, paste, drills and outline Gerbers identical to 0ddd1e54**; fuses loose, clips on the BOM; `gen/release_check.py` passes). Before that: md5 0ddd1e5450ad07381b7142bd4b829251 (2026-12-03: rev C plus PCB-19, K1101 DNP and R1309/R1310 Yageo; copper and Gerbers unchanged from 71ce37f2). Before that: md5 71ce37f2001a6b5575e4ba89a00e4802, rev C, 2026-12-01: layout A (J203, J204, J205 and R911 moved, LED and coil nets re-routed; reviewed on 881f18ce, which differs only in the rev C silk text), black mask, 0 errors; CPL differs from the previous set in those four parts only, BOM unchanged. **Every cart item (PCBWay, NextPCB, JLCPCB) holds the superseded rev B board: don't order those.** Rules added to the .dru and proven with planted faults (`gen/pass5`).

Earlier: Board `bms.kicad_pcb` md5 **066c80a9109cc66e0483746f0493488e** (2026-12-01: on-board fuses F201/F202, review passes 8 and 9; supersedes 38a41502 and every file at PCBWay/NextPCB). Fab files regenerated from this md5 (main-battery GO, 2026-12-01).

Earlier: Board `bms.kicad_pcb` md5 38a4150200f851b8edc59ca34a09aced (2026-12-01: 52 ground vias added to fill empty pockets and double-tie small ground islands, `gen/islands.py`, Chris; nothing else changed from 7a54acfe62cb41c3bfd69da63af60370). **PCBWay: new item PW-board7 + PW-asm8 holds the 38a41502 files (2026-12-01, under review); the old PW-board5 is still in the cart with the 7a54acfe files: do not order it. NextPCB still holds the old files.** Fab files (2026-12-01, `gen/fab.py`, which works on a copy). **Quotes only: no order without Chris.** Reviews: docs/reviews/chris-review-pass3, 4 and 6. Copper is the board file's only: `floor.py` and `route.py` no longer reproduce it (gen/pass4/README.md).

## Board
| Item | Value |
|---|---|
| Size | 213.4 × 65 mm, 1.6 mm, corners r 1.5 (the Gerber job says 213.5 × 65.1, with the outline line width) |
| Layers | 4: F.Cu / In1 GND plane / In2 GND (left) and +BATT (right, with a finger to the AFE) / B.Cu |
| Copper | 1 oz outer, **1 oz inner: required** (pass 9 N2: at 0.5 oz the BATT_IN neck by J203.5 melts at about the same I2t as F201). State it on every quote |
| Material | FR-4 TG150+ |
| Min track / space | 0.20 / 0.20 mm (USB pegs 0.15; rev C1 removed U301's 0.12 mm land-pattern gap) |
| Drills | 0.3 mm vias (453), 0.4 (26). **0.2 mm: 2 vias (BQ_MOSI at R509, one other) and the 12 holes of the ESP32 pad**: check the price step |
| Vias in pads | **U501 only: 12 Ø0.2 mm thermal vias in the ESP32 EPAD (pad 41)**, stock KiCad footprint, open on top inside the mask opening with a 3×3 paste grid between them, **and open on the bottom (B.Mask opening per via, 2026-12-03, adversarial DFM B5: a via open on top and tented below traps flux gas and blows out)**. Intentional: **do not plug, fill or tent them**. No other via in a pad (gate 0). Other vias tented both sides |
| Finish, colours | ENIG; **plain black** mask, white silk (Chris 2026-11-30) |
| Mask web | **≥ 0.127 mm everywhere (Gerber-measured 2026-12-03, rigid DFM fix).** U401, J201 mask margin 0.03 mm and J601 0.02 mm (was the board's 0.05), so their webs are 0.16 mm (were 0.12 and 0.10); rev C1 U301 (SOT-583, 0.5 mm pitch) pads 0.28 wide with margin 0.03: web 0.16 mm. Webs still under 0.152 mm, all ≥ 0.127 (NextPCB black minimum): Q401 SOT-89 0.1385 (2), U701 0.15 (12), U1201 0.15 (14). Order note: "keep mask webs as drawn" |
| Thermal spokes | outer GND pours, 0.5 mm (1.0 on plated-through), full on Q802, U301, U501, U303, U1201, TVS, J202.5 |
| H201 | plated M3, CHASSIS, no mask on both pads; copper-free r 4.5. H202-H204 unplated |
| Silk | "BMS rev C1 2026-12", 180 references; **line and text width ≥ 0.15 mm** (2026-12-03), except 6 J205 outline strokes at 0.12 mm by the board edge (0.15 would break the silk-to-edge rule) |
| Fiducials | 3 global |
| Impedance control | none |
| Quantity | 5 assembled |

## Assembly
- Top side only, SMT first, then through-hole: J202-J208 (Mini-Fit Jr 5569, tin, pegs) and R911 (body 1-2 mm above the board). J601 and U501 are listed SMD; J601's shell legs are through-hole.
- **K1101 is DNP** (Chris fits it by hand, **with an iron since 29 Dec 2026**, method in `../design/parts/inverter-remote.md`; never a hotplate: under a populated 213 mm 4-layer board it re-melts every joint, adversarial DFM B8; see PCB-19). **Its 10 pads keep their paste on purpose**: the reflowed domes pre-tin them for the hot-air fit (DFM review #4/#10). U501: MSL 3 (bake per J-STD-033 if its floor life is exceeded).
- **182 placements, 67 BOM lines** (rev C1, 2026-12-04: +R303, +C307; R302 33k -> 52.3k is a new line; +R1205 100k and +C1206 10n for LED current telemetry LED_IMON -> GPIO5, PCB-23, both on existing lines), every line with an MPN. F201/F202 are one BOM line: **Keystone 3517 clips, 4 pcs, through-hole, soldered**; the glass fuses 0001.2511 (F201) and 0001.2507 (F202) are **not assembled**: supplied loose (`fab/bms-loose.csv`), Chris pushes them in. DNP: K1101 only. Not parts: TP*, H*, FID*, SG1301 (copper gap, no paste). **Assembler files (2026-12-04, PCB-23): J202–J208, F201/F202 clips and Q1001/Q1002/Q1101/Q1102 are left out of the NextPCB BOM/CPL (169 placements, 61 lines) and listed in `fab/bms-loose.csv` for Chris to hand-fit.**
- THT joints on solid pours: J202.5 (all 4 layers full), F201.1 and J203.2 (F.Cu + In2 full): **preheat** (or selective solder) for hole fill.
- CPL origin: outer edge of the board's lower-left corner, same as Gerbers and drills, KiCad rotations.
- Polarity to check against `bms-assembly.pdf`: D301, D302, D303, D902, D1201 (SMA); D401, D402, D404, D801, D1001 (SOT-23); D802, D1002 (SOD-123); U401 pin 1; U301 pin 1 (SOT-583, rev C1); J201 (contacts down).
- U601 USBLC6-2SC6: HXY alternative accepted (PCB-23, 2026-12-04).

## Release claims (checked by `gen/release_check.py bms`)
- Placements: 169 (assembler files; 13 hand-fit parts left off, PCB-23; +R1205, +C1206 LED_IMON)
- BOM lines: 61
- DNP: K1101 (paste kept on its pads: pre-tin for the hot-air fit)
- Vias in pads: U501 (12 Ø0.2 thermal vias in the EPAD, intentional, do not plug)
- Rails: 5 mm on both long edges (or the fab's own rails)

## Order notes for the re-upload (2026-12-03, rigid DFM review; paste into the special-request box of the board and the assembly item)
- Panel: add 5 mm breakaway rails on both long (213.4 mm) edges, with fiducials, or use your own rails: copper reaches 0.30 mm from the edge and J601's pads are 2.3 mm from it.
- Solder mask: black. Keep the mask webs as drawn (smallest 0.1385 mm, all ≥ 0.127 mm); do not gang-open fine-pitch pads.
- U301 (TI TPS62933DRLR, SOT-583): pads are drawn 0.3 mm longer than TI's land pattern on purpose (hand rework); keep as drawn.
- J601 (GCT USB4105-GF-A): shell-leg annular ring 0.20 mm and peg NPTH 0.196 mm from GND pads: GCT's land pattern, keep as drawn.
- U501 EPAD: 12 Ø0.2 mm thermal vias in the pad are intentional and open on both sides (top and bottom solder mask open); do not plug, fill or tent them.
- U501 (Espressif ESP32-S3-WROOM-1U) is MSL 3: keep it dry-packed until assembly and bake it per J-STD-033 if its floor life (168 h at ≤ 30 °C / 60 % RH) is exceeded.
- Through-hole joints on solid copper pours (J202 pin 5, F201 pin 1, J203 pin 2): please preheat or selective-solder for full hole fill.
- K1101 is DNP: do not place it, but print paste on its pads (we pre-tin them and fit the relay by hand).
- F201/F202: solder the Keystone 3517 clips, 2 clips per fuse (4 pcs for the 2 designators; the CPL gives one centroid per fuse, the clip pair sits on its two pads), end stops outward. The 5×20 glass fuses are not part of this assembly; we fit them ourselves.
- No substitutes.

## Hand-soldering at home: cut every tail to 0.7 mm (2026-12-24, agreed with main-battery)
Do this after J202-J208 and the F201/F202 clips are soldered, and **before the board goes on its posts** (it can't be reached afterwards).
1. Cut every conducting tail on the underside, R911's two wires included (PCBWay solders R911; its cut length isn't specified).
2. Touch each cut joint again with the iron, so the cut doesn't leave a cracked joint.
3. Check with a gauge: **0.7 mm maximum below the board, solder cone included**, on every pin.
- Why: the inverter goes up 3.0 mm on spacers, so its earthed cover is 8.0 mm under the board. 0.7 mm leaves 7.3 mm against the 7 mm copper-to-chassis rule. Uncut tails (Mini-Fit 2.0 nominal, 2.76 worst; 3517 clips 2.0) would leave 5.2 mm.
- The Mini-Fit pegs are nylon and stay. J601's stakes (0.95 mm) don't come through the 1.6 mm board. No parts on the underside.
- No change to the PCBWay order. ⚠️ Not yet tried on a real board; the spacers aren't modelled yet, so main-battery may still change the height.

## Before ordering
- DRC (refilled, all severities, parity) 0 errors, 0 unconnected, 0 parity, **3 known warnings (lib_footprint_mismatch on J203, J206 and U501; U501 from its local via-mask edit)**: J203 and J206 Mini-Fit 5569-06A2 footprints differ from KiCad's current library copy (board copy kept on purpose; present before the 2026-12-03 changes). `gen/release_check.py bms` passes (BOM/CPL/xlsx, CPL vs board, DNP and paste, Gerber mask webs and copper gaps, hole to copper, the claims below); ERC 0 errors, 1 pin_to_pin warning (U401.38); netlist diff against e08fe8f2: only the X2 and REG1 edits.
- **Not bounded or bench-only:** design/bench-checks.md (interlock first; OTP is mandatory before the coil can close; IMD calibration).
- J209 (box NTC connector) is out, confirmed by Chris (via ops, 2026-11-30).
- Known, accepted: REG1 0.586 mm from +BATT, DDSG 0.326 mm from REG2 at U401, C1203 without its own via, J601 0.55 mm inside the edge, PRE_PUMP and LED_DATA adjacent.
- Antenna: U.FL at pack (19.6, 11.3): buy a pigtail ≥ 250 mm.

## Quotes (5 assembled, USD, before shipping, duty and tax; no order placed, nothing in a cart)
| | Rev A (2026-11-30) | Rev B, NextPCB firm (2026-11-30, files of md5 7a54acfe) |
|---|---|---|
| Boards | 202.66 | 124.04 |
| Parts | 322.94 (77/77) | 309.64 (66/66 matched) |
| Assembly | 462.10 | 444.51 (setup 50, material 20, assembly 258.28, operation 116.23) |
| Subtotal | 987.70 | 878.19 |
| After the 200 promo | **787.70** | **678.19** |
| Time | 19-29 working days | 19-29 working days |

**Superseded (pass 9 N2: 1 oz inner is required; do not re-use this option set):** Options: TG150, 1.6 mm, plain black, white silk, 1 oz outer, 0.5 oz inner, ENIG 1 u", 0.2 mm drill, tented, 4/4 mil (the form set this from the file's 0.125 mm land-pattern gap inside U301), cross-outs accepted. Rev A's options were not recorded, so part of the difference is options. Longest leads: K1101 12-20 working days, others up to 7-18. Sponsorship: not on the form; nothing was sent to [NextPCB sponsor contact].
PCBWay rev B, calculator only (2026-11-30, no files uploaded, "final price subject to review"): boards 117.70 + assembly 160.01, member -2.78, shipping 28.95 fully discounted: **274.93 USD + parts** (0.5 oz inner not checked in this quote: re-quote at 1 oz inner) (rev A 283.62 + parts). Entered 213.4 x 65, 66 unique, 169 SMD, 4 BGA/QFP, 8 through-hole; other options as left from rev A. **Submitted for review 2026-11-30** (ops go-ahead; Chris put the attestation under ops): saved to cart as PW-board5 (board) and its assembly item, export/content note agreed, Gerbers, BOM and CPL of md5 7a54acfe uploaded. Status "Under Review (2)", Awaiting Payment 0, no checkout, no payment. PCBWay says 1-2 days; the parts price comes with that. Inner copper 1 oz and S1000H TG150 there, against 0.5 oz and "Random" TG150 at NextPCB.

## Mounting hardware (main-battery, 2026-11-30; board unchanged)
Posts under the board: **nylon** M3 hex, 5.0 AF. Top screws at H202, H203, H204: **nylon M3×10, no washer, head Ø5.6 (r 2.8)**. H201 alone is metal with its ring lug. **Do not fit steel screws or washers at H202-H204:** copper (+BATT on In2 at H202 and H204, GND elsewhere) starts 3.5 mm from the hole centre; **unfused BATT_IN (F.Cu) is 3.75 mm and LOAD_IN (B.Cu) 4.05 mm from H202's centre, so a 7 mm steel washer would sit 0.25 mm from unfused pack +: nylon only.** Rev C: 4.0 mm copper keep-out at all four holes.

## Fuses (F201, F202)
Solder two Keystone 3517 clips per fuse (BOM line "F201,F202 / 3517", 4 pcs; the CPL keeps one centroid per fuse footprint, for the clip pair), end stops outward. The fuses (0001.2511 in F201, 0001.2507 in F202) are not in the assembled BOM since 2026-12-03 (`bms-loose.csv`): supplied loose and pushed into the clips by hand: do not solder them.

**PCBWay, board md5 066c80a9 (2026-12-01):** new cart item **PW-board9** (boards) and **PW-asm10** (assembly), files uploaded (gerbers, BOM, CPL, assembly drawing), state "Being reviewed" / "Subject to audit". Options read back: 4 layers, 213.4 x 65, 1.6 mm, S1000H TG150, 4/4 mil, 0.2 mm hole, black, white print, ENIG 1 u", tented, 1 oz outer, 1 oz inner, layers F/In1/In2/B, qty 5; turnkey, top side, 69 unique, 169 SMD, 4 BGA/QFP, 12 through-hole, no substitutes, 3517 clip note. Boards 117.70 + assembly 163.05 - 2.81 member, shipping 28.95 fully discounted = **277.94 USD before parts**, boards 4-5 days, assembly time not shown, review 1-2 days. Items PW-board7/PW-asm8 and PW-board5/PW-asm6 hold old files: do not order. Nothing ordered.

**2 assembled of 5 boards (2026-12-01, files of md5 066c80a9, live calculators, nothing saved to a cart, nothing ordered), USD:**
- **PCBWay 203.64 before parts**, DHL shipping included (28.95, discounted to 0): boards 117.70 (5) + assembly 88.00 (2, 44.00 each; 163.05 for 5) - 2.06 member. Boards 4-5 days, assembly time not shown, no duty or VAT, "final price subject to our review". Options read back as PW-board9: 4 layers, 213.4 x 65, 1.6, S1000H TG150, 4/4 mil, 0.2 mm, black, white, ENIG 1 u", tented, 1 oz / 1 oz; turnkey, top, no substitutes, 69 unique, 169 SMD, 4 BGA/QFP, 12 through-hole. Layer names left blank, no clip note (calculator only). Cart read the same day: PW-board9 "Pass, Payment"; PW-asm10 (qty 5) still "Subject to audit", components 0.00, no assembly time.
- **NextPCB 777.21 list, 577.21 after the 200 promo, parts included except 2 lines, before shipping:** boards 151.16 (5) + parts 171.66 (2 sets, 67/69 matched) + SMT 454.39 (setup 50, material 20, assembly 265.09, operation 119.30). 19-29 working days; longest J601 12-20. Pending (they price by hand): F201 0001.2511 and the 3517 clips. BOM qty 4 kept for 3517 ("Follow BOM file"). Read back: 4 layers, TG150(Random), 1.6, black, white, 1 oz / 1 oz, 4/4 mil, 0.2 mm, tented, ENIG 1 u", single-sided. Form defaults left: depanelization yes, cross-outs accepted.
- **JLCPCB not priced: the BOM doesn't match well enough.** 69 lines: 54 confirmed, 12 in shortage, 1 with no part (J204/207/208 0039300020), 2 others not selected (which lines not read). Short: C302/303, F202, J202, J203/206, J205, Q401, Q801/802, Q1001.. (DMN61D8L), R902/906, R1309/1310, R1311, U301 (LMR604305SBRAKRQ1). The 3517 clip line was dropped (designators "F201 (2 clips)" aren't in the CPL). The sheet also left J601 and R401-405, R406/407, R410, R412-414, R1008 unticked. **Boards only: 118.34** (5; 3 days; TG155, black, ENIG 1 u", 1 oz / 1 oz, 0.2 mm via, via covering **Plugged**: Tented did not take; includes 17.60 Kelvin test), shipping estimate 25.51 read for the bare boards before the final options. No assembly price. Upload auto-saved as draft "bms-gerbers". Scratch BOM/CPL: ~/pcb-work/two/.

**NextPCB cart, 5 boards, 5 assembled, md5 066c80a9 files (2026-12-01 15:05 their time; no checkout, no payment, no message):** **NX-board2** (boards 151.16, 4 days), **NX-asm2** (assembly 428.66 list, 228.66 after the 200 promo, 3-5 days), **NX-asm2** (parts, cart shows "$?" until they price it, 5-7 days). All three "Under Review". Calculator before saving: 151.16 + parts 310.63 (67/69) + 428.66 (setup 50, material 20, assembly 247.35, operation 111.31) = **890.45 list, 690.45 promo, before shipping, F201 and 3517 clips not priced; 19-29 working days.** J601 and R1309/R1310 12-20 days. The promo in the cart was not tested at checkout.
- Saved parameters read back from the cart: 4 layers, 213.4 x 65, 5 pcs, TG150, 1.6, black, white, 1 oz outer, 1 oz inner, 4/4 mil, 0.2 mm, tented, ENIG 1 u", IPC 2, cross-outs accepted, working Gerber not required. "Data conflicts: ask", single-sided, depanelization yes, 3517 "follow BOM" (4) were set in the form; the detail page doesn't list them. CPL and BOM: bms-cpl-nextpcb, bms-bom-nextpcb.
- **Not in the items (no special-request text entered):** clips face outward and fuses pushed in by hand, K1101 reflow <= 240 C, U501 MSL 3, mask webs, polarity list, no substitutes, assembly drawing (no slot used), CPL origin note. No breakaway rails were set: their page says a fixture may cost extra. Send these with the review or before any order.
- SMT list price was higher for 2 assembled (454.39) than for 5 (428.66): as read, reason not known.

**NextPCB BMS notes not added (2026-12-01):** NX-board2, NX-asm2 and NX-asm2 are "Under Review" with only "Edit PO No." and "Delete", no "Edit Order". Adding the special requests (clips, K1101, U501, polarity, no substitutes) would mean deleting and saving again, or the review/staff; neither done.

## JLCPCB, 5 boards made and 5 assembled, most parts from stock (2026-12-01, files of md5 066c80a9; USD)
**426.53 before shipping, duty and tax: boards 118.34 + assembly 308.19.** 61 of 61 submitted lines confirmed (166 of 179 CPL placements). Nothing saved to cart, ordered, paid or sent; the upload auto-saved as a draft "bms-gerbers" (Projects > Quotes). Assembly 308.19 = setup 25.75, stencil 8.27, components 165.24, feeder loading 88.35, SMT 5.90, hand-soldering 3.61, manual 2.15, X-ray 8.25, packaging 0.52, special 0.15. Coupons of 30 and 20 are shown on the form; not tested.
- Read back: 4 layers, 213.4 x 65, 1.6 (default, not changed), FR4 TG155, black, white, ENIG 1 u", 1 oz / 1 oz, 0.2 mm via (forces 4-wire Kelvin test), qty 5; Standard, top side, PCBA qty 5. **Via covering Plugged: Tented is greyed out.** JLCPCB adds 5 mm edge rails (213.4 x 75); depanel "No", solder paste "High temp.", no remark entered: defaults.
- Equivalents fitted: C302/303 C3216X7R1H475KT000E (C342691, TDK 4.7u 50V X7R 1206; ⚠️ taken as the same TDK part under its other ordering code, TDK sheet not checked), R902/906 0603WAF2702T5E (C22967, 27k 1% 100 ppm 75 V), R1309/1310 RC0805FR-072M2L (C137552) and R1311 0805W8F1804T5E (C17399): IMD divider (R+ 2 x 2.2 M, R- 1.8 M + 0.2 M), 1%, 100 ppm, 0805, 150 V as listed by JLCPCB. Same parts under another spelling: J202 39300080 (C490533), J203/206 39300060 (C293509), J205 39300040 (C234187, 34 in stock), R401-405, R406/407, R410, R412-414, R1008 (Panasonic without hyphens).
- Pinned to avoid look-alikes: U303 C15578 (a second "TLV1117LV33DCYR", C48937499, is listed at 12 V / 1.2 V dropout), U601 C7519. J601 C3020560 comes up unticked with a warning mark; ticking it worked (5.12). Maker column not read for every line.
- Stock at the time: BQ7695204 60, L301 24, K1101 159.

| Line | Who | Package | Difficulty | Buy (DigiKey.ca, single-piece CAD, all in stock) |
|---|---|---|---|---|
| All other 61 lines, incl. J202, J203, J205, J206, R911 (THT), J601, K1101, U401, U501 | JLCPCB | | | in the 165.24 |
| U301 LMR604305SBRAKRQ1 | ~~hand~~ **never by hand** (Chris, 2026-12-03: hand soldering yes, "Not WQFN"): fab-assembled only | WQFN-HR 2.5x2 | the fab places it, 1 per board, no 3V3/5V rail without it | 4.07 (3743) |
| Q801, Q802 BSZ146N10LS5ATMA1 | **hand** | TSDSON-8 | hot air | 3.26 each (49046) |
| Q401 FCX491ATA (JLCPCB has 1) | **hand** | SOT-89 | easy-medium | 1.79 |
| Q1001, Q1002, Q1101, Q1102 DMN61D8L-7 (0; LQ-7 has 2). **24 Dec: Q1101, Q1102 get SZNUD3124LT1G (top mark JW6); Q1001, Q1002 only DMN61D8L-7 (1D8)** | **hand** | SOT-23 | easy | 1.28 each |
| J204, J207, J208 0039300020 (0) | **hand** | THT 2x1 Mini-Fit | easy | 1.11 each |
| F201, F202 clips: 4 x Keystone 3517 (0) | **hand** | THT | easy, end stops outward | 0.54 each, 36-3517-ND |
| F201 0001.2511, F202 0001.2507 | **push in** | 5x20 | none | 1.63, 1.54 |

15 parts to solder and 2 fuses to push in per board; about 26 CAD of parts per board at single prices, before shipping.
- Semiconductors not substituted. Global sourcing (their page): LMR604305SBRAKRQ1 and BSZ146N10LS5ATMA1 **8-18 business days** (header says 9-15 days; DigiKey MOQ 3000 for U301), before assembly can start: too late. Pre-order for U301 is "Request a Quote", no lead time shown. Q401 and DMN61D8L not searched there.
- The earlier 3 unselected lines: J204/207/208 had no part, J601 comes up unticked as above; the third was not identified (the pinned BOM removed the ambiguity).
- **Times read:** PCB 3 days + assembly 5-6 days (0), 4-5 days (+49.63), 3-4 days (+99.25). Shipping to Canada as listed: DHL Express 2-4 business days, UPS Saver 3-5, FedEx 4-6, Global Standard 8-12. **Costs read (25.00-31.23 DHL, 25.51 UPS, 30.80 FedEx) are for a default 0.29 kg board; the assembled quote weighs 3.84 kg (their figure), so shipping will be higher and was not read.**
- **Arrival estimate** (mine: PCB and assembly in series, all in business days, DHL, no review hold, no customs delay):

| Assembly | Order 3 Dec | Order 4 Dec | Total before shipping |
|---|---|---|---|
| 5-6 days | 17-22 Dec | 18-23 Dec | 426.53 |
| 4-5 days | 16-21 Dec | 17-22 Dec | 476.16 |
| 3-4 days | 15-18 Dec | 16-21 Dec | 525.78 |

- **Uncertain:** Christmas-season courier and customs; file/DFM review time; placement rotations and polarity not checked in their viewer; K1101 needs reflow <= 240 C and the paste default is "High temp." (ask, or hand-fit it too); whether they leave paste off the unfitted pads; rails have to be cut off (or depanel service priced); 2-assembled price not read; holiday working days unknown.

## JLCPCB cart (2026-12-01, no checkout, no payment, nothing sent to staff; USD)
Cart was empty before. Three items saved, total **759.44 merchandise**; the page showed UPS Saver **62.17** (3-5 business days) and coupons -9.00 applied by itself = 812.61, 4.50 kg; DHL 74.09 (2-4), FedEx 93.85 (4-6), Global Standard not offered (over 1.5 kg / 99 USD). Canada default, no address entered; duty and tax not shown. Page ship date 2026-12-09 for an order on 1 Dec, all items together; the whole cart waits for the slowest item.
- **BMS bms-gerbers_Y9: Y9-9405566A (boards 118.34) + SMT026120164938-9405566A (assembly 292.79) = 411.13**, 5 made and 5 assembled, 2.59 kg on the quote. Assembly: setup 25.75, stencil 8.27, parts 151.03 (60 lines), feeders 86.80, SMT 5.81, placement confirmation 0.45, hand solder 3.61, manual 2.15, X-ray 8.25, packing 0.52, special 0.15. Build: PCB 3 days + assembly 5-6 days (saved); 4-5 days +49.63, 3-4 days +99.25.
- Left out on purpose: the 8 hand lines of the section above and **K1101** (165 placements). Read back: 4 layers, 213.4 x 75 with rails, TG155, 1.6, black, white, ENIG 1 u", 1 oz / 1 oz, **via covering Plugged (Tented greyed out)**, 0.2 mm, Kelvin yes, no mark; Standard, top, rails by JLCPCB, **Confirm Parts Placement Yes** (with "do not confirm automatically" ticked; that tick is not shown in the read-back), depanel No, paste High temp., no bake, no remark, customs description "DIY - HS Code 902300" (my choice: a description is asked for; check it).
- All parts as in the quote; J601 came up unticked and was ticked.

**Placement viewer: our KiCad CPL did NOT match their library; the saved item uses a corrected scratch CPL** (`~/pcb-work/jlccart/bms-cpl-fix.xlsx`, made by fix.py; fab files untouched). Every change, then re-viewed in 2D with pin 1 marks on the silk marks:

| Parts | KiCad CPL rotation | In the viewer | Saved |
|---|---|---|---|
| U401 | 0 | pin 1 lower left | 270 |
| U601 | 0 | pin 1 lower left | 270 |
| U701 | 180 | pin 1 upper right | 90 |
| U801, U802, U1001, U1002, U1202 (SOT-23-5) | 0 | opposite corner | 180 |
| U303 (SOT-223) | 0 | opposite corner | 180 |
| D401, D402, D404, D801, D901, Q901-Q904 | 0 | opposite corner | 180 |
| D1001, Q803 | 180 | opposite corner | 0 |
| Q1003 | 270 | opposite corner | 90 |
| J202, J203, J205 | 180, origin pin 1 | body over the board | 0, x/y = pad centre |
| J206 | 0, origin pin 1 | body over the board | 180, x/y = pad centre |
| R911 | origin pin 1 | 11.4 mm off | x 176.02 |
| U501 | x 117.55 | 0.5 mm off | x 117.08 |
| J601 | y 60.825 | pegs 1.2 mm off | y 59.575 (estimated from the viewer) |

- Agree without change: J201, U1201, D302, D303, D802, D1002, D1201, L301 (no polarity). D403 is bidirectional. No electrolytics on the board.
- **Not resolved, do not order before it is: D301 and D902 (SMAJ15A, TVS).** The viewer shows "+" at our pad 1 (cathode, +BATT / LOAD_P) and "-" at the other end; on the other diodes "+" is the anode. The model has no band, so either they are 180 off or the marks mean something else. Left at KiCad 0. Check in "Confirm Parts Placement" or ask JLCPCB. Not re-viewed after the fix: J203 (right edge), D301, D902, J601 pads up close.
- Their viewer says "for reference only; check the final placement in DFM Analysis 4-6 hours after placing the order".
- Dates if ordered 2 Dec (mine, business days, PCB and assembly in series, no holds): ship 14-15 Dec, UPS 17-22 Dec, DHL 16-21 Dec. With the page's shorter date moved one day (ship 10 Dec): DHL 14-16, UPS 15-17 Dec. Placement confirmation and file review add time, not counted.
- Drafts auto-saved by the uploads: "bms-gerbers" (uncorrected CPL: do not order) and "led-gerbers-cart"; not deleted.
- **Do not order cart item bms-gerbers_Y9:** it was saved before the lead's message that U301, Q801/802 and Q401 get stocked replacements; left in the cart, not deleted. The rotation table above is corrections to JLCPCB's library convention, not errors in our board (after them, U401, U701, U601 and others show their pin 1 mark on our silk mark and leads on our pads). Coupons in the account: not read, beyond the 9.00 the cart applied itself and the 30 and 20 shown on the form.

**D301/D902 (SMAJ15A) orientation, checked on the board 2026-12-01:** pad 1 (cathode) on +BATT / LOAD_P, anode on GND: correct for a unidirectional TVS. The JLCPCB viewer's "+" sits at the cathode, the positive (supply) side of a TVS, so it agrees; on the Schottkys "+" is the anode. Confirm at placement confirmation anyway.


**Colour (Chris, 2026-12-01): "I want all PCBs black, and flex can be usual orange flex colour."** BMS and LED: black solder mask, white silk, on every quote and order. Flex: the usual orange polyimide / yellow coverlay is fine. Read it back before any order.

## NextPCB per-line part leads and stocked swaps (2026-12-01, fresh calculator, qty 5, no cart, no order; USD, working days)
Read from the BOM match table (bms-bom-nextpcb.xlsx, "follow BOM" for 3517): 68/69 matched; **stock counts are not in that table**, only lead and price. Candidates read by matching a scratch BOM (~/pcb-work/nextleads/cand.xlsx, cand2.xlsx). The match table shows no maker: names below are the matched MPN; the maker was not read except on hqonline.com (39300060, USB4105-GF-A, -060). hqonline has no listing for the searches BSZ146N10LS5, DMN61D8L, EE2-5TNUH, LMR604305, ERJPA3F20R0V, BQ7695204. No substitute is approved by this note.

**The other lines (38 + U501, U303 etc.) are In Stock.** Lines over 5 days (upper figure):

| Line | Now (price, lead) | Swap found | Verdict |
|---|---|---|---|
| J601 USB4105-GF-A | 0.998, 12-20 | same MPN written USB4105GFA: 1.010, **4-7**. HQ lists USB4105-GF-A 10456 in stock, ships 4-7, min 800 ⚠️ the MOQ is not in the calculator. USB4105-GF-A-060: 0.973, In Stock (HQ 377, ships at once) is a different variant (⚠️ shorter stakes, from memory; our stake is 0.95 mm) = design check | exact, 4-7 |
| R1309/R1310 2M2 0805 | CRCW08052M20FKEA 0.048, 12-20 | RC0805FR-072M2L 0.0068, **In Stock** (Yageo RC, 1 %; 0805 150 V, 100 ppm per the JLCPCB listing) | swap |
| R1311 1M8 0805 | CRCW08051M80FKEA 0.037, 7-18 | RC0805FR-071M8L 0.0067, **In Stock** | swap |
| R1312 200k | 0.015, 4-7 | RC0805FR-07200KL 0.0046, In Stock | swap |
| R902/R906 27k 0603 | 0.011, 4-7 | RC0603FR-0727KL 0.0027, In Stock | swap |
| R401-405 20R | ERJ-PA3F20R0V 0.078-0.100, 7-18 | ERJPA3F20R0V (same part, no hyphen) 0.054, 4-7. CRCW060320R0FKEAHP 0.058, In Stock: rating not checked against the 0.25 W rule | exact, 4-7 |
| R406/R407 100R | ERJ-PA3F1000V 0.078, 7-18 | ERJPA3F1000V 0.034, **In Stock** | exact |
| R410 100R 0805 0.5 W | ERJ-P06F1000V 0.084, 7-18 | ERJP06F1000V 0.022, **In Stock** | exact |
| R412-414 1k | ERJ-PA3F1001V 0.078, 7-18 | ERJPA3F1001V 0.029, 4-6 | exact, 4-6 |
| R1008 15k | ERJ-3EKF1502V 0.033, 7-18 | ERJ3EKF1502V 0.0073, **In Stock** | exact |
| C302/303 4.7u 50V X7R 1206 | C3216X7R1H475K160AE 0.918, 7-18 | CL31B475KBHNNNE 0.088, GRM31CR71H475KA12L 0.072, CC1206KKX7R9BB475 0.187, C3216X7R1H475KT000E 0.189: all **In Stock**; check DC-bias (buck input needs ≈ 3.3 uF each at 14.6 V) | swap after bias check |
| J203/J206 | 0039300060 1.672, 7-18 | 39300060 0.800 **In Stock** (Molex, HQ 1750, ships at once) | exact |
| J205 | 0039300040 0.695, 7-18 | 39300040 1.137, 4-6 | exact, 4-6 |
| J202, J204/207/208 | 0039300080 0.723, 0039300020 0.398, 5-6 | 39300080 0.941, 39300020 0.583, **In Stock** | exact |
| **K1101** EE2-5TNUH-L | 4.096, 7-18 | none. Only with a design change: TQ2SA-L2-5V / -Z 4.83 / 2.31, EE2-5TNU 6.40, all 4-7 (pinout and coil not checked) | **no** |
| **Q801/802** BSZ146N10LS5ATMA1 | 1.625, 7-18 | none. Only with a design change: BSZ096N10LS5ATMA1 1.156, 4-7, 100 V TSDSON-8 (⚠️ FL footprint and gate charge not checked) | **no** |
| **Q1001/1002/1101/1102** DMN61D8L-7 | 0.610, 7-18 | -13 not matched; DMN61D8LQ-7 175-186, LQ-13 7-18. Design change only: DMN61D8LVT-7 0.356, 4-7 (⚠️ dual, other package) | **no** |
| **U301** LMR604305SBRAKRQ1 | 3.791, 7-18 | none. Design change: LMR33630ADDAR 0.593, LMR51430XDDCR 0.786, TPS62933DRLR 0.340, AP63205WU-7 0.359 In Stock (other packages) | **no** |
| **F202** 0001.2507 | 1.188, 7-18 | none; pushed in by hand, buy at DigiKey | leave off |
| **F201** 0001.2511 | Pending, no price or lead | none; same | leave off |
| **3517 clips** | 0.210, 7-18 (read once; Pending without a BOM quantity match) | none (3517C not matched) | leave off or supply |
| U401 BQ7695204PFBR | 7.141, 4-7 | BQ7695203PFBR is a different factory setting, 7-18 | 4-7 stays |
| D301/D902, D403, Q901/902, R911 | 4-7 | D301: SMAJ15A-E3/5A 4-7, SMAJ15A-13-F In Stock is another maker (protection part: no) | 4-7 stays |
| L301, U1201 | 4-6 | TPS259530DSGT 7-18 | 4-6 stays |

**Estimate** (mine: boards 4 + slowest part line + assembly 3-5, in series; the calculator's 19-29 = 4 + 12-20 + 3-5 confirms this is how they add it. Mon-Fri, 2 Dec is day 0, 1 Jan off, no review hold):

| BMS | Slowest line | Working days | Ships if ordered 2 Dec |
|---|---|---|---|
| As quoted | J601, R1309/1310 12-20 | 19-29 | 29 Dec to 13 Jan |
| With the no-design-change swaps above | K1101, Q801/802, DMN61D8L, U301, clips, F202 7-18 | **14-27** | **22 Dec to 11 Jan** |
| Same, with those lines left off and hand-fitted, or supplied by us (their freight and receiving time not counted) | U401 and others 4-7 | **11-16** | **17 to 24 Dec** |

Add 2-4 business days for the courier (JLCPCB's DHL figure; NextPCB's not read): the third row arrives 21 to 31 Dec. F201 has no lead and is left out of every row. The page says orders "under 5% customer-supplied parts" keep the promo (how 5% is counted is not stated; 14 parts of 173 + clips is about 8% by count).

**LED:** F1 0680H5000-05 7-18 (1.000, no exact swap: 0680H5000-01 unmatched); J1: 39300040 **4-6** (1.137) instead of 7-18; pixel 4-7. With F1 still in: 4 + 7-18 + 3-5 = 14-27 (22 Dec to 11 Jan). With F1 hand-fitted or supplied and J1 as 39300040: 4 + 4-7 + 3-5 = **11-16 (17 to 24 Dec)**.

Not verified: that rewritten MPNs match on the real order (they may be re-checked by hand at review), stock counts, and NextPCB shipping. The BOM upload tool refused ~/vm-outbox (session file access); the same file from the repo was accepted.

**PCBWay, rev C assembled x5 (2026-12-01, cart, under review, no order):** PW-board13 (boards) + PW-asm14 (assembly). Boards 117.70 + assembly 163.05 - 2.81 member = **277.94 with DHL 28.95 discounted to 0; parts NOT included ("0.00"), assembly time "?"**. Finish estimate: boards 6 Dec, assembly 7 Dec (China time). Read back: 4 layers, 213.4 x 65, TG150, black, white silk, ENIG 1 u", 1 oz outer and inner, 69 unique / 169 SMD / 12 THT. Superseded and still payable-looking: AS1P5/PW-asm6, AS1P7/PW-asm8, AS1P9/PW-asm10. Not seen in the read-back: no China substitutes, layer names, assembly notes. NextPCB order-1 (746.84, older board) is an unpaid order group: don't pay.

**NextPCB, rev C assembled x5 (2026-12-02, cart NX-board6 / T-NX-asm4 / B-NX-asm4, "Under Review", no order):** boards 151.16 + parts 311.15 + assembly 228.66 after the 200 promo = **690.97** (890.97 list), production 19-29 working days, driven by J601 and K1101 at 12-20 days. F201 and R1309/R1310 priced by hand (1 working day). Read back black/white, 1 oz outer and inner.

**NextPCB BOM questions ([NextPCB support contact], 1 Dec quote of the older BMS, raised again 2 Dec 11:29 UTC):** F201 0001.2511 no stock, alternative 0001.2511.TR (same fuse, tape-and-reel: acceptable); 3517 "please confirm complete model" (3517 is complete). Reply drafted for Chris in PCB-17; not sent.
- **[NextPCB support contact] (NextPCB) mails are automated (Chris, PCB-17, 2026-12-02: "Look, remember this, that [NextPCB support contact] is an automated bot. Doesn't matter.").** No replies drafted to her. If NextPCB really needs the F201 (.TR) and 3517 answers, they go in the order notes when Chris orders.

**PCBWay quotation for older BMS item PW-asm8 / AS1P7 (2026-12-03 03:33 UTC):** lead time "22-25 days"; 5 assembled: parts 257.15 + assembly 88.00 + boards 117.70 - 2.06 = 460.79 before shipping. Slowest parts 7-10 workdays (0039300060, EE2-5TNUH-L, SRP5030TA-3R3M, FCX491ATA, DMN61D8L-7, LMR604305SBRAKRQ1); the rest in stock. J202 quoted as 0039300080 (matches). Current rev C item PW-asm14 not yet quoted. Brought to Chris in PCB-18.

**Hand soldering (Chris, 3 Dec, via ops):** "I can hand solder, I am compienent and hand soldered the HVC." Not WQFN. So F201/F202 fuses and the 3517 clips can be fitted by him, and K1101 can be left off the order (PCB-19).

**2026-12-03, PCB-19 (Chris: "If PCB had a review agent go over it I’m fine with it. Use the sooner timeline."):** K1101 DNP (Chris hand-fits it: ~~iron, not hot air~~ hot air only, corrected in the next line; steps in `../design/bringup.md` 0a; KEMET EE2 reflow limit 240 °C), R1309/R1310 Yageo RC0805FR-072M2L (was Vishay CRCW08052M20FKEA; both 1 %, ±100 ppm/K, 150 V; Yageo gives no ESD/pulse rating, accepted), J601 written USB4105GFA in the NextPCB BOM only (= GCT USB4105-GF-A, 0.95 mm stake; check maker and full MPN in their match table at order review). Gerbers unchanged; BOM 68 lines, CPL 178 rows. Independent review: no design issue; its blocker (firmware latched E_INV with no relay) fixed by CONFIG_BMS_K1101_FITTED (default off). **Order notes to enter at NextPCB: "K1101 DNP: leave its pads empty", "No substitutes".** (Superseded 2026-12-03: K1101's pads keep their paste as pre-tin; use the order-note text under "Order notes for the re-upload".) With K1101 off and the two swaps, NextPCB production 14-27 working days (was 19-29).
- K1101 hand-fit: **superseded 29 Dec 2026, iron again after a second review (`../design/parts/inverter-remote.md`).** CORRECTED 3 Dec by the DFM review: NUH leads end under the body (0.40 mm of pad visible), so hot air only (never a hotplate on the populated board, adversarial DFM B8) <= 240 C with flux and low airflow, not iron (Q1101/Q1102 0.58 mm away), no-clean flux, no wash (EE2 seal not stated ⚠️); the firmware initialise pulse sets the relay state at boot; turn on CONFIG_BMS_K1101_FITTED after fitting. Assembly PDF crosses out DNP parts (fab.py --cdnp).

**⚠️ SUPERSEDED, don't pay (2026-12-03, adversarial DFM fixes): NX-board10 / NX-asm6 hold the files from before the DFM and adversarial fixes (U501 bottom mask, no drill-map PDFs, its note "K1101: leave its pads empty" contradicts the paste pre-tin). Re-upload the current fab/ set with the order notes above.** NextPCB, rev C (PCB-19 swaps), 5 boards, 2 assembled (2026-12-03, cart NX-board10 / T-NX-asm6 / B-NX-asm6, "Under Review", not ordered): boards 151.16 + parts 152.61 (2 sets) + assembly 450.62 - 200 promo = 554.39 before the 4 hand-priced lines (F201 0001.2511, F202 0001.2507, 3517 x4 "follow BOM", R1311 CRCW08051M80FKEA unmatched). Production 14-27 working days; slowest lines 7-18. J601 matched USB4105-GF-A, 4-7 days (maker not shown while under review: check GCT). Notes: "No substitutes. K1101 DNP: leave its pads empty." Data conflicts: Ask for Confirmation. Read back black/white, 1 oz outer and inner.

**Cart review 2026-12-03 ~08:00 UTC (fresh reviewer, read-only):** at that time all 7 stored files (BMS NX-board10 gerbers/BOM/CPL, LED NX-board11 gerbers/BOM/CPL, flex NX-board9 gerbers) downloaded md5-identical to the repo of that hour; options and notes matched. **No longer true: the DFM fixes and the adversarial fixes (2026-12-03) changed all three packages, so NX-board10/NX-asm6 (BMS), NX-board11 (LED) and NX-board9 (flex) are superseded: re-upload before ordering, don't pay them.** Open: BMS parts B-NX-asm6 still "$?" under NextPCB review (J601 maker, R1309/R1310 and the hand-priced F201, F202, 3517, R1311 to be checked when priced); BMS T-NX-asm6 total 476.07 vs assembly 450.62 (25.45 unexplained). Superseded, don't pay: NX-board6/NX-asm4, NX-board2/NX-asm2 (BMS), NX-board7/NX-asm5, NX-board4/NX-asm3, NX-board1/NX-asm1 (LED), NX-board8, NX-board5, NX-board3 (flex).

**PCBWay PW-asm14 (current BMS item, pre-audit files) BOM questions, 2026-12-03 09:33 UTC:** five Panasonic lines (R401-R405, R406/R407, R410, R412-R414, R1008) quoted as the same MPN without hyphens (same parts); totals not priced until answered; slowest lines 7-10 workdays. Reply + re-upload of the checked BMS put to Chris in PCB-18.

**NextPCB 2-pc quote, 2026-12-03 15:47 UTC (automated sender; no reply per Chris):** BMS 2 pcs $746.10, LED 2 pcs $492.67, both 14-27 working days; mentions part substitutions to confirm (PI/BOM xlsx attached in Gmail). For the pre-audit files: reference pricing only; the re-upload with the checked files gets its own quote.

**PCBWay re-upload of the checked BMS, 2026-12-03 ~20:35 UTC (PCB-18, Chris: "Decision: Send and re-upload"):** new cart item **PW-board17** (boards) + **PW-asm18** (assembly, turnkey), both "Subject to audit"; files from fab/ at board md5 d58df629 (bms-gerbers.zip 3e4aad63, bms-bom.csv, bms-cpl.csv, bms-assembly.pdf), all four "100% Success". Read back: single pieces, 213.4 x 65, 4 layers (layer order F_Cu/In1/In2/B_Cu entered), FR-4 S1000H TG150, 1.6 mm, 4/4 mil, 0.2 mm, black mask, white silk, ENIG 1 u", tented vias, 1 oz outer / 1 oz inner, qty 5; turnkey, top side, qty 5, 66 unique / 168 SMD / 4 BGA-QFP / 12 THT, sensitive parts No, China substitutes No. Calculator: boards 117.70 + assembly 162.29 - 2.80 member, DHL 28.95 discounted to 0 = **277.19 USD before parts** (components 0.00 until audit). Est. finish boards 8 Dec, assembly 9 Dec (China time). **PCBWay caps each remark box at 600 characters**, so the order notes were split and shortened: board box = rails/fiducials, keep mask webs, U301 and J601 land patterns, U501 EPAD vias open both sides, no substitutes; assembly box = no substitutes, K1101 DNP with paste, 3517 clips 2 per fuse end stops outward and glass fuses not fitted, U501 MSL 3 / J-STD-033, preheat or selective solder for J202 p5 / F201 p1 / J203 p2, rails. Not paid, no message sent, no item removed. Superseded, don't pay: AS1P13/PW-asm14, AS1P9/PW-asm10, AS1P7/PW-asm8, AS1P5/PW-asm6.

**NextPCB re-upload, checked files (2026-12-03 ~21:25 UTC = 12-04 05:25 their time; cart only, no checkout, no payment, no message).** Files: bms-gerbers.zip (md5 3e4aad63, board d58df629), bms-cpl-nextpcb.xlsx, bms-bom-nextpcb.xlsx. Chris: "If next, 2" → **5 boards, 2 assembled.**
- Items: **NX-board12** (boards 153.97, 4 days, "Under Review"), **NX-asm8** (assembly 2 pcs, 443.09 list / 243.09 after the 200 promo, 3-5 days, "Under Review"), **NX-asm8** (parts, "$?" until hand-priced, 5-7 days).
- Calculator before saving: boards 153.97 + parts 168.05 (63/66 matched) + SMT 443.09 (setup 50, material 20, assembly 257.30, operation 115.79) = **765.11 list, 565.11 after promo, before shipping; 14-27 working days.** Pending (hand-priced): **L301 SRP5030TA-3R3M, R1008 ERJ-3EKF1502V, R1311 CRCW08051M80FKEA.** Longest priced leads 7-18 days (C302/303, 3517 clips, J203/J206, J205, Q801/802, Q1001.., R401-414 ERJ-PA3, U301).
- Read back from the saved item: FR-4 4 layers, 213.4 x **75** (panel = board + 5 mm rails top & bottom, panel by NextPCB 1x1), 5 pcs, TG150, 1.6 mm, **black / white**, 1 oz outer, **1 oz inner**, 4/4 mil, 0.2 mm, tented, ENIG 1 u", cross-outs accepted, data conflicts "Ask". Assembly: single-sided, IPC 2, depanelization yes, 3517 "Follow BOM file" (4).
- Special requests stored on both items (board text read back): 1 oz inner required, black, rails, mask webs as drawn, U301/J601 land patterns, U501 EPAD vias open both sides; assembly: top only, 178/66, no substitutes, CPL origin, K1101 DNP with paste, 3517 clips 2 per fuse, glass fuses not assembled, U501 MSL 3, preheat THT on pours, polarity list, genuine USBLC6. Assembly PDF not uploaded (no slot on the form).
- **Superseded, don't pay:** NX-board10/NX-asm6/B-NX-asm6 (pre-audit, 2 assembled) and every older BMS item.

## Rev C1 NextPCB upload (2026-12-04 ~20:36 UTC = 12-05 04:36 their time; cart only, no checkout, no payment, no message, nothing deleted)
Files (commit 041ec6d7, the 13 hand-fit parts left off): bms-gerbers.zip **c6e91429**, bms-bom-nextpcb.xlsx **581bcf70** (61 lines), bms-cpl-nextpcb.xlsx **1734001b** (167 placements). The Gerber zip parsed this time (4 layers, 213.4 x 65 read from the file). **5 boards, 2 assembled.**
- Items: **NX-board15** (boards 153.97, 4 days), **NX-asm10** (assembly 2 pcs, 417.08 list / 217.08 after the 200 promo, 3-5 days), **NX-asm10** (parts, "$?" in the cart until their review, 5-7 days). All "Under Review".
- Calculator before saving: boards 153.97 + parts 117.16 (**61/61 matched, none hand-priced**) + SMT 417.08 (setup 50, material 20, assembly 239.36, operation 107.72) = **688.21 list, 488.21 after the promo, before shipping; 14-27 working days.** Slowest lines 7-18 days: C302/C303, R401-405, R406/407, R410, R412-414 (ERJ-PA3/P06), R1008, R1311. U301 TPS62933DRLR In Stock; Q801/802 BSZ146 4-7; J601 USB4105-GF-A 4-7; U401 4-7.
- Board read back from the saved item: FR-4, 4 layers, 213.4 x 75 panel (1x1, break-away rails Top & Bottom 5 mm), 5 set = 5 pcs, cross-outs accepted, TG150, 1.6 mm, black / white, 1 oz outer, 1 oz inner, 4/4 mil (the form parsed 6/6 now that U301's gap is gone; 4/4 kept as on rev C, J601 pegs are 0.15 mm), 0.2 mm, tented, ENIG 1 u", hole density 629, IPC 2, working Gerber not required, data conflicts "Ask for Confirmation". Assembly: turnkey, top side (single-sided), PCBA 2, IPC 2, regular cleaning, no FCT, depanelization yes.
- Board special request (stored): rev C text with "BMS rev C1 (replaces rev C NX-board12)" and the C1 U301 note (TPS62933DRLR SOT-583, pads 0.3 mm longer on purpose, keep as drawn).
- Assembly special request (stored, 967 chars): top only, SMT then THT R911; 167 placements / 61 lines; CPL origin; "Rev C1 replaces rev C (NX-board12/NX-asm8/NX-asm8). Do NOT fit: J202-J208, F201, F202, Q1001, Q1002, Q1101, Q1102, K1101 (paste on K1101 pads as before). Q801/Q802: BSZ146N10LS5ATMA1 or BSZ096N10LS5ATMA1, same part on both. U303 genuine TI TLV1117LV33DCYR and Q903/Q904 genuine onsemi MMBT3904LT1G. Alternatives for passives, SMAJ15A and USBLC6-2SC6 are acceptable if same value/rating/package; ask before any other substitution. U301 TPS62933DRLR pin 1 per the silk dot."; U501 MSL 3 / J-STD-033; U501 EPAD vias open; polarity list incl. U301 pin 1. The rev C clip/fuse and THT-on-pour notes were dropped (those parts are now hand-fit).
- Cart screenshot: ~/pcb-work/orders/bms-c1-cart.jpg.
- **Rev C items superseded, don't pay: NX-board12 / NX-asm8 / NX-asm8** (now "Waiting for Payment"), and every older BMS item (NX-board10/NX-asm6, NX-board6/NX-asm4, NX-board2/NX-asm2).

## Rev C1 + LED_IMON upload (2026-12-04 ~22:03 UTC = 12-05 06:03 their time; cart only, no checkout, no payment, no message, nothing deleted)
- Files (commit 0521f8e7): bms-gerbers.zip **68f1e6c7**, bms-bom-nextpcb.xlsx **f40899b5** (61 lines), bms-cpl-nextpcb.xlsx **438a12f3** (169 placements). Cart shows them with a "_1" suffix. 5 boards, 2 assembled.
- Items: **NX-board16** (boards 153.97, 4 days), **NX-asm11** (assembly 2 pcs, 418.87 list / 218.87 after the 200 promo, 3-5 days), **NX-asm11** (parts, "$?", 5-7 days). All "Under Review".
- Calculator before saving: boards 153.97 + parts 117.16 (**61/61 matched**) + SMT 418.87 (setup 50, material 20, assembly 240.60, operation 108.27) = **690.00 list, 490.00 after the promo, before shipping; 14-27 working days.**
- Read back: same board options as NX-board15 (4 layers, 213.4 x 75 panel 1x1, rails top & bottom 5 mm, TG150, 1.6 mm, black/white, 1 oz outer and inner, 4/4, 0.2 mm, tented, ENIG 1 u", IPC 2, data conflicts Ask); assembly turnkey, top side, 2 pcs, IPC 2, regular cleaning, no FCT, depanelization yes.
- Board special request: copied unchanged from NX-board15. Assembly special request (read back in full, 992 chars): NX-asm10 text with "This upload replaces NX-board15 / NX-asm10 / NX-asm10 (adds R1205 and C1206)." in front, "167 placements" changed to 169, and the "Rev C1 replaces rev C (...)" sentence removed to stay under 1000 characters.
- Cart screenshot: ~/pcb-work/orders/bms-c1i-cart.jpg.
- **NX-board15 / NX-asm10 (B-NX-asm10) superseded, don't pay.**
