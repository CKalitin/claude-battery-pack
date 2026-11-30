# Phase 4 layout and release re-review: BMS rev A (routed pass r4)

*First review (`pcb-review-layout`, commit 69c679c): FIX THEN ORDER, with M1–M3, m1–m8 and n1–n11. That report is replaced by this one; it is in git history.*

**Verdict: FIX THEN ORDER.** 1 blocker, 1 major, 3 minors.

Every earlier major is closed except one half of M2. The HV clearances, chassis path, fiducials, keep-outs and REG caps now meet their rules. I re-ran DRC and got 0 / 0 / 0. But the r4 Freerouting pass put **182 vias inside SMD pads**, and the fab notes order them as plain tented vias. As ordered, a turnkey build will starve solder joints all over the board, including the BQ76952, the buck and the eFuse.

That is one cheap fix: an order option, or a re-route with via-in-pad forbidden. The buck's HF input cap also still reaches VIN only through two vias.

| | |
|---|---|
| Gate | Phase 4 re-review: placement, routing and copper, release (pcb-review briefs) |
| Board | `hw/bms.kicad_pcb` at e466004 (md5 2b6af038…). The fab Gerbers match this board: I regenerated F.Cu, In2, B.Cu and F.Mask with fab.py's options and the files are byte-identical apart from headers |
| Stack-up | 4 layers, 1.6 mm: F.Cu signals + GND pour / In1 GND / In2 +BATT (1.0 mm back from the edge) / B.Cu signals + GND pour. 1 oz outer, 0.5 oz inner assumed (fab-notes) |
| Criteria | TI SNAS875E (LMR60430-Q1) §8.4.1 and land-pattern note 6; TI SLUSE13B (BQ76952); IPC-2221B; PCBWay capability; the design's own audits and decisions B15–B18; intent.md. In-house thresholds are labelled "in-house" |
| Coordinates | Board mm from the **top-left corner, +y down** (KiCad origin (100, 100)). The CPL uses the lower-left corner |
| Reviewer | `pcb-review-layout-2`, fresh context, 2026-11-29. Nothing in `hw/` was edited. Scratch work is in the session scratchpad |

**Method:**
- My own `kicad-cli pcb drc --schematic-parity --severity-all`: 0 violations, 0 unconnected, 0 parity, 0 warnings.
- pcbnew → shapely geometry: every COIL, RLY_X, RLY_HV and CHASSIS item against all other-net copper on all 4 layers; via drill against SMD pad overlap.
- Net graphs (networkx) for the +5V, VBUS, LED and coil paths.
- Net-coloured crops: coil driver F/B, buck, charger relay.
- Review renders, fab package cross-check, and the per-stage boards in `route-work/`.

**Counts:** 38 items judged: 31 pass, 7 deviations (1 BLOCKER, 1 MAJOR, 3 MINOR, 2 NOTE with an action). 4 not judged (listed at the end).

---

