# Phase 4 layout and release review: BMS rev A

**Verdict: FIX THEN ORDER.** There are 0 blockers and 3 majors. The board would probably work as routed, but three things don't meet the design's own requirements or the datasheet, and each is cheap to fix before release:
1. A custom DRC rule switches off the 0.5 mm HV clearance against every pour and plane (63 hidden violations).
2. The buck's PGND has no vias and a thin connection to its capacitors.
3. The chassis spark gap is 21 mm from the connector, and the CHASSIS net runs 0.2–0.3 mm from SPI lines and from +BATT.

Re-run the DRC after the fixes. The rule fix alone brings up the 63 violations.

| | |
|---|---|
| Gate | Phase 4: placement, routing and copper, release (pcb-review briefs) |
| Board | `hw/bms.kicad_pcb` at commit 69c679c (2026-11-29 10:39); lane HEAD ab1450b |
| Stack-up | 4 layers, 1.6 mm: F.Cu signals + GND pour / In1 GND plane / In2 +BATT plane / B.Cu signals + GND pour. 1 oz outer, 0.5 oz inner (fab-notes) |
| Criteria | Datasheets (TI SNAS875E LMR60430-Q1, TI SLUSE13B BQ76952); IPC-2221B Table 6-1; PCBWay capability; the design's own part audits (`design/parts/*.md`); owner rules in intent.md. In-house thresholds are labelled "in-house" |
| Coordinates | Board mm from the **top-left corner, +y down** (KiCad view, origin at KiCad (100, 100)). The CPL uses a lower-left origin |
| Reviewer | `pcb-review-layout`, fresh context, 2026-11-29. Nothing in `hw/` was edited. Scratch work is in the session scratchpad (`review/`) |

**Tools used:** my own `kicad-cli pcb drc` (0 violations as delivered, confirmed), with a copy of the DRU in which one condition was corrected; pcbnew Python geometry (shapely distances between every HV item and every other-net copper item on every layer); net-coloured renders of the coil driver, buck, USB, BQ and precharge areas; kicad-happy `analyze_pcb.py`, whose findings were judged one by one below.

**Counts:** 34 items judged: 22 pass, 12 deviations (3 MAJOR, 8 MINOR, plus 1 claim corrected as a NOTE). 4 items not judged (list at the end).

---

## MAJOR

### M1. The DRU rule "HV inside own footprint" switches off HV clearance for every track, via and pour. 63 hidden violations.
- **Where:** `hw/bms.kicad_dru` rule 3, condition `(A.NetClass == 'COIL' || A.NetClass == 'RLY_HV') && A.Parent == B.Parent`.
- **What's wrong:** tracks, vias and zones have no footprint parent, so `A.Parent == B.Parent` is also true for every track/via against every zone or track. The rule's 0.2 mm therefore replaces the COIL/RLY_HV class clearance of 0.5 mm everywhere except at footprint pads. The zone filler then pulled the GND pours and both inner planes to 0.20 mm from the HV copper.
- **Evidence:** in a scratch copy I changed only this condition to `... && A.Type == 'Pad' && B.Type == 'Pad' && A.Parent == B.Parent` and re-ran DRC. It gives **63 clearance violations, all HV track or via against zone, all at 0.200–0.48 mm**:

  | Net | Where (examples) | Count |
  |---|---|---|
  | `/CHG_RLY_X` (charger-relay coil node) | B.Cu track (42.1–44.2, 14.4); via (41.68, 26.75); via (41.41, 24.08); F.Cu (43.9–44.6, 26.8–27.9). Pours on F/B.Cu, In1 GND, In2 +BATT | 19 |
  | `/10. CHARGER RELAY/CHG_MID` | F.Cu (40.3–43.5, 23.8–34.2); vias (41.18, 29.96), (43.52, 24.41) | 22 |
  | `/GV14_X2` | F.Cu track at R807 (115.6, 18.84) and to J204.2 (116.76, 20.00): GND pour at 0.20 mm | 5 |
  | `/8. CONTACTOR/GV14_MID` | B.Cu (112.15, 17.09); vias (112.92, 14.60), (113.61, 23.72), (109.80, 17.09) | 17 |

