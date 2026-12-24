# Front LED board: intent (draft 1, 2026-11-30; geometry from spec/interface.md §5 and cad/tower17.py)

Purpose: 309 RGB pixels behind the pack's front grille (SOC bar, digits, "WE WILL WIN" dark), and the air path out through it.

| Item | Value | From |
|---|---|---|
| Pixels | 309, (k + j) even, pitch 7.78125 mm, k 0-33, j 0-20, less 7 screws and the text | spec §5; re-counted ✓ 309 |
| Air holes | Ø6, (k + j) odd: 277 nodes inside \|y\| 80, **267 drilled** ((32,1) at the header, nine near notches dropped with tower17) | tower17 `air_holes`; re-counted ; **superseded 2026-12-01: none drilled** |
| Outline | y ±80, z 36...300.9 (160 × 264.9 mm), 1.6 mm, notches at the shell screws | tower17 `_front_panel` |
| Standoffs | 4 × M3 at (±46.69, 102.25), (±46.69, 164.5), hole Ø3.4 | spec §5 |
| Heights | LED face ≤ 3.0 mm (diffuser gap, spacers on the standoffs); back 7.0 mm to the end plate below its top, free above | spec §5 |
| Power | 5 V (≈ 4.70 V at the board at 2 A with F1, ≈ 4.66 V at the far pixel) from the BMS eFuse, 2.39-2.78 A limit; firmware cap 5 W typical, 10 W peak | led-link.md |
| Data | one line, 5 V, 100 Ω at the BMS, cable ≈ 196 mm | led-link.md, spec §4 |
| Connector | Mini-Fit Jr 2×2 0039300040, same pin map as J205: 1 5 V, 2 DATA, 3 GND, 4 GND; on the back, mates upward | owner rule "mini fits for everything" |
| Assembly | NextPCB PCBA (sponsored), 2 layers, minimum 0603 passives, black mask ⚠️ | owner-requirements §6; black and 0603 were for the BMS, taken as the default here |
| Environment | front = air exit; 80 °C LED limit (Inolux) | parts/led.md |

## Draft 1 status (hw/led_gen.py, hw/run_led.sh, not a release)
- Placement ✓ DRC 0: 309 pixels, ~~276 air holes~~ (none since 2026-12-01) (one, node (32,1), dropped under the header pads), header J1 at y −72.96, pin rows z 289.9 / 284.4, body y −77.85...−68.15 ✓ main-battery.
- Data: zigzag over row pairs on F.Cu; first run left 4 of 310 nets open. 5 V pour F.Cu + B.Cu bridges, GND plane B.Cu: in work.
- Header tails ≈ 1.9 mm ⚠️ into the 3.0 mm diffuser gap. Standoffs: nearest pad edge 8.55 mm from the hole centre (M3 spacer Ø5.5 has 5.8 mm clear).
- Schematic (hw/led_sch.py): 9 sheets, netlist = spec exactly, ERC 0 errors 0 warnings. Header position confirmed by main-battery.
- Not started: silk, review, fab files. Chain, DOUT_END test point: none.

## Routed draft 4 (2026-12-01, md5 9c3e5c4c, gates.sh passes; review 4 findings closed or accepted)
- DRC all severities: 1 warning (J1 footprint differs from the library: its silk past the edge was moved to B.Fab), 0 open, 0 parity issues; 313 nets match the schematic; 0 vias in SMD pads; no copper on a foreign pad (checked in led_gen.py before KiCad can relabel it).
- Data: all on F.Cu. 5 V: F.Cu strips + 83 B.Cu bridges ≤ 2.2 mm (Chris: no empty islands), most via ends doubled. GND: one B.Cu plane behind F1; GND_IN pour at J1.
- Drop (led_drop.py, 0.25 mm grid, 2.0 A): 5 V 33 mV worst, GND 3 mV. Modelled, not measured.
- Edge rules: power copper ≥ 1.0 mm (2.0 at notches); data traces ≥ 0.5 mm. **Exceptions:** none under 1.0 mm for power copper (reviewed list in hw/led_edge_exc.json: pieces between 1.0 and 2.0 mm of a notch); pads 0.963 at the edge columns.
- ~~267 air holes Ø6.0 (of 277 nodes: (32,1) at the header and the nine tower17 drops at the notches); plain outline, no arcs.~~ Superseded 2026-12-01: no air holes.
- Not done: second review, fab files, fab quote, coil-lead and lead-bend confirmation for F1 and J1.