## Status of the first review's findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| M1 | DRU switched off HV clearance | **Closed** | Rule now `A.Type == 'Pad' && B.Type == 'Pad' && A.Parent == B.Parent`. Independent geometry check, all layers, planes included: COIL ≥ 0.50 mm. CHG_RLY_X ≥ 1.25 mm to all copper except its own pads and CHG_MID (≥ 0.6, per DRU). CHG_MID ≥ 0.60. Only own-footprint pad pairs and the two justified pairs are below class |
| M2 | Buck PGND: no vias, thin links | **PGND closed; VIN side open → MAJOR M1 below** | PGND bar → C301-GND is 0.45 mm F.Cu → C302/C303-GND 0.6 mm. GND vias: bar end (50.85, 50.80), C301 (46.80, 51.95), (46.23, 51.16), C302/C303, C305/C306. BOOT is now 0.3–0.4 mm |
| M3 | Spark gap 21 mm away; CHASSIS 0.2 mm from SPI and 0.3 mm from +BATT | **Closed** | SG1301 (29.90, 40.66) is 4.4 mm from J203.4 (29.90, 45.06), on a straight 0.3 mm F.Cu link, with 2 GND vias. The R1309–R1311 divider is beside J203. CHASSIS is 11.7 mm long, F.Cu only, no vias. Clearances: J203.4 to In2 +BATT 1.00 mm; to logic ≥ 0.513 mm (R1310.1), 0.526 (FLEX_NTC4), 0.538 (SH_MISO_5V, B.Cu) |
| m1 | GV14 FETs back-to-front | **Power path closed; D801 not → MINOR m1 below** | Q801/Q802 now at 0°. GV14_MID is a 2.0 mm F.Cu link, 2.5 mm long. Q802 source has 4 GND vias. But D801 is now joined by a 55 mm loop |
| m2 | COIL width 1.0 mm | **Closed** | Class is 2.0 mm (B15). Necks: 0.8 mm × 1.3 mm at the Q801 source (5.2 A, 75 ms: < 5 K adiabatic). 1.0 mm stubs to D801 and R807 carry no coil current |
| m3 | REG1/REG18 caps far | **Closed** | C409 is 0.74 mm from REG1 (pin 35) and C408 0.66 mm from REG18 (pin 24), each with a GND via at the cap |
| m4 | Copper under mounting hardware | **Closed** | Rule areas ⌀7 mm on F/B and ⌀5 mm on In1/In2. Nearest copper is 3.48 mm (outer) and 2.49 mm (inner) from each hole centre |
| m5 | No fiducials | **Closed** | FID1 (12, 62.5), FID2 (128, 2.5), FID3 (12, 2.5) |
| m6 | Silk designators and labels | **Mostly closed → MINOR m2 below** | 221/221 designators visible. Silk labels on J202, J204, J205, J208, J209 and J601. The J203, J206, J207 and J201 labels are on **F.Fab only** |
| m7 | `min_connection` 0 | **Closed** | 0.2 mm, `connection_width` set to warning, 0 warnings |
| m8 | U301 escape DRU too broad | **Closed** | Rule limited to `B.Type == 'Track' && B.NetName == '+5V'` inside U301's courtyard |
| n1 | VBUS drop | **Improved; fab-notes number stale → NOTE n1** | |
| n2 | +5V necks | **Pass** | See n2 below |
| n3 | Q801 gate DRU | **Pass (re-derived)** | Gate (D801-K) to GV14_MID: 0.21 mm pad-to-pad in Q801, 0.30 mm via to pad. Bounded to ≤ 5.7 V by the buffer and D801 |
| n4 | USB FS routing | **Pass** | D± ≈ 7–13 mm each, USBLC6 between the receptacle and the ESP32 |
| n5 | Fab package | **Pass, one order detail left** | Job file is now revision "A". Finish is still "None": select ENIG on the order (fab-notes says so) |
| n6 | U501 EPAD vias | **Folded into B1** | |
| n7 | In2 edge pull-back | **Closed** | 1.0 mm |
| n8 | Trunk under R911 | **Pass** | |
| n9 | J201 tabs | **Closed** | J201.MP is on GND (B17) |
| n10 | U303 tab copper | **Unchanged, pass** | 7.4 mm² +3V3 tab pad; ≈ 0.17 W average |
| n11 | Upper FET gates | **Pass** | |

---

## BLOCKER

### B1. 182 vias sit inside SMD pads as open, unfilled holes. The solder will wick down them.
- **Where:** board-wide. Of 357 vias, **193 have their drill overlapping an F.Cu SMD pad and 182 are centred inside one**. U501's 12 EPAD vias are counted separately. By package:
  - 0402: 89. 0603/0805/1206: 33. SOT-23/-5/-6: 36. SOD-123/SMA: 8. K1101: 4. TP pads: 4.
  - Fine-pitch and leadless IC pins (worst first):
    - **U401 (BQ76952) pin 37** (BREG, 46 % of the drill on the pad) and **pin 25** (BQ_ALERT, 37 %);
    - **U1201 (TPS259530, WSON) pin 8** GND (47 %);
    - **U301 (LMR60430) pin 1 VIN** (96 %);
    - U302 (TPS2116) pins 1 and 5;
    - U701 (TXU0304, TSSOP) pins 1 and 7;
    - D403/D1202 (TPD1E10B09, DPY0002A 0.6 × 1 mm): 84–100 %;
    - J601 VBUS pins A4/B9 (31 %);
    - Q802 drain pad 5 and source pad 1;
    - U303 pins 1 and 3.
  - Full list: rerun the overlap check below.
- **Cause (from the boards in `route-work/`):** `bms.placed-r4` has 0 vias. **`bms.pass-r4` (straight after Freerouting) has 183 vias in pads.** The previous routed board (`bms.widened`, 10:37) had **0**. So Freerouting 2.6 placed them in r4, even though the DSN pad stacks say `(attach off)`. finish.py's "no via in an SMD pad" rule (B16) only covers the connections finish.py makes itself. DRC doesn't flag a same-net via in a pad.
- **Rule:**
  - TI SNAS875E RAK0009A land pattern, note 6: "vias under paste be filled, plugged or tented".
  - The design's own B16: no via in an SMD pad.
  - fab-notes orders "vias tented both sides", but a mask opening over a pad exposes any via inside it, so these 182 are neither tented nor filled.
