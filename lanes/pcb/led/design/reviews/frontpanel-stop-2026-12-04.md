# Front panel stop: LED-side facts (pcb helper, 2026-12-04 ~21:00 UTC)

## 1. Timeline: how the pipe lost its light
- v1 `cad/tower.py` (eac5a3d9, 2026-11-23): "charge pipe slot" in the front plate; v02-v03 README: "LED status matrix and light pipe".
- v5-v16 (`tower5.py`...`tower15.py`, last ed093f9d 2026-11-24): `_front_panel` top edge stops 1 mm under the pipe, commented "edge-lit from LEDs on this edge". So the LED board's top edge was meant to light the pipe. No LED part was ever placed for it in any CAD/board file.
- v17 `tower17.py` (9350a396, 2026-11-27 22:17, main-battery): slot, `light_pipe()` and PIPE_Z copied unchanged; the edge-lit comment dropped ("front zone: LED board only"). From then on nothing names a light source.
- LED board intent (10110d1b, 2026-11-30, pcb) was written from tower17 `_front_panel` + spec §5: outline z 36...300.9, 309 matrix pixels, no pipe row. spec/interface.md §5 lists the pipe only as a footprint exception. Not caught by LED reviews 1-4 (they reviewed the board against its intent, not the front stack's purpose).

## 2. Geometry (tower17 at origin/master)
- LED board x 165.9-167.5, top z 300.9; top pixel row k 33 at z 296.8 (10 pixels, j odd, 15.56 mm pitch).
- Pipe (clear acrylic 3.0): x 169.69-178.47, z 301.9-304.9, y +-77.3; its back face is 2.19 mm ahead of the board front and 1.0 above the board top.
- Diffuser x 170.49-173.49, top 300.9. Plate inner face 175.49.
- Top screw tabs: notch z 305.94-314.74 at |y| >= 72.4. Antenna box x 166.5-167.1 (in the board plane), y -40...0, z 305.1-313.4. J1 header back face to z 303.85.

## 3. Option A (LED board re-spin)
- Extend outline 300.9 -> 305.4 full width (0.54 below the tab notch); +4.5 mm, 160 x 269.4 (+1.7 % area).
- Row of 20 SK6805-EC20 at z 303.4 (pipe centre), y -66.5...+66.5, pitch 7.0 = 10 segments x 2 pixels, 1.3 mm air to the pipe back face. +20 x 100 nF.
- Edge: pixel pads end ~0.9 mm from the new edge: under our 1.0 mm power-copper edge rule unless power feeds from below (it must). 4 mm band between row 33 pads (~298) and the new row for 5 V/GND/caps: tight, feasible.
- Chain: insert the 20 at the START (DATA_IN at J1 y -73, z ~290 -> pipe row -> old pixel 1 at (-77.8, 289)); appending after pixel 309 (bottom right, y 70, z 47.8) needs a ~260 mm return. Firmware index +20.
- Current: 20 x 15 mA = 0.30 A full white (1.5 W); one colour 0.10 A. Inside the 5 W cap / 2.39 A eFuse; the cap now covers 329 pixels.
- Price: NextPCB boards ~+2 %, +100 pixels for 5 boards ~+$10, +40 placements/board (623->663) ~+$10-20 assembly: est +$25-40 ⚠️ not quoted. Lead time unchanged.
- Main-battery side: antenna overlaps (z 305.1 vs 305.4) -> move it up >= 5 mm from board copper (z >= ~310) or elsewhere; check w_pe_bf (+y, "turns back above the light pipe") vs the extension.
- Evenness ⚠️: 20 spots 1.3 mm behind an 8.8 mm clear bar will show spots unless the pipe back face is frosted/diffusing. Not modelled or measured.
- Hours: generator + route 2.5-3, gates/fab/release_check 1, fresh review 1-1.5, fixes 0.5-1, re-upload + read-back 1 => 6-7.5 h. From 21:00 UTC that is 03:00-04:30. **Not credible by 03:30 with a fresh review; ~coin flip only if review finds nothing.**

## 3b. Option C (no LED board change): move the slot down to the top pixel row
- Slot + pipe at z 296.8 (k 33) instead of 303.4; plate row-33 holes replaced by the slot (k 32 hole edge 291.4 -> 3.8 mm web). Pipe back face at the diffuser front (173.49), so the 10 row-33 pixels (15.56 pitch) light it through the 3 mm diffuser: literally "10 segments".
- LED board, its review, fab files and cart unchanged. Firmware: row 33 = charge bar (matrix loses its top row). Main-battery: plate DXF, pipe part, CAD/checks, SCS re-quote. Evenness and brightness ⚠️ unmeasured.

## 4. Option B (delete slot + pipe): LED board unchanged; charge on the matrix (firmware's fill bar already planned).

## 5. Antenna
- Part: none chosen (bom.md P16 "not chosen"; audit-2026-12-03-bought P16 FAIL generic). Not in any cart or order. BMS U.FL at pack (19.6, 11.3); fab-notes says buy a pigtail >= 250 mm.
- Today's CAD puts the antenna above the slot (z 305.1-313.4 vs slot 301.8-305.0), 8 mm behind solid 3.175 Al: off the slot. Plate holes are Ø4.8 waveguides far below cutoff (v14 review C5: grid ~26 dB).
- A: slot stays, antenna must move (overlap) and sits off-slot ⚠️ loss unquantified. B: no front window at all (antenna above the board has no holes in front) -> needs another path. C: slot is in front of the board, so the antenna cannot sit behind it.
- Robust under all: external 2.4 GHz antenna through a bulkhead in an SCS part (rear plate or lid): Linx ANT-2.4-LCW-RPS dipole RP-SMA (DigiKey stock 3,498, $3.76) + U.FL-to-RP-SMA bulkhead pigtail (Taoglas CAB.01088 200 mm 1.37, stock 939, $5.31 ⚠️ connector end not confirmed from the drawing). Internal fallback: Molex 146153-0250 (flex 2.4/5 GHz, 250 mm, stock 4,438, $3.05) ⚠️ size not read from the drawing; needs >= ~5-10 mm from metal and a window.

## 6. Orphan scan (quick, PCB-side release parts)
- LED REV B: 4 x Ø3.4 standoff holes (mate spacers), Ø3.0 J1 peg, 7 screw notches (mate plate tabs), J1 (mates LED link): all mated. Diffuser LED_FUSE_WIN mates F1. No orphan found. The MISSING feature is the pipe row.
- BMS rev C1: U.FL on U2 has no mating antenna in any BOM/cart (P16). 4 holes match tower17 BMS_HOLE_XY (not re-measured). No other orphan found in fab-notes.
- Flex: ring pads/stiffeners all mate cell/bar studs and J201; no orphan found (quick read of README/design.md only).