## Pixel swap option (2026-12-01, for the 22 Dec date; not applied)
WS2812B-2020 (LCSC lists 620 k of the V6 part; sheet read is V1.3, Adafruit copy; V6 not read ⚠️): pin order round the part is the same as IN-PI20TAT (DI, GND, DO, VDD clockwise), so a 90 degree turn keeps every net. Land: 0.7 x 0.7 pads, centres +-0.915 / +-0.55 (after the turn x +-0.55, y +-0.915) against ours x +-0.65, y +-0.60, 0.8 x 0.7. Body 2.2 x 2.0 x 0.84. So a new footprint and a rerun of the gates (edges, spacing, caps, air holes), not a re-route of the nets; 1 day est. Its channels draw 12 mA against 5 mA (Inolux name 5R5G5B): full white 309 x 36 mA = 11 A against the 2.58 A eFuse, so the firmware cap carries more weight; the 10 W cap and drop numbers were computed for the present part. Reflow and moisture limits not compared.

## Drop-in pixel (2026-12-01, Chris: "Holy shit the LEDs are expensive and long lead!!!!"; asked in PCB-7, not applied)
OPSCO SK6805-EC20 (spec A2, 2021-01-20, LCSC file): land pattern, pin numbering, body, 5 mA class, VIH/VIL, T0H/T1H, supply and operating range equal to IN-PI20TAT5R5G5B (Inolux v1.3). Dimmer: 40-160 / 80-320 / 20-80 mcd against 200-400 / 300-500 / 50-100. LCSC 0.0684 USD at 500-2499, 4536 listed. Supersedes the WS2812B-2020 option (12 mA, different pads). Not compared: reflow, MSL, standby current. NextPCB lead time not quoted.

## Colour, asked by Chris (2026-12-01, PCB-7)
Chris expected "only white or nothing"; the RGB part was chosen on the pcb side (no request found). White-only with plain 0603 LEDs and matrix drivers: about 25-30 USD for 5 boards in parts against 434 (Inolux) or about 116 (SK6805-EC20), but a new board, firmware and a BMS connector change (two wires): not by 22 Dec. White shown on RGB pixels costs nothing.

**Rod ends (main-battery, 2026-12-01, provisional until its D53 run is clean):** steel rods end 3.0 mm from the board's back at y ±72, z 51.3 and 142.3 (were 51.2 / 154.2), chassis potential. Planned with the no-hole board (MB-13): no B.Cu copper within 7.0 mm and no via within 7.3 mm of the four points; pixel GND vias and two +5 V bridges move. Today 2-6 vias sit inside each.

**Air holes removed (Chris, MB-13, 2026-12-01: "I want to delete perforated PCB"):** every "air hole" line above is history; the generator sets AIR = [].

**REV C (617 px) interface, committed to main-battery 2026-12-04:** F1 moves to the BACK side (outside the rod-end zones, near J1); nothing on the front taller than a pixel / 0603 cap except J1 tails (as today), so the diffuser has no window. Pixel at node (31,0) replaces the old F1 window.

## REV C, 617 pixels (2026-12-04; files in `revc/`, generator `revc/gen.py`)
**What changed and why:** main-battery's C2 front (MB-34) doubles the pixel grid. It has 618 nodes; (32, 1) is dropped because J1 pin 1 sits 1.2 mm from it (agreed with main-battery), which leaves 617. Row k33 (21 px) is the charge bar.