- **Effect:**
  - A 0.3 mm finished hole through 1.6 mm holds 0.11 mm³.
  - An 0402 pad's paste deposit (0.5 × 0.55 mm, 0.12 mm stencil, ~50 % metal) holds ≈ 0.016 mm³ of solder.
  - **The barrel can swallow ~7× the joint's solder.**
  - Expect starved or open joints and tombstones on the passives, and opens or voids on the TQFP, WSON and WQFN pins. Those pins can't be inspected without X-ray, and the U301 and U1201 pins are hard to rework.
  - With ~180 pads per board, every one of the 5 boards will probably have defects.
- **Fix, either:**
  1. **Re-route without via-in-pad (preferred, no cost):**
     - Make the flow fail when any via drill overlaps an SMD pad. Add the check to `route.py drc` or `copper_report.py`; my one-liner is `pad.HitTest(via.GetPosition())` over the non-THT F.Cu pads.
     - Find why Freerouting 2.6 ignores `(attach off)` in r4 (CLI option or version). Or let finish.py dog-bone the affected connections: via ≥ 0.15 mm clear of the pad edge, with a short track.
     - Keep U501's EPAD vias: they come from the module footprint. Ask PCBWay to plug those 12, as fab-notes already says.
  2. **Or order "via in pad, resin filled and copper capped" (POFV/VIPPO) for all vias** on the PCBWay form. No layout change. Cost adder ⚠️ not quoted. Write it into fab-notes as a required option, not an "ask".
- **Re-review:** rerun the overlap check (target 0, U501 EPAD excepted) and the U301 crop.

---

## MAJOR

### M1. The buck's HF input cap C301 reaches U301 VIN only through two vias and the In2 plane.
- **Where:**
  - C301 (100 nF 0402) at (46.80, 50.55): its VIN pad C301.1 (46.80, 50.07) has a via in the pad to In2.
  - U301.1 VIN (47.80–48.40, 49.55–50.25) has its own via in the pad (48.275, 50.07).
  - **There is no F.Cu copper between them.** The gap is 0.7 mm and empty. The nearest other-net copper is the BQ_REG1 0.2 mm track at y 48.77.
  - The PGND side is fixed (0.45 mm F.Cu to C301.2).
- **Rule:** TI SNAS875E §8.4.1: "the most critical PCB feature is the loop formed by the input capacitor… and power ground… traces in this loop must be wide and short… Place the input capacitors as close as possible to the VIN and GND terminals." Fig. 8-38 shows C_INHF on top, directly across VIN and PGND. Also the audit `buck-5v.md` §8.
- **Effect:**
  - The HF loop goes F.Cu → via → In2 (about 1.1–1.3 mm down, past In1) → via → VIN, instead of a 0.7 mm surface link.
  - My estimate is +1–2 nH in the critical loop ⚠️ not field-solved. That is the same order as the PGND defect the first review rated MAJOR: more SW-node ringing at 14.6 V in, in the same box as the Wi-Fi coax.
  - It also puts both ends of the loop through via-in-pad (B1).
- **Fix:**
  1. Add a ≥ 0.5 mm F.Cu track from C301.1 to U301.1, along y ≈ 50.0 from x 47.05 to 47.8.
  2. Move the two In2 vias out of the pads, to the north side of C301.1 and U301.1 (or fill them, B1).
  3. Keep C302/C303 as they are: bulk caps tolerate the plane path.
- **To do.**

---

## MINOR

### m1. D801 (Q801 gate clamp) is joined to GV14_MID by a 55 mm, 2 mm-wide B.Cu loop around J204.
- **Where:**
  - D801.1 (anode, GV14_MID) goes through a via at (106.90, 20.16) to B.Cu.
  - On B.Cu the track runs (106.2, 11.8) → (121.4, 10.7) → (128.9, 18.2) → (128.9, 21.9) → (113.5, 22.9), then up through a via at (112.92, 22.28) **inside Q802's drain pad**.
  - That is 55.4 mm on B.Cu (nets.csv), and it rings J204.1 (+BATT) at 0.51 mm.
  - The direct F.Cu path, about 4 mm long, is blocked by the D801-K track at x 108.1.
