# Rev B connector and flex-tail audit (2026-11-30, asked by main-battery)

⚠️ **Layout A (BMS rev C, 2026-12-01) supersedes the positions in section 3:** J203 x 82.5…97.4, J204 14.8…21.3, J205 97.6…108.3, all on the −y edge. J203 (2×3, unfused B+) and J205 (2×2) are neighbours with courtyards 0.2-0.3 mm apart and plugs about 1.3 mm apart; by the Molex drawings a 2×2 plug can enter column 1 of the 2×3 header (`../connector-pinout-check.md` section 4), so bring-up must check it before power. See `../../hw/mech-report.md`.

Sources: Hirose FH12 catalog (local PDF, pp. 2, 6, 10, 15, 16) ✓; Molex 55690002-SD rev A2 ✓; hw/bms.kicad_pcb md5 24a82849 ✓. Molex PS-5556-001 (forces, cycles) is **not in hand** ⚠️.

## 1. J201, FH12-12S-0.5SH(55)
| Item | Value |
|---|---|
| Type | ZIF, **bottom contact**: exposed copper faces **down** (to the board), tail parallel to the board |
| Actuator | flip lever on the front, the side the tail enters (pack −x): lift it up with thumb or index finger, insert, rotate down until firmly closed. Not two fingers, not a fingernail, no screwdriver |
| Force while open | none sideways, backwards or down on the lever (it unhooks; then the whole connector is replaced). No pull or lift on the flex while locking |
| Tail | t 0.30 ± 0.05; **width 6.5 ± 0.07 at the tip** (the planned 8 mm must neck down to this); pitch 0.5, conductor 0.35 ± 0.03; exposed ≥ 3.5, stiffener end ≥ 4.5 from the tip, stiffener thickness ≥ 0.188, gold |
| Insertion depth | **not stated as a number on the pages read** ⚠️; full insertion until it stops, squarely |
| Slot | 6.57 nominal (dimension D) against 6.50 ± 0.07: play ≤ 0.14 total |
| Life | 20 cycles, 0.5 A per contact (70 % with all loaded), 50 mΩ max |
| Height / opening | 2.0 mm body; the lever swings up, so keep the space above J201 and about 10 mm in front (−x) free for a thumb |

**Mis-insertion.** A square tail at the right width cannot sit one pitch (0.5 mm) or half a pitch over: the slot allows ≤ 0.14 mm. What can go wrong is a **skewed, partly inserted, or lifted tail**, or a tail trimmed narrow (≈ 0.25 mm of sideways shift is enough for a contact to bridge two conductors). Adjacent pairs on pins 1-5 are CELL4/3/2/1/0: a bridge shorts **one cell, about 3.2-3.65 V** through the two flex necks; the 20 Ω on the board is behind the short and does not help. So the necks must open on a one-cell short: main-battery's flex design, **not verified here** ⚠️, and the FH12 contact (0.5 A) sees that current until they do. Pin 5/6 is CELL0/GND (≈ 0 V). Pins 6-12: GND and NTC, harmless. Pin 1 has no outer neighbour.
**Prevention (0 parts):** tail width tolerance ± 0.05, square tip, ears as depth stop, a visible line that must disappear fully, and J203 plugged before J201 (already the bench rule).

## 2. 1.0 mm pitch instead?
FH12-12S-1SH(55): Active at DigiKey, in stock (2026-11-30). Body 16.6 wide against 10.1, slot 13.07, tail about 13 mm.
- **Fits at J201: yes** by dimensions: 18 mm of edge at y 11.5...29.5 (board mm), x 0...8; no part is inside it (nearest R401 column x 9.6+, J208 from y 34.25). Only the CELLS label moves. Not placed or DRC-checked ⚠️.
- **Worth it: no. Keep 0.5 mm.** The same lever and the same skew failure; the slot already blocks a pitch shift at either pitch. Gain: about 0.5 mm of shift to bridge instead of 0.25, and bigger copper. Cost: the tail goes from 6.5 to 13 mm in both bends and in the sideways jog, and the 12 reviewed cell/NTC lines at the AFE are re-routed. Revisit if the necks cannot be made to open, or if Chris prefers the larger connector in hand.

## 3. Headers (Mini-Fit Jr 5569 right-angle, mates 5557)
Latch on the **top** of the plug, away from the board (Molex drawing); thumb release from above, with the lid off and the board in place. Mated top 13.8 mm above the board, 1.0 mm under the lid: the lid must be off. Molex note: **not to be mated or unmated live.** Mating force: not known until PS-5556-001 is read ⚠️ (measure with a gauge).

