# Sense flex route and plug-in experience (Chris, 2026-11-30)

> "Iterate on the flex PCB and my experience plugging in connectors. All runs should be minimal stress on corners and easy to plug in. My instinct is that routing the flex PCB through the G10 board will be difficult."

## 1. Requirements
| # | Requirement | Source |
|---|---|---|
| R1 | No threading of the flex through a closed hole while a deck is being lowered | Chris 2026-11-30 |
| R2 | Out-of-plane bends few, straight, R ≥ 3 mm (static, once), no vias/pads/pours in them; sideways moves are cut in the outline, not folded | v14-design-notes §1 |
| R3 | The connector end is a straight run of ≥ 20 mm, reached from above with the lid off | Chris |
| R4 | Flex contacts face DOWN at J201 (FH12-12S-0.5SH bottom contact); tail tip 6.5 ± 0.07 wide, 0.30 ± 0.05 thick, exposed ≥ 3.5 | pcb, connectors-revB-audit.md |
| R5 | Every lead bends ≥ 3 × OD on the centre line; PE leads also ≥ 2.5 × OD on the inside of the bend (review floor, D59); every connector can be gripped, seen and unplugged | 3 × OD: Chris's post "It Must Be Beautiful" (skills/mech-design/LESSONS.md 15); 2.5 × inside: review-pebond6 MINOR 3 / team lead; D59; `bends17.py` (gates PE leads), `plugaudit17.py` |

## 2. Flex: routes considered
| Route | Why it lost / won |
|---|---|
| Old: closed slots in deck 1 and deck 2 at x −122, y −17 | Two 9 × 3 mm slots, threaded blind under the charger and then the inverter while they are lowered. Model had sharp corners. **Lost** |
| Open notches in the deck edges | No threading, but a 28–45 mm notch into each deck, next to the rear posts. **Lost** |
| **Outside the rear edges of both decks (x −158.5)** | 2 straight bends, no slots, the tail just stands against the rear wall (7 mm gap, 2.5 mm off the decks) while decks go in. Tail 198.8 mm to the tip (pcb; taped to the rear plate, not the end plate). **Chosen** |
| Connector on the cell tops, or a wire harness instead of the flex | Extra connector and five sense leads. **Lost** |

**Chosen path:** spine y +17 → over the rear end plate → bend 1 (R 4) up → in-plane jog to y 36 (clear of the 40 mm fan) → bend 2 (R 4) toward +x at z 323.9 → jog to y 24.5 → straight into J201. With two same-sense bends, the face that is UP on the cell tops ends DOWN at J201: contacts on that face. Slots removed from both decks (two fewer waterjet features).

**Assembly:** flex screwed to the busbars on the bench; tail folded up and taped to the rear end plate; module in; deck 1 and deck 2 lowered beside it (nothing to thread); tail let down over the fan's +y side, then: lift J201's lever, push the squared tail in against its ears, press the lever down.

### 2b. Tail 2 (2026-12-01, D54; replaces the path above)
- **Why:** the 80 mm fan (Chris) sits where the old tail stood, and v16-lite (D53) lowered the busbars 5.9 mm while the BMS stayed up: the old tail was 5.9 mm short.
- **Path:** spine y 17 → flat S under deck 1 (neutral z 203.05) → +y to y 62.5 → bend 1 (R 7) → riser x −159, y 57.9–67.1 → bend 2 (R 7) → shelf z 324 → J201 (unchanged). 9.25 mm strip, 0.85 mm taps, slack 2.6 mm; riser 109.3 mm (106.7 needed). Live board 08095e83; my model reads `cad/flex_tail17.json` and fails if the riser is short.
- **Numbers:** 16 mm to the fan, 2.85 to the relay body and deck-1 edge, 6.6 to the rear plate (nominal; not in the ± copper list), 0.2 over bus_A's −x end (tape the deburred edge).
- **Losing:** −y lane (fan then off-centre or the lane blocked by a standoff and the ground ring); in-plane jog above z 225 (edge reaches 231.5).
- ⚠️ 2.6 mm slack bows up to ≈ 10.6 mm (estimate): MB-16. Whole flex 110 mm tall: panel price rises.

## 3. Connectors (all plugs, lid off; numbers from `plugaudit17.py` on the model)
- **Easy (board edge):** J2, J3, J5, J6, J7, J8: 96–100 % visible from above, ≥ 46 mm of pull room. J4 and J3 sit 2.9 mm apart: only the pair a hand can't straddle (unplug J204 first from its −x side, or move it: asked pcb: **no**, J204 at x 78 lands in the precharge resistor, a re-placement; silk prints "GV14 COIL: OUT FIRST").
- **Bench-only (under the board by design):** CN100, CN301 and both PP45 halves (9–44 % visible). They are plugged on the bench before deck 2 goes in; unplugging later means lifting the BMS board (4 screws, 8 plugs).
- **C13:** slides in along −x after the deck-1 screws.
- **Latch:** Mini-Fit latch on top, reached from above with the board in place (pcb). ⚠️ Mating force unconfirmed (search summaries: ≤ 6.9 N mate, ≥ 3.4 N unmate, 2004; 14.7 N insertion, 2016); 30 mating cycles max (Molex part sheet, read by pcb). Never mate live (Molex).