| Choice | Options looked at | Picked | Why |
|---|---|---|---|
| Pixel count | 309 (REV B) / 617 | 617 | C2 front node map (MB-34) |
| Layers | 2 (REV B: F.Cu 5 V strips + 83 B.Cu bridges) / 4 | 4: F.Cu parts + data, In1 GND, In2 +5V, B.Cu J1/F1/GND_IN | At twice the density the 2-layer bridge scheme has no room between pixels. Planes give 7 mV (+5V) and 4 mV (GND) worst drop at 2.0 A (`revc/led_drop.py`; inner copper taken as 17.5 µm ⚠️ until NextPCB's stack-up is confirmed) |
| 5 V supply | LED-board buck + B+ switch (`bms/design/parts/led-power-617.md`) / plain 5 V from the BMS, ≤ 50 % lit | Plain 5 V, no buck | Lead's spec, but **Chris hasn't confirmed it yet (PCB-23)**. A back-side area y −70…−45, z 255…275, 4.0 mm tall (25 × 20 mm, below F1) is kept free for the buck; main-battery checked it clear (≥ 3 mm from every C2 part) and holds it in spec §5 |
| Data chain | Two chains / one serpentine | One serpentine from J1, top row first, right to left | No BMS change. The charge bar is indices 0–20, one contiguous range (`revc/led_map.csv`: pixel, index, k, j, y, z, use) |
| F1 | Front (REV B) / back | Back, centre y −72.96 z 277.9, 2.54 mm tall | Pixel (31, 0) needs the front spot. Nothing on the front taller than ~1.1 mm, so the diffuser needs no window |
| Decoupling | As REV B | 100 nF 0603 per pixel + 2 × 22 µF 1206 (C618, C619) at J1 | Unchanged |

**Power:** 617 px idle ≈ 0.62 A, 3.1 W (1 mA each, 2021 datasheet; 0.5 mA in the newer one, `parts/led.md`). The BMS eFuse limit is 2.39–2.78 A, and the board is designed for 2.0 A.
- **The firmware cap must be a current budget, not a pixel count** (review REV C M1). Half the pixels at full white is ≈ 5.2 A, which would trip the eFuse.
- The rule: 0.62 A + Σ over pixels (R + G + B duty) × 5 mA ≤ 2.0 A, so Σ duty ≤ 276 channel-equivalents.
- That is ≈ 15 % of the pixels at full white, or ≈ 45 % lit in one colour.
- "≤ 50 % lit" (PCB-23) only holds for single-colour frames.
- The 21 vias in the buck reserve are plane stitching and move if the buck is chosen.

**Traps found while routing:**
- At the four rod ends, In2 keeps 6.0 mm clear (main-battery: copper ≥ 6.0, outside the M6 nut corners); vias stay ≥ 6.3 mm from rod centres.
- In the strips between the 6.0 mm keep-out and the board edge (lower corners), GND antipads cut the +5V plane into islands. Four groups (C558/C599, C579, C580) are therefore fed on F.Cu (hand links in `gen.py`, one 0.25 mm neck under a DRU exception, < 40 mA). Rule: DRC unconnected = 0 is the proof. The CORE plane-reach check alone was not enough.
- The via placer and the B.Cu data fallback could drop vias into their own-net pads (6 found). Now no via drill may come within 0.05 mm of an SMD pad (`revc/vip.py` gate).

**Gates (2026-12-04):**
- DRC 0 errors / 0 unconnected, with only the J1/LED20 library-mismatch notes;
- schematic parity 0 (`led_sch.py` → `led_names.py`, `led_sync.py`);
- via-in-pad 0;
- rod gate PASS (`revc/led_rods.py`);
- `release_check led` PASS (`revc/fab_xlsx.py`).

**Open:**
- PCB-23 (buck or not);
- the fab's inner copper weight;
- pixel idle current measured on the bench.