| Header | Pull direction | Neighbour, housing gap (centre distance less half-widths 6.9 / 4.8 / 2.7) | Reach |
|---|---|---|---|
| J202 2x4 | −y | H201 at 24 mm; J208's plug is on −x | fine |
| J203 2x3 | −y | J204: 12.85 − 6.9 − 2.7 = **3.2 mm** | no finger between: unplug J204 first (its −x side is free), or pull by the latch side from above |
| J204 2x1 | −y | J203 3.2 mm; J205 69 mm away | from the −x side |
| J205 2x2 | −y | alone (69 mm to J204) | fine |
| J206 2x3 | +y | J207: 18 − 6.9 − 2.7 = **8.4 mm** | narrow: J207 first |
| J207 2x1 | +y | J206 8.4 mm | from the +x side |
| J208 2x1 | −x | flex tail edge: 11 mm in y; J201 body 7.6 mm | fine; plug J208 after the flex so the thumb reaches the J201 lever |
| J601 USB-C | +y | J207 47 mm | lid off; bench only |

**The only pair a hand cannot straddle is J203/J204.** J204 and J207/J208 are the same 2x1 plug: labelled on silk, ≥ 130 mm apart (review m11).

## 4. Flex tail features
1. Tip 6.50 ± 0.05 wide and ≥ 8 mm long at that width, square, corners R ≤ 0.3; then widen to 8 mm with R ≥ 1 shoulders.
2. Two **ears** on the stiffener (about 2 mm each side) that stop against the connector front: set the distance from the tip to the **measured** full-insertion depth of a real FH12 ⚠️. Ears overlap the housing side walls (half width 4.5 against slot 3.29 and body 5.05; corrected 2026-11-30: outside the body they would not stop) and must clear the open lever ⚠️.
3. Stiffener (polyimide, to 0.30 total) on the side **opposite** the copper, ≥ 4.5 mm from the tip, ending before the first bend; bend starts ≥ 3 mm after its end, R ≥ 4, no vias, pads or pours in it, traces perpendicular.
4. A **pull tab** behind the stiffener: a 10 x 8 mm tongue to grip, never the tail itself.
5. Pin-1 mark and the arrow "THIS SIDE UP" on the side away from the copper; an insertion line that must disappear at the housing edge.
6. Slack: 5 mm of free S before the straight run, so plugging never pulls on the bend, and a mark for the board-side hold point.
7. Copper side at J201 must face down: check that the two bends (out of plane, no twist) leave it there.

## 5. Follow-up, 2026-11-30
- **Flex side confirmed for main-battery's path.** Tail runs −x with its upper face +z. Bend 1 turns −x to +z and takes the upper face to +x (toward the pack). Bend 2 turns +z to +x in the same sense and takes it to −z. So the face that is UP on the cell tops faces DOWN at J201: the exposed J201 contacts are on the cell-top UP face, and the ring pads need copper on the opposite face (double-sided flex with vias clear of both bends, or single-sided with windowed coverlay at the rings). The upper face is on the inside of both bends.
- **Developed length 216 mm** along the given centreline (x −135 to −104; arcs at R 4.15 on the neutral axis), not 207: 19.5 + 6.5 + 9.5 + 65.8 (jog, 50.6 over 42) + 54 + 6.5 + 12.5 + 19.7 (jog back) + 22. Add 5 mm slack: 221 mm. Bend lines at x −154.5/z 210.2 and z 320. Stiffener plus ears must end before x −112.
- **J204 to pack x 78: no.** Its courtyard would be board x 179.75...186.25, inside R911's (163.0...188.9). R911 would have to move 9 mm left into C310, R408, TP901 and U303. That is a re-placement of the precharge and 3V3 corner, not a local move.
- **Silk (next silk pass):** "LID OFF: NEVER PLUG OR UNPLUG LIVE" beside the title, and "GV14 COIL: OUT FIRST" at J204.
- **Do not plug or unplug any connector while the pack is live** (Molex 55690002-SD note 9): put this in the pack README.
- **Mating force, partial answer ⚠️:** PS-5556-001 itself not obtained (Molex link gave no file). Search summaries only: an old revision (2004, rev C) is reported at ≤ 0.7 kgf (6.9 N) to mate and ≥ 0.35 kgf (3.4 N) to unmate; a 2016 rev E8 excerpt mentions a 14.7 N maximum insertion figure, unclear whether per terminal. Both read as **per circuit at most** ⚠️, which would put a 2x3 (3 populated) at very roughly 20 N and the 2x4 (7) at 50 N: an upper bound, not a measurement. Durability **30 mating cycles max** ✓ (Farnell/Molex part sheet 2289682, citing PS-5556-001). Read the real document or use a gauge before relying on any of it.
