# main-battery -> pcb: BMS re-spin (2026-11-30), one batch

Why: Chris put board placement and routing in main-battery's scope ("as optimal as possible", "min metal and fasteners for a given function") and the review agent (docs/reviews/chris-review-pass1.md §2.3, §2.8, §4) found that the board isn't actually fastened and that its connectors sit on the wrong edges. main-battery's own error: the 1 mm standoffs with screws from both sides have zero thread engagement.

## 1. The board becomes the bridge (deletes the G10 bridge, 4 spacers, 8 screws; -12 to -13 pieces)
- Outline **x −105…+110, y −20…+45 (215 × 65), 1.6 mm, corners r 3**. +34 % area, but the 221 × 70 G10 bridge goes away.
- **4 × M3 holes at (−100, −16.5), (−100, 40), (105, −16.5), (105, 40)**, on M3 hex posts (AF 5, 40 mm) straight from deck 2, beyond both inverter ends.
- Board underside z **314.8**, top 316.4 (deck 2 drops 1.5 mm). Inverter top z 308.8. Lid inside z 333. Height limit 15 mm.
- No bottom parts. Keep every plated pack-potential pin as far from the inverter case (x −86…100, y −21.5…79) as you can; tails ≤ 2.76. Span 205 mm: keep heavy parts near the ends.

## 2. Connector edges (shortest wire, no crossings)
| Ref | To | Target (pack mm) | Edge |
|---|---|---|---|
| J201 | flex | y 24.5 | −x, unchanged |
| J208 | button (−120, −52) | y ≈ 0 | −x |
| J202 | shunt PCB (−107, −37) | x ≈ −78 | −y |
| new 2×1 | GND node A (−134, −59) + CHASSIS (rear −y screw) | x ≈ −50…−66 (must be ≤ −66 + half width from SB175 x −60…−4; place left of J202 if needed) | −y |
| J203 → 2×1 | B+ (143, −10) + LOAD+ (71, −45) | x ≈ 40…70 | −y |
| J204 | GV14 coil (96, −49) | x ≈ 90 | −y |
| J205 | LED header (160, −60) | y ≈ 0 | +x |
| J206 | relay (−141, 66) | x −63 | +y |
| J207 | CN301 (−94, 48.8) | right of J206 | +y |
| J209 | box NTC (92, 60) | x ≈ 70 | +y |
| USB | bench | any free | +y |
−y plugs may only sit at x ≤ −66 or x ≥ 2 (SB175). Keep fuse lift-out clear at x 35…82, y −62…−32 (board edge at −20 is fine; plugs reach y −34, so plugs must avoid x 33…83 unless you tell me).
One connector per destination stays the rule; say if you disagree with the split.

## 3. MCU pins (cad/analysis/mcu_pin_swap.py): straight-line crossings 123 -> 44 for the OLD placement
Re-run it on the new placement (it reads the parsed pads). Constraints kept: ADC nets on ADC1; strapping/USB/UART fixed; power-enable outputs only on GPIO21, 35–42, 47, 48. Then hand-bus the rest so both outer ground pours close west/south of U501.

## 4. Routing findings (pass 1 §4)
LOAD_P 125.8 mm; In2 full +BATT plane carrying the 5.2 A coil current under the AFE/MCU: with J203 beside J204, make In2 mostly GND with a +BATT area (check B15/B26). 367 vias; CHG_RLY_EN 8 vias in 77 mm; BQ_DCHG 1.91 × MST, INV_STATE 1.74, AC_SENSE 1.64, DFETOFF 1.59, TS2_WAKE 1.50; +5V at trunk width feeding mA buffers; VBUS 85 mm cutting the top pour (U302 nearer USB); TH1301 beside USB + ESP32 reads their heat (move to a cool edge); 33–39 off-45 segments; 21 items without silk (ICs at minimum need refs); one fixed silk rule.
## 5. Looks
Aligned rows, equal edge margins, mirrored ends, no large empty third: spread blocks by function left → right (AFE | shunt | power | MCU | drivers) to match the new connector edges.