- **Rule:**
  - First review m1 fix 3: "Put D801 against Q801 pins 3–4".
  - fab-notes says "GV14_MID is a short link on F.Cu". That's true for the power path, not for the clamp.
- **Effect:**
  - Electrically small. The clamp current is gate charge (tens of mA). The loop adds ≈ 15–25 nH ⚠️ estimated, which is under 1 V of overshoot on Q801's V_GS (±20 V abs max, BSZ146N10LS5).
  - It is still 110 mm² of switching node, a 70–80 V kick swinging over the +BATT plane: ≈ 20 pF to In2.
  - Plus a via-in-pad on the 5.2 A FET.
- **Fix:**
  1. Delete the loop.
  2. Run a ≤ 5 mm, ≥ 0.5 mm B.Cu track from the existing via (106.90, 20.16) east to a new 0.8/0.4 via on the 2 mm MID track at about (111.2, 20.6). That area of B.Cu is empty.
  3. Or rotate D801 so its anode faces Q801 and link it on F.Cu.
  4. Update the fab-notes sentence.

### m2. The J203 (power), J206 (charger relay), J207 (inverter remote) and J201 (cell flex) function labels are on F.Fab, not silk.
- **Where:** "B+ LD+ GND CHS" (40.0, 65.0), "CHG RELAY" (49.1, 22.3), "INV REMOTE" (56.9, 22.3), "CELL FLEX" (10.7, 26.6) are all on F.Fab. The board carries only designators there.
- **Rule:** checklist §9, "every connector labelled with function, polarity and rating". fab-notes says "Each header has a silk label", and that isn't true for these four.
- **Effect:**
  - J207 is one of four identical 2×1 housings (J204/J207/J208/J209), and it's the only one without a silk function label.
  - J203 carries B+, LOAD+ and CHASSIS, and its pins have no silk identity.
- **Fix:**
  1. Put the four labels on F.Silkscreen. "B+ LD+ GND CHS" fits on the courtyard's +x side at about (37.5, 47), rotated 90°. The other three fit above or beside their housings, as J208's "BUTTON" does.
  2. Re-run silk DRC.

### m3. The +5V LED trunk changes layer through single vias.
- **Where:** the 2 A trunk (C306 → C1202) goes through one 0.8/0.4 mm via at (62.2, 63.5) and one at (66.6, 63.5). C305/C306 → the rest of the +5V tree goes through one via at (49.1, 60.5).
- **Effect:** about 1 mΩ and a few K each at 2 A (0.4 mm barrel, 20 µm plating ≈ 0.025 mm², like a 0.7 mm 1 oz track). It works, but each via is a single point of failure on the LED feed (in-house: ≥ 2 vias per layer change above 1 A).
- **Fix:** add a second via beside each, or keep the trunk on F.Cu past (62–67, 63.5) if B1's re-route frees room.

---

## NOTE

### n1. VBUS is better than fab-notes says; correct the numbers.
- J601 → R306 is now 0.4 mm on B.Cu, 67 mm long, with 2 vias. That's ≈ 85 mΩ: **31 mV at 0.37 A, 43 mV at 0.5 A**.
- fab-notes still gives 180 mΩ / 65–90 mV / 0.15 mm segments.
- To do: update fab-notes.

### n2. +5V and buck sense.
- The trunk is 57.7 mm of 0.8 mm plus 2 vias ≈ 37 mΩ: 74 mV and ≈ 10 K at 2 A. fab-notes is confirmed.
- U301's VOUT sense (pin 6) runs 10 mm of 0.25–0.4 mm F.Cu to the via at R303.1 (56.25, 49.62). It no longer goes to C306, so the regulation point is the far end of a 20 mm, 0.8 mm B.Cu feeder carrying ≤ 0.4 A. That's ≈ 6 mV of offset, the opposite way to droop.
- The sense route stays east of U301, away from SW and L301.
- Pass. If you want a true Kelvin sense, take pin 6 to C306.1.

### n3. BQ76952 filter placement: the far ones are on slow nets.
- The VC10…VC1 filter parts are 1.2–3 mm from their pins.
- These are further away: VC0 (R405 7.1 mm, C405 7.9 mm), TS2 (R418 10 mm), TS3 (C413 8.5 mm), TS1 (5 mm).
- These are DC or slow nets, filtered at the far end, and there is no fast aggressor nearby.
- Nothing to do. Move C405 closer if there's room after B1.