- **Rule and effect:** `charger-relay-driver.md` §5c puts CHG_RLY_X at **up to ≈ 120–150 V** when both clamps act (DCHG trip or the 5 V rail dying while energised). For that band, IPC-2221B Table 6-1 requires:
  - B4 (conductors under solder mask): **0.4 mm**. CHG_RLY_X and CHG_MID tracks sit **0.2 mm** from the GND pour, so 0.2 mm under the requirement.
  - A6 (uncoated pads): **0.8 mm**. The X pads are at 0.50–0.55 mm: J206.2 to the BTN_IN track 0.507 and to the BQ_ALERT track 0.523; Q1001.3 to the D1001-K track 0.55; R1005.1 0.543. That is 0.25–0.3 mm under.
  - The audit itself asks for **≥ 1.25 mm on X and ≥ 0.6 mm on M**.
  - Inner layers (B1, 101–150 V, 0.2 mm) pass even at 0.2 mm.
  - GV14_X2 (≤ 80 V, B4 51–100 V = 0.13 mm) passes IPC but not the class's own 0.5 mm.
- **Physical effect:** small. It's a millisecond transient inside a closed box, and 0.2 mm under mask won't arc at 150 V. But it's a rule failure, and the DRC that should have caught it was disarmed ("a DRC item that doesn't run is a check not done").
- **Fix:**
  1. Change the condition to `(A.NetClass == 'COIL' || A.NetClass == 'RLY_HV') && A.Type == 'Pad' && B.Type == 'Pad' && A.Parent == B.Parent`, refill the zones and re-run DRC.
  2. Set RLY_HV clearance to **0.8 mm** (IPC A6 for exposed pads at 101–150 V). Move the BTN_IN and BQ_ALERT tracks off J206.2 and the tracks off Q1001.3 and R1005.1 to keep 0.8 mm.
  3. Or record in `decisions.md`, with the owner's acceptance, why the 150 V double-clamp case doesn't need A6.
- **Status:** to do.

### M2. The LMR60430 (U301) PGND has no vias, and its links to C_IN and C_OUT are 0.2 mm tracks and pour necks.
- **Where:** U301 at (49.0, 51.0), pad 2 PGND bar from x 47.75 to 50.25 at y 51.0. C301 (100 nF HF input cap) at (46.8, 50.55); C302 and C303 (4.7 µF bulk input) at (44.7 / 42.1, 50.05); C305 and C306 (22 µF output) at (51.2 / 53.8, 59.0).
- **Evidence:** pcbnew query and net-coloured render (`buckz.png`):
  - The PGND pad has **no vias** and no GND via within 2.5 mm. The nearest are (45.9, 52.0), (48.2, 47.8) and (52.7, 49.3).
  - The pad's copper connections are **3 × 0.2 mm tracks**. The F.Cu GND pour (zone clearance 0.3 mm) reaches it only through narrow necks between the fine-pitch pins.
  - The C302 and C303 GND pads connect back through 0.2 mm tracks: 3.3 mm and 5.9 mm from the VIN pin.
  - The output-cap return to PGND is about 7 mm through pour around TP301 and the SW copper.
- **Rule:** TI SNAS875E §8.4.1 asks to place C_IN as close as possible to VIN and GND with wide, short traces. §8.4.1.1 says: "This pin [PGND] must be connected directly to the ground of the input and output capacitors… Thermal vias must be evenly distributed under the PGND pin." Fig. 8-38 shows C_INHF and C_IN on the pins. The design's own audit `buck-5v.md` §2 says "PGND: ground plane, via array", and §8 asks for C_IN directly across pins 1–2 and thermal vias into the inner planes.
- **Effect:**
  - The hot-loop inductance through C301 rises by roughly 1–2 nH (0.2 mm tracks, about 1.2 mm), and the bulk-cap loop by about 5 nH. That means more SW-node ringing and more EMI on a board that shares a box with the Wi-Fi antenna lead.
  - Thermal: `buck-5v.md` §6 gives T_J ≈ 101 °C at 60 °C air and 0.75 W, using an assumed θ_JA of 55 °C/W. That assumption needs the PGND vias. Without them θ_JA tends toward the JEDEC 84.5 °C/W, so **T_J ≈ 123 °C** at 3 A: still under 150 °C, but with half the margin.