## 4. Wire bends
First count 18 of 26; now **12 of 26** under 3 × wire OD (loose bundles judged per wire) (worst A2 0.8, LED 0.9, P2 1.2). Re-slacked and re-routed; new numbers in this file when the run is done. A 10 AWG lead needs R ≥ 17.7 mm, so a short lead between two fixed connectors may not reach it: those get listed as such, not hidden.

## 4a. Flex, pcb's design so far (lanes/pcb/flex/, 2026-11-30)
- Spine moved to **y +17** (pcb's idea): one vertical jog of 19 mm instead of 51; developed length 198.8 mm to the tip (was 217.4); 11.3 mm straight after bend 1; jog ends 4.6 mm under the fan. Three taps on the −y side get 43 mm tabs that cross y 0 only at cell boundaries (clear of the vents by 1.0 mm).
- Two copper layers, vias only in the stiffened spine, 0603 NTCs on the tap tabs, M3 screw as the tap contact: bare ISO 7380 M3 × 5 A2 head on the ring, no washer, 0.6 N·m max (torque.md [joint:flex-tap], 2026-12-07).
- **The old "fusible neck opens in milliseconds" rule is false** for a short at the connector: 0.3 mm × 18 µm traces limit it to ≈ 1–1.7 A. New: 0.50 mm tap traces, 0.10 × 3 mm neck, 31–83 ms on paper for every adjacent pair; ⚠️ coupon test before ordering; chip fuse per tap is the open fallback.
- REG12 bug found by pcb in the BQ OTP list (0x0D → REG2 off, contactor dead): corrected to 0xFD.

## 4a-2. Derisked flex (Chris via pcb, 2026-12-01: "I'm fine with flex, just so long as it's not high risk")
- ⚠️ **Not decided by Chris (2026-12-01, PCB-9, their own correction via pcb):** A neck only, B neck plus chip fuses, C chips only. The copper (bfb4f6e4) is the same for A and B; only the parts list differs. Earlier text here said chip fuses had replaced the necks: that was pcb's and ops' reading. Part under consideration: Vishay MFU0603 0.5 A.
- **Bends at R 7 on the R 4 outline** (chosen: 2.58 mm shorter path becomes slack; a new outline for R 7 would leave a tight hand bend short). Distances to decks, posts, fan, rear plate unchanged at 2.5 mm; end plates and rods not covered by that check. Form over a Ø14 rod.
- **Loop compliance [calc], beam model, no out-of-plane buckling:** growth hard limit 2.85 mm, front fixed. T1/T3/T5 loops 0.45 N/mm, ≤ 0.42 % edge strain; T2/T4 loops about 7.5 N/mm, so the free spine follows them: ±0.72 mm each, **1.8 % edge strain** (1.5 % before the longer stiffener). Fix asked: narrower legs. ⚠️ Not measured.
- Losing options: rigid FR4 tap board clamped at 5 taps (2.13 mm end to end; slots do not work once clamped); straight FFC at y 24.5 (fan fills the rear gap to y 27.8; needs J201 at y ≥ 32, a BMS connector move); ring-lug wires with fuses on the BMS (0.3–0.5 m unfused, over W3's 178 mm).

## 4b. Order for the fit check (with the parts order, not now)
2 × FH12-12S-0.5SH(55), 1 × 0.5 mm 12-way FFC, 5 × ISO 7380 M3 × 5 A2 (the 5 D10 spares: buy 16, design uses 11; also the bench ring test). Used to measure insertion depth, the connector's front face, and whether the ears clear the open lever.

## 5. Open
- ⚠️ Flex outline, stack and stiffener: pcb. Insertion depth unmeasured (measure a real FH12).
- ⚠️ A skewed tail can bridge two neighbouring cell taps (0.25 mm, 3.2–3.65 V) through the necks; not verified that the necks open.
- ⚠️ Flex behaviour over the rear end plate with the cells growing 2.85 mm: the tail has slack in the vertical part, not simulated.

## 6. LED board ground fuse (Chris, 2026-11-30)
- **Since 2026-12-01 (Chris, PCB-7): SMD fuse on the FRONT of the LED board, Bel 0680H5000-05 (6.10 × 2.54 × 2.54, 5,000 A at 72 V DC per its sheet), centre pack y −77.45, z 279.70; the diffuser has a 5.0 × 7.6 mm window over it (pcb board 2772da75).** Earlier (superseded): Schurter SPT 5 × 20 pigtail 5 A (0001.2511.PT) in LED GND, beside J1 on the board's back; UL breaking 1500 A at 150 VDC (2014 sheet, ⚠️ not the current one) against an estimated 330–420 A: 3.6–4.5 ×. Opens slowly (minutes) on a few amps of fault. Not covered: +5 V and DATA. **Double fault (LED GND on chassis while B+ is on chassis):** pixels see about 9.6 V reversed (untested); DATA limited to ≈ 15 mA by 820 Ω (TI output clamp limit ±20 mA); +5 V may be back-fed past the eFuse's OUT limit. Accepted by default; the BQ half of the interlock still opens the contactor on a +5 V overvoltage (E1).
- BMS top screws at H202–H204: nylon M3 × 10, no washer. Keep-out round holes: head/washer/hex + 1.0 mm on every layer; H202–H204 as built are 3.5 mm (GND, +BATT on In2), rev C 4.0.