### n4. +BATT enters only through In2 thermal reliefs.
- J203.1 and J204.1 join In2 through 0.4 mm spokes (THT thermal), 0.5 oz assumed.
- Four spokes ≈ 0.18 mΩ. At 5.2 A for 75 ms they rise < 15 K even adiabatically, and they conduct into the pad and plane.
- Pass. If PCBWay gives 1 oz inner at no cost (fab-notes ⚠️), take it.

### n5. Fab package.
- BOM 197 = CPL 197 = board minus 24 non-parts (TP × 14, H × 4, FID × 3, SG1301, DNP C601/C602).
- Every CPL X/Y/rotation matches the board to 0.02 mm / 0.1°, using the aux origin (99.95, 165.05).
- The drill file uses the same origin as the Gerbers: U301's VIN via is X48.325 Y14.977 in both.
- Free vias are tented in F.Mask ✓.
- Gerber set: 4 copper layers, mask, paste, silk, edge, PTH and NPTH ✓.
- The job file still says Finish "None": select ENIG on the form.

---

## Judged items

| # | Area | Item | Result |
|---|---|---|---|
| 1 | Placement | Block grouping and flow from the connectors | pass |
| 2 | Placement | Passives at their pins (REG1, REG18, buck, coil) | pass (n3) |
| 3 | Placement | Buck hot loop, PGND side | pass |
| 4 | Placement | Buck hot loop, VIN side | **fail** (M1) |
| 5 | Placement | GV14 coil power path J204 → Q801 → Q802 → GND | pass |
| 6 | Placement | GV14 gate clamp loop (D801) | **fail** (m1) |
| 7 | Placement | Noisy vs sensitive (buck ≥ 25 mm from U401; IMD node beside J203) | pass |
| 8 | Placement | Fine-pitch escape (TQFP-48, FH12, WSON, RAK) | pass |
| 9 | Placement | Thermal: U301 PGND vias, U303, FETs | pass |
| 10 | Placement | Connector orientation, mating, keying (J206 2×3, B18) | pass |
| 11 | Placement | Mounting keep-outs, all layers | pass |
| 12 | Placement | Fiducials, courtyards (DRC 0) | pass |
| 13 | Routing | DRC severities and ignored checks (courtyard, centred via, filters, type, tuning: none hides a defect) | pass |
| 14 | Routing | DRU custom rules: scope and justification (5 rules) | pass |
| 15 | Routing | `min_connection` | pass |
| 16 | Routing | Narrowest neck per power net (COIL, PRE, PWR_2A, PWR_05A, LED_5V_SW, VBUS) | pass (n1, n2) |
| 17 | Routing | Vias at current-carrying layer changes | **fail-minor** (m3) |
| 18 | Routing | Via-in-pad | **fail** (B1) |
| 19 | Routing | Plane continuity (no inner tracks; In1 1 piece, In2 1 piece) | pass |
| 20 | Routing | Converter ground return | pass |
| 21 | Routing | Kelvin and sense routing (cell taps via the RC filters; buck VOUT sense) | pass (n2) |
| 22 | Routing | Zone pieces after fill: F 44 / B 38 islands, all net-connected (KiCad keeps none isolated: 0 isolated-copper warnings) | pass |
| 23 | Routing | Edge and cable-exit stitching | pass |
| 24 | HV | COIL 0.5 mm, all layers | pass |
| 25 | HV | RLY_X 1.25 mm / RLY_HV 0.6 mm, all layers | pass |
| 26 | HV | CHASSIS 0.5 / 1.0 mm and spark gap | pass |
| 27 | HV | Q801 gate DRU (≤ 5.7 V across 0.2 mm) | pass |
| 28 | HV | X–MID 0.6 mm DRU (Q1001 avalanche ≈ 75 V; IPC-2221B B2, 31–150 V, 0.6 mm) | pass |
| 29 | HV | U301 escape DRU (0.12 mm, +5V sense track only) | pass |
| 30 | Copper | +BATT entry through In2 reliefs | pass (n4) |
| 31 | Release | CPL vs board (197 parts, position and rotation) | pass |
| 32 | Release | BOM vs CPL vs schematic (parity 0) | pass |
| 33 | Release | Gerber/drill set, origin, currency vs board | pass |
| 34 | Release | Mask: free vias tented | pass; via-in-pad **fail** (B1) |
| 35 | Release | Silk identity, revision, designators | pass |
| 36 | Release | Silk connector function labels | **fail-minor** (m2) |
| 37 | Release | PCBWay limits (0.12 mm gap, 0.15 mm track, 0.2 mm drill) | pass |
| 38 | Brief | Precharge (R911/Q901/Q902, PRE 0.6 mm), K1101, USB-C J601/USBLC6 | pass |