- **Fix:**
  1. Add 3 vias in PGND at x = −0.7, 0 and +0.7 mm, y = 0 (TI's positions; ⌀0.2–0.25 mm drill / 0.45 mm pad), **filled and capped** (PCBWay "via in pad, resin filled") or tented from B.Cu.
  2. If via-in-pad isn't wanted: put 2 × 0.3 mm GND vias at each end of the PGND bar, ≤ 0.5 mm from the pad. Then join PGND, C301-GND, C302/C303-GND and C305/C306-GND with solid copper: a local GND zone with a U301-scoped clearance rule, or a wide track of ≥ 1 mm.
  3. Move C302 so its GND pad abuts the PGND bar end.
  4. Widen the BOOT track from C304 to pin 4 from 0.2 to ≥ 0.4 mm (TI: "wide traces for CBOOT").
- **Status:** to do. Re-review the buck crop afterwards.

### M3. The chassis spark gap is 21 mm from J203.4, and CHASSIS runs 0.2 mm from SPI and 0.3 mm from +BATT.
- **Where:**
  - CHASSIS enters at J203.4 (29.9, 45.06). SG1301 (0.3 mm gap to GND) is at (50.82, 43.19).
  - The net is 45 mm long (18.7 mm on F.Cu, 26.4 mm on B.Cu) with 5 vias: (34.6, 41.8), (40.2, 41.8), (50.8, 44.6), (57.3, 43.9), (62.1, 42.1).
- **Evidence (geometry):**
  - CHASSIS copper is 0.20–0.22 mm from SH_MOSI and SH_MISO (the shunt SPI lines), +3V3, Net-(D1002-K) (Q1003.1) and R1007.1.
  - **The J203.4 pad (bare) is 0.204 mm from an SH_MISO track.**
  - J203.4 and every CHASSIS via are 0.30 mm from the **In2 +BATT plane**.
- **Rule:** `ad-dividers.md` §2 (review M4): "a copper spark gap ≈ 0.3 mm from the J3-4 net to ground **at the connector**… keep the chassis net **≥ 1 mm from B+/LOAD+** copper".
- **Effect:**
  - An ESD strike on the chassis lead travels about 20 mm of trace and 2 vias (≈ 20–25 nH) before it reaches the gap: ≈ 0.6–0.8 kV of extra drop at 30 A/ns.
  - The first places to break down are then the 0.2 mm gaps to the shunt SPI (into the ESP32 and TXU0304) and the 0.3 mm gap to +BATT, not SG1301.
  - The +BATT gap also sits in the insulation-monitored path: a breakdown there connects B+ to the chassis.
- **Fix:**
  1. Move SG1301 to within 3 mm of J203.4, with its GND side going straight to J203.3 or to two GND vias.
  2. Put R1309, R1310 and R1311 (the IMD divider) next to J203 too, so CHASSIS is a short run on one layer with no vias.
  3. Keep CHASSIS ≥ 1 mm from +BATT and LOAD_P on every layer: In2 keepout around J203.4 and any CHASSIS via. Keep it ≥ 0.5 mm from logic (in-house): a CHASSIS net class with 0.5 mm clearance and a DRU against +BATT.
- **Status:** to do.

---

## MINOR

### m1. The GV14 FET pair is placed back-to-front: GV14_MID goes through B.Cu on single vias, and Q802's source has one GND via.
- Q801 (112, 17) and Q802 (112, 23) are both rotated 180°. Q801's source pads (y 15.55) face away from Q802's drain tab (y 22.5–25). GV14_MID therefore goes F.Cu → one 0.8/0.4 mm via (112.92, 14.60) → 12 mm on B.Cu → one via (113.61, 23.72).
- Q802's source (5.2 A) has **one** 0.3 mm GND via within 3 mm, at (113.51, 21.55), plus the F.Cu pour.
- The D801 clamp loop (anode → via → B.Cu → via → Q801 source; cathode → 6 mm of 0.15 mm track → Q801 gate) is about 14 mm long.
- **Effect:** adiabatic rise at 5.2 A for 75 ms, 20 µm plating:
  - 0.4 mm via: ≈ 16 K;
  - 0.3 mm via: ≈ 28 K.

  Both survive, but each is a single point of failure and the loop is larger than it needs to be.
- **Fix:**
  1. Rotate both FETs to 0°, so Q801's source sits directly above Q802's drain tab. Join them with F.Cu copper ≥ 2 mm wide and drop the B.Cu run and both vias.
  2. Add ≥ 4 × 0.3 mm GND vias at Q802's source pads.
  3. Put D801 against Q801 pins 3–4.
- **To do.**

### m2. The COIL class width (1.0 mm) is half the audit's requirement, and nothing records why.
- `gv14-driver.md` §10 asks for "≥ 2 mm traces / 5.5 A".
- For the real 75 ms pulse, 1.0 mm × 35 µm is fine: ≈ 8 K adiabatic, matching placement.py's comment.
- But if the GV14's internal economizer fails and the coil stays in pick-up, 5.2 A continuous gives ≈ **58 K** rise (IPC-2221 external chart, 1 mm, 1 oz); the 0.8 mm neck on GV14_MID gives more.
- **Fix:** widen X2 and MID to 2 mm where there's room (there is, right of Q801), or add a `decisions.md` row accepting 1.0 mm for the pulse-only case.

### m3. The BQ76952 REG1 capacitor is 19 mm from its pin, and the REG18 cap is 4 mm away.
- C409 (2.2 µF, REG1) is at (32.82, 32.59), 19.2 mm from U401 pin 35, over 0.15–0.2 mm track. SLUSE13B §7.5 asks for C_EXT ≥ 1 µF from REG1 to VSS.
- C408 (4.7 µF, REG18) is 4.1 mm from pin 24. SLUSE13B §18.1: "as close to the REG18 pin as possible, with minimized trace inductance".
- **Fix:** put C409 (or an added 1 µF) and C408 within 2 mm of their pins, each with a GND via at the cap.

### m4. Copper sits under the mounting hardware.
- On every layer, copper reaches 0.25 mm from the ⌀3.2 mm walls of H201–H204: GND pour on F and B (under the M3 head and the standoff), In1 GND, and the **In2 +BATT plane 0.25 mm from the hole wall**.
- Checklist §9 asks for no other-net copper under mounting hardware. Whether the screws can reach the chassis depends on the G10 bridge hardware ⚠️.
- **Fix:** keep-outs of ⌀7 mm on F.Cu and B.Cu (head 5.5 mm + washer) and ⌀5 mm on In1 and In2.

### m5. There are no fiducials.
- 205 SMD parts, 0.5 mm TQFP-48, 0.5 mm FPC and 0.5 mm WSON, with no fiducial on the board (kicad-happy FD-001).
- PCBWay can use pads or panel-rail fiducials, but global fiducials are standard.
- **Fix:** 3 × ⌀1 mm copper fiducials with ⌀2 mm mask openings at three corners, clear of the M3 keep-outs.

### m6. Silkscreen: most designators are hidden, three are misplaced, and the connectors have no function labels.
- 175 of 218 reference designators are hidden.
- Three labels sit on the wrong part:
  - "D301" is inside L301's outline at (45.8, 57.5);
  - "D902" is inside R911's outline at (68.0, 55.6);
  - "U801" is inside U501's courtyard.
- J202–J209 carry only designators. The board has four identical 2-pin housings (J204 GV14, J207 INV, J208 BTN, J209 NTC) and three identical 2×2 housings (J203 power taps, J205 LED, J206 charger relay). Mis-plugging the J203 harness into J205 puts B+ on LED_5V_SW and LED_DATA.
- **Fix:**
  - Show designators for all ICs, FETs, diodes, connectors and TPs at least (or ship an assembly drawing, see n5).
  - Move the three misplaced labels.
  - Add function and pin-1 text at each header, e.g. "B+ LD+ GND CHS".
  - Consider different harness lengths, or the board-edge positions, as the mis-plug guard, and record it.

### m7. The board setup has `min_connection` = 0.
- Zone necks aren't checked, which is why M2's 0.25 mm PGND necks pass silently.
- **Fix:** set `min_connection` to 0.2 mm (or per class in the DRU) and re-run.

### m8. The "LMR60430 pin escape" DRU rule is broader than its justification.
- The condition allows 0.12 mm between *any* U301 pad and *any* track inside U301's courtyard.
- Only the FB (+5V) track actually uses it: 0.121 and 0.145 mm from PGND, and 0.18 mm from the PG pad. The justification holds for that track.
- **Fix:** add `&& B.NetName == '+5V'` to the condition.

---

## NOTE (nothing to do unless stated)

### n1. The VBUS drop claim is low; the temperature claim holds.
- J601 → U302 runs about 44 mm of 0.15 mm, 15 mm of 0.25 mm and 2 mm of 0.2 mm, 1 oz outer, plus vias: **≈ 180 mΩ**.
- Drop: **65 mV at 0.37 A, 90 mV at 0.5 A**, against the claimed 50 mV.
- ΔT of the 0.15 mm segments: 3.5–6.5 K (IPC-2221 external). The ~6 °C claim holds.
- LDO headroom stays ≥ 0.6 V from a 4.4 V VBUS.
- **To do:** correct the number in the notes.

### n2. The +5V necks are all on low-current branches.
- Every +5V segment narrower than 0.8 mm is on a branch to logic (LV1T34s, TXU0304), the K1101 coil pulses or the shunt's 5 V supply: ≤ 0.1 A, ≤ 1 mV.
- The trunk.py LED trunk is ≈ 60 mm × 0.8 mm ≈ 37 mΩ: 74 mV and ΔT ≈ 10 K at 2 A.
- Pass.

### n3. The "Q801 gate to source, clamped by D801" rule is justified.
- V_gate − V_MID ≤ 5 V (buffer) + 0.7 V (MID ≥ −0.7 V through Q802's body diode).
- V_MID − V_gate ≤ 0.9 V (D801).
- The gate net can follow the mid node up to ≈ 25–35 V during a simultaneous turn-off, but the rule only concerns the MID-to-gate pair. 0.2 mm is fine for ≤ 6 V.
- It holds only while D801 is fitted (it's a BOM part, not DNP ✓).

### n4. USB routing is acceptable for full speed.
- USB D+ and D− are routed separately, partly on B.Cu, where their reference is In2 (+BATT).
- That's acceptable at 12 Mb/s full speed (no impedance requirement, fab-notes).
- The USBLC6 sits between the receptacle and the ESP32 ✓.
- The VBUS damping (R306 + C308, C307) is 55 mm from J601 at U302. The 55 nH of track is small next to the cable's ≈ µH, so the simulation in usb-c.md still applies.

### n5. Fab package: consistent, with small fixes to the order details.
- BOM (197) = CPL (197) = board minus 21 non-parts (TP ×14, H ×4, SG1301, DNP C601/C602) ✓.
- Every CPL X/Y/rotation matches the board, with the origin at the outer edge of the Edge.Cuts line (99.95, 165.05): a uniform 0.05 mm offset from the nominal corner. That's harmless; mention it to PCBWay.
- Gerbers: 4 copper layers, mask, paste, silk, edge, PTH and NPTH drills ✓. Drills: 0.2 mm (U501 EPAD only), 0.3/0.4 mm vias, 1.2 mm (AC05), 1.8 mm (Mini-Fit), 3.0/3.2 mm NPTH ✓.
- The job file says Revision "rev?" and Finish "None": state ENIG and rev A on the order.
- Because most designators are hidden, include a PDF assembly drawing (F.Fab + F.Silk with pin-1 and cathode marks) for PCBWay's polarity check.

### n6. U501 EPAD has 12 open 0.2 mm vias.
- These come from the ESP32 footprint, so expect solder wicking.
- Ask for plugged vias or B.Mask tenting, or accept it: the module is grounded through its pins too.

### n7. The In2 +BATT plane is 0.3 mm from the routed edge.
- That's inside PCBWay's rules. A 0.5–1.0 mm pull-back is cheap insurance for a battery plane in a metal box.

### n8. The +5V LED trunk runs under R911.
- The trunk (y 61.8) passes under the AC05 body (R911, x 71–89).
- Energy per precharge is small, and the B10 hardware limit caps the time at ≤ 1 s, so the body stays near ambient. Fine.

### n9. J201's FPC mounting pads are joined by a stray track.
- A 9 mm track on net "unconnected-(J201-MountPin-PadMP)" joins the two mounting pads. Harmless.
- Tie them to GND (better for ESD at the flex entry) or delete the track.

### n10. U303's tab has little heat-spreading copper.
- The TLV1117LV33 tab (+3V3) has only 0.4 mm tracks.
- Average dissipation is ≈ 0.17 W (+25 K at about 150 °C/W); the 0.6 W peaks are short. Fine.
- Add copper to the tab if it's free.

### n11. The upper FET gates are fine.
- The upper charger-relay FET gate (10 kΩ + BAS116) and the GV14 upper gate (1 kΩ + BAS116) are placed and connected as the audits describe ✓.

---

## Judged items (pass / fail)

| # | Area | Item | Result |
|---|---|---|---|
| 1 | Placement | Block grouping and flow from the connectors | pass |
| 2 | Placement | Passives at the pins they serve | **fail**: C409 (m3), C302/C303 (M2) |
| 3 | Placement | Critical loops: buck hot loop | **fail** (M2) |
| 4 | Placement | Critical loops: GV14 coil path (J204 → Q801 → Q802 → GND) | pass with m1 |
| 5 | Placement | Noisy vs sensitive (buck vs BQ, IMD 20 ms RC, ESP32) | pass (buck ≥ 25 mm from U401; IMD node filtered) |
| 6 | Placement | Escape room for fine pitch (TQFP-48, FH12, WSON, RAK) | pass |
| 7 | Placement | Thermal: U301 | **fail** (M2); LDO and FETs pass |
| 8 | Placement | Connector orientation and mating (edges, rot) | pass (vs placement.py anchors; enclosure fit is main-battery's check) |
| 9 | Placement | Mounting-hardware keep-outs | **fail** (m4) |
| 10 | Placement | Assembly: courtyards (0 overlaps), polarity marks, THT access | pass; fiducials **fail** (m5) |
| 11 | Routing | DRC config: severities | pass (only courtyard / filter / centred-via checks ignored; none hides a defect) |
| 12 | Routing | DRC config: custom rules | **fail** (M1); m8 |
| 13 | Routing | DRC config: min_connection | **fail** (m7) |
| 14 | Routing | Narrowest neck per power net vs required width | pass (n1, n2); COIL m2 |
| 15 | Routing | Vias where current changes layer | **fail-minor** (m1) |
| 16 | Routing | Plane continuity (inner layers carry no tracks) | pass |
| 17 | Routing | Converter ground return | **fail** (M2) |
| 18 | Routing | Kelvin sense: cell taps via 20 Ω/220 nF; SRP/SRN to VSS at the pins (shunt is off-board over SPI); buck FB from C306 through a separate B.Cu run | pass |
| 19 | Routing | Zone pieces after fill: In1 1 piece, In2 1 piece; F/B pours 36/32 pieces, all connected (island removal = always) | pass |
| 20 | Routing | Ground stitching at edges and cable exits | pass (THT GND pins tie the planes; no fast edges leave the board) |
| 21 | Routing | Copper under mounting hardware | **fail** (m4) |
| 22 | HV | COIL and RLY_HV clearance, all layers | **fail** (M1) |
| 23 | HV | CHASSIS net and spark gap | **fail** (M3) |
| 24 | HV | Q801 gate DRU justification | pass (n3) |
| 25 | HV | LMR60430 escape DRU justification | pass, scope too broad (m8) |
| 26 | Release | CPL vs board (position and rotation, 197 parts) | pass (n5) |
| 27 | Release | BOM vs CPL vs schematic (parity 0) | pass |
| 28 | Release | Gerber and drill layer set | pass (n5) |
| 29 | Release | Silk identity and revision ("Claude battery pack BMS rev A 2026-11") | pass |
| 30 | Release | Silk designators and connector labels | **fail** (m6) |
| 31 | Release | PCBWay limits: 0.12 mm gap ≥ 0.1; 0.15 mm track; 0.2 mm drill | pass |
| 32 | Brief | Precharge FETs and R911 placement | pass (n8) |
| 33 | Brief | K1101 placement; reflow note in fab-notes | pass |
| 34 | Brief | USB-C J601 / USBLC6 / VBUS damping | pass (n4) |

**Not judged:**
- U.FL cable exit and the plug's mating clearance against the enclosure. Only the board side was checked: nothing tall within 3 mm of the module's U.FL.
- J201 FPC contact side against the flex. That belongs to the flex/CAD check with main-battery.
- Full-board thermal in the closed box (bench item).
- Radiated EMI beyond the hot-loop judgement. The kicad-happy `emc` skill wasn't run.

## Highest risk, and what will hurt at bring-up
- **Highest risk:** M2. A buck with no PGND vias is the most likely part to misbehave on the bench (ringing, jitter, heat at LED load), and it's the hardest to rework once built.
- **Bring-up pain:**
  - The hidden designators (m6) make probing slow.
  - The 21 mm CHASSIS run makes the IMD reading sensitive to SPI activity: the 0.2 mm adjacency to SH_MISO and SH_MOSI couples the 500 kHz clock into a 2 MΩ node. The ADC's 20 ms RC filters most of it, so it's a minor reading offset ⚠️ not quantified.
- **intent.md requirements not met by the layout:**
  - §7 "design to rules both fabs meet (0.15/0.15)" is met, except U301's documented 0.12 mm.
  - The audit requirements in `ad-dividers.md` §2 (M3), `buck-5v.md` §2/§8 (M2), `gv14-driver.md` §10 (m2) and `charger-relay-driver.md` §5c (M1) are not met.