**Not judged:**
- U.FL coax exit and plug clearance against the enclosure (main-battery's CAD check).
- J201 FPC contact side against the flex (main-battery).
- Closed-box thermal (bench).
- Radiated EMI beyond the hot-loop judgement (the kicad-happy `emc` skill wasn't run).

## Highest risk, and what will hurt at bring-up
- **Highest risk:** B1.
  - It's invisible in DRC and renders, and it fails at the assembler.
  - The likely result is intermittent opens on 0402s, SOT-23s and the BQ76952 / TPS259530 / LMR60430 pins.
  - Those are the hardest faults to find on 5 boards.
  - Fix it before anything else. Either way it's cheap: a re-route, or one checkbox on the order form.
- **Bring-up:** M1 shows up as SW-node ringing on the scope at 14.6 V in; check it with a short ground spring on TP301. It is cheap to fix now.
- **intent.md / audit requirements not met:**
  - `buck-5v.md` §8 and SNAS875E §8.4.1 (M1).
  - B16 "no via in an SMD pad" (B1).
  - The rest of intent §7 (0.15/0.15 mm rules both fabs meet; 0.3/0.6 mm vias) is met.

---

## Re-check 2 (commit d84fcc4, board md5 a3a25d3a…, `pcb-review-layout-2`, 2026-11-29)

**Verdict: ORDER, once B1's 20 vias are closed.** Either way works:
- **(a)** POFV is written into fab-notes as a required order line (not a choice), including U501's EPAD holes; or
- **(b)** `viapad.py` reports 0.

Every other finding is closed.

**DRC (my run):** 0 errors, 0 unconnected, 0 parity, 1 warning. The warning is a 0.162 mm connection-width neck on /BOARD_NTC_ADC: an ADC input carrying µA, accepted ✓.

| Item | Result | Evidence |
|---|---|---|
| **B1** vias in pads | **Open in layout: 20 remain (19 that matter). Closed by POFV** | See below |
| **M1** C301 → VIN | **Closed** | 0.5 mm F.Cu track (46.80, 50.07) → (48.28, 50.07). +BATT via 0.5/0.2 at (47.43, 50.07), mid-track; its hole edge is 0.17 mm from the nearest mask opening. No via in the C301.1 or U301.1 pads |
| **m1** D801 loop | **Closed** | The D801.1 → Q801.1 path is 4.1 mm: F.Cu stub → via (107.05, 18.90) → 3.0 mm × 0.8 mm B.Cu → via (110.40, 19.25) → 1.0 mm × 0.6 mm F.Cu. GV14_MID totals 7.0 mm F.Cu + 5.3 mm B.Cu, 3 vias. The 55 mm loop is gone, and no via sits in Q802's drain pad |
| **m2** labels | **Closed** | 10 function labels on F.Silkscreen, 0 silk warnings in DRC |
| **m3** trunk vias | **Closed for the 2 A path** | Both C306 → C1202 layer changes have twins: (61.42, 62.76) + (62.20, 63.54), and (66.55, 63.54) + (67.65, 63.54). The single vias left, at (49.12, 60.47) and (57.00, 48.92), feed ≤ 0.4 A of logic and K1101 ✓ |

**B1 in detail:**
- **The gate is correct.** `viapad.py` flags a via when its hole reaches within 0.05 mm of an SMD pad's copper. That is exactly the mask opening, since `pad_to_mask_clearance` is 0.05.
  - My independent shapely check agrees: **20 vias, all centred inside a pad**.
  - The other 351 vias have their holes outside every opening.
- **The 20, worst first:**
  1. **U501.5, U501.6, U501.36:** ESP32 module lands (FLEX_NTC4_ADC, FLEX_NTC5_ADC, RXD0). A joint under the module that can't be inspected; rework means removing the module.
  2. **D403.2:** TPD1E10B09, DPY0002A 0.6 × 1 mm. The 0.3 mm hole is most of the pad.
  3. **U601.1, U601.6:** USBLC6 D− pins. Leaded and visible, so reworkable.
  4. **13 passives:** 0402/0603 C701, C1302, C1303, C309, C404, C414, R409, R414, R417, R704, R1103, R1305, TH1301. Tombstone or starved-joint risk, but reworkable.
  5. **TP403:** a test pad with nothing placed on it. Harmless.
- **Does POFV close B1? Yes.**
  - Resin-filled, copper-capped vias (IPC-4761 type VII) leave a flat, solderable pad. That is the standard via-in-pad process, and it covers all 20.
  - One trap: U501's 12 × 0.2 mm EPAD holes come from the module footprint. They are drilled as **ComponentDrill (tool T2)**, not ViaDrill. A fab filling "vias" may skip them, so name them on the order: "fill and cap all 0.2–0.4 mm holes, including the 12 × 0.2 mm in U501's thermal pad".
  - Cost and lead-time adder ⚠️ not quoted.
- **Does re-placing work? Yes,** if `viapad.py` gets to 0. If time is short, clear the first three groups (U501, D403, U601) first, but then POFV is still needed for the rest. POFV is whole-board, so a mixed approach saves nothing.
- **Dog-bones look sane.**
  - 208 vias are in new positions versus `bms.r4-finished`. Stub to pad: 19 are < 0.5 mm, 119 are 0.5–1 mm, 51 are 1–1.5 mm, 17 are 1.5–3.5 mm.
  - Power classes keep their class width at the stub (PWR_05A ≥ 0.4, PWR_2A 0.8, COIL ≥ 0.6, RLY_HV 0.4).
  - All copper clearances pass DRC.
  - In the U401 crop, every stub leaves the pad end and none crosses a neighbouring pin.
- **The eight 0.5/0.2 mm fallback vias** are U402.3, R415.2, C307.2, R702.1, R503.1, C1302.1, C1301.1 and the C301 VIN via.
  - Ring 0.15 mm, drill 0.2 mm, aspect 8:1: within PCBWay's limits ✓.
  - They do depart from intent §7 ("0.3/0.6 mm vias, rules both fabs meet"), so add a decisions.md line, and check NextPCB if it is still the alternative fab.

**New, small:**
- **m4 (MINOR, moot with POFV):** three tented vias have a mask web under 0.1 mm between their hole and a pad opening. PCBWay's minimum mask web is about 0.1 mm and its registration about ±0.05 mm ⚠️ typical values, not quoted. A misregistered mask can uncover a sliver of the hole:
  - R904.2: via (85.43, 45.52), web 0.014 mm;
  - C301.2: (46.23, 51.16), 0.057 mm;
  - U1002.5: (27.65, 31.36), 0.057 mm.
  - Fix: raise the `viapad.py` margin to hole ≥ 0.1 mm outside the opening (in-house) and nudge these three.
- **n6 (NOTE):** a dead-end GV14_MID via at (113.82, 22.38) with about 1.5 mm² of 2 mm B.Cu stub (left from the old loop; no current). Harmless; delete it if you touch the area.
- **n7 (NOTE):** the "B+ LD+ GND CHS" label at (38.2, 53.8, 90°) runs straight into D301's designator, so it reads "D301B+ LD+ GND CHS". Leave a 1 mm gap, or move the label to J203's −x side.

## Review 3 (2026-11-30, pcb-review-layout-3, fresh context)
**5577cfa: DO NOT ORDER** (0 blockers, 1 major). M1: decoupling caps 10-38 mm of copper from U701, U1002, U303, U402, U1202, U801 (in the placement all along; the earlier layout reviews didn't flag it). Minors: in-pad gate measured from pad copper instead of the mask opening (4 vias at 0.05-0.10 mm); +5V via with a 0.10 mm ring; no cap near U601.5. The earlier via-in-pad blocker is closed.

**0f1d8f7 (after B21): ORDER, 0 blockers, 0 majors, 4 minors.** M1, in-pad gate and ring closed.
| # | Minor | State |
|---|---|---|
| 1 | U1001.5 lost its cap (24.5 mm of copper) | C1001 moved to 1.4 mm in 268b5e4 (delta check pending) |
| 2 | U302 output lost C310 (9.6 mm straight) | kept, B21; ⚠️ Chris to accept, or 100 nF in rev B |
| 3 | U802.5 cap path 7.4 mm | C801 moved to 1.7 mm in 268b5e4 (delta check pending) |
| 4 | U601.5 (USBLC6 VBUS) has no cap within 59 mm | ⚠️ Chris to accept (bench-only USB), or 100 nF in rev B |

Notes: BQ_ALERT 84 mm beside BQ_MOSI (0.06-0.16 V estimated, passes; 10 k R417 would cut it); R1306.2 via 0.098 mm from the opening (2 um under target); 0.5/0.2 vias now 15. J202 matches harnesses.md and the Molex drawing. HV clearances, planes, USB skew, fab outputs: pass. Not judged: EMI, yield, stock and prices, harness as built, enclosure fit. Reviewer corrections: path lengths are supply leg only; nH figures are hand estimates; it is a fresh reviewer, so "mine included" was wrong.

**268b5e4: ORDER, 0 blockers, 0 majors, 3 minors** (first-list minors 1 and 3 closed). U302 output: C310 23.9 mm of copper away, B21's reason wrong (TPS2116 10.1). U302.3: C309 12.9 mm of copper (pre-existing). U601.5: 59 mm, bench only. Follow-up: C312 added at U302.7 and C309 moved to U302 (B22), so this verdict does not cover the current board until the delta check; placement.py now has C1001, C801, C309, C312; decap.py rail list widened.

**79f7ff4 (board md5 97593c39): ORDER, 0 blockers, 0 majors, 0 new minors.** C310/U302 output and C309/U302.3 closed (U302.2/.7 4.1 mm to C312, U302.3 3.1 mm to C309). U601.5 still for Chris. Notes: BQ_DCHG runs 0.65 mm from the left edge (rule 0.3), mind edge damage; SH_NSS passes CHG_MID at 0.68 mm (rule 0.6), passes; U302.6 VBUS to C307 9.1 mm unchanged; B22's 5.2 V figure not verified. In-pad 0 of 473, netlist diff only C312, BOM 198 = CPL 198, fab matches. Not judged: renders, EMI, yield, stock, harness as built, enclosure fit.

**e724ae2 (delta: B23, B24; pcb-review-delta): ORDER, 0 blockers, 0 majors, 2 minors.** Minor 1: hot-plug bound incomplete at low cable inductance: C603 changed to 10 nF (value only: same footprint, copper, gerbers; B23). Minor 2: black web has no margin at 0.22 mm: order note added, plain black. Not judged: PCBWay's mask handling and CPL rotations, ESD figures, USBLC6 clamping in the hot-plug model, stock. The 10 nF swap was checked by DRC, parity and BOM only.

## Review 4: clean layout (B25, B26), pcb-review-clean-layout, 2026-11-30
**0c6ae98: DO NOT ORDER, 0 blockers, 3 majors, 9 minors, all local.** M1 +5V output pour cut in two by a +3V3 track; M2 C502 (10 uF) 54 mm from U501.2; M3 C702 and C1002 reached their pins only through vias. Fixes (floor.py, so a re-route can't undo them): +5V 2 mm locked track and one-piece pour; C501/C502 stacked at U501.2 on a locked track (2.7 / 4.9 mm of copper); decoupling caps joined by locked direct tracks (`CAPS`; `paths.py` measures copper path, all 1.6-4.9 mm except U301 sense, EN and the U302 MODE strap). Minors: labels under their own headers, J203 pin by pin, TP labels beside pads; TI DYF0002A land for D403/D1202; D902 at J203.2 and three vias per side on D301/D902; R1201 on F.Cu at U1201.7; D1202 in line before J205; locked copper no longer widened (X2 and LOAD_P sense stay thin); fab-notes, mech report and request file regenerated; assembly PDF without values.

**e0805c0: ORDER, 0 blockers, 0 majors, 2 minors, 6 notes** (full recheck). Minors then fixed on top: C412 joined straight to U401.21 (3.9 mm, was 20.4) and FLEX_NTC5 crosses under the USB shell on B.Cu; delta check requested. Not judged: EMI, PCBWay rotation and mask handling, stock/price, new 0603 MPN ratings against datasheets, buck stability re-derivation, enclosure fit, closed-box thermal. 21 parts have no silk designator (assembly PDF has all).

**997b397 (board md5 bdf9dcf0, delta check): ORDER, 0 blockers, 0 majors, 0 new minors.** C412 and FLEX_NTC5 closed. Only the listed copper changed; fab regenerates identically (drill-map PDFs not compared). 367 vias. Open by choice: 21 parts without silk designators.

**Correction (2026-11-30): "by choice" was wrong for most of the 21 missing designators.** `silk_floor.py` tries only 4-7 spots per label. A 0.2 mm grid search on a copy (label box against pads, silk and other labels; not DRC-checked) finds room for 17 of 21 without moving parts: 15 clean, 2 (C411, R411) inside another part's outline box. No spot: C413, D501, R705, R906. Q1101, Q1102, Q401, U302, U601, U801, U1001 are among those that fit. Silk-only change, not made yet; to batch with main-battery's review findings, then re-run DRC, fab and a delta review.
